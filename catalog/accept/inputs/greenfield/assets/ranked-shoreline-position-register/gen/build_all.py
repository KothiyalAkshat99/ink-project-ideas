#!/usr/bin/env python3
"""Build every shoreshift fixture (samples/) and truth file (truth/). Python 3 stdlib + numpy.

python3 -I gen/build_all.py
Synthetic shorelines from a seeded coastline model with planted retreat rates, written as ESRI shapefiles (own
writer, gen/shpio.py) and GeoJSON in NZTM2000 metres (3 decimals). Truth is computed from the coordinates exactly as
written, with gen/coast.py (rules in its docstring).
"""
import sys
sys.dont_write_bytecode = True
import hashlib, json, math, shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import coast as C    # noqa: E402
import shpio         # noqa: E402

S, T = ROOT / "samples", ROOT / "truth"
E0, N0 = 1951240.0, 5792615.0
ROT = math.radians(8.0)

ERR = {  # survey: georef, digitising, pixel, proxy
    "1943-02-17": (4.6, 2.5, 1.2, 4.0), "1952-11-03": (3.8, 2.2, 1.0, 4.0), "1961-01-22": (3.1, 2.0, 0.8, 4.0),
    "1975-03-09": (2.7, 1.8, 0.6, 4.0), "1985-01-30": (2.2, 1.6, 0.5, 4.0), "1996-12-14": (1.6, 1.4, 0.4, 4.0),
    "2007-02-28": (0.05, 0.0, 0.0, 1.5), "2023-10-05": (0.03, 0.0, 0.0, 1.5)}
ERR_V2 = (3.1, 1.2, 0.8, 4.0)
U = {k: math.sqrt(sum(x * x for x in v)) for k, v in ERR.items()}
SRC = {"1943-02-17": "NZAM run 1621 (scan, georeferenced 2019)", "1952-11-03": "NZAM run 3302",
       "1961-01-22": "NZAM run 4417", "1975-03-09": "council run C/1975/12", "1985-01-30": "council run C/1985/03",
       "1996-12-14": "council orthophoto 1996", "2007-02-28": "RTK walk (Trimble R8)", "2023-10-05": "RTK walk (Trimble R12i)"}
KB_DATES = ["1943-02-17", "1952-11-03", "1961-01-22", "1979-12-02", "1996-12-14", "2012-03-21", "2023-10-05"]
KB_U = {"1979-12-02": math.sqrt(2.4 ** 2 + 1.7 ** 2 + 0.5 ** 2 + 4.0 ** 2), "2012-03-21": math.sqrt(0.03 ** 2 + 1.5 ** 2)}


def world(p, e0=E0, n0=N0, rot=ROT):
    x, y = p
    return (round(e0 + x * math.cos(rot) - y * math.sin(rot), 3), round(n0 + x * math.sin(rot) + y * math.cos(rot), 3))


def _ref_A():
    """the smooth reference coastline frame (no digitising wiggle): straight, then a gentle 20 degree left turn"""
    a = math.radians(20)
    return [(0, 0), (1660.0, 0), (1660.0 + 420 * math.cos(a), 420 * math.sin(a))]


def base_A():
    """Rangi's hand-digitised baseline: the reference frame with a zigzag where he clicked round the river mouth
    groyne (vertices between s 1500 and 1660, +-6 m)"""
    zz = [(1513.0, 0), (1541.0, 6.0), (1569.0, -6.0), (1597.0, 6.0), (1626.0, -5.0)]
    ref = _ref_A()
    pts = [ref[0]] + zz + ref[1:]
    w = [world(p) for p in pts]
    c = C.cumlen(w)
    for v in c[1:-1]:
        assert abs(v / 25 - round(v / 25)) * 25 > 0.05, v
    return w


def ref_A():
    return [world(p) for p in _ref_A()]


def base_B():
    return [world(p, 1962870.0, 5789940.0, math.radians(-4.0)) for p in [(0, 0), (520.0, 0), (1200.0, 0)]]


def smooth_noise(rng, n, amp, width=12):
    x = rng.normal(0, 1, n + 2 * width)
    k = np.hanning(2 * width + 1)
    y = np.convolve(x, k / k.sum(), mode="valid")
    return amp * y[:n] / (y.std() or 1)


def shoreline(base, dfun, t, rng, amp, s_from=None, s_to=None, hook=False):
    base = ref_A() if base == "A" else base
    """points landward of the baseline: base(s) + d(s) * n300(s); digitised from the far end (east) westwards"""
    b = np.asarray(base)
    L = C.cumlen(b)[-1]
    ss = np.arange(-30.0, L + 30.0 + 1e-9, 5.0)
    off = rng.normal(0, 1)
    noise = smooth_noise(rng, len(ss), amp)
    pts = []
    for s, nz in zip(ss, noise):
        if s_from is not None and s < s_from:
            continue
        if s_to is not None and s > s_to:
            continue
        p, _ = C.point_at(b, s)
        a, _ = C.point_at(b, s - 150)
        c, _ = C.point_at(b, s + 150)
        n = C.right_normal(c - a)
        tang = (c - a) / np.hypot(*(c - a))
        if s < 0 or s > L:   # extend straight beyond the ends
            p = p + tang * (s - min(max(s, 0), L))
        d = dfun(s, t) + off + nz
        pts.append(tuple(p + d * n))
    pts = pts[::-1]
    if hook:   # spit tip recurving into the river: digitised first, landward of the main line
        p0 = np.array(pts[0])
        a, _ = C.point_at(b, L - 150)
        c, _ = C.point_at(b, L)
        tang = (c - a) / np.hypot(*(c - a))
        n = C.right_normal(c - a)
        hk = [p0 + 55 * n - 190 * tang, p0 + 62 * n - 120 * tang, p0 + 58 * n - 50 * tang, p0 + 35 * n, p0 + 12 * n + 8 * tang]
        pts = [tuple(h) for h in hk] + pts
    return [(round(x, 3), round(y, 3)) for x, y in pts]


def d_A(s, t):
    r = 0.18 + 0.32 * math.exp(-((s - 900) / 350) ** 2) - (0.33 if s > 1880 else 0)
    return 160 + 25 * math.sin(s / 310) + 10 * math.cos(s / 90) + r * (t - 1943)


def d_B(s, t):
    r = 0.55 if s <= 737.5 else 0.0
    return 140 + 12 * math.sin(s / 200) + r * (t - 1943)


def write_shp(base_path, parts, date, unc, vdatum, proxy, prj):
    shpio.write(str(base_path), [(parts, [date, SRC.get(date, "council run"), unc, vdatum, proxy])],
                [("SURV_DATE", "C", 10, 0), ("SOURCE", "C", 48, 0), ("UNC_M", "N", 6, 1), ("VDATUM", "C", 24, 0),
                 ("PROXY", "C", 24, 0)], prj)
    back = shpio.read(str(base_path))
    assert [list(map(tuple, p)) for p in back[0][0]] == [list(p) for p in parts]


def h(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    for d in ("shorelines", "baselines", "notes", "incoming"):
        shutil.rmtree(S / d, ignore_errors=True)
    rng = np.random.default_rng(2193)
    dA, dB = S / "shorelines/waiorongo", S / "shorelines/kauri_bay"
    dA.mkdir(parents=True)
    dB.mkdir(parents=True)
    (S / "baselines").mkdir()
    (S / "notes").mkdir()
    (S / "incoming").mkdir()
    bA, bB = base_A(), base_B()
    lines = {}
    for date in ["1943-02-17", "1952-11-03", "1961-01-22", "1975-03-09", "1996-12-14", "2007-02-28", "2023-10-05", "1985-01-30"]:
        t = C.decimal_year(date)
        amp = 0.3 if date >= "2007" else 1.2
        kw = {}
        if date == "1985-01-30":
            kw = {"s_to": 1060.0}
        ln = shoreline("A", d_A, t, rng, amp, hook=(date != "1985-01-30"), **kw)
        if date == "2023-10-05":   # rover lost fix between s 700 and 1000: two parts
            bb = np.asarray(bA)
            def s_of(p):
                return float(np.dot(np.asarray(p) - bb[0], (bb[1] - bb[0]) / np.hypot(*(bb[1] - bb[0]))))
            parts = [[p for p in ln if not (700 <= s_of(p) <= 1000) and s_of(p) > 1000], [p for p in ln if s_of(p) < 700]]
            lines[date] = parts
        else:
            lines[date] = [ln]
    t61 = C.decimal_year("1961-01-22")
    rng2 = np.random.default_rng(1961)
    v2 = shoreline("A", d_A, t61, rng2, 0.5, hook=True)
    # files
    for date, parts in lines.items():
        if date == "2023-10-05":
            continue
        tgt = (S / "incoming" / ("sl_%s" % date)) if date == "1985-01-30" else dA / ("sl_%s" % date)
        prj = shpio.PRJ_NZMG if date == "1975-03-09" else shpio.PRJ_NZTM
        vd = "Moturiki 1953" if date == "2007-02-28" else ("none (photo)" if date < "2007" else "NZVD2016")
        proxy = "dune toe (RTK)" if date >= "2007" else "dune toe (photo)"
        write_shp(tgt, parts, date, round(U[date], 1), vd, proxy, prj)
    write_shp(S / "incoming/sl_1961-01-22_v2", [v2], "1961-01-22", round(math.sqrt(sum(x * x for x in ERR_V2)), 1), "none (photo)",
              "dune toe (photo)", shpio.PRJ_NZTM)
    gj = {"type": "FeatureCollection", "name": "rtk_2023-10-05",
          "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::2193"}},
          "features": [{"type": "Feature", "properties": {"surv_date": "2023-10-05", "source": SRC["2023-10-05"], "unc_m": round(U["2023-10-05"], 1),
                                                          "vdatum": "NZVD2016", "proxy": "dune toe (RTK)",
                                                          "note": "lost fix behind the boat ramp, no points there"},
                        "geometry": {"type": "MultiLineString", "coordinates": [[list(p) for p in part] for part in lines["2023-10-05"]]}}]}
    (dA / "rtk_2023-10-05.geojson").write_text(json.dumps(gj, indent=1) + "\n")
    def base_geojson(name, pts):
        return json.dumps({"type": "FeatureCollection", "name": name, "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::2193"}},
                           "features": [{"type": "Feature", "properties": {"name": name, "land_side": "right"},
                                         "geometry": {"type": "LineString", "coordinates": [list(p) for p in pts]}}]}, indent=1) + "\n"
    (S / "baselines/waiorongo_baseline.geojson").write_text(base_geojson("waiorongo offshore baseline", bA))
    (S / "baselines/kauri_bay_baseline.geojson").write_text(base_geojson("kauri bay offshore baseline", bB))
    # Kauri Bay: clean files; retry seeds until every transect is clearly significant or clearly not
    for seed in range(100, 200):
        rb = np.random.default_rng(seed)
        kb = {}
        for date in KB_DATES:
            kb[date] = [shoreline(bB, d_B, C.decimal_year(date), rb, 0.3 if date >= "2007" else 1.0)]
        ok, sig = True, []
        Ukb = {d: KB_U.get(d, U.get(d)) for d in KB_DATES}
        for tid, s, p0, p1 in C.transects(bB):
            obs = [(C.decimal_year(d), C.crossings(p0, p1, kb[d][0])[0], Ukb[d]) for d in KB_DATES]
            r = C.rates(obs)
            ratio = abs(r["LRR"]) / r["LCI95"]
            if 0.6 < ratio < 1.6:
                ok = False
                break
            if ratio >= 1.6:
                sig.append(tid)
        if ok:
            break
    for date in KB_DATES:
        vd = "none (photo)" if date < "2007" else "NZVD2016"
        SRC.setdefault(date, "council run")
        write_shp(dB / ("sl_%s" % date), kb[date], date, round(Ukb[date], 1), vd, "dune toe (photo)" if date < "2007" else "dune toe (RTK)", shpio.PRJ_NZTM)
    # survey errors and t table
    with open(S / "notes/survey_errors.csv", "w") as f:
        f.write("survey_date,area,georef_m,digitising_m,pixel_m,proxy_m,notes\n")
        for d, v in sorted(ERR.items()):
            f.write("%s,waiorongo,%.2f,%.2f,%.2f,%.2f,%s\n" % (d, *v, "RTK: GNSS + walking the toe" if d >= "2007" else "photo"))
        for d in KB_DATES:
            if d in ERR:
                v = ERR[d]
            elif d == "1979-12-02":
                v = (2.4, 1.7, 0.5, 4.0)
            else:
                v = (0.03, 0.0, 0.0, 1.5)
            f.write("%s,kauri_bay,%.2f,%.2f,%.2f,%.2f,%s\n" % (d, *v, "RTK" if d >= "2007" else "photo"))
    with open(S / "notes/t_table_975.csv", "w") as f:
        f.write("df,t_0.975\n")
        for df in range(1, 31):
            f.write("%d,%.4f\n" % (df, C.t_ppf975(df)))
    tq = {df: round(C.t_ppf975(df), 4) for df in range(1, 31)}
    (S / "notes/datum_rules.txt").write_text(
        "Datum rules for shoreline inputs (from the council's GIS standards, section 4.2)\n\n"
        "- Horizontal: NZGD2000 / New Zealand Transverse Mercator 2000 (EPSG:2193) only. Anything else is held back\n"
        "  until it is reprojected and re-checked; do not reproject automatically.\n"
        "- Vertical: shorelines from height-based surveys (RTK) must be on NZVD2016. Photo-interpreted proxies have no\n"
        "  vertical reference ('none').\n"
        "- A file that breaks either rule is excluded from rates and listed with the reason.\n")
    # ---------------- truth
    t = {"U": {d: round(v, 4) for d, v in U.items()}, "t_table": tq}
    files_A = {d: lines[d] for d in lines if d != "1985-01-30"}
    def obs_for(tr, files, smoothing_rule):
        tid, s, p0, p1 = tr
        out, multi = [], []
        for d, parts in sorted(files.items()):
            xs = sorted(x for part in parts for x in C.crossings(p0, p1, part))
            if not xs:
                continue
            if len(xs) > 1:
                multi.append(d)
            out.append((C.decimal_year(d), xs[0], d, len(xs)))
        return out, multi
    def table(base, files, smoothing, Umap, multi_ok):
        rows = {}
        for tr in C.transects(base, smoothing=smoothing):
            obs, multi = obs_for(tr, files, smoothing)
            r = C.rates([(o[0], o[1], Umap[o[2]]) for o in obs], tq)
            r = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}
            r["multi"] = multi
            r["dist"] = {o[2]: round(o[1], 3) for o in obs}
            r["s"] = tr[1]
            rows[tr[0]] = r
        return rows
    TA = C.transects(bA)
    t["s1"] = {"files": {d: {"unc_attr": round(U[d], 1), "vdatum": ("Moturiki 1953" if d == "2007-02-28" else ("none (photo)" if d < "2007" else "NZVD2016")),
                             "crs": "NZMG" if d == "1975-03-09" else "NZTM2000"} for d in files_A}}
    s2 = table(bA, files_A, None, U, False)
    t["s2"] = {"count": len(TA), "T001_start": list(TA[0][2]), "T001_end": [round(x, 3) for x in TA[0][3]],
               "rows": s2, "multi": sorted(k for k, v in s2.items() if v["multi"])}
    # crossing transect pairs (within length) without / with smoothing
    def crossing_pairs(trs):
        pairs = []
        for (a, _, p0, p1), (b, _, q0, q1) in zip(trs, trs[1:]):
            if C.crossings(p0, p1, [q0, q1]):
                pairs.append([a, b])
        return pairs
    TS = C.transects(bA, smoothing=200.0)
    s5 = table(bA, files_A, 200.0, U, True)
    t["s5"] = {"rows": s5, "multi": sorted(k for k, v in s5.items() if v["multi"]), "pairs_plain": crossing_pairs(TA),
               "pairs_smoothed": crossing_pairs(TS)}
    good = {d: p for d, p in files_A.items() if d not in ("1975-03-09", "2007-02-28")}
    t["s6"] = {"excluded": {"sl_1975-03-09": "horizontal CRS NZMG", "sl_2007-02-28": "vertical datum Moturiki 1953"},
               "rows": table(bA, good, 200.0, U, True)}
    UK = {d: KB_U.get(d, U.get(d)) for d in KB_DATES}
    kb_rows = table(bB, kb, None, UK, False)
    t["s7"] = {"significant": sig, "count": len(kb_rows), "rows": kb_rows,
               "headland_ids": [k for k, v in kb_rows.items() if v["s"] > 737.5]}
    g8 = dict(good)
    g8["1985-01-30"] = lines["1985-01-30"]
    r8 = table(bA, g8, 200.0, U, True)
    t["s8"] = {"rows": r8, "with_1985": sorted(k for k, v in r8.items() if "1985-01-30" in v["dist"]),
               "without_1985": sorted(k for k, v in r8.items() if "1985-01-30" not in v["dist"])}
    g9 = dict(g8)
    g9["1961-01-22"] = [v2]
    t["s9"] = {"rows": table(bA, g9, 200.0, U, True),
               "sha256": {str(p.relative_to(S)): h(p) for p in sorted((S / "shorelines/waiorongo").iterdir())},
               "sha256_v2": {str(p.relative_to(S)): h(p) for p in sorted((S / "incoming").iterdir()) if "_v2" in p.name}}
    T.mkdir(parents=True, exist_ok=True)
    (T / "shoreshift.json").write_text(json.dumps(t, indent=1, sort_keys=True) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
