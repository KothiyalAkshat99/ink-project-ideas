"""dxf2assets scenario: which regions, conventions, plants and notes go into which session, and the truth."""
import argparse
import copy
import io
import json
import math
import random
import tarfile
from pathlib import Path

import dxfgen as G
from dxfgen import A

QUAD = {(0, 0): "SW", (1, 0): "SE", (0, 1): "NW", (1, 1): "NE"}
WE = {(0, 0): "W", (1, 0): "E"}

ERA = {
    "c1": (1988, 1999, ["PE", "PE", "ST"], {"PE": [63, 90, 125, 180], "ST": [100, 150]}),
    "c2": (1962, 1975, ["CI", "CI", "ST"], {"CI": [75, 100, 150, 200], "ST": [100, 150]}),
    "c3": (1978, 1989, ["CI", "ST", "PE"], {"CI": [100, 150], "ST": [100, 150], "PE": [90, 125]}),
    "c4": (2001, 2008, ["PE", "PE"], {"PE": [90, 125, 180, 250]}),
    "c5": (2018, 2025, ["PE"], {"PE": [63, 90, 125, 180]}),
}


def region(prefix, origin, cols, rows, conv, seed, names, plant=True):
    assets, gaps = G.build_region(prefix, origin, cols, rows, ERA[conv], seed, plant)
    for a in assets:
        sx, sy = int(a.sheet[len(prefix)]), int(a.sheet[len(prefix) + 1])
        a.sheet = prefix + names[(sx, sy)]
    return assets


def sheets(assets):
    return sorted({a.sheet for a in assets})


def frame_for(sheet, prefix, origin, names):
    inv = {prefix + v: k for k, v in names.items()}
    sx, sy = inv[sheet]
    return G.frame_of(origin, sx, sy)


def write_region(out, folder, assets, conv, prefix, origin, names, extra=None, surveyed=None):
    folder = out / folder
    folder.mkdir(parents=True, exist_ok=True)
    for sh in sheets(assets):
        mine = [a for a in assets if a.sheet == sh]
        fr = frame_for(sh, prefix, origin, names)
        if conv == "c2":
            txt = G.write_c2(mine, sh, fr, surveyed)
        elif conv == "c1":
            txt = G.write_c1(mine, sh, fr, (extra or {}).get(sh, ()))
        else:
            txt = G.WRITERS[conv](mine, sh, fr)
        (folder / f"{sh}.dxf").write_bytes(txt.encode("ascii"))


def truth_assets(assets):
    return [a for a in assets if not getattr(a, "unmapped", False)]


def asset_csv(path, assets):
    rows = G.asset_rows(truth_assets(assets))
    for r in rows:
        r["class"] = r["cls"]
    G.write_csv(path, [r for r in rows if r["class"] != "endcap"],
                ["sheet", "class", "material", "diameter_mm", "pressure", "install_year", "length_m", "ref"])


def summary_csv(path, assets):
    G.write_csv(path, G.sumrows(truth_assets(assets)), G.SUM_HDR)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--only-bulk", action="store_true")
    a = ap.parse_args()
    out, truth, chk = Path(a.out), Path(a.truth), Path(a.check_inputs)
    checks = {}
    if a.only_bulk:
        bulk(out, None, checks, write=True)
        return
    for p in (out, truth, chk):
        p.mkdir(parents=True, exist_ok=True)

    # ---------------- region A: 1990s house standard (s1, s2, s5, s7, s10)
    oA = (426000.0, 552000.0)
    A_ = region("NZ2652", oA, 2, 2, "c1", 101, QUAD)
    rng = random.Random(1101)
    mains = [x for x in A_ if x.kind == "main" and x.press == "LP"]
    for m in rng.sample(mains, 2):
        m.missing = "year"
    ac = [m for m in mains if m.sheet == "NZ2652NE" and m.pts[0][0] == m.pts[1][0]][3]
    ac.layer_override, ac.unmapped = "GM-LP-AC", True
    # syphons on two horizontal LP mains (rot 90: connection point 0.8 m north of the insert)
    for m in [x for x in mains if x.pts[0][1] == x.pts[1][1] and x.sheet == "NZ2652SW"][4:6]:
        px, py = G.mid(m.pts)
        A_.append(A("syphon", [(px + 10.0, py - 0.8)], rot=90.0, sheet=m.sheet))
    # a valve drawn 0.6 m off its main
    v = [x for x in A_ if x.kind == "valve" and x.sheet == "NZ2652SE"][2]
    v.pts = [(v.pts[0][0] + (0.6 if v.rot == 90.0 else 0.0), v.pts[0][1] + (0.6 if v.rot == 0.0 else 0.0))]
    v.off = True
    sk = {"NZ2652NW": [("SKETCH", G.e_line("SKETCH", (426100.0, 552600.0), (426130.0, 552640.0))),
                       ("SKETCH", G.e_text("SKETCH", (426102.0, 552645.0), "PROPOSED DIVERSION?"))]}
    write_region(out, "drawings/1990s", A_, "c1", "NZ2652", oA, QUAD, extra=sk)
    asset_csv(truth / "s1_assets.csv", A_)
    summary_csv(truth / "s1_summary.csv", A_)
    tA = G.topology(truth_assets(A_))
    tAc = G.topology(truth_assets(A_), close_gaps=True)
    dangle_rows = []
    for i, e in tA["dangles"]:
        m = tA["mains"][i]
        p = m.pts[0 if e == 0 else -1]
        near = min(((G.poly_dist(p, o.pts), j, o) for j, o in enumerate(tA["mains"]) if j != i), key=lambda t: (t[0], t[1]))
        near = (near[0], near[2])
        dangle_rows.append(dict(sheet=m.sheet, x=f"{p[0]:.2f}", y=f"{p[1]:.2f}", gap_m=f"{near[0]:.2f}",
                                candidate_pressure=near[1].press, closable="yes" if near[0] <= G.GAP else "no"))
    G.write_csv(truth / "s2_dangles.csv", dangle_rows, ["sheet", "x", "y", "gap_m", "candidate_pressure", "closable"])
    checks["s1"] = dict(assets=sum(1 for x in truth_assets(A_) if x.kind != "endcap"),
                        mains=sum(1 for x in truth_assets(A_) if x.kind == "main"),
                        valves=sum(1 for x in A_ if x.kind == "valve"),
                        length_m=round(sum(x.length() for x in truth_assets(A_) if x.kind == "main"), 1),
                        missing_year=2, unmapped_layers={"NZ2652NE": ["GM-LP-AC"], "NZ2652NW": ["SKETCH"]})
    checks["s2"] = dict(components=tA["components"], dangles=len(tA["dangles"]),
                        unconnected_valves=len(tA["unconnected_valves"]),
                        unconnected_valve_ref=[x.ref for x in tA["unconnected_valves"]],
                        closed=len(tAc["closed"]), components_after_closing=tAc["components"],
                        closed_lp_to_mp=sum(1 for i, e, j, d in tAc["closed"]
                                            if tAc["mains"][i].press != tAc["mains"][j].press))
    # ---------------- regions B, C, D: conventions 2, 3, 4 (s3)
    oB, oC, oD = (424000.0, 556000.0), (428000.0, 556000.0), (430000.0, 552000.0)
    B_ = region("NZ2456", oB, 2, 1, "c2", 202, WE)
    C_ = region("NZ2856", oC, 2, 1, "c3", 303, WE)
    D_ = region("NZ3052", oD, 2, 1, "c4", 404, WE)
    for k, m in enumerate([x for x in D_ if x.kind == "main"]):
        m.ref = f"GN117-P{k + 1:04d}"
    for x in D_:
        if x.kind in ("valve", "governor"):
            x.ref = "GN117-" + x.ref
    write_region(out, "drawings/1970s", B_, "c2", "NZ2456", oB, WE, surveyed=1974)
    write_region(out, "drawings/1980s", C_, "c3", "NZ2856", oC, WE)
    write_region(out, "drawings/2000s", D_, "c4", "NZ3052", oD, WE)
    for nm, R in (("s3_summary_1970s", B_), ("s3_summary_1980s", C_), ("s3_summary_2000s", D_)):
        summary_csv(truth / f"{nm}.csv", R)
    asset_csv(truth / "s3_assets_1970s.csv", B_)
    checks["s3"] = dict(detect={**{s: "1970s" for s in sheets(B_)}, **{s: "1980s" for s in sheets(C_)},
                                **{s: "2000s" for s in sheets(D_)}, **{s: "1990s" for s in sheets(A_)}},
                        topo_1970s=G.topo_metrics(B_), topo_1980s=G.topo_metrics(C_), topo_2000s=G.topo_metrics(D_))
    # ---------------- region E: new 1980s sheets with mirrored inserts (s4)
    oE = (428000.0, 558000.0)
    E_ = region("NZ2858", oE, 2, 1, "c3", 505, WE, plant=False)
    ysp = oE[1] + 150 + 2.4
    specials = []
    for k, (gx, mirror) in enumerate(((oE[0] + 180.0, "scale"), (oE[0] + 680.0, "extrusion"))):
        y = ysp + 20.0
        sheet = "NZ2858" + WE[(G.sheet_of(gx, y, oE)[0], 0)]
        specials.append(A("main", [(gx, ysp), (gx, y)], mat="ST", dia=100, press="MP", year=1987, sheet=sheet))
        specials.append(A("governor", [(gx + 1.2, y)], rot=180.0, mirror=mirror, ref=f"G58{k + 1}", sheet=sheet))
        specials.append(A("main", [(gx + 2.4, y), (gx + 40.0, y)], mat="PE", dia=90, press="LP", year=1987,
                          sheet=sheet))
        specials.append(A("endcap", [(gx + 40.0, y)], rot=0.0, sheet=sheet))
    hz = [x for x in E_ if x.kind == "main" and x.press == "LP" and x.pts[0][1] == x.pts[1][1]]
    for k, m in enumerate(hz[2:5]):
        px, py = G.mid(m.pts)
        mir = "extrusion" if k == 2 else "scale"
        specials.append(A("syphon", [(px + 7.0, py + 0.8)], rot=90.0 if mir == "scale" else 270.0, mirror=mir,
                          sheet=m.sheet))
    E_ += specials
    write_region(out, "drawings/1980s_batch2", E_, "c3", "NZ2858", oE, WE)
    summary_csv(truth / "s4_summary_batch2.csv", E_)
    tE = G.topology(E_)
    G.write_csv(truth / "s4_governors.csv", [dict(ref=g.ref, inlet="MP", outlet="LP") for g in E_ if g.kind == "governor"],
                ["ref", "inlet", "outlet"])
    checks["s4"] = dict(topo=G.topo_metrics(E_), governors=sum(1 for x in E_ if x.kind == "governor"),
                        syphons=sum(1 for x in E_ if x.kind == "syphon"),
                        mirrored_governors=["G581", "G582"])
    # what a reader that ignores mirroring would see
    naive = copy.deepcopy(E_)
    for x in naive:
        if x.mirror == "scale":
            x.mirror = ""
        elif x.mirror == "extrusion":
            x.mirror, x.pts = "", [(-x.pts[0][0], x.pts[0][1])]
    checks["s4"]["naive_topo"] = G.topo_metrics(naive)
    # ---------------- s5: reviewer status + an edited copy of a signed-off sheet (check input)
    rev = out / "review"
    rev.mkdir(exist_ok=True)
    (rev / "status.csv").write_text("sheet,status,reviewer,date\nNZ2652SW,signed-off,K. Osei,2027-01-18\n"
                                    "NZ2652SE,in-review,K. Osei,2027-01-20\nNZ2456W,open,,\n", newline="")
    sw = [copy.deepcopy(x) for x in A_ if x.sheet == "NZ2652SW"]
    edited = [x for x in sw if x.kind == "main" and x.press == "LP"][0]
    edited.dia = 250 if edited.dia != 250 else 180
    (chk / "edited").mkdir(parents=True, exist_ok=True)
    (chk / "edited/NZ2652SW.dxf").write_bytes(G.write_c1(sw, "NZ2652SW", frame_for("NZ2652SW", "NZ2652", oA, QUAD))
                                              .encode("ascii"))
    review = []
    for sh in sheets(A_):
        mine = truth_assets([x for x in A_ if x.sheet == sh])
        review.append(dict(sheet=sh, unmapped_layers=";".join(checks["s1"]["unmapped_layers"].get(sh, [])),
                           missing_attributes=sum(1 for x in mine if x.missing),
                           dangles=sum(1 for i, e in tA["dangles"] if tA["mains"][i].sheet == sh),
                           unconnected_valves=sum(1 for x in tA["unconnected_valves"] if x.sheet == sh)))
    G.write_csv(truth / "s5_review.csv", review, ["sheet", "unmapped_layers", "missing_attributes", "dangles",
                                                   "unconnected_valves"])
    # ---------------- region F: the fifth contractor (s6)
    oF = (432000.0, 556000.0)
    F_ = region("NZ3256", oF, 2, 1, "c5", 606, WE)
    write_region(out, "drawings/2026_survey", F_, "c5", "NZ3256", oF, WE)
    summary_csv(truth / "s6_summary_2026.csv", F_)
    checks["s6"] = dict(topo=G.topo_metrics(F_))
    # ---------------- s7: gap list instead of closing
    checks["s7"] = dict(components=tA["components"], dangles=len(tA["dangles"]))
    # ---------------- s8: the 2000s sheets redrawn to the house standard
    write_region(out, "drawings/2000s_redrawn", D_, "c1", "NZ3052", oD, WE)
    xw = [dict(old_asset_id=x.ref, sheet=x.sheet, cls=x.kind) for x in D_ if x.kind in ("main", "valve", "governor")]
    G.write_csv(truth / "s8_crosswalk_old_ids.csv", xw, ["old_asset_id", "sheet", "cls"])
    checks["s8"] = dict(crosswalk_rows=len(xw))
    # ---------------- s10: corrected sheets
    corr, changes = corrections(A_, oA)
    for sh, items in corr.items():
        (out / "corrections").mkdir(exist_ok=True)
        (out / f"corrections/{sh}_rev2.dxf").write_bytes(
            G.write_c1(items, sh, frame_for(sh, "NZ2652", oA, QUAD)).encode("ascii"))
    G.write_csv(truth / "s10_changes.csv", changes, ["sheet", "class", "change"])
    checks["s10"] = dict(changes=len(changes),
                         unchanged={sh: sum(1 for x in truth_assets(corr[sh]) if x.kind != "endcap") -
                                    sum(1 for c in changes if c["sheet"] == sh and c["change"] != "removed")
                                    for sh in corr})
    notes(out)
    bulk(out, truth, checks, write=False)
    (truth / "checks.json").write_text(json.dumps(checks, indent=1, sort_keys=True) + "\n")


def corrections(A_, oA):
    corr, changes = {}, []
    se = [copy.deepcopy(x) for x in A_ if x.sheet == "NZ2652SE"]
    v = [x for x in se if x.kind == "valve" and not getattr(x, "off", False)][0]
    v.pts = [(v.pts[0][0] + (3.0 if v.rot == 0.0 else 0.0), v.pts[0][1] + (3.0 if v.rot == 90.0 else 0.0))]
    changes.append(dict(sheet="NZ2652SE", **{"class": "valve"}, change="moved"))
    m = [x for x in se if x.kind == "main" and x.press == "LP" and x.dia == 90 and not x.missing][0]
    m.dia = 125
    changes.append(dict(sheet="NZ2652SE", **{"class": "main"}, change="attributes"))
    # a new 63 PE service main off a junction, capped
    j = [x for x in se if x.kind == "main" and x.press == "LP" and x.pts[0][0] == x.pts[1][0]][1]
    p = j.pts[0]
    se.append(A("main", [p, (p[0] + 25.0, p[1] + 0.0)], mat="PE", dia=63, press="LP", year=2026, sheet="NZ2652SE"))
    se.append(A("endcap", [(p[0] + 25.0, p[1])], rot=0.0, sheet="NZ2652SE"))
    changes.append(dict(sheet="NZ2652SE", **{"class": "main"}, change="added"))
    corr["NZ2652SE"] = se
    nw = [copy.deepcopy(x) for x in A_ if x.sheet == "NZ2652NW"]
    r = [x for x in nw if x.kind == "main" and x.press == "LP" and x.pts[0][1] == x.pts[1][1]
         and abs(x.length() - 100) < 1e-6][2]
    (x1, y1), (x2, y2) = r.pts
    r.pts = [(x1, y1), (x1 + 30.0, y1), (x1 + 30.0, y1 - 8.0), (x1 + 70.0, y1 - 8.0), (x1 + 70.0, y1), (x2, y2)]
    changes.append(dict(sheet="NZ2652NW", **{"class": "main"}, change="geometry"))
    gone = [x for x in nw if x.kind == "main" and x.press == "LP" and x.pts[0][1] == x.pts[1][1] and x is not r
            and not x.missing][5]
    nw.remove(gone)
    for v in [x for x in nw if x.kind == "valve" and G.poly_dist(x.pts[0], gone.pts) < 0.2]:
        nw.remove(v)
        changes.append(dict(sheet="NZ2652NW", **{"class": "valve"}, change="removed"))
    changes.append(dict(sheet="NZ2652NW", **{"class": "main"}, change="removed"))
    corr["NZ2652NW"] = nw
    return corr, changes


def bulk(out, truth, checks, write):
    """4,000 sheets (80 x 50) of a sparse 250 m street grid, conventions 1990s and 1980s mixed, in one tar."""
    origin = (400000.0, 530000.0)
    rng = random.Random(9000)
    cols, rows = 80, 50
    xs = [origin[0] + 125 + 250 * k for k in range(cols * 2)]
    ys = [origin[1] + 125 + 250 * k for k in range(rows * 2)]
    era = ERA["c1"]
    assets = []
    segs = [((x, a), (x, b)) for x in xs for a, b in zip(ys, ys[1:])] + \
           [((a, y), (b, y)) for y in ys for a, b in zip(xs, xs[1:])]
    for k, (p, q) in enumerate(segs):
        m = rng.choice(era[2])
        at = dict(mat=m, dia=rng.choice(era[3][m]), year=rng.randrange(era[0], era[1] + 1), press="LP")
        for piece in G.split_at_sheets([p, q], origin):
            sx, sy = G.sheet_of((piece[0][0] + piece[1][0]) / 2, (piece[0][1] + piece[1][1]) / 2, origin)
            assets.append(A("main", piece, sheet=f"BK{sx:02d}{sy:02d}", **at))
    conv = {f"BK{sx:02d}{sy:02d}": ("c1" if rng.random() < 0.6 else "c3") for sx in range(cols) for sy in range(rows)}
    mains = assets
    tot = {}
    for x in mains:
        tot[x.mat] = tot.get(x.mat, 0.0) + x.length()
    if truth is not None:
        t = G.topology(mains)
        checks["s9"] = dict(sheets=cols * rows, mains=len(mains), components=t["components"],
                            dangles=len(t["dangles"]), length_by_material={k: round(v, 1) for k, v in tot.items()},
                            sheets_1990s=sum(1 for v in conv.values() if v == "c1"))
    if not write:
        return
    by = {}
    for x in mains:
        by.setdefault(x.sheet, []).append(x)
    folder = out / "bulk"
    folder.mkdir(parents=True, exist_ok=True)
    with tarfile.open(folder / "drawings_2027_full_set.tar", "w", format=tarfile.GNU_FORMAT) as tf:
        for sh in sorted(conv):
            sx, sy = int(sh[2:4]), int(sh[4:6])
            fr = G.frame_of(origin, sx, sy)
            txt = (G.write_c1 if conv[sh] == "c1" else G.write_c3)(by.get(sh, []), sh, fr).encode("ascii")
            ti = tarfile.TarInfo(f"drawings_full/{conv[sh] == 'c1' and '1990s' or '1980s'}/{sh}.dxf")
            ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(txt), 1798761600, 0o644, 0, 0, "", ""
            tf.addfile(ti, io.BytesIO(txt))


def notes(out):
    c = out / "conventions"
    c.mkdir(exist_ok=True)
    (c / "DS-90_drawing_standard.txt").write_text(DS90, newline="\r\n")
    (c / "older_and_contractor_conventions.txt").write_text(OLDER, newline="\r\n")
    n = out / "notes"
    n.mkdir(exist_ok=True)
    (n / "gis_team_topology_rules.txt").write_text(TOPO, newline="\r\n")
    (n / "batch2_cover_email.txt").write_text(BATCH2, newline="\r\n")
    (n / "review_process.txt").write_text(REVIEW, newline="\r\n")
    (n / "incident_IR-2027-004.txt").write_text(INCIDENT, newline="\r\n")
    (n / "redraw_completion_GN-2027-031.txt").write_text(REDRAW, newline="\r\n")
    (n / "corrections_cover_note.txt").write_text(CORR, newline="\r\n")
    k = out / "contractor5"
    k.mkdir(exist_ok=True)
    (k / "LAYER_SCHEDULE.txt").write_text(C5, newline="\r\n")


DS90 = """Drawing standard DS-90 (gas mains records, 1990 onwards) - summary of what matters for the migration
====================================================================================================
Units metres, British National Grid. AutoCAD R2000 drawings (older R14 sheets were saved forward in 2001).

Mains        LWPOLYLINE on layer GM-<pressure>-<material>
             pressure LP (low, < 75 mbar), MP (medium, 75 mbar - 2 bar), IP (intermediate)
             material PE (polyethylene), ST (steel), CI (cast iron), DI (ductile iron)
             a MAINTAG block at the middle of the main carries attributes DIA (nominal diameter, mm) and
             YR (year laid)
Valves       block GV, attribute VNO (valve number); drawn on top of the main, insertion point on the main
Governors    block GOV, attribute GNO; inlet side of the symbol at local -1.2 m, outlet at +1.2 m
Syphons      block SYPH (water trap), connection to the main at local +0.8 m
End caps     block EC at a capped end
Other layers (FRAME, TITLE, construction layers) are not records.
Each block definition has POINT entities on layer CONN at its connection points.
"""

OLDER = """Older and contractor drawing conventions (from the records office's notes)
==========================================================================
1970s hand-digitised sheets (bureau digitising 1989, AutoCAD R12):
  mains are chains of LINEs on layer MAINS, digitised in short pieces; one TEXT label per run on MAINS-TEXT,
  e.g. "6in CI LP" (size in inches, material, pressure), placed beside the middle of the run; a run ends at a
  junction or a bend. Valves block V on VALVES with the valve number as TEXT next to it; governors block G on
  GOVS, number as TEXT. No year on the mains: use the SURVEYED year in the title block.
  Inch sizes: 3in = 75 mm, 4in = 100 mm, 6in = 150 mm, 8in = 200 mm, 12in = 300 mm.
1980s CAD sheets (AutoCAD R12):
  mains POLYLINE (with VERTEX records) on 80-MAIN-<pressure>; tag block TAG80 at the middle with SIZE (inches
  with a " for CI and ST, mm for PE), MATL and DATE (year); VALVE80 (REF), GOV80 (REF), SYPH80, CAP80.
2000s contractor as-laid set (contract GN/2004/117, AutoCAD 2004):
  mains LWPOLYLINE on UTIL_GAS_<nominal dia>_<material> (PE100 / PE80 / ST, all count as PE or ST) with width
  0.25; CTR_PIPE_TAG block with NOM_DIA, MATERIAL, PRESSURE, INST_DATE (dd/mm/yyyy) and ASSET_ID; CTR_VALVE
  (ASSET_ID, TYPE), CTR_PRI (district governor, ASSET_ID), CTR_CAP.
"""

TOPO = """From the GIS team: what 'connected' means for the network model
==============================================================
- Snap tolerance 0.10 m. A main's end connects to another main when it lies within 0.10 m of that main
  (its end or anywhere along it - a tee). Mains that merely cross do not connect.
- Fittings connect through their connection points (block CONN points, after the insert's scale, rotation and
  mirroring): a valve or governor point within 0.10 m of a main connects to it.
- A dangle is a main end that connects to nothing (no main, no fitting, no end cap).
- An unconnected valve has a connection point that is on no main.
- For the regulator we need connected components and the list of dangles.
"""

BATCH2 = """From: records office
Subject: second batch of 1980s sheets (NZ2858)

These two sheets came back from the scanning contractor's archive. The CAD operator in 1986 mirrored and
rotated symbols freely - some with a negative X scale, some by flipping the view (they come out with an
extrusion direction of 0,0,-1). The two district governors on these sheets feed the estate from the MP spur.
"""

REVIEW = """Sheet review (records team)
=========================
Every converted sheet gets a review list: layers we could not map, mains or fittings missing attributes,
topology issues (dangles, unconnected valves). The reviewer works through it and records the outcome in
review/status.csv (sheet, status open / in-review / signed-off, reviewer, date). Once a sheet is signed off its
assets are what goes to the regulator: a later conversion must not change them unless the sheet is reopened.
"""

INCIDENT = """Incident report IR-2027-004 - network model connections
=======================================================
The trial network model sent to the hydraulic modelling team contained 312 connections that do not exist: the
automatic gap closing joined low-pressure stubs and ends to medium-pressure mains running alongside them in the
same street, across the carriageway. The modelling team found LP and MP networks merged in 40 places.
Decision: no automatic connections. Every gap goes to the sheet's review list with its length and the
candidate main(s) for a person to decide.
"""

REDRAW = """Redraw completion note GN-2027-031
==================================
The 2000s contractor sheets (NZ3052W, NZ3052E) have been redrawn by the drawing office to our house standard
DS-90 so that all current records follow one standard. The redrawn sheets replace the contractor sheets; the
contractor's ASSET_IDs are not carried on the redrawn sheets. The contractor importer is no longer needed.
Downstream systems still hold the GN117-... asset ids and need a crosswalk.
"""

CORR = """Corrected sheets, revision 2 (records office)
=============================================
NZ2652SE rev 2: valve moved to its surveyed position; a main's diameter corrected; the 2026 service main added.
NZ2652NW rev 2: main rerouted around the new culvert; an abandoned main removed (abandoned 2026).
"""

C5 = """LAYER SCHEDULE - survey contract SC-2026-09 (contractor's drawing standard)
=========================================================================
AutoCAD 2013 format. One layer per asset class:
  GAS-MAIN   mains (LWPOLYLINE); data block GM_DATA at mid-length with
             SIZE_MM    nominal diameter, mm
             MAT_CODE   1 = PE, 2 = ST, 3 = CI
             OP_PRESS   operating pressure in mbar (75 = LP, 2000 = MP)
             LAID       year laid
  GAS-VALVE  block VLV, attribute TAG
  GAS-PRS    pressure reducing station (district governor), block PRS, attribute TAG; inlet at local -1.2
  GAS-CAP    block CAP
  SHEET      frame and title
Connection points as POINTs on layer CONN inside each block.
"""
