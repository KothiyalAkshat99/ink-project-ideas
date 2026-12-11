#!/usr/bin/env python3
"""Build every flatpanel fixture (samples/), check-time input (check_inputs/) and truth file (truth/).

python3 -I gen/build_all.py            # from the assets folder; stdlib for the samples, numpy (QA side) for truth
python3 -I gen/build_all.py --big      # also writes the s9 yacht cover (15 MB, not committed)
Seeds: 4107 (reexport shuffle), 4108 (s6 damage). Deterministic: truth numbers are rounded before writing.
"""
import json, math, os, random, sys
sys.dont_write_bytecode = True
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from geom import Hood, hood_panels, paraboloid_panels, cap_panels, write_obj, dist, rnd   # noqa: E402
import meshtruth as mt   # noqa: E402
import numpy as np   # noqa: E402

ROOT = HERE.parent
S = ROOT / "samples"
T = ROOT / "truth"
C = ROOT / "check_inputs"


def w(rel, text, crlf=False):
    p = S / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="\r\n" if crlf else "\n") as fh:
        fh.write(text)


def obj(rel, panels, **kw):
    p = S / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    return write_obj(str(p), panels, **kw)


def r2(x, n=2):
    return round(float(x), n)


def seam_key(a, b):
    return "|".join(sorted([a, b]))


def dxf_r12(path, polylines, texts=()):
    out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSBASE", "10", "0.0", "20", "0.0",
           "30", "0.0", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for layer, pts in polylines:
        out += ["0", "POLYLINE", "8", layer, "66", "1", "70", "1"]
        for x, y in pts:
            out += ["0", "VERTEX", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y, "30", "0.0"]
        out += ["0", "SEQEND", "8", layer]
    for layer, x, y, h, s in texts:
        out += ["0", "TEXT", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y, "30", "0.0", "40", "%.1f" % h, "1", s]
    out += ["0", "ENDSEC", "0", "EOF"]
    p = S / path
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="\r\n") as fh:
        fh.write("\n".join(out) + "\n")


def boundary_loop(panel):
    """Ordered boundary vertex loop of a disc-like panel."""
    es = mt.boundary_edges(panel)
    adj = {}
    for a, b in es:
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    start = es[0][0]; loop = [start]; prev = None
    while True:
        nxt = [v for v in adj[loop[-1]] if v != prev]
        prev = loop[-1]
        if nxt[0] == start:
            break
        loop.append(nxt[0])
    return loop


def shoelace(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def poly_perim(pts):
    return sum(dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))


def offset_area(pts, dists):
    """Mitred outward offset of a closed polygon, edge i (pts[i]->pts[i+1]) moved out by dists[i]."""
    if shoelace(pts) < 0:
        pts = pts[::-1]; dists = dists[::-1]
        dists = dists[1:] + dists[:1]
        # after reversal edge i joins pts[i] -> pts[i+1] of the reversed list = old edge n-2-i; recompute below
    n = len(pts)
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L   # outward for CCW
        d = dists[i]
        lines.append(((x1 + nx * d, y1 + ny * d), (dx / L, dy / L)))
    out = []
    for i in range(n):
        (p, u), (q, v) = lines[i - 1], lines[i]
        den = u[0] * v[1] - u[1] * v[0]
        if abs(den) < 1e-9:
            out.append(q)
            continue
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((p[0] + u[0] * t, p[1] + u[1] * t))
    return abs(shoelace(out))


def edge_class(panel, panels, a, b, seam_allow, hem):
    V = panel["verts"]; key = frozenset([V[a], V[b]])
    for o in panels:
        if o is panel:
            continue
        oV = o["verts"]
        if any(frozenset([oV[x], oV[y]]) == key for x, y in mt.boundary_edges(o)):
            return seam_allow[seam_key(panel["name"], o["name"])]
    return hem


def notch_count(L, step=300.0, clear=50.0):
    k = 0
    while (k + 1) * step <= L - clear + 1e-9:
        k += 1
    return k


def panel_summary(panels):
    out = {}
    for p in panels:
        out[p["name"]] = {"area_m2": r2(mt.area3d(p) / 1e6, 4), "perimeter_mm": r2(mt.perimeter(p), 1),
                          "vertices": len(p["verts"]), "triangles": len(mt.tris(p)),
                          "max_angle_defect_deg": r2(mt.angle_defect_max(p), 3)}
    return out


def main():
    big = "--big" in sys.argv
    truth = {}
    hood = Hood()

    # ------------------------------------------------------------ s1
    hv3 = hood_panels(hood)
    scan_ref = ["o SCAN_REF_GUNWALE"] + ["v %.4f %.4f %.4f" % (x, 1010.0, -55.0) for x in (0.0, 400.0, 800.0, 1250.0)]
    nv = sum(len(p["verts"]) for p in hv3)
    scan_ref += ["l %d %d %d %d" % (nv + 1, nv + 2, nv + 3, nv + 4)]
    obj("models/s1/hood_v3.obj", hv3, extra_lines=scan_ref)
    w("models/s1/hood_v3.mtl", "# Rhino\n\nnewmtl canvas\nKa 0.0000 0.0000 0.0000\nKd 0.1765 0.2471 0.3647\n"
      "Ks 1.0000 1.0000 1.0000\nTf 0.0000 0.0000 0.0000\nd 1.0000\nNs 0\n", crlf=True)
    tri3 = [
        {"name": "FLAP_A", "verts": [rnd(p) for p in [(0, 0, 0), (600, 0, 0), (600, 400, 0), (0, 400, 0)]],
         "faces": [[0, 1, 2], [0, 2, 3]]},
        {"name": "FLAP_B", "verts": [rnd(p) for p in [(600, 0, 0), (600, 400, 0), (900, 400, 300), (900, 0, 300)]],
         "faces": [[0, 3, 2], [0, 2, 1]]},
        {"name": "FLAP_C", "verts": [rnd(p) for p in [(0, 400, 0), (600, 400, 0), (900, 400, 300), (300, 650, 250)]],
         "faces": [[0, 1, 3], [1, 2, 3]]},
    ]
    obj("models/s1/three_panels.obj", tri3, normals=False, mtl=False)
    w("models/s1/jobsheet_hood_v3.txt", """JOB 25-118  SPRAY HOOD v3   customer boat: MERLIN (36 ft sloop, 2004)
Scan: Leica BLK360 over the coachroof 14/10, cleaned in Rhino 8, surface by RP
Export: Rhino 8 > File > Export Selected > OBJ
   - Export Rhino object names as OBJ objects
   - Mesh: custom, max edge length 100 mm, quads kept
   - Units: millimetres (model units)
   - Write normals: yes
Panels: SIDE_P, TOP, SIDE_S, BACK (window panel cut later from BACK)
SCAN_REF_GUNWALE is the reference polyline, not a panel.
Fabric: Sunbrella Marine 152 cm, navy. Seams welded on the hood top, sewn into the back panel.
Cutter: Eastman, takes DXF R12, units mm, one closed polyline per cut line.
""", crlf=True)
    seams1 = mt.seams(hv3)
    truth["s1"] = {"panels": panel_summary(hv3), "panel_names": sorted(p["name"] for p in hv3),
                   "seams_3d_mm": {seam_key(*k): r2(v, 1) for k, v in sorted(seams1.items())},
                   "total_area_m2": r2(sum(mt.area3d(p) for p in hv3) / 1e6, 4),
                   "three_panels": {"panels": panel_summary(tri3),
                                    "seams_3d_mm": {seam_key(*k): r2(v, 1) for k, v in sorted(mt.seams(tri3).items())}}}

    # ------------------------------------------------------------ s2
    cap = cap_panels()
    obj("models/s2/winch_cover.obj", cap)
    side_p = [p for p in hv3 if p["name"] == "SIDE_P"][0]
    uv = mt.lscm(side_p)
    loop = boundary_loop(side_p)
    pts = [tuple(uv[i]) for i in loop]
    new_perim, new_area = poly_perim(pts), abs(shoelace(pts))
    # the 2019 hand pattern: every 3rd boundary point, 0.4 % longer along the panel's long axis, moved on the table
    old = [(x * 1.004 + 512.0, y + 230.0) for k, (x, y) in enumerate(pts) if k % 3 == 0]
    dxf_r12("patterns/2019/hood_side_port.dxf", [("PATTERN", old)],
            texts=[("TEXT", 700.0, 500.0, 25.0, "MERLIN HOOD SIDE PORT 2019 RP")])
    truth["s2"] = {
        "developable": {p["name"]: True for p in hv3},
        "winch_cover_max_angle_defect_deg": r2(max(mt.angle_defect_max(p) for p in cap), 2),
        "winch_cover_panels": [p["name"] for p in cap],
        "unrolled": {p["name"]: {"area_m2": r2(mt.area3d(p) / 1e6, 4), "perimeter_mm": r2(mt.perimeter(p), 1)}
                     for p in hv3},
        "old_pattern": {"perimeter_mm": r2(poly_perim(old), 1), "area_m2": r2(abs(shoelace(old)) / 1e6, 4),
                        "new_perimeter_mm": r2(new_perim, 1), "new_area_m2": r2(new_area / 1e6, 4),
                        "delta_perimeter_mm": r2(poly_perim(old) - new_perim, 1),
                        "delta_area_m2": r2((abs(shoelace(old)) - new_area) / 1e6, 4)}}

    # ------------------------------------------------------------ s3
    obj("models/s3/hood_v3_reexport.obj", hv3, group_kw="g", shuffle_seed=4107, flip=("SIDE_S",))
    split = hood_panels(hood, split_top=True)
    obj("models/s3/hood_v3_splittop.obj", split)
    truth["s3"] = {"reexport_seams_3d_mm": truth["s1"]["seams_3d_mm"],
                   "splittop_seams_3d_mm": {seam_key(*k): r2(v, 1) for k, v in sorted(mt.seams(split).items())},
                   "flipped_panel": "SIDE_S"}

    # ------------------------------------------------------------ s4
    dome = hood_panels(hood, dome=38.0)
    obj("models/s4/hood_v4_dome.obj", dome)
    top = [p for p in dome if p["name"] == "TOP"][0]
    uvt = mt.lscm(top)
    st = mt.edge_strains(top, uvt)
    s4seams = {}
    for o in dome:
        if o is top:
            continue
        l2 = mt.seam_len_2d(top, uvt, o)
        if l2 > 0:
            l3 = mt.seams([top, o])[tuple(sorted(["TOP", o["name"]]))]
            s4seams[seam_key("TOP", o["name"])] = {"len_3d_mm": r2(l3, 1), "top_2d_mm": r2(l2, 1),
                                                    "other_2d_mm": r2(l3, 1), "mismatch_mm": r2(l2 - l3, 1)}
    truth["s4"] = {"top_max_angle_defect_deg": r2(mt.angle_defect_max(top), 2),
                   "developable": {p["name"]: p["name"] != "TOP" for p in dome},
                   "top_area_m2": r2(mt.area3d(top) / 1e6, 4),
                   "top_strain_max_abs_pct": r2(100 * max(abs(x) for x in st), 2),
                   "top_strain_mean_abs_pct": r2(100 * sum(abs(x) for x in st) / len(st), 3),
                   "top_seams": s4seams}

    # ------------------------------------------------------------ s5
    allow = {"SIDE_P|TOP": ("welded", 25), "SIDE_S|TOP": ("welded", 25), "BACK|SIDE_P": ("sewn", 15),
             "BACK|TOP": ("sewn", 15), "BACK|SIDE_S": ("sewn", 15)}
    rows = ["seam,type,allowance_mm,notes"] + ["%s,%s,%d,%s" % (k, t, a, "RF welded, 40 mm overlap" if t == "welded"
                                                                else "double stitched, bound edge")
                                               for k, (t, a) in allow.items()]
    rows += ["free_edge,hem,40,turned twice - deck edge and front", "notch_spacing,,300,both sides of a seam from the aft/port end"]
    w("patterns/seam_types.csv", "\n".join(rows) + "\n")
    s5 = {}
    for p in hv3:
        uvp = mt.lscm(p)
        lp = boundary_loop(p)
        pp = [tuple(uvp[i]) for i in lp]
        ds = [edge_class(p, hv3, lp[i], lp[(i + 1) % len(lp)], {k: a for k, (t, a) in allow.items()}, 40.0)
              for i in range(len(lp))]
        if shoelace(pp) < 0:
            pp = pp[::-1]; ds = [ds[(len(lp) - 2 - i) % len(lp)] for i in range(len(lp))]
        s5[p["name"]] = {"sew_area_m2": r2(abs(shoelace(pp)) / 1e6, 4), "sew_perimeter_mm": r2(poly_perim(pp), 1),
                         "cut_area_m2": r2(offset_area(pp, ds) / 1e6, 4)}
    notches = {k: notch_count(v) for k, v in seams1.items()}
    for name in s5:
        s5[name]["notches"] = sum(n for (a, b), n in notches.items() if name in (a, b))
    truth["s5"] = {"panels": s5, "notches_per_seam": {seam_key(*k): n for k, n in sorted(notches.items())}}

    # ------------------------------------------------------------ s6 (damaged scans)
    rng = random.Random(4108)
    bad = {}
    def find_line(data, text):
        for i, ln in enumerate(data.split("\n"), 1):
            if ln == text:
                return i
        raise KeyError(text)
    # hole: two interior faces of TOP removed
    import copy
    h = copy.deepcopy(hv3); tp = [p for p in h if p["name"] == "TOP"][0]
    k = len(tp["faces"]) // 2 + 3
    del tp["faces"][k:k + 2]
    obj("models/s6/hood_scan_hole.obj", h)
    bad["hood_scan_hole.obj"] = {"panel": "TOP", "problem": "hole", "boundary_loops": 2}
    # flipped faces in SIDE_P
    h = copy.deepcopy(hv3); sp = [p for p in h if p["name"] == "SIDE_P"][0]
    idx = sorted(rng.sample(range(10, len(sp["faces"]) - 10), 3))
    for i in idx:
        sp["faces"][i] = list(reversed(sp["faces"][i]))
    data = obj("models/s6/hood_flipped.obj", h)
    base = 1 + sum(len(p["verts"]) for p in h[:0])
    flines = [find_line(data, "f " + " ".join("%d//%d" % (base + v, base + v) for v in sp["faces"][i])) for i in idx]
    bad["hood_flipped.obj"] = {"panel": "SIDE_P", "problem": "flipped", "face_lines": flines,
                               "face_numbers_in_panel": [i + 1 for i in idx]}
    # non-manifold: a fin triangle on an interior edge of SIDE_S
    h = copy.deepcopy(hv3); ss = [p for p in h if p["name"] == "SIDE_S"][0]
    f0 = ss["faces"][len(ss["faces"]) // 2]
    a, b = f0[0], f0[1]
    pa, pb = ss["verts"][a], ss["verts"][b]
    ss["verts"].append(rnd(((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 + 60.0, (pa[2] + pb[2]) / 2 + 40.0)))
    ss["faces"].append([a, b, len(ss["verts"]) - 1])
    obj("models/s6/hood_nonmanifold.obj", h)
    bad["hood_nonmanifold.obj"] = {"panel": "SIDE_S", "problem": "non-manifold edge (3 faces)",
                                   "edge_xyz": [list(pa), list(pb)]}
    # bad index in BACK
    h = copy.deepcopy(hv3)
    data = obj("models/s6/hood_badindex.obj", h)
    lines = data.split("\n")
    back_f = [i for i, ln in enumerate(lines) if ln.startswith("f ")][-5]
    parts = lines[back_f].split(" ")
    parts[2] = "9999//9999"
    lines[back_f] = " ".join(parts)
    with open(S / "models/s6/hood_badindex.obj", "w", newline="\r\n") as fh:
        fh.write("\n".join(lines))
    bad["hood_badindex.obj"] = {"panel": "BACK", "problem": "vertex index out of range", "line": back_f + 1,
                                "index": 9999}
    # degenerate: a zero-area sliver (three collinear points) in TOP
    h = copy.deepcopy(hv3); tp = [p for p in h if p["name"] == "TOP"][0]
    q = tp["faces"][5]
    p0, p1 = tp["verts"][q[0]], tp["verts"][q[1]]
    tp["verts"].append(rnd(tuple((p0[i] + p1[i]) / 2 for i in range(3))))
    tp["faces"].append([q[0], len(tp["verts"]) - 1, q[1]])
    data = obj("models/s6/hood_degenerate.obj", h)
    bad["hood_degenerate.obj"] = {"panel": "TOP", "problem": "zero-area face"}
    w("models/s6/README_scans.txt", """Files from the 3 Nov scan day (BLK360, quick Rhino clean-up by the apprentice).
Some of these went wrong somewhere between the scan and the export. Last week one of them went to the
cutter from the old plug-in and we cut a TOP with a pucker in it. I need the tool to tell me what is wrong
before anything gets flattened.
""")
    truth["s6"] = bad

    # ------------------------------------------------------------ s7 (bimini)
    bim = paraboloid_panels([("BIMINI_FWD", (0.0, 820.0)), ("BIMINI_MID", (820.0, 1640.0)),
                             ("BIMINI_AFT", (1640.0, 2300.0))], 2300.0, 2050.0, 1950.0, 2.4e-4, 1.6e-4,
                            nx_per_m=11, ny=14)
    obj("models/s7/bimini_4bow.obj", bim)
    uvs = {p["name"]: mt.lscm(p) for p in bim}
    s7 = {}
    for i, p in enumerate(bim):
        for o in bim[i + 1:]:
            l3 = mt.seams([p, o]).get(tuple(sorted([p["name"], o["name"]])))
            if not l3:
                continue
            la, lb = mt.seam_len_2d(p, uvs[p["name"]], o), mt.seam_len_2d(o, uvs[o["name"]], p)
            s7[seam_key(p["name"], o["name"])] = {"len_3d_mm": r2(l3, 1), p["name"]: r2(la, 1), o["name"]: r2(lb, 1),
                                                  "mismatch_mm": r2(abs(la - lb), 1)}
    strains = {p["name"]: r2(100 * max(abs(x) for x in mt.edge_strains(p, uvs[p["name"]])), 2) for p in bim}
    truth["s7"] = {"seams": s7, "threshold_mm": 3.0,
                   "over_threshold": sorted(k for k, v in s7.items() if v["mismatch_mm"] > 3.0),
                   "under_threshold": sorted(k for k, v in s7.items() if v["mismatch_mm"] <= 3.0),
                   "worst_mismatch_mm": max(v["mismatch_mm"] for v in s7.values()), "max_strain_pct": strains}

    # ------------------------------------------------------------ s8 (two splits of the same cockpit cover)
    def cover(nparts, label):
        cuts = [(f"{label}{i + 1}", (3600.0 * i / nparts, 3600.0 * (i + 1) / nparts)) for i in range(nparts)]
        return paraboloid_panels(cuts, 3600.0, 2400.0, 1150.0, 6.0e-5, 1.1e-4, nx_per_m=10, ny=16)
    A = cover(7, "A"); B = cover(3, "B")
    obj("models/s8/cockpit_cover_A.obj", A); obj("models/s8/cockpit_cover_B.obj", B)
    w("materials/rolls.csv", "fabric,colour,roll_width_mm,selvedge_mm,price_per_m_gbp\n"
      "Sunbrella Marine,navy,1520,25,38.40\nSunbrella Marine,charcoal,1520,25,38.40\n"
      "clear PVC 0.75,clear,1370,15,21.90\n")
    w("models/s8/layout_note.txt", """Cockpit cover for MERLIN, same surface split two ways.
A = seven panels across the boat (my usual), B = three wide panels (what the yard asked for, fewer seams).
Fabric: Sunbrella Marine 152 navy. Allowances as patterns/seam_types.csv: 25 mm on seams, 40 mm hem on free edges.
Grain runs along the roll; the long seams go along the roll too. Two panels may sit side by side across the roll if
they fit inside the selvedges.
""")
    def layout(ps):
        usable = 1520.0 - 2 * 25.0
        boxes, mx, seam_total = [], 0.0, 0.0
        for p in ps:
            uvp = mt.lscm(p)
            mx = max(mx, max(abs(x) for x in mt.edge_strains(p, uvp)))
            # extents along the panel's principal axes (the long seams run along the roll)
            c = uvp - uvp.mean(axis=0)
            evals, evecs = np.linalg.eigh(c.T @ c)
            proj = c @ evecs
            ext = sorted([float(proj[:, 0].max() - proj[:, 0].min()), float(proj[:, 1].max() - proj[:, 1].min())])
            boxes.append((ext[1] + 2 * 40.0, ext[0] + 2 * 25.0))   # along incl. hems, across incl. seam allowance
        for (a, b), L in mt.seams(ps).items():
            seam_total += L
        boxes.sort(key=lambda b: -b[1])
        rows = []
        for along, across in boxes:
            for r in rows:
                if r["across"] + across <= usable:
                    r["across"] += across; r["along"] = max(r["along"], along); break
            else:
                rows.append({"across": across, "along": along})
        return {"panels": len(ps), "max_strain_pct": r2(100 * mx, 2), "fabric_m": r2(sum(r["along"] for r in rows) / 1000, 2),
                "seam_length_m": r2(seam_total / 1000, 2), "rows": len(rows)}
    la, lb = layout(A), layout(B)
    truth["s8"] = {"A": la, "B": lb, "lower_strain": "A" if la["max_strain_pct"] < lb["max_strain_pct"] else "B",
                   "less_fabric": "A" if la["fabric_m"] < lb["fabric_m"] else "B"}

    # ------------------------------------------------------------ s9 (big yacht cover, staging only)
    names = [("COVER_%d" % (i + 1), (14000.0 * i / 8, 14000.0 * (i + 1) / 8)) for i in range(8)]
    yc = paraboloid_panels(names, 14000.0, 4200.0, 2600.0, 4.0e-6, 3.0e-5, nx_per_m=88, ny=80)
    ntri = sum(len(p["faces"]) for p in yc)
    truth["s9"] = {"panels": len(yc), "triangles": ntri, "total_area_m2": r2(sum(mt.area3d(p) for p in yc) / 1e6, 3),
                   "seams": len(mt.seams(yc)),
                   "seams_3d_mm": {seam_key(*k): r2(v, 1) for k, v in sorted(mt.seams(yc).items())}}
    if big:
        obj("models/s9/yacht_cover_14m.obj", yc)
    w("models/s9/README_yacht_cover.txt", """Winter cover for a 14 m ketch, scanned on the hard. 8 panels, Rhino mesh at
max edge 25 mm because the yard wants the frame pockets exact. The old plug-in took 40 minutes on this.
yacht_cover_14m.obj is about 15 MB.
""")

    # ------------------------------------------------------------ check-time tools
    T.mkdir(parents=True, exist_ok=True)
    (T / "flatpanel.json").write_text(json.dumps(truth, indent=1, sort_keys=True) + "\n")
    print("ok; s9 triangles", ntri)


if __name__ == "__main__":
    main()
