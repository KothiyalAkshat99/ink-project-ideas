#!/usr/bin/env python3
"""Generate Morag's survey/ folder (transect definitions, Garmin GPSMAP 67 GPX tracks and quadrat waypoints, data
sheets) and the truth the hidden checks use. Stdlib only; deterministic for a given --seed.

Usage:
  python3 -I gen/transectgen.py --seed 6714 --out samples --truth truth --check-inputs check_inputs           # committed
  python3 -I gen/transectgen.py --seed 6714 --out samples --truth truth --check-inputs check_inputs --season  # + season/

The upland area, transect ids, place names and surveyors are invented. Coordinates are WGS84, projected for truth
with gen/utm.py (UTM zone 30N, EPSG:32630).
"""
import argparse, csv, datetime as dt, json, math, os, random, sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utm  # noqa: E402

CORRIDOR = 10.0      # m either side
MIN_DRIFT = 20.0     # m along the line
GAP_S = 60           # s between fixes = signal gap
HDOP_MAX = 4.0
SAT_MIN = 5
PLACES = ["Allt na Criche", "Coire Buidhe", "Meall Odhar", "Druim nan Eun", "Lochan Uaine", "Creag Bheag",
          "Sron a' Chleirich", "Glas Choire", "Bealach Dubh", "Carn Liath", "Fionn Choire", "Allt Ruadh"]
SURVEYORS = ["Ali Rahman", "Eilidh MacLeod", "Tom Fraser", "Kirsty Duncan", "Jamie Nicol", "Sorcha Grant"]


# ------------------------------------------------------------------ geometry
def make_line(rng, i):
    e0 = 470000 + rng.uniform(0, 30000)
    n0 = 6310000 + rng.uniform(0, 20000)
    h = rng.uniform(0, 2 * math.pi)
    pts = [(e0, n0)]
    for k in range(5):
        h += math.radians(rng.uniform(-9, 9)) if k else 0
        e, nn = pts[-1]
        pts.append((e + 100 * math.sin(h), nn + 100 * math.cos(h)))
    return pts


def project(pts, e, nn):
    """nearest point on the polyline: along (m from M0), signed offset (+ right of M0->M5)"""
    best = None
    acc = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        t = max(0.0, min(1.0, ((e - x1) * dx + (nn - y1) * dy) / (L * L)))
        px, py = x1 + t * dx, y1 + t * dy
        d = math.hypot(e - px, nn - py)
        cross = dx * (nn - y1) - dy * (e - x1)      # >0 = left of direction
        s = -1.0 if cross > 0 else 1.0
        if best is None or d < best[0] - 1e-9:
            best = (d, acc + t * L, s * d)
        acc += L
    return best[1], best[2]


def length(pts):
    return sum(math.hypot(x2 - x1, y2 - y1) for (x1, y1), (x2, y2) in zip(pts, pts[1:]))


def point_at(pts, a, off):
    acc = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if a <= acc + L or (x2, y2) == pts[-1]:
            t = (a - acc) / L
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            # right normal of (ux, uy) is (uy, -ux)
            return x1 + t * (x2 - x1) + off * uy, y1 + t * (y2 - y1) - off * ux
        acc += L


# ------------------------------------------------------------------ walking simulation
def walk(rng, pts, start, *, dt_s=1, speed=0.75, drifts=(), bad=(), gaps=(), reverse=False, stops=True, sigma=1.6,
         a0=5.0, a1=495.0):
    """-> list of fixes dict(lat, lon, ele, time, sat, hdop, seg) and quadrat waypoints"""
    fixes, wpts = [], []
    t = start
    a = a1 if reverse else a0
    step = -speed * dt_s if reverse else speed * dt_s
    ex = ey = 0.0
    rho = 0.96
    seg = 0
    qnext = [x for x in range(50, 500, 50)]
    if reverse:
        qnext = qnext[::-1]
    gap_at = sorted(gaps, key=lambda g: g[0], reverse=reverse)
    while (a <= a1 if not reverse else a >= a0):
        off = 0.0
        for d0, d1, o in drifts:
            ramp = 8.0
            if d0 - ramp <= a <= d1 + ramp:
                w = min(1.0, (a - (d0 - ramp)) / ramp, ((d1 + ramp) - a) / ramp)
                off = o * max(0.0, w)
        ex = rho * ex + math.sqrt(1 - rho * rho) * rng.gauss(0, sigma)
        ey = rho * ey + math.sqrt(1 - rho * rho) * rng.gauss(0, sigma)
        isbad = any(b0 <= a <= b1 for b0, b1 in bad)
        e, nn = point_at(pts, a, off)
        e, nn = e + ex, nn + ey
        hdop = round(rng.uniform(0.7, 1.6), 1)
        sat = rng.randint(9, 14)
        if isbad:
            ang = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(12, 19)
            e, nn = e + r * math.cos(ang), nn + r * math.sin(ang)
            hdop = round(rng.uniform(5.2, 9.5), 1)
            sat = rng.randint(3, 6)
        lat, lon = utm.from_utm(e, nn)
        fixes.append({"lat": round(lat, 8), "lon": round(lon, 8), "ele": round(600 + a * 0.12 + rng.uniform(-1, 1), 2),
                      "time": t, "sat": sat, "hdop": hdop, "seg": seg})
        # quadrat stop
        if stops and qnext and ((not reverse and a >= qnext[0]) or (reverse and a <= qnext[0])):
            q = qnext.pop(0)
            dwell = rng.randint(240, 480)   # quick cover estimate: 4-8 min per quadrat
            wa = q + rng.uniform(-1.5, 1.5)
            we, wn = point_at(pts, wa, off + rng.uniform(-1.5, 1.5))
            wlat, wlon = utm.from_utm(we, wn)
            wpts.append({"q": q, "lat": round(wlat, 8), "lon": round(wlon, 8), "time": t + dt.timedelta(seconds=dwell // 2)})
            for _ in range(dwell // dt_s):
                t += dt.timedelta(seconds=dt_s)
                ex = rho * ex + math.sqrt(1 - rho * rho) * rng.gauss(0, sigma * 0.6)
                ey = rho * ey + math.sqrt(1 - rho * rho) * rng.gauss(0, sigma * 0.6)
                e2, n2 = point_at(pts, a, off)
                lat, lon = utm.from_utm(e2 + ex, n2 + ey)
                fixes.append({"lat": round(lat, 8), "lon": round(lon, 8), "ele": round(600 + a * 0.12, 2), "time": t,
                              "sat": rng.randint(9, 14), "hdop": round(rng.uniform(0.7, 1.6), 1), "seg": seg})
        # signal gap: keep walking, log nothing
        for g in list(gap_at):
            ga, secs, newseg = g
            if (not reverse and a >= ga) or (reverse and a <= ga):
                gap_at.remove(g)
                t += dt.timedelta(seconds=secs)
                a += step * secs / dt_s
                if newseg:
                    seg += 1
                break
        t += dt.timedelta(seconds=dt_s)
        a += step
    return fixes, wpts


# ------------------------------------------------------------------ reference analysis
def analyse(pts, fixes):
    L = length(pts)
    rows = []
    for i, f in enumerate(fixes):
        e, nn = utm.to_utm(f["lat"], f["lon"])
        al, off = project(pts, e, nn)
        cert = f["hdop"] <= HDOP_MAX and f["sat"] >= SAT_MIN
        rows.append({"i": i, "along": al, "off": off, "certain": cert, "time": f["time"], "seg": f["seg"]})
    # drift runs over certain fixes
    segs, run = [], []
    def close():
        if run:
            lo, hi = min(r["along"] for r in run), max(r["along"] for r in run)
            if hi - lo > MIN_DRIFT:
                mx = max(run, key=lambda r: abs(r["off"]))
                segs.append({"from": round(lo, 1), "to": round(hi, 1), "max_off": round(mx["off"], 1),
                             "side": "right" if mx["off"] > 0 else "left", "fixes": len(run)})
    prev = None
    for r in rows:
        if not r["certain"]:
            continue
        gap = prev is not None and (r["time"] - prev["time"]).total_seconds() > GAP_S
        if abs(r["off"]) > CORRIDOR and not gap:
            run.append(r)
        else:
            close()
            run = [r] if abs(r["off"]) > CORRIDOR else []
        prev = r
    close()
    # gaps
    gaps = []
    for p, q in zip(rows, rows[1:]):
        s = (q["time"] - p["time"]).total_seconds()
        if s > GAP_S:
            gaps.append({"start": p["time"].strftime("%H:%M:%S"), "end": q["time"].strftime("%H:%M:%S"), "seconds": int(s),
                         "from": round(min(p["along"], q["along"]), 1), "to": round(max(p["along"], q["along"]), 1)})
    # coverage
    iv = []
    for p, q in zip(rows, rows[1:]):
        if p["certain"] and q["certain"] and abs(p["off"]) <= CORRIDOR and abs(q["off"]) <= CORRIDOR and \
                (q["time"] - p["time"]).total_seconds() <= GAP_S:
            lo, hi = sorted((p["along"], q["along"]))
            iv.append((max(0.0, lo), min(L, hi)))
    iv.sort()
    tot, cur = 0.0, None
    for lo, hi in iv:
        if cur is None or lo > cur[1]:
            if cur:
                tot += cur[1] - cur[0]
            cur = [lo, hi]
        else:
            cur[1] = max(cur[1], hi)
    if cur:
        tot += cur[1] - cur[0]
    direction = "forward" if rows[-1]["along"] > rows[0]["along"] else "reverse"
    return rows, segs, gaps, round(100 * tot / L, 2), direction


# ------------------------------------------------------------------ GPX writing (Garmin GPSMAP 67 style)
HEAD = ('<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n'
        '<gpx xmlns="http://www.topografix.com/GPX/1/1" xmlns:gpxx="http://www.garmin.com/xmlschemas/GpxExtensions/v3" '
        'xmlns:wptx1="http://www.garmin.com/xmlschemas/WaypointExtension/v1" '
        'xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1" creator="GPSMAP 67" version="1.1" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.topografix.com/GPX/1/1 '
        'http://www.topografix.com/GPX/1/1/gpx.xsd http://www.garmin.com/xmlschemas/GpxExtensions/v3 '
        'http://www8.garmin.com/xmlschemas/GpxExtensionsv3.xsd http://www.garmin.com/xmlschemas/TrackPointExtension/v1 '
        'http://www8.garmin.com/xmlschemas/TrackPointExtensionv1.xsd">\n')


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def gpx(fixes, wpts=(), name=None, wpt_names=None):
    out = [HEAD, f'  <metadata>\n    <link href="http://www.garmin.com">\n      <text>Garmin International</text>\n'
           f'    </link>\n    <time>{iso(fixes[0]["time"] if fixes else wpts[0]["time"])}</time>\n  </metadata>\n']
    for k, w in enumerate(wpts):
        nm = wpt_names[k] if wpt_names else w["name"]
        out.append(f'  <wpt lat="{w["lat"]:.8f}" lon="{w["lon"]:.8f}">\n    <ele>{w.get("ele", 612.0):.2f}</ele>\n'
                   f'    <time>{iso(w["time"])}</time>\n    <name>{nm}</name>\n    <sym>Flag, Blue</sym>\n'
                   f'    <type>user</type>\n  </wpt>\n')
    if fixes:
        out.append(f'  <trk>\n    <name>{name}</name>\n    <extensions>\n      <gpxx:TrackExtension>\n'
                   f'        <gpxx:DisplayColor>Cyan</gpxx:DisplayColor>\n      </gpxx:TrackExtension>\n    </extensions>\n')
        seg = None
        for f in fixes:
            if f["seg"] != seg:
                if seg is not None:
                    out.append("    </trkseg>\n")
                out.append("    <trkseg>\n")
                seg = f["seg"]
            out.append(f'      <trkpt lat="{f["lat"]:.8f}" lon="{f["lon"]:.8f}">\n        <ele>{f["ele"]:.2f}</ele>\n'
                       f'        <time>{iso(f["time"])}</time>\n        <sat>{f["sat"]}</sat>\n'
                       f'        <hdop>{f["hdop"]:.1f}</hdop>\n      </trkpt>\n')
        out.append("    </trkseg>\n  </trk>\n")
    out.append("</gpx>\n")
    return "".join(out)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=6714)
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--season", action="store_true", help="also write the staging-only season/ archive")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    root = Path(a.out) / "survey"
    tr = Path(a.truth)
    root.mkdir(parents=True, exist_ok=True)
    tr.mkdir(parents=True, exist_ok=True)
    T = {}

    lines = {f"T{i:02d}": make_line(rng, i) for i in range(1, 61)}
    # transects.csv: markers M0..M5 in WGS84 (7 decimals, as the park GIS exports them)
    rows = []
    for tid, pts in lines.items():
        place = PLACES[(int(tid[1:]) * 7) % len(PLACES)]
        for k, (e, nn) in enumerate(pts):
            lat, lon = utm.from_utm(e, nn)
            rows.append([tid, f"M{k}", f"{lat:.7f}", f"{lon:.7f}", place if k == 0 else ""])
    with open(root / "transects.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\r\n")
        w.writerow(["transect_id", "marker", "lat", "lon", "site"])
        w.writerows(rows)
    # the truth uses the rounded marker positions exactly as written
    lines = {}
    for tid, mk, la, lo, _ in rows:
        lines.setdefault(tid, []).append(utm.to_utm(float(la), float(lo)))
    T["lengths"] = {tid: round(length(p), 2) for tid, p in lines.items()}

    def track(tid, day, hhmm, rngk, **kw):
        h, m = map(int, hhmm.split(":"))
        start = dt.datetime(*day, h, m, rngk.randint(0, 59))
        return walk(rngk, lines[tid], start, **kw)

    def save_track(rel, tid, fixes, wpts=(), label=None, with_wpts=False):
        name = label or fixes[0]["time"].strftime("%Y-%m-%d %H:%M:%S")
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        names = [f"{tid}Q{w['q'] // 50:02d}" for w in wpts] if with_wpts else None
        p.write_text(gpx(fixes, wpts if with_wpts else (), name, names), encoding="utf-8")

    # ---- s1/s2: T14 2026, clean with a 50 m drift in mist and a short 12 m wander
    r14 = random.Random(a.seed + 14)
    f14, w14 = track("T14", (2026, 6, 18), "09:12", r14, drifts=[(178, 236, 31.0), (361, 373, -14.0)])
    save_track("tracks/2026/T14_2026-06-18.gpx", "T14", f14)
    rows14, segs14, gaps14, cov14, dir14 = analyse(lines["T14"], f14)
    assert len(segs14) == 1 and not gaps14, segs14
    with open(tr / "T14_2026_offsets.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["fix", "along_m", "offset_m"])
        for r in rows14:
            w.writerow([r["i"] + 1, f"{r['along']:.2f}", f"{r['off']:.2f}"])
    short = [r for r in rows14 if r["certain"] and abs(r["off"]) > CORRIDOR and 340 < r["along"] < 400]
    T["s1"] = {"n_fixes": len(rows14), "first": {"along": round(rows14[0]["along"], 2), "off": round(rows14[0]["off"], 2)},
               "fix_500": {"along": round(rows14[499]["along"], 2), "off": round(rows14[499]["off"], 2)},
               "length": T["lengths"]["T14"]}
    T["s2"] = {"T14_segments": segs14, "T14_short_wander_fixes": len(short),
               "T14_short_wander_span": round(max(r["along"] for r in short) - min(r["along"] for r in short), 1) if short else 0}

    # ---- s3: T22 under the crags: high-hdop fixes thrown 12-19 m off line, plus one real drift
    r22 = random.Random(a.seed + 22)
    f22, _ = track("T22", (2026, 6, 20), "10:41", r22, drifts=[(300, 342, -24.0)], bad=[(120, 170), (402, 418)])
    save_track("tracks/2026/T22_2026-06-20.gpx", "T22", f22)
    rows22, segs22, gaps22, cov22, _ = analyse(lines["T22"], f22)
    assert len(segs22) == 1, segs22
    naive = analyse_naive(lines["T22"], f22)
    T["s3"] = {"T22_segments": segs22, "T22_uncertain": sum(1 for r in rows22 if not r["certain"]),
               "T22_naive_segments": naive, "T22_coverage": cov22}

    # ---- s4: T31 walked from M5 to M0, drift near the end of the line
    r31 = random.Random(a.seed + 31)
    f31, _ = track("T31", (2026, 6, 24), "14:05", r31, drifts=[(60, 104, 27.0)], reverse=True)
    save_track("tracks/2026/T31_2026-06-24.gpx", "T31", f31)
    rows31, segs31, _, cov31, dir31 = analyse(lines["T31"], f31)
    assert dir31 == "reverse" and len(segs31) == 1
    T["s4"] = {"T31_segments": segs31, "direction": dir31, "T31_coverage": cov31,
               "T31_first_fix_along": round(rows31[0]["along"], 1)}
    with open(tr / "T31_2026_offsets.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["fix", "along_m", "offset_m"])
        for r in rows31:
            w.writerow([r["i"] + 1, f"{r['along']:.2f}", f"{r['off']:.2f}"])

    # ---- hidden (check-time only, never staged): T27 walked in reverse with drifts on both sides
    r27 = random.Random(a.seed + 27)
    f27, _ = track("T27", (2026, 7, 1), "13:30", r27, drifts=[(80, 131, -18.0), (300, 333, 22.0)], reverse=True)
    ci = Path(a.check_inputs)
    ci.mkdir(parents=True, exist_ok=True)
    (ci / "T27_2026-07-01.gpx").write_text(gpx(f27, (), f27[0]["time"].strftime("%Y-%m-%d %H:%M:%S")), encoding="utf-8")
    _, segs27, _, cov27, dir27 = analyse(lines["T27"], f27)
    assert len(segs27) == 2 and dir27 == "reverse", segs27
    T["hidden_T27"] = {"segments": segs27, "coverage": cov27}

    # ---- s5: T09 with two dropouts: 2 min in the same trkseg, 3.5 min with a new trkseg
    r09 = random.Random(a.seed + 9)
    f09, _ = track("T09", (2026, 6, 26), "11:20", r09, gaps=[(140, 120, False), (330, 210, True)])
    save_track("tracks/2026/T09_2026-06-26.gpx", "T09", f09)
    rows09, segs09, gaps09, cov09, _ = analyse(lines["T09"], f09)
    assert len(gaps09) == 2 and not segs09, (gaps09, segs09)
    T["s5"] = {"T09_gaps": gaps09, "T09_coverage": cov09, "T14_coverage": cov14, "T22_coverage": cov22,
               "T09_naive_coverage": naive_cov(lines["T09"], f09)}

    # ---- s6: quadrats on T14 and T22 (separate waypoint files, as downloaded with Garmin BaseCamp)
    wq = []
    for tid, wpts, day in (("T14", w14, "2026-06-18"), ("T22", None, "2026-06-20")):
        if wpts is None:
            r = random.Random(a.seed + 220)
            _, wpts = track("T22", (2026, 6, 20), "10:41", r, drifts=[(300, 342, -24.0)], bad=[(120, 170), (402, 418)])
        wq.append((tid, wpts, day))
    T["s6"] = {}
    sheet = []
    for tid, wpts, day in wq:
        wl = []
        names = []
        for w in wpts:
            names.append(f"{tid}Q{w['q'] // 50:02d}")
            wl.append(dict(w))
        if tid == "T14":   # double quadrat at stop 5: Q05a and Q05b one metre apart, separate notes
            k = [i for i, w in enumerate(wl) if w["q"] == 250][0]
            w2 = dict(wl[k])
            e, nn = utm.to_utm(w2["lat"], w2["lon"])
            la2, lo2 = utm.from_utm(e + 0.9, nn + 0.4)
            w2.update(lat=round(la2, 8), lon=round(lo2, 8), time=w2["time"] + dt.timedelta(seconds=95))
            names[k] = f"{tid}Q05a"
            wl.insert(k + 1, w2)
            names.insert(k + 1, f"{tid}Q05b")
        if tid == "T22":   # one waypoint taken at the wrong stop (surveyor pressed Mark 40 m early)
            k = [i for i, w in enumerate(wl) if w["q"] == 400][0]
            e, nn = utm.to_utm(wl[k]["lat"], wl[k]["lon"])
            pts = lines[tid]
            al, off = project(pts, e, nn)
            ne, nn2 = point_at(pts, al - 40, off)
            la2, lo2 = utm.from_utm(ne, nn2)
            wl[k] = dict(wl[k], lat=round(la2, 8), lon=round(lo2, 8))
        p = root / f"waypoints/{tid}_{day}_quadrats.gpx"
        p.parent.mkdir(parents=True, exist_ok=True)
        for w in wl:
            w["ele"] = 612.0
        p.write_text(gpx([], wl, None, names), encoding="utf-8")
        res = {}
        for nm, w in zip(names, wl):
            e, nn = utm.to_utm(w["lat"], w["lon"])
            al, off = project(lines[tid], e, nn)
            stop = int(round(al / 50.0)) * 50
            planned = int(nm[4:6]) * 50
            res[nm] = {"along": round(al, 1), "off": round(off, 1), "planned": planned,
                       "dist_to_planned": round(abs(al - planned), 1), "matches": abs(al - planned) <= 15}
        T["s6"][tid] = res
        with open(tr / f"quadrats_{tid}_2026.csv", "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["waypoint", "planned_m", "along_m", "ok"])
            for nm, v in res.items():
                w.writerow([nm, v["planned"], f"{v['along']:.1f}", "yes" if v["matches"] else "no"])
        surv = "Ali Rahman" if tid == "T14" else "Eilidh MacLeod"
        for nm, w in zip(names, wl):
            q = nm[3:]
            note = {"Q05a": "Calluna 60%, Eriophorum 10%, bare peat 5%", "Q05b": "Sphagnum 40%, Eriophorum 25%, pool edge"}.get(q, "")
            sheet.append([tid, q, int(nm[4:6]) * 50, w["time"].strftime("%d/%m/%Y"), w["time"].strftime("%H:%M"), surv,
                          rng.randint(55, 95), note or rng.choice(["Calluna dominant", "Nardus grassland", "Vaccinium + Calluna",
                                                                   "wet flush, Juncus", "grazed short, sheep dung"])])
    (root / "datasheets").mkdir(parents=True, exist_ok=True)
    with open(root / "datasheets/quadrats_2026.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\r\n")
        w.writerow(["Transect", "Quadrat", "Planned stop (m)", "Date", "Time", "Surveyor", "Total cover %", "Notes"])
        w.writerows(sheet)

    # ---- s8: T14 in 2024 and 2025 (+ their quadrat waypoints), compare years
    r1424 = random.Random(a.seed + 1424)
    f1424, w1424 = track("T14", (2024, 7, 2), "10:03", r1424, drifts=[(190, 248, 22.0)])
    r1425 = random.Random(a.seed + 1425)
    f1425, w1425 = track("T14", (2025, 6, 27), "09:48", r1425, drifts=[(186, 226, 27.0), (420, 452, -18.0)])
    save_track("tracks/2024/T14_2024-07-02.gpx", "T14", f1424, w1424, with_wpts=True)
    save_track("tracks/2025/T14_2025-06-27.gpx", "T14", f1425, w1425, with_wpts=True)
    yrs = {2024: f1424, 2025: f1425, 2026: f14}
    bins = {}
    comp = {}
    for y, f in yrs.items():
        rows_y, segs_y, _, cov_y, _ = analyse(lines["T14"], f)
        comp[y] = {"segments": segs_y, "coverage": cov_y}
        for b in range(0, 500, 50):
            sel = [r["off"] for r in rows_y if r["certain"] and b <= r["along"] < b + 50]
            bins.setdefault(b, {})[y] = round(sum(sel) / len(sel), 1) if sel else None
    wy = {2024: w1424, 2025: w1425, 2026: w14}
    quad_ok = {}
    for q in range(50, 500, 50):
        ok = []
        for y, ws in wy.items():
            w = [x for x in ws if x["q"] == q][0]
            e, nn = utm.to_utm(w["lat"], w["lon"])
            al, off = project(lines["T14"], e, nn)
            ok.append(abs(al - q) <= 5 and abs(off) <= 5)
        quad_ok[f"Q{q // 50:02d}"] = all(ok)
    with open(tr / "T14_year_bins.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["bin_from_m", "mean_offset_2024", "mean_offset_2025", "mean_offset_2026"])
        for b in range(0, 500, 50):
            w.writerow([b] + [bins[b][y] for y in (2024, 2025, 2026)])
    T["s8"] = {"years": comp, "bin_mean_offset": {str(k): v for k, v in bins.items()}, "quadrats_comparable": quad_ok,
               "drift_bins_all_years": [b for b in range(0, 500, 50) if all(
                   any(s["from"] < b + 50 and s["to"] > b for s in comp[y]["segments"]) for y in comp)]}

    # ---- s9 / s10: season archive (staging-only, 1 s logging); truth always written
    KNOWN = {(2026, "T14"): f14, (2026, "T22"): f22, (2026, "T31"): f31, (2026, "T09"): f09, (2024, "T14"): f1424,
             (2025, "T14"): f1425}
    plan = {}
    for y in (2024, 2025, 2026):
        for tid in lines:
            rr = random.Random(a.seed * 1000 + y * 100 + int(tid[1:]))
            kw = {}
            u = rr.random()
            if u < 0.30:
                d0 = rr.uniform(40, 400)
                kw["drifts"] = [(d0, d0 + rr.uniform(25, 70), rr.choice([-1, 1]) * rr.uniform(14, 35))]
            if rr.random() < 0.20:
                b0 = rr.uniform(30, 430)
                kw["bad"] = [(b0, b0 + rr.uniform(10, 40))]
            if rr.random() < 0.12:
                kw["gaps"] = [(rr.uniform(60, 420), rr.randint(70, 200), rr.random() < 0.5)]
            kw["reverse"] = rr.random() < 0.25
            # chronic trouble spot on a few transects (crag + mist every year)
            if int(tid[1:]) in (7, 14, 33, 48) and "drifts" not in kw:
                base = {7: 300, 14: 190, 33: 90, 48: 410}[int(tid[1:])]
                kw["drifts"] = [(base, base + 40, 25.0)]
            day = dt.date(y, 6, 1) + dt.timedelta(days=int(tid[1:]) // 2 + rr.randint(0, 3))
            plan[(y, tid)] = (day, kw)
    rows_cov = []
    trouble = {}
    for (y, tid), (day, kw) in sorted(plan.items()):
        rr = random.Random(a.seed * 7 + y * 1000 + int(tid[1:]))
        start = dt.datetime(day.year, day.month, day.day, 9 + rr.randint(0, 6), rr.randint(0, 59), rr.randint(0, 59))
        if (y, tid) in KNOWN:   # the files she already has are part of the season
            f = KNOWN[(y, tid)]
            start = f[0]["time"]
            day = start.date()
        else:
            f, _ = walk(rr, lines[tid], start, **kw)
        rows_s, segs_s, gaps_s, cov_s, dir_s = analyse(lines[tid], f)
        rows_cov.append([tid, y, f"{cov_s:.2f}", len(segs_s), len(gaps_s), dir_s])
        for s in segs_s:
            for b in range(0, 500, 50):
                if s["from"] < b + 50 and s["to"] > b:
                    trouble.setdefault(tid, {}).setdefault(b, set()).add(y)
        if a.season:
            p = root / f"season/{y}/{tid}_{day.isoformat()}.gpx"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(gpx(f, (), start.strftime("%Y-%m-%d %H:%M:%S")), encoding="utf-8")
    with open(tr / "season_coverage.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["transect", "year", "coverage_pct", "drift_segments", "gaps", "direction"])
        w.writerows(rows_cov)
    spots = {tid: sorted(b for b, ys in d.items() if len(ys) >= 2) for tid, d in trouble.items()}
    spots = {k: v for k, v in spots.items() if v}
    T["s10"] = {"trouble_spots": spots, "n_transects_with_spots": len(spots), "n_guides": 60}
    T["s9"] = {"n_files": len(plan), "mean_coverage": round(sum(float(r[2]) for r in rows_cov) / len(rows_cov), 2),
               "below_90": sorted(f"{r[0]}/{r[1]}" for r in rows_cov if float(r[2]) < 90.0)}

    (root / "README_field.txt").write_text(FIELD_NOTE, encoding="utf-8")
    (root / "survey_manual_extract.txt").write_text(MANUAL, encoding="utf-8")
    (tr / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("ok", len(rows_cov), "season tracks", "season written" if a.season else "(season truth only)")


def analyse_naive(pts, fixes):
    """drift segments if every fix were trusted (what a model that ignores hdop reports)"""
    fx = [dict(f, hdop=1.0, sat=10) for f in fixes]
    return analyse(pts, fx)[1]


def naive_cov(pts, fixes):
    """coverage if gaps are bridged by straight lines (the trap)"""
    rows = analyse(pts, fixes)[0]
    L = length(pts)
    ok = [r for r in rows if r["certain"] and abs(r["off"]) <= CORRIDOR]
    lo, hi = min(r["along"] for r in ok), max(r["along"] for r in ok)
    return round(100 * (min(hi, L) - max(lo, 0)) / L, 2)


FIELD_NOTE = """Transect survey 2026 -- notes for the data (M. Buchanan)

* Handhelds: Garmin GPSMAP 67, track log interval 1 s, WGS84. Download with BaseCamp / Garmin Express as GPX.
* Transect lines are in transects.csv: markers M0 (start cairn) to M5 (end cairn) every 100 m, WGS84 from the park GIS.
  Some lines bend at a marker. Work in UTM zone 30N (EPSG:32630), metres.
* "Along" = metres from M0 along the line, whichever way the surveyor walked. "Offset" = metres from the line,
  + to the right when looking from M0 towards M5, - to the left.
* Corridor: 10 m either side. A drift is a stretch more than 10 m off line for more than 20 m along it.
* Quadrat stops every 50 m (Q01 at 50 m ... Q09 at 450 m). Surveyors mark a waypoint at each quadrat, named
  T14Q03 etc. Two quadrats at one stop are a and b (T14Q05a, T14Q05b).
* GPS quality: the 67 writes <sat> and <hdop> per point. Survey manual: hdop over 4 or fewer than 5 satellites
  = position not trusted (under the crags on T22 this happens a lot).
* Signal: when the unit loses the sky it writes nothing; sometimes it starts a new track segment afterwards.
"""

MANUAL = """Extract from the upland vegetation monitoring manual (park authority, v3.2)

4.3 Re-location. Permanent transects are re-walked from the start cairn (M0) to the end cairn (M5); where ground
conditions require, they may be walked in reverse. Record the direction.
4.4 Positional quality. A position with HDOP > 4.0 or fewer than 5 satellites in view is not used for the corridor
assessment. It is neither evidence of drift nor evidence of being on the line.
4.5 Corridor. The surveyor should remain within 10 m of the line. Deviations of more than 10 m sustained over more
than 20 m of line are reported as drift, with their extent (from-to, m along the line) and side.
4.6 Coverage. The proportion of the line length walked within the corridor with trusted positions logged at
intervals of no more than 60 s. A period without positions longer than 60 s is a gap: the line between the last
position before and the first after it is NOT counted as walked.
4.7 Quadrats. A quadrat record is comparable between years when both its waypoints lie within 5 m of the planned
stop along the line and within 5 m of the line.
"""

if __name__ == "__main__":
    main()
