"""Generate creasecheck assets: carton dielines as DXF (CUT / CREASE / CREASE_REV layers, ANNO labels, ignored DIM and
REG layers), board grades, control points, fold sequence sheets, a mill sheet, and truth from gen/ccref.py.

python3 -I gen/make_assets.py --out .      (numpy; deterministic)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ccref  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)


def w(path, text, nl="\n"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace("\n", nl))


def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)


def f(x):
    return f"{x:.4f}".rstrip("0").rstrip(".") if x != int(x) else f"{int(x)}.0"


# ------------------------------------------------------------------ DXF writer (AC1015 subset, as the CAD exports it)
class Dxf:
    def __init__(self, name):
        self.name, self.ents, self.h = name, [], 0x100

    def _h(self):
        self.h += 1
        return f"{self.h:X}"

    def line(self, layer, a, b):
        self.ents += ["0", "LINE", "5", self._h(), "100", "AcDbEntity", "8", layer, "100", "AcDbLine",
                      "10", f(a[0]), "20", f(a[1]), "30", "0.0", "11", f(b[0]), "21", f(b[1]), "31", "0.0"]

    def lwpoly(self, layer, pts, closed=True):
        e = ["0", "LWPOLYLINE", "5", self._h(), "100", "AcDbEntity", "8", layer, "100", "AcDbPolyline",
             "90", str(len(pts)), "70", "1" if closed else "0", "43", "0.0"]
        for x, y in pts:
            e += ["10", f(x), "20", f(y)]
        self.ents += e

    def text(self, layer, at, s, height=3.0):
        self.ents += ["0", "TEXT", "5", self._h(), "100", "AcDbEntity", "8", layer, "100", "AcDbText",
                      "10", f(at[0]), "20", f(at[1]), "30", "0.0", "40", f(height), "1", s, "100", "AcDbText"]

    def circle(self, layer, c, r):
        self.ents += ["0", "CIRCLE", "5", self._h(), "100", "AcDbEntity", "8", layer, "100", "AcDbCircle",
                      "10", f(c[0]), "20", f(c[1]), "30", "0.0", "40", f(r)]

    def save(self, path, layers):
        out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1015", "9", "$INSUNITS", "70", "4",
               "9", "$MEASUREMENT", "70", "1", "0", "ENDSEC",
               "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", str(len(layers))]
        for nm, col in layers:
            out += ["0", "LAYER", "2", nm, "70", "0", "62", str(col), "6", "CONTINUOUS"]
        out += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"] + self.ents + ["0", "ENDSEC", "0", "EOF"]
        w(path, "\n".join(out) + "\n", nl="\r\n")


LAYERS = [("CUT", 1), ("CREASE", 3), ("CREASE_REV", 5), ("ANNO", 7), ("DIM", 8), ("REG", 6)]


def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))


def build(name, outline, panels, hinges, path, cut_as_lines=False, extras=True):
    """outline: CCW list; panels: name -> polygon; hinges: name -> (a, b, pA, pB, reverse)"""
    d = Dxf(name)
    if cut_as_lines:
        for i in range(len(outline)):
            d.line("CUT", outline[i], outline[(i + 1) % len(outline)])
    else:
        d.lwpoly("CUT", outline)
    for h, (a, b, p, q, rev) in hinges.items():
        d.line("CREASE_REV" if rev else "CREASE", a, b)
        d.text("ANNO", ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), h, 2.5)
    for p, poly in panels.items():
        d.text("ANNO", centroid(poly), p)
    if extras:
        xs = [p[0] for p in outline]
        ys = [p[1] for p in outline]
        d.line("DIM", (min(xs), min(ys) - 8), (max(xs), min(ys) - 8))
        d.text("DIM", ((min(xs) + max(xs)) / 2, min(ys) - 12), f"{max(xs) - min(xs):g}")
        for cx, cy in ((min(xs) - 10, min(ys) - 10), (max(xs) + 10, max(ys) + 10)):
            d.circle("REG", (cx, cy), 2.0)
    d.save(path, LAYERS)
    return ccref.Model(panels, hinges, list(panels)[0])


# ------------------------------------------------------------------ dielines
def sleeve(names, hnames, rev=()):
    xs = [0, 60, 100, 160, 200]
    outline = [(0, 0), (60, 0), (100, 0), (160, 0), (200, 0), (215, 5), (215, 95), (200, 100), (160, 100), (100, 100),
               (60, 100), (0, 100)]
    pan = {}
    for i in range(4):
        pan[names[i]] = [(xs[i], 0), (xs[i + 1], 0), (xs[i + 1], 100), (xs[i], 100)]
    pan[names[4]] = [(200, 0), (215, 5), (215, 95), (200, 100)]
    hin = {}
    for i in range(4):
        hin[hnames[i]] = ((xs[i + 1], 0), (xs[i + 1], 100), names[i], names[i + 1], hnames[i] in rev)
    return outline, pan, hin


SL_NAMES = ["FRONT", "SIDE A", "BACK", "SIDE B", "GLUE"]
SL_H = ["H3", "H1", "H4", "H2"]          # labels as drawn by the CAD operator, not left to right
o, pn, hn = sleeve(SL_NAMES, SL_H)
build("sleeve4", o, pn, hn, S / "dielines" / "sleeve4.dxf")
m_sleeve = ccref.Model(pn, hn, "FRONT")

wcsv(T / "s1_hinges_sleeve4.csv", ["hinge", "panel_a", "panel_b"],
     sorted([h, *sorted((v[2], v[3]))] for h, v in hn.items()))
# unseen check dieline: other labels, cut drawn as separate LINEs
CK_NAMES = ["P-FRT", "P-LFT", "P-BCK", "P-RGT", "P-GLU"]
o2, pn2, hn2 = sleeve(CK_NAMES, ["C2", "C4", "C1", "C3"])
build("sleeve4_check", o2, pn2, hn2, C / "sleeve4_check.dxf", cut_as_lines=True)
wcsv(T / "s1_hinges_check.csv", ["hinge", "panel_a", "panel_b"],
     sorted([h, *sorted((v[2], v[3]))] for h, v in hn2.items()))

# control points (flat coordinates, inside face)
CP = [("C1", "BACK", 130, 20), ("C2", "SIDE B", 180, 80), ("C3", "GLUE", 207, 50), ("C4", "SIDE A", 80, 50),
      ("C5", "FRONT", 30, 30), ("C6", "BACK", 155, 95)]
wcsv(S / "dielines" / "sleeve4_control_points.csv", ["point", "panel", "x_mm", "y_mm"], [list(c) for c in CP])


def cp_rows(m, angles, t, cps):
    Tm = m.transforms(angles, t)
    return [[n, *[round(float(v), 4) for v in m.point(Tm, p, (x, y), t)]] for n, p, x, y in cps]


BOARDS = [("GC2-300", 300, 230), ("GC1-350", 350, 255), ("GC1-400", 400, 295), ("GC1-450", 450, 330),
          ("SBS-600", 600, 420)]
w(S / "boards" / "boards.csv", "grade,caliper_um,gsm\n" + "".join(f"{g},{c},{s}\n" for g, c, s in BOARDS))

# s2: one fold, zero thickness (sheet says "fold H1 by 90" - H1 is the crease between SIDE A and BACK)
w(S / "sequences" / "fs_sleeve_one.txt", "# Fold sequence sheet FS-0401 sleeve4 - first fold check (E.S.)\n"
  "base FRONT\nboard none\n1 H1 90\n")
wcsv(T / "s2_points_one_fold.csv", ["point", "x", "y", "z"], cp_rows(m_sleeve, {"H1": 90}, 0.0, CP))
m_ck = ccref.Model(pn2, hn2, "P-FRT")
wcsv(T / "s2_points_check.csv", ["point", "x", "y", "z"],
     cp_rows(m_ck, {"C4": 90, "C1": -45}, 0.0, [("K1", "P-BCK", 140, 60), ("K2", "P-RGT", 170, 10),
                                                 ("K3", "P-GLU", 210, 40)]))
w(C / "fs_check.txt", "# check sequence\nbase P-FRT\nboard none\n1 C4 90\n2 C1 -45\n")
wcsv(C / "check_points.csv", ["point", "panel", "x_mm", "y_mm"],
     [["K1", "P-BCK", 140, 60], ["K2", "P-RGT", 170, 10], ["K3", "P-GLU", 210, 40]])

# s3: same fold with board thickness
for g, cal in (("GC1-350", 350), ("SBS-600", 600)):
    wcsv(T / f"s3_points_{g}.csv", ["point", "x", "y", "z"], cp_rows(m_sleeve, {"H1": 90}, cal / 1000, CP))
w(S / "sequences" / "fs_sleeve_closed.txt", "# FS-0402 sleeve4 closed (tube) on GC1-400\nbase FRONT\nboard GC1-400\n"
  "1 H1 90\n2 H4 90\n3 H3 90\n4 H2 90\n")
wcsv(T / "s3_points_closed_GC1-400.csv", ["point", "x", "y", "z"],
     cp_rows(m_sleeve, {"H1": 90, "H4": 90, "H3": 90, "H2": 90}, 0.4, CP))


# ------------------------------------------------------------------ tuck3: front, side, top, tuck, dust flap
def tuck(dust_drop):
    """dust_drop = allowance: the dust-flap crease sits dust_drop mm below the top crease"""
    yd = 110 - dust_drop
    outline = [(0, 0), (70, 0), (100, 0), (100, yd), (98, yd + 14), (74, yd + 14), (72, yd), (70, yd), (70, 110),
               (70, 140), (67, 155), (3, 155), (0, 140), (0, 110)]
    if dust_drop == 0:
        outline.remove((70, yd))
    pan = {"FRONT": [(0, 0), (70, 0)] + ([(70, yd)] if dust_drop else []) + [(70, 110), (0, 110)],
           "SIDE": [(70, 0), (100, 0), (100, yd), (72, yd), (70, yd)],
           "TOP": [(0, 110), (70, 110), (70, 140), (0, 140)],
           "TUCK": [(0, 140), (70, 140), (67, 155), (3, 155)],
           "DUST": [(72, yd), (100, yd), (98, yd + 14), (74, yd + 14)]}
    hin = {"H1": ((70, 0), (70, yd), "FRONT", "SIDE", False),
           "H2": ((0, 110), (70, 110), "FRONT", "TOP", False),
           "H3": ((0, 140), (70, 140), "TOP", "TUCK", False),
           "H4": ((72, yd), (100, yd), "SIDE", "DUST", False)}
    return outline, pan, hin


def convex_ok(pan):
    for p, poly in pan.items():
        n = len(poly)
        for i in range(n):
            a, b, c = poly[i], poly[(i + 1) % n], poly[(i + 2) % n]
            cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            assert cr >= -1e-9, (p, poly)


o, pn, hn = tuck(0)
convex_ok(pn)
build("tuck3", o, pn, hn, S / "dielines" / "tuck3.dxf")
m_t = ccref.Model(pn, hn, "FRONT")
SEQ_A = [("H1", 90), ("H4", 90), ("H2", 90), ("H3", 90)]
SEQ_B = [("H1", 90), ("H2", 90), ("H4", 90), ("H3", 90)]
w(S / "sequences" / "fs_tuck3_A.txt", "# FS-0410 tuck3 - dust flap first (current sample-room practice)\n"
  "base FRONT\nboard GC1-400\n" + "".join(f"{i + 1} {h} {a}\n" for i, (h, a) in enumerate(SEQ_A)))
w(S / "sequences" / "fs_tuck3_B.txt", "# FS-0411 tuck3 - top panel first\nbase FRONT\nboard GC1-400\n"
  + "".join(f"{i + 1} {h} {a}\n" for i, (h, a) in enumerate(SEQ_B)))
TR = {}
resA, _ = ccref.run_sequence(m_t, SEQ_A, 0.4)
resB, _ = ccref.run_sequence(m_t, SEQ_B, 0.4)


def prof_rows(res):
    rows = []
    for i, (h, a0, a1, pairs, onset) in enumerate(res):
        rows.append([i + 1, h, "yes" if pairs else "no", " ".join(f"{p}/{q}" for p, q in pairs),
                     "" if onset is None else round(onset, 2)])
    return rows


wcsv(T / "s5_profile_A.csv", ["step", "hinge", "clash", "pairs", "onset_deg"], prof_rows(resA))
wcsv(T / "s5_profile_B.csv", ["step", "hinge", "clash", "pairs", "onset_deg"], prof_rows(resB))
# s4: clash on closing the top panel (step 3 of A)
h, a0, a1, pairs, onset = resA[2]
assert pairs and onset and 60 < onset < 90, resA
TR["s4_pairs"] = [f"{p}/{q}" for p, q in pairs]
TR["s4_onset_deg"] = round(onset, 2)
wcsv(T / "s4_first_clash.csv", ["panel_a", "panel_b", "step", "onset_deg"], [[p, q, 3, round(onset, 2)] for p, q in pairs])
TR["s5_A"] = prof_rows(resA)
TR["s5_B"] = prof_rows(resB)
assert any(r[2] == "yes" for r in TR["s5_B"])

# s8: revised allowance (dust crease 0.4 mm lower) - saved and reopened gives the same mesh
o, pn, hn = tuck(0.4)
convex_ok(pn)
build("tuck3_rev", o, pn, hn, S / "dielines" / "tuck3_rev.dxf")
m_r = ccref.Model(pn, hn, "FRONT")
resR, angR = ccref.run_sequence(m_r, SEQ_A, 0.4)
assert not any(r[3] for r in resR), resR
Tm = m_r.transforms(angR, 0.4)
verts = []
for p in m_r.panels:
    lo, hi = m_r.solid(Tm, p, 0.4)
    verts += [tuple(v) for v in lo] + [tuple(v) for v in hi]
import numpy as np  # noqa: E402
V = np.array(verts)
TR["s8_vertices"] = len(verts)
TR["s8_bbox"] = [round(float(x), 4) for x in list(V.min(axis=0)) + list(V.max(axis=0))]
wcsv(T / "s8_bbox.csv", ["min_x", "min_y", "min_z", "max_x", "max_y", "max_z"], [TR["s8_bbox"]])

# s9: mill sheet caliper range; status of every non-hinged pair in the closed state at both ends of the range
w(S / "boards" / "mill_sheet_GC1-400.txt", """MILL TEST CERTIFICATE (extract)
Grade: GC1 folding boxboard, 295 g/m2
Caliper: 400 um nominal, tolerance +/- 20 um (380-420 um)
Reel 44817-03, 2026-02-09
""")


def pair_status(m, angles, tmin, tmax):
    a = {(p, q) for p, q, _ in ccref.clashes(m, angles, tmin)}
    b = {(p, q) for p, q, _ in ccref.clashes(m, angles, tmax)}
    names = sorted(m.panels)
    adj = {frozenset((v[2], v[3])) for v in m.hinges.values()}
    rows = []
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            if frozenset((p, q)) in adj:
                continue
            s = "clash" if (p, q) in a and (p, q) in b else "uncertain" if ((p, q) in a) != ((p, q) in b) else "clear"
            rows.append([p, q, s])
    return rows


ps = pair_status(m_r, angR, 0.38, 0.42)
wcsv(T / "s9_pairs_rev.csv", ["panel_a", "panel_b", "status"], ps)
assert any(r[2] == "uncertain" for r in ps), ps
ps0 = pair_status(m_t, angR, 0.38, 0.42)
wcsv(T / "s9_pairs_orig.csv", ["panel_a", "panel_b", "status"], ps0)

# s6: reverse scores - a sleeve variant where H2 and H4 are reverse creases
o, pn, hn = sleeve(SL_NAMES, SL_H, rev=("H2", "H4"))
build("sleeve4_rev", o, pn, hn, S / "dielines" / "sleeve4_rev.dxf")
m_rev = ccref.Model(pn, hn, "FRONT")
w(S / "sequences" / "fs_sleeve_rev.txt", "# FS-0420 sleeve4_rev - reverse scores on H2, H4\nbase FRONT\nboard GC1-350\n"
  "1 H1 90\n2 H4 60\n3 H3 45\n4 H2 30\n")
wcsv(T / "s6_points_rev.csv", ["point", "x", "y", "z"],
     cp_rows(m_rev, {"H1": 90, "H4": 60, "H3": 45, "H2": 30}, 0.35, CP))


# s7: crash-lock style base with a diagonal glue crease, mountain folds and a pre-break
def crash():
    outline = [(0, 0), (60, 0), (60, 40), (60, 60), (55, 85), (20, 75), (0, 60), (0, 40)]
    pan = {"BASE": [(0, 0), (60, 0), (60, 40), (0, 40)],
           "LOCK": [(0, 40), (60, 40), (60, 60), (20, 75), (0, 60)],
           "GLUE": [(60, 60), (55, 85), (20, 75)]}
    hin = {"K1": ((0, 40), (60, 40), "BASE", "LOCK", False),
           "K2": ((60, 60), (20, 75), "LOCK", "GLUE", False)}
    return outline, pan, hin


o, pn, hn = crash()
convex_ok(pn)
build("crashlock", o, pn, hn, S / "dielines" / "crashlock_base.dxf")
m_c = ccref.Model(pn, hn, "BASE")
SEQ_C = [("K1", 135), ("K1", 0), ("K2", -170), ("K1", -90), ("K2", -120)]
w(S / "sequences" / "fs_crashlock.txt", "# FS-0430 crash-lock base: pre-break K1, then glue flap back (mountain), "
  "then lock down\nbase BASE\nboard GC1-400\n" + "".join(f"{i + 1} {h} {a}\n" for i, (h, a) in enumerate(SEQ_C)))
CPC = [("L1", "LOCK", 30, 55), ("L2", "GLUE", 45, 75), ("L3", "GLUE", 57, 64), ("L4", "BASE", 10, 10)]
wcsv(S / "dielines" / "crashlock_control_points.csv", ["point", "panel", "x_mm", "y_mm"], [list(c) for c in CPC])
final_c = {}
for h, a in SEQ_C:
    final_c[h] = a
wcsv(T / "s7_points_crashlock.csv", ["point", "x", "y", "z"], cp_rows(m_c, final_c, 0.4, CPC))
# what a tool that adds the angles (instead of setting them) would print, kept for the record
wrong = {"K1": 135 + 0 - 90, "K2": -170 - 120}
TR["s7_cumulative_wrong"] = cp_rows(m_c, wrong, 0.4, CPC)
TR["s10_steps_A"] = len(SEQ_A)

w(S / "rules" / "FOLDING_RULES.md", """# How we model a fold (Elif, sample room)

- Dielines are in mm (`$INSUNITS` 4). Panels are the regions the CUT outline is split into by creases (CREASE and
  CREASE_REV layers). Each panel and each crease carries its label (layer ANNO). DIM and REG layers are ignored.
- The flat board lies on z = 0 with the print side down; it fills z from 0 to the caliper t. The inside face is z = t.
- A fold sheet gives target angles, in degrees, per crease; a step turns one crease from where it is to that angle.
  The base panel never moves.
- Positive = valley fold: the panel on the far side turns up, about the crease line on the inside face (z = t).
  Negative = mountain fold: it turns down, about the crease line on the outside face (z = 0).
- A reverse score (layer CREASE_REV) folds the other way: the angle on the sheet is applied with the opposite sign.
- Control points are on the inside face of their panel.
- Two panels clash when they overlap by more than 0.01 mm. Panels joined by a crease never clash with each other.
  A clash "starts" at the first angle where it appears (report to 0.1 degree); while a crease turns, check at least
  every degree.
""")
w(T / "truth.json", json.dumps(TR, indent=1) + "\n")
print("ok", TR["s4_pairs"], TR["s4_onset_deg"], TR["s5_A"], TR["s5_B"], ps, ps0, TR["s8_bbox"])
