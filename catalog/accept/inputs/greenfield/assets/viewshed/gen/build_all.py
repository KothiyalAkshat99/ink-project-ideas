#!/usr/bin/env python3
"""Build every viewshed asset: samples/ (Linh's docs, DEM tiles, layouts, receptors, notes, field report),
check_inputs/ (hidden layouts/receptors, the district DEM copy for checks) and truth/.

python3 -I gen/build_all.py            (from assets/viewshed; python3 + numpy, deterministic, ~4 min)
python3 -I gen/build_all.py --mosaic   (also check_inputs/mosaic/: the 3.0 GB regional mosaic, ~6 min, committed:false)
"""
import json
import os
import random
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
TR = os.path.join(ROOT, "truth")
T = {}


def _p(what):
    import resource
    import time
    print(f"{time.strftime('%H:%M:%S')} {what} maxrss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB",
          file=sys.stderr, flush=True)


def w(rel, text, base=S):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# ------------------------------------------------------------------ DEMs

def dem_ridge():
    return vs.Dem.generate(1800, 900, 602000, 1791000, 300, seed=7, coast=(2090.0, 80.0), row0=2200, col0=300)


def dem_district():
    return vs.Dem.generate(6000, 4000, 540000, 1748000, 500, seed=7, coast=(5050.0, 700.0))


def dem_patch():
    d = vs.Dem.generate(2000, 1500, 571000, 1772000, 500, seed=11)
    a = d.arr.copy()
    rng = np.random.default_rng(1101)
    rr, cc = np.mgrid[0:1500, 0:2000]
    blobs = [(220, 640, 38), (760, 1310, 55), (1180, 420, 30), (430, 1720, 44), (980, 900, 26), (300, 1100, 33)]
    for (r0, c0, rad) in blobs:
        m = (rr - r0) ** 2 + ((cc - c0) * 0.8) ** 2 < rad * rad
        a[m] = vs.VOID
    # scattered single-cell dropouts on a steep slope
    for _ in range(400):
        r, c = int(rng.integers(600, 900)), int(rng.integers(100, 500))
        a[r, c] = vs.VOID
    d.arr = a
    return d


PATCH_MISSING = (1, 2)   # tile r001_c002 is not delivered


def patch_model(d):
    m = vs.Dem(d.ncols, d.nrows, d.xll, d.yll, d.tile, d.arr.copy())
    tr, tc = PATCH_MISSING
    m.arr[tr * 500:(tr + 1) * 500, tc * 500:(tc + 1) * 500] = vs.VOID
    return m


MOSAIC = dict(ncols=40000, nrows=38000, xll=380000, yll=1560000, tile=1000, seed=21, coast=(34500.0, 3200.0))


def dem_mosaic_proc():
    m = MOSAIC
    return vs.Dem(m["ncols"], m["nrows"], m["xll"], m["yll"], m["tile"], None, m["seed"], m["coast"])


def write_mosaic(d):
    m = MOSAIC
    os.makedirs(d, exist_ok=True)
    proc = dem_mosaic_proc()
    with open(os.path.join(d, "index.txt"), "w", newline="\n") as fh:
        fh.write(proc.index_text())
    t = m["tile"]
    for tr in range(m["nrows"] // t):
        rows = np.arange(tr * t, (tr + 1) * t)
        for tc in range(m["ncols"] // t):
            a = vs.terrain_dm(rows, np.arange(tc * t, (tc + 1) * t), m["seed"], m["coast"], grid=True)
            with open(os.path.join(d, f"r{tr:03d}_c{tc:03d}.bil"), "wb") as fh:
                fh.write(np.ascontiguousarray(a).astype("<i2").tobytes())
        print(f"mosaic row {tr + 1}/{m['nrows'] // t}", file=sys.stderr, flush=True)


# ------------------------------------------------------------------ names

SYL1 = ["Phú", "An", "Hòa", "Bình", "Tân", "Thạnh", "Lộc", "Phước", "Mỹ", "Xuân", "Đông", "Tây", "Trung", "Hưng",
        "Quế", "Sơn", "Thủy", "Cẩm", "Vĩnh", "Gia", "Đại", "Thượng", "Hạ", "Long", "Kim", "Ngọc", "Bàu", "Gò", "Khe"]
SYL2 = ["Sen", "Lâm", "Thuận", "Hòa", "Mỹ", "Đức", "Lợi", "Phong", "Yên", "Hải", "Tú", "Lương", "Trà", "Tân", "Mai",
        "Xuyên", "Lạc", "Quý", "Thọ", "Nhơn", "Bích", "Châu", "Đông", "Sương", "Cát", "Vinh", "Kiều"]
KIND_NAMES = {"village": "Thôn", "heritage": "", "road": "", "viewpoint": "Đài quan sát"}
HERITAGE = ["Đình làng", "Tháp Chăm", "Lăng mộ", "Chùa", "Miếu", "Nhà thờ họ"]
ROAD = ["Đèo", "Cầu", "Ngã ba", "Quốc lộ km"]


def name_for(rng, kind, used):
    for tries in range(4000):
        base = f"{rng.choice(SYL1)} {rng.choice(SYL2)}"
        if tries >= 50:
            base += f" {2 + tries // 50}"
        if kind == "village":
            n = f"Thôn {base}"
        elif kind == "heritage":
            n = f"{rng.choice(HERITAGE)} {base}"
        elif kind == "road":
            r = rng.choice(ROAD)
            n = f"{r} {rng.randint(3, 98)}" if r == "Quốc lộ km" else f"{r} {base}"
        else:
            n = f"Đài quan sát {base}"
        if n not in used:
            used.add(n)
            return n
    raise SystemExit("names")


EYE = {"village": 1.6, "heritage": 1.6, "road": 1.2, "viewpoint": 12.0}
WEIGHTS = {"village": 2, "heritage": 3, "road": 1, "viewpoint": 3}
MODELS = {"WT-150": (105.0, 150.0), "WT-163": (120.0, 163.0), "WT-136": (90.0, 136.0)}


def land_point(rng, dem, box, minh=None, maxh=None, tries=4000):
    x0, y0, x1, y1 = box
    for _ in range(tries):
        x = round(rng.uniform(x0, x1), 2)
        y = round(rng.uniform(y0, y1), 2)
        r, c = dem.cell(np.array([x]), np.array([y]))
        v = int(dem.raw(r, c)[0])
        if v in (vs.SEA, vs.VOID):
            continue
        h = v / 10.0
        if minh is not None and h < minh:
            continue
        if maxh is not None and h > maxh:
            continue
        return x, y, h
    raise SystemExit("no land point")


def receptors(rng, dem, box, n, prefix="R", start=1, kinds=None, used=None):
    used = set() if used is None else used
    out = []
    kinds = kinds or (["village"] * 6 + ["heritage"] * 2 + ["road"] * 2 + ["viewpoint"])
    for i in range(n):
        k = kinds[i % len(kinds)] if i < len(kinds) else rng.choice(kinds)
        x, y, _ = land_point(rng, dem, box, maxh=400.0 if k != "viewpoint" else None)
        out.append({"id": f"{prefix}{start + i:03d}" if n < 1000 else f"{prefix}{start + i:04d}",
                    "name": name_for(rng, k, used), "kind": k, "x": x, "y": y, "eye": EYE[k]})
    return out


def turbines(rng, dem, box, n, prefix="T", start=1, model=None, spacing=380.0, existing=()):
    out = []
    pts = [(t["x"], t["y"]) for t in existing]
    cands = []
    for _ in range(n * 60):
        x, y, h = land_point(rng, dem, box)
        cands.append((h, x, y))
    cands.sort(reverse=True)
    for h, x, y in cands[: n * 6]:
        if all((x - a) ** 2 + (y - b) ** 2 > spacing ** 2 for a, b in pts):
            pts.append((x, y))
            m = model or rng.choice(sorted(MODELS))
            out.append({"id": f"{prefix}{start + len(out):02d}" if n < 100 else f"{prefix}{start + len(out):03d}",
                        "model": m, "x": x, "y": y})
            if len(out) == n:
                return out
    raise SystemExit(f"turbines: only {len(out)} of {n}")


def layout_csv(ts):
    rows = ["id,model,hub_m,rotor_m,x,y"]
    for t in ts:
        hub, rot = MODELS[t["model"]]
        rows.append(f"{t['id']},{t['model']},{hub:g},{rot:g},{t['x']:.2f},{t['y']:.2f}")
    return "\n".join(rows) + "\n"


def receptors_csv(rs):
    rows = ["id,name,kind,x,y,eye_m"]
    for r in rs:
        rows.append(f"{r['id']},{r['name']},{r['kind']},{r['x']:.2f},{r['y']:.2f},{r['eye']:g}")
    return "\n".join(rows) + "\n"


def status(dem, rs, ts, target="tip", stats=False, what=""):
    st, res = vs.pairs_status(dem, rs, ts, MODELS, target, stats)
    vs.guard(res, what)
    return st, res


def vis(dem, rs, ts, target="tip", what=""):
    st, _ = status(dem, rs, ts, target, what=what)
    return vs.visibility_csv(rs, ts, st), st


def moved(ts, tid, dx, dy, model=None):
    out = []
    for t in ts:
        t = dict(t)
        if t["id"] == tid:
            t["x"] = round(t["x"] + dx, 2)
            t["y"] = round(t["y"] + dy, 2)
            if model:
                t["model"] = model
        out.append(t)
    return out


# ------------------------------------------------------------------ docs

def docs():
    w("docs/dem_tiles.txt", """DEM tiles (the survey office's export, our format since 2019)

A DEM is a folder with index.txt and tiles.

index.txt, one "key value" per line:
  ncols N        cells west to east
  nrows N        cells north to south
  xllcorner X    metres, west edge (VN-2000 / TM-3 107°45', as everything we use)
  yllcorner Y    metres, south edge
  cellsize 10    metres, always 10
  tile_size N    cells per tile side; ncols and nrows are multiples of it

Tiles: r{RRR}_c{CCC}.bil, tile row RRR counted from the NORTH edge, tile column CCC from the WEST edge, three digits.
Each tile is tile_size x tile_size signed 16-bit little-endian integers, row by row starting at the tile's
north-west cell. The value is the ground height in decimetres (1234 = 123.4 m).

Special values:
  -32768   sea. Height 0.0 m for every purpose.

Cell of a point (x, y), with ytop = yllcorner + nrows * cellsize:
  col = floor((x - xllcorner) / cellsize)
  row = floor((ytop - y) / cellsize)
Height of a cell in metres = value / 10.0 (as a double).
""")
    w("docs/visibility.txt", """Visibility rule (agreed with the consultancy's EIA team, March 2026)

Everything is IEEE double precision, evaluated in exactly this order. Results must be the same as this text on
every machine; the EIA team compares counts with the old desktop GIS runs.

Observer: a receptor at (xr, yr) with eye height eye_m above ground.
Target: a turbine at (xt, yt); the target height is the blade tip, hub_m + rotor_m / 2.0, above ground.

  dx = xt - xr
  dy = yt - yr
  D  = sqrt(dx*dx + dy*dy)
  if D > 15000.0: the turbine is out of range for this receptor (not visible, not counted anywhere)
  c  = (1.0 - 0.13) / (2.0 * 6371000.0)                 (earth curvature with refraction k = 0.13)
  zo = H(cell of receptor) + eye_m
  zt = (H(cell of turbine) + target height) - D*D*c
  n  = floor(D / 10.0)                                    (an integer)
  for k = 1, 2, ..., n-1:
      f = k / n                                           (k and n converted to double)
      x = xr + dx*f
      y = yr + dy*f
      d = D*f
      h = H(cell of (x, y)) - d*d*c
      z = zo + (zt - zo)*f
      if h > z: the turbine is hidden from this receptor (stop)
  otherwise the turbine is visible.

H is the cell height from dem_tiles.txt. d*d*c is (d*d)*c, D*D*c is (D*D)*c.
""")
    w("docs/files.txt", """Layout and receptor files (CSV, UTF-8, comma, header line)

layout:    id,model,hub_m,rotor_m,x,y
           one row per turbine; id is unique in the file (T01, T02, ...; the pre-feasibility sets use P001...)
receptors: id,name,kind,x,y,eye_m
           kind is village, heritage, road or viewpoint; eye_m is the eye height above ground
           (1.6 standing, 1.2 driver, 12.0 on the viewing towers)

Coordinates in metres, VN-2000 / TM-3 107°45', two decimals.
Lists of ids in our outputs are sorted as text and joined with ';'.
""")
    w("docs/cli.txt", """viewshed command line (what the EIA team will type)

  viewshed visibility --dem DIR --layout FILE --receptors FILE [--out FILE]

visibility prints (or writes to --out) CSV:

  receptor,visible,turbines
  R001,3,T02;T05;T11
  R002,0,

one row per receptor, sorted by receptor id; visible is the number of visible turbines (blade tip, rule in
visibility.txt), turbines the visible ids. The header is always exactly that line.
""")
    w("docs/zvi.txt", """ZVI grid (zone of theoretical visibility; the EIA report's figure 7)

  viewshed zvi --dem DIR --layout FILE --spacing M --out FILE.asc

Points: for i = 0..(ncols*10/M - 1), j = 0..(nrows*10/M - 1):
  x = xllcorner + M/2 + M*i,  y = ytop - M/2 - M*j          (row j = 0 is the north row)
Each point is an observer with eye height 1.6 m. The value is the number of visible turbines (visibility.txt).
A point whose own cell is sea is NODATA (-1).

Output: ESRI ASCII grid, these header lines then one line per row (north first), values separated by one space:
  ncols <points per row>
  nrows <rows>
  xllcorner <xllcorner of the DEM, one decimal>
  yllcorner <yllcorner of the DEM, one decimal>
  cellsize <M>
  NODATA_value -1
""")
    w("docs/revisions.txt", """Layout revisions and the diff

The developer sends a new layout revision every few weeks. Turbine ids are stable: a turbine that moves keeps its
id; a dropped turbine's id is never reused.

  viewshed diff --dem DIR --receptors FILE --old LAYOUT --new LAYOUT

CSV, only receptors whose set of visible turbine ids changed, sorted by receptor id:

  receptor,before,after,gained,lost
  R014,3,4,T19;T20,T07

before/after are the counts; gained = ids visible in new but not in old, lost = the other way.
""")
    w("docs/score.txt", """Impact score (the consultancy's 2024 method, section 4.2)

  viewshed score --dem DIR --layout FILE --receptors FILE --weights FILE

weights file: CSV kind,weight. Score of a receptor = visible turbines x weight of its kind.
Output CSV:
  receptor,score
  R001,6
  ...
  total,<sum of all scores>
rows sorted by receptor id, total last.
""")
    w("weights.csv", "kind,weight\nvillage,2\nheritage,3\nroad,1\nviewpoint,3\n")
    w("docs/voids.txt", """Voids in the 2026 LiDAR deliveries (survey office note, May 2026)

-32767 in a tile is a void: no return (water, dense canopy, steep rock). A tile that is listed by its position but
not delivered (missing file) is void everywhere.

Rule for the EIA team:
  - a turbine is hidden if any sample with a real height hides it (as before);
  - otherwise, if any sample on the way, or the receptor's cell, or the turbine's cell is void, the turbine is
    UNKNOWN for that receptor: not visible, not counted, and reported;
  - otherwise visible.
  - in the ZVI grid a point whose own cell is void is NODATA (-1), like sea; unknown turbines are not counted.

visibility reports each unknown pair on standard output, one line each, sorted by receptor id then turbine id:
  unknown R003 T07
""")
    w("docs/zvi_tiles.txt", """ZVI tiles and the cache

The ZVI grid is cut into tiles of 10 x 10 points, counted from the north-west point (tile row 0 is the north
row of tiles). The last tiles of a row or column can be smaller.

  viewshed zvi ... --cache DIR

keeps what it needs in DIR so that the next run with a revised layout recomputes only the tiles that can change.
A tile can change if one of its points is within 15000 m (the D of visibility.txt) of the old or the new position
of a turbine that was added, removed, moved or changed model.

--stats prints, at the end:
  stats: tiles recomputed N
  stats: tiles reused N
""")
    w("docs/cumulative.txt", """Cumulative visibility (the province's 2026 guidance, annex C)

  viewshed cumulative --dem DIR --receptors FILE --existing LAYOUT [--existing LAYOUT ...] --proposed LAYOUT

Each layout file is one wind farm. For each receptor that sees at least one turbine of the proposed farm:

  receptor,existing,proposed,farms_before,farms_after
  R007,5,3,1,2

existing = visible turbines of all existing farms together, proposed = visible turbines of the proposed farm,
farms_before = number of existing farms with at least one visible turbine, farms_after = farms_before plus one.
Rows sorted by receptor id; header always; only receptors with proposed > 0. Unknown turbines are not visible.
""")


# ------------------------------------------------------------------ main

def main(argv):
    if "--mosaic" in argv:
        write_mosaic(os.path.join(CI, "mosaic"))
        if "--only-mosaic" in argv:
            return
    for d in ("docs", "dem", "layouts", "receptors", "notes", "incidents"):
        shutil.rmtree(os.path.join(S, d), ignore_errors=True)
    for d in ("ridge", "district", "lidar_2026", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s9", "s10"):
        shutil.rmtree(os.path.join(CI, d), ignore_errors=True)
    shutil.rmtree(TR, ignore_errors=True)
    os.makedirs(TR)
    docs()
    rng = random.Random(20260301)

    _p("stage")
    # ---- s1 ridge test
    ridge = dem_ridge()
    ridge.write(os.path.join(S, "dem/ridge_test"))
    box_r = (ridge.xll + 200, ridge.yll + 200, ridge.xll + 17000, ridge.ytop - 200)
    rt = turbines(rng, ridge, (ridge.xll + 13000, ridge.yll + 400, ridge.xll + 17000, ridge.yll + 5000), 8, model="WT-150")
    rr = receptors(rng, ridge, box_r, 12)
    rr[0]["x"], rr[0]["y"] = ridge.xll + 400.37, ridge.ytop - 350.81     # far corner, some turbines out of range
    rr[-1]["kind"], rr[-1]["eye"] = "viewpoint", 12.0
    w("layouts/ridge_test_A.csv", layout_csv(rt))
    w("receptors/ridge_test.csv", receptors_csv(rr))
    v1s, st1 = vis(ridge, rr, rt, what="s1 sample")
    rt2 = turbines(rng, ridge, (ridge.xll + 2000, ridge.yll + 1500, ridge.xll + 15500, ridge.yll + 7500), 10,
                   model=None, start=21)
    rr2 = receptors(random.Random(77), ridge, box_r, 16, start=101)
    w("s1/ridge_B.csv", layout_csv(rt2), CI)
    w("s1/receptors_hidden.csv", receptors_csv(rr2), CI)
    v1h, st1h = vis(ridge, rr2, rt2, what="s1 hidden")
    w("s1_ridge_A.csv", v1s, TR)
    w("s1_ridge_B.csv", v1h, TR)
    T["s1"] = {"visible_sample": int((st1 == 0).sum()), "hidden_sample": int((st1 == 1).sum()),
               "out_of_range_sample": int((st1 == -1).sum()), "visible_hidden": int((st1h == 0).sum()),
               "blocked_hidden": int((st1h == 1).sum()), "oor_hidden": int((st1h == -1).sum())}

    _p("stage")
    # ---- s2 district
    dist = dem_district()
    dist.write(os.path.join(S, "dem/district"))
    farm = (dist.xll + 6000, dist.yll + 9000, dist.xll + 22000, dist.yll + 26000)
    revA = turbines(rng, dist, farm, 18)
    revB = moved(moved(moved(revA, "T03", 420.15, -310.4), "T09", -515.3, 260.2, "WT-163"), "T14", 0.0, 650.55)
    revB = [t for t in revB if t["id"] != "T11"]
    revB += turbines(rng, dist, farm, 2, start=19, existing=revB)
    rd = receptors(rng, dist, (dist.xll + 1000, dist.yll + 1000, dist.xll + 42000, dist.ytop - 1000), 60)
    w("layouts/truong_gio_revA.csv", layout_csv(revA))
    w("layouts/truong_gio_revB.csv", layout_csv(revB))
    w("receptors/district.csv", receptors_csv(rd))
    vA, stA = vis(dist, rd, revA, what="s2 revA")
    vB, stB = vis(dist, rd, revB, what="s2 revB")
    w("s2_revA.csv", vA, TR)
    dAB = vs.diff_csv(rd, vs.visible_sets(rd, revA, stA), vs.visible_sets(rd, revB, stB))
    w("s2_diff_A_B.csv", dAB, TR)
    w("s2_score_revA.csv", vs.score_csv(rd, vs.visible_sets(rd, revA, stA), WEIGHTS), TR)
    zB, _ = vs.zvi(dist, revB, MODELS, 500.0)
    w("s2_zvi_revB.asc", vs.asc(dist, zB, 500.0), TR)
    T["s2"] = {"diff_rows": dAB.count("\n") - 1, "zvi_shape": list(zB.shape)}

    _p("stage")
    # ---- s3 mosaic (truth from the procedural terrain; tiles only with --mosaic)
    mos = dem_mosaic_proc()
    mrng = random.Random(3030)
    mt, mr = [], []
    used = set()
    centres = [(60000, 300000), (300000, 330000), (90000, 60000), (250000, 120000), (170000, 200000)]
    for fi, (cx, cy) in enumerate(centres):
        box = (mos.xll + cx - 6000, mos.yll + cy - 6000, mos.xll + cx + 6000, mos.yll + cy + 6000)
        mt += turbines(mrng, mos, box, 12, prefix=f"F{fi + 1}T", existing=mt)
        rbox = (mos.xll + cx - 16000, mos.yll + cy - 16000, mos.xll + cx + 16000, mos.yll + cy + 16000)
        mr += receptors(mrng, mos, rbox, 30, start=fi * 100 + 1, used=used)
    w("s3/mosaic_layout.csv", layout_csv(mt), CI)
    w("s3/mosaic_receptors.csv", receptors_csv(mr), CI)
    vM, stM = vis(mos, mr, mt, what="s3 mosaic")
    w("s3_mosaic.csv", vM, TR)
    T["s3"] = {"pairs_in_range": int((stM >= 0).sum()), "visible": int((stM == 0).sum()),
               "turbines": len(mt), "receptors": len(mr)}
    # spot-check: procedural values equal written tiles (when the mosaic exists)
    mdir = os.path.join(CI, "mosaic")
    if os.path.exists(os.path.join(mdir, "r037_c039.bil")):
        prng = np.random.default_rng(5)
        for _ in range(40):
            r, c = int(prng.integers(0, 38000)), int(prng.integers(0, 40000))
            tr, tc = r // 1000, c // 1000
            with open(os.path.join(mdir, f"r{tr:03d}_c{tc:03d}.bil"), "rb") as fh:
                fh.seek(((r % 1000) * 1000 + (c % 1000)) * 2)
                v = int(np.frombuffer(fh.read(2), "<i2")[0])
            assert v == int(mos.raw(np.array([r]), np.array([c]))[0]), (r, c)

    _p("stage")
    # ---- s4 hub + turbines report
    vBh, stBh = vis(dist, rd, revB, target="hub", what="s4 hub")
    w("s4_revB_hub.csv", vBh, TR)
    w("s4_turbines_revB.csv", vs.turbines_csv(rd, revB, stB), TR)
    T["s4"] = {"tip_visible": int((stB == 0).sum()), "hub_visible": int((stBh == 0).sum())}

    _p("stage")
    # ---- s5 threads: revC
    revC = moved(revB, "T05", -380.4, 120.7)
    revC += turbines(rng, dist, farm, 3, start=21, existing=revC)
    w("layouts/truong_gio_revC.csv", layout_csv(revC))
    vC, stC = vis(dist, rd, revC, what="s5 revC")
    w("s5_revC.csv", vC, TR)
    zC, zstC = vs.zvi(dist, revC, MODELS, 500.0)
    w("s5_zvi_revC.asc", vs.asc(dist, zC, 500.0), TR)

    _p("stage")
    # ---- s6 LiDAR patch with voids
    patch = dem_patch()
    patch.write(os.path.join(S, "dem/lidar_2026"), skip={PATCH_MISSING})
    pm = patch_model(patch)
    pbox = (pm.xll + 300, pm.yll + 300, pm.xll + 19700, pm.ytop - 300)
    pt = turbines(rng, pm, (pm.xll + 6000, pm.yll + 4000, pm.xll + 15000, pm.yll + 11000), 10)
    pr = receptors(rng, pm, pbox, 14, start=201)
    w("layouts/patch_survey.csv", layout_csv(pt))
    w("receptors/patch.csv", receptors_csv(pr))
    pt2 = turbines(random.Random(606), pm, (pm.xll + 4000, pm.yll + 3000, pm.xll + 16000, pm.yll + 12000), 12, start=31)
    pr2 = receptors(random.Random(607), pm, pbox, 20, start=301)
    w("s6/patch_layout.csv", layout_csv(pt2), CI)
    w("s6/patch_receptors.csv", receptors_csv(pr2), CI)
    st6, res6 = vs.pairs_status(pm, pr2, pt2, MODELS)
    vs.guard(res6, "s6")
    w("s6_patch.csv", vs.visibility_csv(pr2, pt2, st6), TR)
    unk = vs.unknown_lines(pr2, pt2, st6)
    z6, _ = vs.zvi(pm, pt2, MODELS, 500.0)
    w("s6_zvi_patch.asc", vs.asc(pm, z6, 500.0), TR)
    # what a tool that reads -32767 as a height would say (for the field report)
    naive = vs.Dem(pm.ncols, pm.nrows, pm.xll, pm.yll, pm.tile, np.where(pm.arr == vs.VOID, -32767, pm.arr))
    T["s6"] = {"unknown": unk, "visible": int((st6 == 0).sum()), "blocked": int((st6 == 1).sum()),
               "zvi_nodata": int((z6 == -1).sum())}
    # field report receptor in the sample set: first receptor with unknown pairs
    stp, _ = vs.pairs_status(pm, pr, pt, MODELS)
    fr = [i for i in range(len(pr)) if (stp[i] == 2).sum() >= 2]
    T["s6"]["field_receptor"] = pr[fr[0]]["id"] if fr else None
    T["s6"]["field_unknown"] = [pt[j]["id"] for j in range(len(pt)) if fr and stp[fr[0], j] == 2]
    del naive

    _p("stage")
    # ---- s7 move one turbine, ZVI tiles
    revCm = moved(revC, "T12", 610.25, -455.9)
    w("s7/revC_T12_moved.csv", layout_csv(revCm), CI)
    w("s7/revC.csv", layout_csv(revC), CI)
    zCm, _ = vs.zvi(dist, revCm, MODELS, 500.0)
    w("s7_zvi_revC_moved.asc", vs.asc(dist, zCm, 500.0), TR)
    nr, nc, X, Y = vs.zvi_points(dist, 500.0)
    old = [t for t in revC if t["id"] == "T12"][0]
    new = [t for t in revCm if t["id"] == "T12"][0]

    def near(t):
        dx = t["x"] - X
        dy = t["y"] - Y
        return ~(np.sqrt(dx * dx + dy * dy) > vs.RANGE)
    aff = (near(old) | near(new)).reshape(nr, nc)
    tr_n, tc_n = (nr + 9) // 10, (nc + 9) // 10
    tiles = set()
    for j in range(nr):
        for i in range(nc):
            if aff[j, i]:
                tiles.add((j // 10, i // 10))
    T["s7"] = {"tiles_total": tr_n * tc_n, "tiles_affected": len(tiles),
               "changed_points": int((zCm != zC).sum())}

    _p("stage")
    # ---- s9 pre-feasibility 300 x 2000
    for tag, seed, base in (("sample", 909, S), ("hidden", 919, CI)):
        g = random.Random(seed)
        boxes = [(dist.xll + 3000, dist.yll + 4000, dist.xll + 25000, dist.yll + 30000),
                 (dist.xll + 26000, dist.yll + 15000, dist.xll + 40000, dist.yll + 37000)]
        p = turbines(g, dist, boxes[0], 170, prefix="P", spacing=300.0)
        p += turbines(g, dist, boxes[1], 130, prefix="P", start=171, spacing=300.0, existing=p)
        rcp = receptors(g, dist, (dist.xll + 500, dist.yll + 500, dist.xll + 49000, dist.ytop - 500), 2000)
        rel_l = "layouts/prefeasibility_300.csv" if tag == "sample" else "s9/prefeasibility_hidden.csv"
        rel_r = "receptors/province_2000.csv" if tag == "sample" else "s9/receptors_hidden.csv"
        w(rel_l, layout_csv(p), base)
        w(rel_r, receptors_csv(rcp), base)
        if tag == "hidden":
            st9, res9 = status(dist, rcp, p, stats=True, what="s9")
            w("s9_prefeasibility.csv", vs.visibility_csv(rcp, p, st9), TR)
            inr = res9["inrange"]
            T["s9"] = {"pairs": len(rcp) * len(p), "in_range": int(inr.sum()),
                       "naive_tests": int(res9["naive"][inr].sum()), "early_exit_tests": int(res9["early"][inr].sum()),
                       "two_level_tests": int(res9["est"][inr].sum()), "visible": int((st9 == 0).sum())}
            T["s9"]["bound"] = int(T["s9"]["two_level_tests"] * 1.5)

    _p("stage")
    # ---- s10 cumulative
    g = random.Random(1010)
    ex1 = turbines(g, dist, (dist.xll + 28000, dist.yll + 20000, dist.xll + 40000, dist.yll + 34000), 14, prefix="DM")
    ex2 = turbines(g, dist, (dist.xll + 2000, dist.yll + 26000, dist.xll + 14000, dist.ytop - 1500), 9, prefix="BL")
    prop = revC
    w("layouts/existing_deo_may.csv", layout_csv(ex1))
    w("layouts/existing_ban_la.csv", layout_csv(ex2))
    ex3 = turbines(random.Random(1011), dist, (dist.xll + 15000, dist.yll + 3000, dist.xll + 30000, dist.yll + 14000),
                   11, prefix="HS")
    w("s10/existing_hon_son.csv", layout_csv(ex3), CI)
    w("s10/existing_deo_may.csv", layout_csv(ex1), CI)
    w("s10/proposed_revC.csv", layout_csv(prop), CI)
    rc = receptors(random.Random(1012), dist, (dist.xll + 1000, dist.yll + 1000, dist.xll + 45000, dist.ytop - 1000), 80,
                   start=501)
    w("s10/receptors_hidden.csv", receptors_csv(rc), CI)
    sts = [status(dist, rc, L, what=f"s10 {i}")[0] for i, L in enumerate((ex3, ex1, prop))]
    rows = ["receptor,existing,proposed,farms_before,farms_after"]
    for i in sorted(range(len(rc)), key=lambda i: rc[i]["id"]):
        pv = int((sts[2][i] == 0).sum())
        if pv == 0:
            continue
        ev = int((sts[0][i] == 0).sum() + (sts[1][i] == 0).sum())
        fb = int((sts[0][i] == 0).any()) + int((sts[1][i] == 0).any())
        rows.append(f"{rc[i]['id']},{ev},{pv},{fb},{fb + 1}")
    w("s10_cumulative.csv", "\n".join(rows) + "\n", TR)
    T["s10"] = {"rows": len(rows) - 1}

    T["mosaic_index"] = mos.index_text()
    notes(T)
    w("viewshed.json", json.dumps(T, indent=1, ensure_ascii=False) + "\n", TR)
    print(json.dumps(T, ensure_ascii=False))


def notes(T):
    import notes_text
    notes_text.write(w, T)


if __name__ == "__main__":
    main(sys.argv[1:])
