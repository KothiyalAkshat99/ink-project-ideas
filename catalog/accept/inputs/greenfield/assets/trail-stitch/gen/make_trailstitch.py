#!/usr/bin/env python3
"""trail-stitch asset generator (own work, stdlib only, deterministic).

Usage: python3 -I gen/make_trailstitch.py [ASSET_DIR]            # samples/ + truth/ (committed set)
       python3 -I gen/make_trailstitch.py [ASSET_DIR] --big OUTDIR TRUTHFILE [--weeks 12]
           # s9 staging season: the trek every week for 12 weeks at 1 s from two devices (~220 MB, not committed)
ASSET_DIR defaults to the folder above gen/. Every file is written with fixed formatting and seeded noise, so the
bytes (and MANIFEST.json sha256) are reproducible.

Distances in truth use the haversine formula on the coordinates exactly as written, R = 6371008.8 m.
"""
import hashlib
import itertools
import json
import math
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = 6371008.8
UTC = timezone.utc
GPX_HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<gpx version="1.1" creator="{creator}" xmlns="http://www.topografix.com/GPX/1/1">\n')


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(min(1.0, math.sqrt(h)))


def dist(pts):
    return sum(hav(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def iso(t, off=None):
    if off is None:
        return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    lt = t.astimezone(timezone(timedelta(minutes=off)))
    sign = "+" if off >= 0 else "-"
    return lt.strftime("%Y-%m-%dT%H:%M:%S") + f"{sign}{abs(off)//60:02d}:{abs(off)%60:02d}"


def fmt(x, nd=6):
    return f"{x:.{nd}f}"


def write_gpx(path, segments, creator="TrailStitch fixture", name=None, wpts=(), off=None, ele_nd=1, extra=None):
    """segments: list of lists of dict(lat, lon, ele|None, t, [ext])."""
    path.parent.mkdir(parents=True, exist_ok=True)
    out = [GPX_HEAD.format(creator=creator)]
    for w in wpts:
        out.append(f'  <wpt lat="{fmt(w["lat"])}" lon="{fmt(w["lon"])}">\n')
        if w.get("ele") is not None:
            out.append(f'    <ele>{w["ele"]:.{ele_nd}f}</ele>\n')
        if w.get("t") is not None:
            out.append(f'    <time>{iso(w["t"], off)}</time>\n')
        out.append(f'    <name>{w["name"]}</name>\n')
        if w.get("desc"):
            out.append(f'    <desc>{w["desc"]}</desc>\n')
        if w.get("sym"):
            out.append(f'    <sym>{w["sym"]}</sym>\n')
        out.append('  </wpt>\n')
    out.append('  <trk>\n')
    if name:
        out.append(f'    <name>{name}</name>\n')
    for seg in segments:
        out.append('    <trkseg>\n')
        for p in seg:
            out.append(f'      <trkpt lat="{fmt(p["lat"])}" lon="{fmt(p["lon"])}">')
            if p.get("ele") is not None:
                out.append(f'<ele>{p["ele"]:.{ele_nd}f}</ele>')
            out.append(f'<time>{iso(p["t"], p.get("off", off))}</time>')
            if p.get("ext"):
                out.append(f'<extensions>{p["ext"]}</extensions>')
            out.append('</trkpt>\n')
        out.append('    </trkseg>\n')
    out.append('  </trk>\n</gpx>\n')
    path.write_bytes("".join(out).encode("utf-8"))


def P(lat, lon, t, ele=None, **kw):
    d = {"lat": round(lat, 6), "lon": round(lon, 6), "t": t, "ele": ele}
    d.update(kw)
    return d


def ll(p):
    return (p["lat"], p["lon"])


# ---------------------------------------------------------------------------------------------- path model
def offset(lat, lon, north_m, east_m):
    dlat = north_m / (R * math.pi / 180)
    dlon = east_m / (R * math.pi / 180 * math.cos(math.radians(lat)))
    return lat + dlat, lon + dlon


def route(anchor, legs):
    """anchor (lat, lon, ele); legs: list of (north_m, east_m, dele). Returns polyline [(lat, lon, ele)]."""
    pts = [anchor]
    for n, e, dz in legs:
        la, lo = offset(pts[-1][0], pts[-1][1], n, e)
        pts.append((la, lo, pts[-1][2] + dz))
    return pts


def sample(poly, t0, speed, dt, rng, sigma=2.5, ele_sigma=1.0, start_m=0.0, stop_m=None):
    """walk along poly at speed m/s, one fix every dt s, between distances start_m..stop_m; gaussian noise in m."""
    cum = [0.0]
    for i in range(len(poly) - 1):
        cum.append(cum[-1] + hav(poly[i], poly[i + 1]))
    stop_m = cum[-1] if stop_m is None else stop_m
    out = []
    s, k = start_m, 0
    while s <= stop_m + 1e-9:
        while k < len(cum) - 2 and cum[k + 1] < s:
            k += 1
        f = 0 if cum[k + 1] == cum[k] else (s - cum[k]) / (cum[k + 1] - cum[k])
        a, b = poly[k], poly[k + 1]
        la, lo = a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])
        ze = a[2] + f * (b[2] - a[2])
        la, lo = offset(la, lo, rng.gauss(0, sigma), rng.gauss(0, sigma))
        out.append(P(la, lo, t0, round(ze + rng.gauss(0, ele_sigma), 1)))
        t0 = t0 + timedelta(seconds=dt)
        s += speed * dt
    return out


def at(t, h, m=0, s=0):
    return t.replace(hour=h, minute=m, second=s)


# ---------------------------------------------------------------------------------------------- sessions
def s1(S, T):
    d = datetime(2026, 9, 13, 10, 0, tzinfo=UTC)
    A = [P(0.0, 0.000, d), P(0.0, 0.001, d + timedelta(minutes=1)), P(0.0, 0.002, d + timedelta(minutes=2))]
    B = [P(0.0, 0.002, d + timedelta(minutes=2)), P(0.0, 0.003, d + timedelta(minutes=3)),
         P(0.0, 0.004, d + timedelta(minutes=4))]
    write_gpx(S / "walks/practice/A_watch.gpx", [A], creator="Garmin Connect")
    write_gpx(S / "walks/practice/B_phone.gpx", [B], creator="OsmAnd~ 4.8.6")
    Bc = [dict(p) for p in B]
    Bc[0]["lat"] = 0.0003   # ~33 m north of A's 10:02 fix
    write_gpx(S / "walks/practice/B_phone_disagree.gpx", [Bc], creator="OsmAnd~ 4.8.6")
    # the real outing: Hohgant ridge loop, watch 5 s sampling dies at ~62 %, phone 2 s from 2:20 before that
    rng = random.Random(1001)
    poly = route((46.7710, 7.8790, 1220.0), [(600, 300, 140), (500, -200, 160), (400, 500, 120), (300, 700, 60),
                                            (-200, 900, -80), (-600, 400, -150), (-700, -300, -170),
                                            (-300, -900, -60), (0, -1400, -40)])
    total = dist([(p[0], p[1]) for p in poly])
    t0 = datetime(2026, 9, 13, 8, 2, 0, tzinfo=UTC)
    speed = 1.05
    full = sample(poly, t0, speed, 1, rng, sigma=0.0, ele_sigma=0.0)   # noiseless reference at 1 s
    rngw, rngp = random.Random(1002), random.Random(1003)
    dur = (full[-1]["t"] - t0).total_seconds()
    watch_end = t0 + timedelta(seconds=5 * round(0.62 * dur / 5) + 20)    # battery died
    phone_start = watch_end - timedelta(seconds=140)                        # phone started 2:20 before that
    watch, phone = [], []
    for i, q in enumerate(full):
        if q["t"] <= watch_end and i % 5 == 0:
            la, lo = offset(q["lat"], q["lon"], rngw.gauss(0, 2.0), rngw.gauss(0, 2.0))
            watch.append(P(la, lo, q["t"], round(q["ele"] + rngw.gauss(0, 0.8), 1)))
        if q["t"] >= phone_start and i % 2 == 0:
            la, lo = offset(q["lat"], q["lon"], rngp.gauss(0, 4.0), rngp.gauss(0, 4.0))
            phone.append(P(la, lo, q["t"], round(q["ele"] + rngp.gauss(0, 3.0), 1)))
    write_gpx(S / "walks/2026-09-13_hohgant/watch_2026-09-13.gpx", [watch], creator="Garmin Connect",
              name="Hohgant loop")
    write_gpx(S / "walks/2026-09-13_hohgant/phone_2026-09-13.gpx", [phone], creator="OsmAnd~ 4.8.6",
              name="Track 2026-09-13 10:39")
    wt = {p["t"] for p in watch}
    shared = sorted(p["t"] for p in phone if p["t"] in wt)
    overlap = [p for p in phone if p["t"] <= watch_end]
    union_times = sorted(wt | {p["t"] for p in phone})
    T["s1.json"] = {
        "practice": {
            "joined_count": 5, "shared_fix": "2026-09-13T10:02:00Z",
            "order": [[0.0, 0.0], [0.0, 0.001], [0.0, 0.002], [0.0, 0.003], [0.0, 0.004]],
            "sources": {"10:01": "A", "10:02": "A+B", "10:03": "B"},
            "disagree_10_02_m": round(hav((0.0, 0.002), (0.0003, 0.002)), 2),
            "distance_m": round(dist([(0.0, 0.0), (0.0, 0.004)]), 2),
        },
        "hohgant": {
            "watch_points": len(watch), "phone_points": len(phone), "shared_timestamps": len(shared),
            "overlap_window": [iso(phone_start), iso(watch_end)], "phone_points_in_overlap": len(overlap),
            "union_timestamps": len(union_times),
            "joined_min": len(watch) + len(phone) - len(overlap), "joined_max": len(union_times),
            "first": iso(watch[0]["t"]), "last": iso(phone[-1]["t"]),
            "watch_distance_m": round(dist([ll(p) for p in watch]), 1),
            "phone_distance_m": round(dist([ll(p) for p in phone]), 1),
            "route_length_m": round(total, 1),
            "notes": "a join that keeps both devices' fixes in the overlap has union_timestamps points; one that hands "
                     "over at a single instant has between watch_points+phone_points-phone_points_in_overlap and "
                     "union_timestamps",
        },
    }


def s2(S, T):
    d = datetime(2026, 9, 13, 10, 0, tzinfo=UTC)
    B = [P(0.0, 0.002 + 0.001 * i, d + timedelta(minutes=20 + i)) for i in range(3)]
    write_gpx(S / "walks/practice/B_phone_late.gpx", [B], creator="OsmAnd~ 4.8.6")
    Bf = [dict(p) for p in B]
    Bf[0]["lon"] = 0.0065   # resumed fix 500 m further east than the last A fix
    Bf[1]["lon"] = 0.0075
    Bf[2]["lon"] = 0.0085
    write_gpx(S / "walks/practice/B_phone_late_far.gpx", [Bf], creator="OsmAnd~ 4.8.6")
    # a longer walk with planted gaps: forgot to restart after lunch (26 min), a 7 min hole, a 90 s dropout
    rng = random.Random(2001)
    poly = route((46.6930, 7.9930, 1560.0), [(800, 200, 210), (600, 600, 180), (200, 900, 40), (-400, 800, -120),
                                            (-900, 300, -200), (-500, -600, -90)])
    t0 = datetime(2026, 9, 20, 7, 30, 0, tzinfo=UTC)
    full = sample(poly, t0, 0.85, 10, rng, sigma=2.0, ele_sigma=1.0)
    m = lambda mins: t0 + timedelta(minutes=mins)
    holes = [(m(30), m(56)), (m(70), m(77)), (m(90), m(91.5))]   # lunch 26 min, 7 min, 90 s dropout
    kept = [p for p in full if not any(a < p["t"] < b for a, b in holes)]
    write_gpx(S / "walks/2026-09-20_lauterbrunnen/phone_2026-09-20.gpx", [kept], creator="OsmAnd~ 4.8.6",
              name="Track 2026-09-20 09:30")
    gaps = []
    for i in range(len(kept) - 1):
        dtg = (kept[i + 1]["t"] - kept[i]["t"]).total_seconds()
        if dtg > 10:
            gaps.append({"from": iso(kept[i]["t"]), "to": iso(kept[i + 1]["t"]), "seconds": dtg,
                         "jump_m": round(hav(ll(kept[i]), ll(kept[i + 1])), 1)})
    segs, cur = [], [kept[0]]
    for a, b in zip(kept, kept[1:]):
        if (b["t"] - a["t"]).total_seconds() > 300:
            segs.append(cur)
            cur = []
        cur.append(b)
    segs.append(cur)
    T["s2.json"] = {
        "practice": {
            "gap_from": "2026-09-13T10:02:00Z", "gap_to": "2026-09-13T10:20:00Z", "gap_minutes": 18,
            "warnings_5min": {"original": 0, "late": 1},
            "recorded_distance_m": round(dist([(0, 0), (0, 0.002)]) + dist([(0, 0.002), (0, 0.004)]), 2),
            "jump_m_late": 0.0,
            "far": {"jump_m": round(hav((0, 0.002), (0, 0.0065)), 1),
                    "recorded_distance_m": round(dist([(0, 0), (0, 0.002)]) + dist([(0, 0.0065), (0, 0.0085)]), 1)},
        },
        "lauterbrunnen": {
            "points": len(kept), "gaps_over_10s": gaps,
            "gaps_over_5min": [g for g in gaps if g["seconds"] > 300],
            "segment_count_5min": len(segs),
            "recorded_distance_m_5min": round(sum(dist([ll(p) for p in s]) for s in segs), 1),
            "jumps_m_5min": [g["jump_m"] for g in gaps if g["seconds"] > 300],
            "all_points_distance_m": round(dist([ll(p) for p in kept]), 1),
        },
    }


def s3(S, T):
    d = datetime(2026, 9, 13, 10, 0, tzinfo=UTC)
    B = [P(0.0, 0.002 + 0.001 * i, d + timedelta(minutes=2 + i), off=60) for i in range(3)]
    write_gpx(S / "walks/practice/B_phone_local.gpx", [B], creator="OsmAnd~ 4.8.6")
    A = [P(0.0, 0.000, d, 512.0), P(0.0, 0.001, d + timedelta(minutes=1), 0.0),
         P(0.0, 0.002, d + timedelta(minutes=2), None)]
    write_gpx(S / "walks/practice/A_watch_ele.gpx", [A], creator="Garmin Connect")
    # Lake walk at sea-level: phone writes local +02:00, watch UTC; some fixes lack <ele>, some are 0.0 on the shore
    rng = random.Random(3001)
    poly = route((46.4560, 6.5550, 2.0), [(300, 400, 0), (200, 600, 1), (-100, 700, -1), (-300, 300, 0)])
    t0 = datetime(2026, 7, 4, 15, 0, 0, tzinfo=UTC)
    full = sample(poly, t0, 1.2, 5, rng, sigma=2.0, ele_sigma=0.0)
    for i, p in enumerate(full):
        p["ele"] = 0.0 if i % 9 == 4 else (None if i % 13 == 6 else round(abs(rng.gauss(1.5, 0.8)), 1))
    cut = len(full) * 3 // 5
    watch = full[:cut + 6]
    phone = [dict(p, off=120) for p in full[cut:]]
    write_gpx(S / "walks/2026-07-04_lakeshore/watch_2026-07-04.gpx", [watch], creator="Garmin Connect")
    write_gpx(S / "walks/2026-07-04_lakeshore/phone_2026-07-04.gpx", [phone], creator="OsmAnd~ 4.8.6")
    T["s3.json"] = {
        "practice": {"instant_10_02": "2026-09-13T10:02:00Z", "local_written": "2026-09-13T11:02:00+01:00",
                     "ele_zero_time": "2026-09-13T10:01:00Z", "ele_missing_time": "2026-09-13T10:02:00Z",
                     "export_segments_gapped": 2, "export_points_gapped": 6,
                     "sha256_note": "source files must be byte-identical before and after"},
        "lakeshore": {"watch_points": len(watch), "phone_points": len(phone), "overlap_points": 6,
                      "zero_ele_points": sum(1 for p in full if p["ele"] == 0.0),
                      "missing_ele_points": sum(1 for p in full if p["ele"] is None),
                      "first": iso(full[0]["t"]), "last": iso(full[-1]["t"]), "joined_points": len(full),
                      "phone_first_local": iso(phone[0]["t"], 120)},
    }


def s4(S, T):
    """out-and-back through junction J twice; watch dies on the way back, phone only recorded the return leg."""
    rng = random.Random(4001)
    J = (46.6020, 7.7400, 1430.0)
    out_leg = route((46.5950, 7.7310, 1180.0), [(400, 500, 120), (378, 400, 130)])   # trailhead -> J
    out_leg[-1] = J
    spur = route(J, [(500, 300, 220), (400, -100, 180)])                           # J -> lake -> back to J
    t0 = datetime(2026, 8, 22, 6, 45, 0, tzinfo=UTC)
    poly = out_leg + spur[1:] + list(reversed(spur[:-1]))[1:] + list(reversed(out_leg))[1:]
    full = sample(poly, t0, 1.0, 5, rng, sigma=0.0, ele_sigma=0.0)
    # junction visits on the noiseless walk
    dj = [(hav(ll(p), J[:2]), p["t"]) for p in full]
    visits = []
    for i, (dd, t) in enumerate(dj):
        if dd < 15 and (not visits or (t - visits[-1][1]).total_seconds() > 600):
            visits.append((dd, t))
        elif dd < 15 and dd < visits[-1][0]:
            visits[-1] = (dd, t)
    rw, rp = random.Random(4002), random.Random(4003)
    watch_end = visits[1][1] + timedelta(minutes=6)
    phone_start = visits[1][1] - timedelta(minutes=3)
    watch, phone = [], []
    for q in full:
        if q["t"] <= watch_end:
            la, lo = offset(q["lat"], q["lon"], rw.gauss(0, 2), rw.gauss(0, 2))
            watch.append(P(la, lo, q["t"], round(q["ele"] + rw.gauss(0, .8), 1)))
        if q["t"] >= phone_start:
            la, lo = offset(q["lat"], q["lon"], rp.gauss(0, 3.5), rp.gauss(0, 3.5))
            phone.append(P(la, lo, q["t"] + timedelta(seconds=2), round(q["ele"] + rp.gauss(0, 2.5), 1)))
    wpts = [{"lat": J[0], "lon": J[1], "ele": J[2], "name": "Junction Bachsee/Waldspitz", "sym": "Crossing"}]
    write_gpx(S / "walks/2026-08-22_bachsee/watch_2026-08-22.gpx", [watch], creator="Garmin Connect")
    write_gpx(S / "walks/2026-08-22_bachsee/phone_2026-08-22.gpx", [phone], creator="OsmAnd~ 4.8.6")
    write_gpx(S / "walks/2026-08-22_bachsee/junction.gpx", [], creator="QGIS 3.40.4-Bratislava", wpts=wpts)
    nearest_out = min(watch[:len(watch) // 2], key=lambda p: hav(ll(p), J[:2]))
    T["s4.json"] = {
        "junction": [J[0], J[1]],
        "visits_utc": [iso(v[1]) for v in visits],
        "watch_points": len(watch), "phone_points": len(phone),
        "watch_end": iso(watch[-1]["t"]), "phone_start": iso(phone[0]["t"]),
        "intended_join_visit": 2, "intended_join_time_approx": iso(visits[1][1]),
        "wrong_join_time": iso(nearest_out["t"]),
        "outbound_points_before_visit2": sum(1 for p in watch if p["t"] <= visits[1][1]),
        "joined_span": [iso(watch[0]["t"]), iso(phone[-1]["t"])],
        "joined_duration_s": (phone[-1]["t"] - watch[0]["t"]).total_seconds(),
        "bbox_all_fixes": {"min_lat": min(p["lat"] for p in watch + phone), "max_lat": max(p["lat"] for p in watch + phone),
                           "min_lon": min(p["lon"] for p in watch + phone), "max_lon": max(p["lon"] for p in watch + phone)},
        "notes": "a join at visit 1 throws away ~the whole lake spur and gives a walk far shorter than joined_span; "
                 "the phone timestamps are 2 s later than the watch's (device clock), so no shared timestamps",
    }


def s5(S, T):
    rng = random.Random(5001)
    poly = route((46.0200, 7.7480, 1620.0), [(500, -300, 90), (600, -100, 110), (300, 400, 60), (-200, 500, -40)])
    t0 = datetime(2026, 10, 3, 9, 15, 0, tzinfo=UTC)
    pts = sample(poly, t0, 1.15, 4, rng, sigma=2.0, ele_sigma=0.6)
    base = S / "walks/2026-10-03_findeln"
    write_gpx(base / "phone_2026-10-03.gpx", [pts], creator="OsmAnd~ 4.8.6")
    # same fixes, app CSV export: local time with offset, unknown column baro_hpa, accuracy column
    lines = ["timestamp,latitude,longitude,altitude_m,accuracy_m,baro_hpa,battery_pct"]
    for i, p in enumerate(pts):
        lines.append(f"{iso(p['t'], 120)},{fmt(p['lat'])},{fmt(p['lon'])},{p['ele']:.1f},"
                     f"{3 + int(abs(p['lat']) * 1e6) % 7},{1013.25 * (1 - 2.25577e-5 * p['ele']) ** 5.25588 - 0.004 * (i // 15):.2f},{max(5, 81 - i // 40)}")
    (base / "phone_2026-10-03_export.csv").write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    # the same export as it came back from her mail program, saved with a .txt name
    (base / "phone_export_mailed.txt").write_bytes(("\r\n".join(lines) + "\r\n").encode("utf-8"))
    # GeoJSON variant (lon, lat, ele) with times in properties.coordTimes and an unknown property heartRates
    gj = {"type": "FeatureCollection", "features": [{
        "type": "Feature",
        "properties": {"name": "Findeln 2026-10-03", "device": "OsmAnd~ 4.8.6",
                       "coordTimes": [iso(p["t"]) for p in pts],
                       "stepCounts": list(itertools.accumulate(5 + int(p["lon"] * 1e6) % 4 for p in pts))},
        "geometry": {"type": "LineString", "coordinates": [[p["lon"], p["lat"], p["ele"]] for p in pts]}}]}
    (base / "phone_2026-10-03.geojson").write_text(json.dumps(gj, separators=(",", ":")) + "\n", encoding="utf-8")
    # a watch file of the same walk with a vendor extension inside trkpt (heart rate)
    rw = random.Random(5002)
    wpts = []
    for i, p in enumerate(pts):
        if i % 2 == 0:
            la, lo = offset(p["lat"], p["lon"], rw.gauss(0, 1.5), rw.gauss(0, 1.5))
            wpts.append(P(la, lo, p["t"], p["ele"],
                          ext=f'<gpxtpx:TrackPointExtension xmlns:gpxtpx="http://www.garmin.com/xmlschemas/'
                              f'TrackPointExtension/v1"><gpxtpx:hr>{110 + (i * 13) % 40}</gpxtpx:hr>'
                              f'</gpxtpx:TrackPointExtension>'))
    write_gpx(base / "watch_2026-10-03.gpx", [wpts], creator="Garmin Connect")
    T["s5.json"] = {
        "points": len(pts), "first": iso(pts[0]["t"]), "last": iso(pts[-1]["t"]),
        "first_latlon": [pts[0]["lat"], pts[0]["lon"]], "last_latlon": [pts[-1]["lat"], pts[-1]["lon"]],
        "distance_m": round(dist([ll(p) for p in pts]), 1),
        "unknown_fields": {"csv": ["baro_hpa", "battery_pct"], "geojson": ["stepCounts"]},
        "known_optional_fields": {"csv": ["accuracy_m"]},
        "csv_local_offset": "+02:00", "csv_line_endings": "CRLF",
        "watch_points": len(wpts),
        "notes": "the three phone files hold the same fixes: same count, times and positions (6 decimals)",
    }


def s6(S, T):
    """switchbacks: the trail passes the shelter twice, 25 m apart; the Shelter waypoint is 10 m from the FIRST
    pass but its time says the SECOND pass. The watch re-sent a block of 40 fixes covering the second pass."""
    rng = random.Random(6001)
    legs = [(250, 100, 50), (0, 300, 6), (25, 0, 4), (0, -300, 30), (25, 0, 4), (0, 300, 30),
            (300, 150, 80), (250, -100, 60)]
    poly = route((46.5480, 8.0330, 1350.0), legs)
    t0 = datetime(2026, 6, 14, 7, 0, 0, tzinfo=UTC)
    pts = sample(poly, t0, 0.95, 5, rng, sigma=1.0, ele_sigma=0.4)
    # pass 1 = leg poly[1]->poly[2] (eastward), pass 2 = poly[3]->poly[4] (westward, 25 m north)
    mid1 = ((poly[1][0] + poly[2][0]) / 2, (poly[1][1] + poly[2][1]) / 2)
    sh_lat, sh_lon = offset(mid1[0], mid1[1], 10, 0)
    seg2 = [p for p in pts if p["t"] > t0 + timedelta(seconds=(hav(poly[0], poly[1]) + hav(poly[1], poly[2])
                                                                  + hav(poly[2], poly[3])) / 0.95)]
    anchor = min(seg2[:80], key=lambda p: hav(ll(p), (sh_lat, sh_lon)))
    first_pass = min(pts, key=lambda p: hav(ll(p), (sh_lat, sh_lon)))
    shelter = {"lat": round(sh_lat, 6), "lon": round(sh_lon, 6), "ele": anchor["ele"], "t": anchor["t"],
               "name": "Shelter Rotstock", "desc": "unlocked, water outside"}
    spring_p = pts[25]
    spring = {"lat": round(spring_p["lat"] - 0.0001, 6), "lon": round(spring_p["lon"] + 0.0001, 6),
              "ele": spring_p["ele"], "t": spring_p["t"], "name": "Spring", "desc": "trickle only in June"}
    ia = pts.index(anchor)
    i0 = ia - 20
    dup = [dict(p) for p in pts[i0:i0 + 40]]
    write_gpx(S / "walks/2026-06-14_rotstock/watch_2026-06-14.gpx", [pts[:i0 + 40], dup, pts[i0 + 40:]],
              creator="Garmin Connect", wpts=[spring, shelter])
    T["s6.json"] = {
        "points_total_in_file": len(pts) + 40, "points_unique": len(pts), "segments_in_file": 3,
        "duplicate_segment_number": 2, "duplicate_segment_points": 40,
        "duplicate_span": [iso(dup[0]["t"]), iso(dup[-1]["t"])],
        "shelter": {"name": "Shelter Rotstock", "anchor_time": iso(anchor["t"]),
                    "anchor_latlon": [anchor["lat"], anchor["lon"]],
                    "distance_to_anchor_m": round(hav(ll(anchor), (sh_lat, sh_lon)), 1),
                    "nearest_by_position_time": iso(first_pass["t"]),
                    "distance_to_nearest_m": round(hav(ll(first_pass), (sh_lat, sh_lon)), 1)},
        "spring": {"name": "Spring", "anchor_time": iso(spring_p["t"])},
        "pass_separation_m": 25.0,
        "distance_unique_m": round(dist([ll(p) for p in pts]), 1),
        "notes": "segment 2 of the file is a byte copy of 40 fixes of segment 1 (same times); removing it leaves "
                 "points_unique fixes; the shelter belongs to the fix at anchor_time (second pass, its time), "
                 "not to the position-nearest fix on the first pass",
    }


def s7(S, T):
    rng = random.Random(7001)
    poly = route((46.6240, 8.0410, 1980.0), [(500, 300, 120), (300, 500, 80)])
    t0 = datetime(2026, 8, 2, 9, 0, 0, tzinfo=UTC)
    a = sample(poly[:2], t0, 1.0, 5, rng, sigma=1.0, ele_sigma=0.3)
    stop = a[-1]
    pause = []
    tt = stop["t"]
    for i in range(144):   # 12 min at 5 s, jitter about 4 m around the stop
        tt = tt + timedelta(seconds=5)
        la, lo = offset(stop["lat"], stop["lon"], rng.gauss(0, 3.5), rng.gauss(0, 3.5))
        pause.append(P(la, lo, tt, round(stop["ele"] + rng.gauss(0, 0.6), 1)))
    b = sample(poly[1:], tt + timedelta(seconds=5), 1.0, 5, rng, sigma=1.0, ele_sigma=0.3)
    pts = a + pause + b
    moved = [len(a) // 2, len(a) + len(pause) + len(b) // 3]
    orig = {}
    for k, idx in enumerate(moved):
        orig[idx] = (pts[idx]["lat"], pts[idx]["lon"])
        la, lo = offset(pts[idx]["lat"], pts[idx]["lon"], 260 + 90 * k, -180)
        pts[idx] = dict(pts[idx], lat=round(la, 6), lon=round(lo, 6))
    write_gpx(S / "walks/2026-08-02_faulhorn/phone_2026-08-02.gpx", [pts], creator="OsmAnd~ 4.8.6")
    raw = dist([ll(p) for p in pts])
    no_out = [p for i, p in enumerate(pts) if i not in moved]
    clean = a + [pause[-1]] + b
    clean = [p for p in clean if p is not pts[moved[0]] and p is not pts[moved[1]]]
    clean = [p for i, p in enumerate(a) if i != moved[0]] + [P(stop["lat"], stop["lon"], pause[-1]["t"])] + \
        [p for i, p in enumerate(b) if i != moved[1] - len(a) - len(pause)]
    keep_b = [p for i, p in enumerate(a) if i != moved[0]] + [P(stop["lat"], stop["lon"], pause[-1]["t"])] + b
    T["s7.json"] = {
        "collapsed_drop_first_only_m": round(dist([ll(p) for p in keep_b]), 1),
        "points": len(pts), "pause": {"from": iso(pause[0]["t"]), "to": iso(pause[-1]["t"]), "fixes": len(pause),
                                      "jitter_distance_m": round(dist([ll(p) for p in [stop] + pause]), 1)},
        "moved": [{"time": iso(pts[i]["t"]), "index_1based": i + 1,
                   "jump_m": round(hav(orig[i], ll(pts[i])), 1)} for i in moved],
        "raw_distance_m": round(raw, 1),
        "without_moved_m": round(dist([ll(p) for p in no_out]), 1),
        "cleaned_distance_m_approx": round(dist([ll(p) for p in clean]), 1),
        "notes": "undo of all cleanup restores the file's 'points' fixes byte-for-byte in lat/lon/time; redo gives the "
                 "same cleaned walk again",
    }


def s8(S, T):
    """the phone clock was 47 min behind; its fixes overlap the watch's timestamps but are 3+ km away."""
    rng = random.Random(8001)
    poly = route((46.5770, 7.9600, 1040.0), [(1200, 600, 180), (900, 900, 200), (700, 1100, 160),
                                            (500, 1300, 120), (400, 900, 60)])
    t0 = datetime(2026, 9, 27, 7, 0, 0, tzinfo=UTC)
    full = sample(poly, t0, 1.25, 5, rng, sigma=0.0, ele_sigma=0.0)
    cut = len(full) // 2
    rw, rp = random.Random(8002), random.Random(8003)
    watch = []
    for q in full[:cut]:
        la, lo = offset(q["lat"], q["lon"], rw.gauss(0, 2), rw.gauss(0, 2))
        watch.append(P(la, lo, q["t"], q["ele"]))
    skew = timedelta(minutes=47)
    phone = []
    for q in full[cut - 10:]:
        la, lo = offset(q["lat"], q["lon"], rp.gauss(0, 3), rp.gauss(0, 3))
        phone.append(P(la, lo, q["t"] - skew, q["ele"]))
    write_gpx(S / "walks/2026-09-27_isenfluh/watch_2026-09-27.gpx", [watch], creator="Garmin Connect")
    write_gpx(S / "walks/2026-09-27_isenfluh/phone_2026-09-27.gpx", [phone], creator="OsmAnd~ 4.8.6")
    ov_from, ov_to = phone[0]["t"], watch[-1]["t"]
    wmap = {p["t"]: p for p in watch}
    seps = [hav(ll(p), ll(wmap[p["t"]])) for p in phone if p["t"] in wmap]
    T["s8.json"] = {
        "watch_points": len(watch), "phone_points": len(phone),
        "overlap": [iso(ov_from), iso(ov_to)], "overlap_minutes": round((ov_to - ov_from).total_seconds() / 60, 2),
        "min_separation_m_at_same_time": round(min(seps), 0), "max_separation_m_at_same_time": round(max(seps), 0),
        "phone_clock_behind_min": 47,
        "watch_distance_m": round(dist([ll(p) for p in watch]), 1),
        "phone_distance_m": round(dist([ll(p) for p in phone]), 1),
        "phone_last_shifted": iso(phone[-1]["t"] + skew), "phone_first_shifted": iso(phone[0]["t"] + skew),
        "implied_speed_kmh_if_interleaved": round(max(seps) / 5 * 3.6, 0),
        "notes": "interleaving by time would zig-zag 3+ km every 5 s; the right answer keeps them as two segments "
                 "with a visible conflict; a clock-offset suggestion of about 47 min is a bonus",
    }


def trek(S, T, step, both_devices, outdir=None, week=0):
    """6-day hut-to-hut trek in local time (UTC+2), midnight local boundaries, ten planted gaps."""
    rng = random.Random(9001)
    tz = timezone(timedelta(hours=2))
    days = []
    start = (46.5000, 7.6000, 1100.0)
    cur = start
    # (minutes after the walk's start, length in minutes); the 4-min hole on day 2 is under the threshold
    gap_plan = {0: [(55, 9)], 1: [(50, 6), (122, 25)], 2: [(80, 14), (140, 4)], 3: [(40, 7), (100, 40)],
                4: [(70, 11), (155, 5.5)], 5: [(40, 19), (110, 8)]}
    gaps = []
    out_days = []
    for d in range(6):
        drng = random.Random(9100 + d + 100 * week)
        legs = [(drng.uniform(-800, 1200), drng.uniform(300, 1500), drng.uniform(-200, 250)) for _ in range(9)]
        poly = route(cur, legs)
        cur = poly[-1]
        date = datetime(2026, 7, 18, tzinfo=tz) + timedelta(days=d + 7 * week)
        # day 3 is a night descent after a storm: 21:30 local, past local midnight (no UTC date change)
        st = date.replace(hour=7, minute=10 + d) if d != 3 else date.replace(hour=21, minute=30)
        pts = sample(poly, st.astimezone(UTC), 0.9, step, drng, sigma=2.0, ele_sigma=1.0)
        holes = []
        for after, mins in gap_plan[d]:
            a = st + timedelta(minutes=after)
            holes.append((a.astimezone(UTC), (a + timedelta(minutes=mins)).astimezone(UTC)))
        kept = [p for p in pts if not any(a < p["t"] < b for a, b in holes)]
        out_days.append((date, kept, holes))
    allp = [p for _, k, _ in out_days for p in k]
    allp.sort(key=lambda p: p["t"])
    # files: one per device-day as the watch writes them: split at the device's UTC midnight (X3 trap)
    files = {}
    for p in allp:
        key = p["t"].strftime("%Y-%m-%d")
        files.setdefault(key, []).append(p)
    target = Path(outdir) if outdir else S / "walks/trek_2026-07"
    for key, ps in files.items():
        write_gpx(target / f"watch_{key}.gpx", [ps], creator="Garmin Connect")
        if both_devices:
            rp = random.Random(9200 + int(key.replace("-", "")) % 100000)
            ph = [P(*offset(p["lat"], p["lon"], rp.gauss(0, 3), rp.gauss(0, 3)), p["t"], p["ele"]) for p in ps]
            write_gpx(target / f"phone_{key}.gpx", [ph], creator="OsmAnd~ 4.8.6")
    # truth: gaps > 5 min, daily summaries by LOCAL day
    gl, walks = [], 1
    for a, b in zip(allp, allp[1:]):
        g = (b["t"] - a["t"]).total_seconds()
        if g > 3 * 3600:
            walks += 1
        elif g > 300:
            gl.append({"from": iso(a["t"]), "to": iso(b["t"]), "minutes": round(g / 60, 2)})
    perday = {}
    prev = None
    for p in allp:
        k = p["t"].astimezone(tz).strftime("%Y-%m-%d")
        e = perday.setdefault(k, {"points": 0, "distance_m": 0.0, "gaps": 0, "first": None, "last": None})
        e["points"] += 1
        e["first"] = e["first"] or iso(p["t"], 120)
        e["last"] = iso(p["t"], 120)
        if prev is not None:
            g = (p["t"] - prev["t"]).total_seconds()
            same = prev["t"].astimezone(tz).strftime("%Y-%m-%d") == k
            if 300 < g <= 3 * 3600:
                e["gaps"] += 1
            elif g <= 300 and same:
                e["distance_m"] += hav(ll(prev), ll(p))
        prev = p
    for e in perday.values():
        e["distance_m"] = round(e["distance_m"], 0)
    return {"gaps_over_5min": gl, "gap_count": len(gl), "walks": walks, "days_local": perday, "points": len(allp),
            "files_utc_days": sorted(files), "tz": "+02:00",
            "rule": "a break > 3 h starts a new walk (overnight rest, not a gap); a break > 5 min inside a walk is a "
                    "gap; days are LOCAL (+02:00) days; the night walk of 21 Jul crosses local midnight, so its last "
                    "part belongs to 22 Jul local although the UTC date (and the watch's file) is 21 Jul"}


def s9(S, T):
    t = trek(S, T, 10, False)
    T["s9.json"] = t


def s10(S, T):
    rng = random.Random(10001)
    poly = route((46.4100, 8.1400, 980.0), [(700, 300, 120), (900, 700, 160), (1100, 200, 140), (800, -300, 90),
                                           (600, 500, 40)])
    t0 = datetime(2026, 10, 18, 7, 20, 0, tzinfo=UTC)
    pts = sample(poly, t0, 1.05, 5, rng, sigma=2.0, ele_sigma=0.8)
    n = len(pts)
    tun_a, tun_b = int(n * 0.42), int(n * 0.47)          # tunnel: no fixes for ~ 5 % of the walk
    seg1, seg2 = pts[:tun_a], pts[tun_b:]
    stops = []
    for frac, name, desc in ((0.12, "Wasserfall", "photo stop"), (0.40, "Tunnel north portal", "headlamp on"),
                             (0.49, "Tunnel south portal", ""), (0.78, "Alp Hütte", "lunch, 35 min")):
        p = pts[int(n * frac)]
        stops.append({"lat": p["lat"], "lon": p["lon"], "ele": p["ele"], "t": p["t"], "name": name, "desc": desc})
    base = S / "walks/2026-10-18_tunnel_trail"
    write_gpx(base / "watch_2026-10-18.gpx", [seg1, seg2], creator="Garmin Connect", wpts=stops,
              name="Tunnel trail")
    # phone copy of the morning only, with a 6 s jitter at the start (to be joined again in the archive run)
    rp = random.Random(10002)
    ph = [P(*offset(p["lat"], p["lon"], rp.gauss(0, 3), rp.gauss(0, 3)), p["t"], p["ele"]) for p in pts[:n // 3]]
    write_gpx(base / "phone_2026-10-18.gpx", [ph], creator="OsmAnd~ 4.8.6")
    T["s10.json"] = {
        "sources": {f.name: {"sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "bytes": f.stat().st_size}
                    for f in sorted(base.glob("*.gpx"))},
        "segments": 2, "segment_points": [len(seg1), len(seg2)],
        "tunnel_gap": {"from": iso(seg1[-1]["t"]), "to": iso(seg2[0]["t"]),
                       "minutes": round((seg2[0]["t"] - seg1[-1]["t"]).total_seconds() / 60, 2),
                       "straight_m": round(hav(ll(seg1[-1]), ll(seg2[0])), 1)},
        "stops": [{"name": s["name"], "time": iso(s["t"])} for s in stops],
        "phone_points": len(ph), "phone_span": [iso(ph[0]["t"]), iso(ph[-1]["t"])],
        "recorded_distance_m": round(dist([ll(p) for p in seg1]) + dist([ll(p) for p in seg2]), 1),
        "notes": "the archive export must keep 2 segments with the tunnel as an unknown interval (no fixes invented), "
                 "all 4 stops, and an edit log; the phone fixes in the morning overlap the watch",
    }


def main():
    a = sys.argv[1:]
    asset = Path(a[0]) if a and not a[0].startswith("--") else Path(__file__).resolve().parent.parent
    if "--big" in a:   # --big OUTDIR TRUTHFILE [--weeks N]: a season of the trek, 1 s fixes, watch + phone
        i = a.index("--big")
        out, tfile = Path(a[i + 1]), Path(a[i + 2])
        weeks = int(a[a.index("--weeks") + 1]) if "--weeks" in a else 12
        res = {}
        for w in range(weeks):
            res[f"week{w:02d}"] = trek(None, {}, 1, True, outdir=out / f"trek_week{w:02d}", week=w)
        tfile.parent.mkdir(parents=True, exist_ok=True)
        tfile.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
        return
    S, Tdir = asset / "samples", asset / "truth"
    T = {}
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9, s10):
        f(S, T)
    Tdir.mkdir(parents=True, exist_ok=True)
    for k, v in T.items():
        (Tdir / k).write_text(json.dumps(v, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
