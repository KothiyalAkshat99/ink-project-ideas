#!/usr/bin/env python3
"""Generator for datumshift (ranked-map-datum-change-preview): Callum's gis/ folder + QA truth. Stdlib only,
deterministic (random.Random(SEED)). The NTv2 grid cut is committed (gen/cut_grid.py made it from the ICSM national grid).
usage: python3 -I gen/dsgen.py --out samples --truth truth --check-inputs check_inputs
The 2.1 million-feature bulk file is separate: python3 -I gen/bigconn.py samples/gis/bulk/property_connections.geojson
"""
import argparse, csv, io, json, math, os, random, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geodesy as g

SEED = 9446
GRID_REL = "gis/grids/GDA94_GDA2020_conformal_and_distortion_MNC.gsb"
E0, N0 = 471500.0, 6501500.0          # south-west corner of the town network (MGA zone 56, GDA94)
AMG_OFFSET = (-112.94, -184.61)       # AMG66 coordinates sit roughly this far from MGA94 here (planted trap)
CRS_URN = "urn:ogc:def:crs:EPSG::28356"


def r3(v, d=3):
    return round(v + 0.0, d)


def fc(name, feats, crs=CRS_URN, extra=None):
    d = {"type": "FeatureCollection", "name": name}
    if crs is not None:
        d["crs"] = {"type": "name", "properties": {"name": crs}}
    if extra:
        d.update(extra)
    d["features"] = feats
    return d


def dump(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    # GDAL-style export: one feature per line
    head = {k: v for k, v in obj.items() if k != "features"}
    s = json.dumps(head, ensure_ascii=False)[:-1] + ',\n"features": [\n'
    s += ",\n".join(json.dumps(f, ensure_ascii=False) for f in obj["features"])
    s += "\n]\n}\n"
    p.write_text(s)


def pt(i, aid, x, y, props):
    return {"type": "Feature", "properties": dict(asset_id=aid, **props), "geometry": {"type": "Point", "coordinates": [x, y]}}


def network(rng):
    """Street-grid town: mains along streets as 2-6 vertex lines, valves on main vertices, hydrants near mains."""
    mains, vertices = [], []
    k = 0
    for row in range(30):
        for col in range(30):
            k += 1
            x0 = E0 + col * 520 + rng.uniform(-40, 40)
            y0 = N0 + row * 520 + rng.uniform(-40, 40)
            nv = rng.randint(2, 6)
            horiz = (row + col) % 2 == 0
            pts = []
            for v in range(nv):
                if horiz:
                    pts.append([r3(x0 + v * 95 + rng.uniform(-6, 6)), r3(y0 + rng.uniform(-8, 8))])
                else:
                    pts.append([r3(x0 + rng.uniform(-8, 8)), r3(y0 + v * 95 + rng.uniform(-6, 6))])
            aid = f"WM-{k:06d}"
            mat = rng.choice(["DICL", "PVC-O", "PE100", "AC", "CICL"])
            dia = rng.choice([100, 150, 150, 200, 250, 375])
            mains.append({"type": "Feature", "properties": {"asset_id": aid, "material": mat, "diameter_mm": dia,
                                                            "install_year": rng.randint(1958, 2024)},
                          "geometry": {"type": "LineString", "coordinates": pts}})
            vertices.append((aid, pts))
    return mains, vertices


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples"); ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    o = ap.parse_args()
    S, T, C = Path(o.out), Path(o.truth), Path(o.check_inputs)
    T.mkdir(parents=True, exist_ok=True); C.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    grid = g.NTv2(str(S / GRID_REL))
    truth = {}

    # ------------------------------------------------------------------ s1 layers
    mains, verts = network(rng)
    valves, hydrants = [], []
    vi = 0
    for aid, pts in verts:
        if rng.random() < 0.67:
            vi += 1
            x, y = pts[rng.randrange(len(pts))]
            valves.append(pt(vi, f"V-{vi:06d}", x, y, {"main_id": aid, "type": rng.choice(["sluice", "sluice", "air", "scour"]),
                                                       "size_mm": rng.choice([100, 150, 200])}))
    # one raw-water intake valve far west, outside the regional grid cut (lon ~152.32)
    ex, ny = g.tm_forward(-31.46, 152.32)
    vi += 1
    out_id = f"V-{vi:06d}"
    valves.append(pt(vi, out_id, r3(ex), r3(ny), {"main_id": "RAW-INTAKE-1", "type": "sluice", "size_mm": 450}))
    hi = 0
    for aid, pts in verts:
        if rng.random() < 0.4:
            hi += 1
            x, y = pts[0]
            hydrants.append(pt(hi, f"HY-{hi:06d}", round(x + rng.uniform(-3, 3), 2), round(y + rng.uniform(-3, 3), 2),
                               {"main_id": aid, "type": rng.choice(["spring", "spring", "pillar"])}))
    dump(S / "gis/water_mains.geojson", fc("water_mains", mains))
    dump(S / "gis/valves.geojson", fc("valves", valves, crs="EPSG:28356"))
    dump(S / "gis/hydrants.geojson", fc("hydrants", hydrants))

    def bbox(feats):
        xs, ys = [], []
        for f in feats:
            c = f["geometry"]["coordinates"]
            cs = [c] if f["geometry"]["type"] == "Point" else (c if f["geometry"]["type"] == "LineString" else [p for r in c for p in r])
            for x, y in cs:
                xs.append(x); ys.append(y)
        return [min(xs), min(ys), max(xs), max(ys)]

    truth["s1"] = {
        "water_mains": dict(crs="EPSG:28356", count=len(mains), bbox=bbox(mains), decimals=3),
        "valves": dict(crs="EPSG:28356", count=len(valves), bbox=bbox(valves), decimals=3),
        "hydrants": dict(crs="EPSG:28356", count=len(hydrants), bbox=bbox(hydrants), decimals=2),
    }

    # ------------------------------------------------------------------ s2 / s3 control marks (GDA94)
    marks = []
    for i, (lat, lon, h) in enumerate([(-31.48213, 152.70544, 18.412), (-31.55902, 152.79031, 41.307),
                                       (-31.62018, 152.88466, 7.955), (-31.51177, 152.61208, 112.640),
                                       (-31.43695, 152.91623, 63.081), (-31.69412, 152.74987, 25.512)]):
        name = ["SS 141207", "SS 141388", "PM 62931", "SS 140944", "PM 63105", "SS 141502"][i]
        marks.append((name, lat, lon, h))

    def dms(v, neg):
        s = "-" if v < 0 else ""
        v = abs(v); d = int(v); m = int((v - d) * 60); sec = (v - d - m / 60) * 3600
        return f"{s}{d} {m:02d} {sec:08.5f}"
    rows = [[n, dms(lat, True), dms(lon, False), f"{h:.3f}", "B" if i % 2 else "A", "GDA94"] for i, (n, lat, lon, h) in enumerate(marks)]
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n")
    w.writerow(["mark", "latitude_dms", "longitude_dms", "ellipsoidal_height_m", "class", "datum"]); w.writerows(rows)
    (S / "gis/control/control_marks.csv").parent.mkdir(parents=True, exist_ok=True)
    (S / "gis/control/control_marks.csv").write_text(b.getvalue())
    # the DMS strings are what the product reads: recompute the decimal values from them
    def undms(s):
        neg = s.startswith("-"); d, m, sec = s.lstrip("-").split()
        v = int(d) + int(m) / 60 + float(sec) / 3600
        return -v if neg else v
    mk = []
    for r in rows:
        lat, lon, h = undms(r[1]), undms(r[2]), float(r[3])
        la2, lo2, h2 = g.helmert_gda94_to_gda2020(lat, lon, h)
        e94, n94 = g.tm_forward(lat, lon); e20, n20 = g.tm_forward(la2, lo2)
        mk.append(dict(mark=r[0], lat94=lat, lon94=lon, h94=h, lat2020=la2, lon2020=lo2, h2020=h2,
                       e94=e94, n94=n94, e2020=e20, n2020=n20))
    truth["marks"] = mk
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n")
    w.writerow(["mark", "lat2020", "lon2020", "h2020", "e94", "n94", "e2020", "n2020"])
    for m in mk:
        w.writerow([m["mark"], f"{m['lat2020']:.10f}", f"{m['lon2020']:.10f}", f"{m['h2020']:.4f}", f"{m['e94']:.4f}",
                    f"{m['n94']:.4f}", f"{m['e2020']:.4f}", f"{m['n2020']:.4f}"])
    (T / "marks.csv").write_text(b.getvalue())
    # s3: an inverse case and a far-from-CM round trip (Kruger accuracy)
    far = (-31.09, 150.15)   # 2.85 degrees west of the zone 56 central meridian
    fe, fn = g.tm_forward(*far)
    truth["s3"] = dict(inverse_e=480000.0, inverse_n=6510000.0,
                       inverse_latlon=list(g.tm_inverse(480000.0, 6510000.0)), far_latlon=list(far), far_en=[fe, fn])

    # ------------------------------------------------------------------ s4 shifts + reservoirs
    def first_xy(f):
        c = f["geometry"]["coordinates"]
        return c if f["geometry"]["type"] == "Point" else (c[0] if f["geometry"]["type"] == "LineString" else c[0][0])
    def shift_rows(feats, method):
        out = []
        for f in feats:
            x, y = first_xy(f)
            if method == "helmert":
                t = g.mga94_to_mga2020_helmert(x, y)
            else:
                t = g.mga94_to_mga2020_grid(grid, x, y)
            out.append((f["properties"]["asset_id"], t and t[0] - x, t and t[1] - y))
        return out
    res = []
    for k, (cx, cy, w_, h_) in enumerate([(474800, 6504200, 62, 48), (480150, 6509900, 90, 70), (485300, 6512600, 40, 40),
                                          (476950, 6514400, 55, 80), (482400, 6503150, 120, 64), (486900, 6505800, 70, 52)], 1):
        ring = [[cx - w_ / 2, cy - h_ / 2], [cx + w_ / 2, cy - h_ / 2], [cx + w_ / 2 + 8, cy + h_ / 2], [cx - w_ / 2, cy + h_ / 2 + 6]]
        ring = [[r3(x), r3(y)] for x, y in ring]
        if k == 3:
            ring = list(reversed(ring))   # clockwise outer ring (desktop edit)
        coords = [ring + [ring[0]]]
        if k == 2:   # a hole: the tank footprint is excluded from the site
            hole = [[cx - 8, cy - 8], [cx - 8, cy + 8], [cx + 8, cy + 8], [cx + 8, cy - 8]]
            hole = [[r3(x), r3(y)] for x, y in hole]
            coords.append(hole + [hole[0]])
        res.append({"type": "Feature", "properties": {"asset_id": f"RS-{k:03d}", "name": ["Hilltop", "Bellbird", "Lake Rd",
                    "Kooringal", "North Ridge", "Settlers"][k - 1] + " reservoir site"},
                    "geometry": {"type": "Polygon", "coordinates": coords}})
    dump(S / "gis/reservoir_sites.geojson", fc("reservoir_sites", res))

    def area(rings):
        return abs(g.ring_area(rings[0][:-1])) - sum(abs(g.ring_area(r[:-1])) for r in rings[1:])
    areas = []
    for f in res:
        rings = f["geometry"]["coordinates"]
        after = [[list(g.mga94_to_mga2020_helmert(x, y)) for x, y in r] for r in rings]
        areas.append([f["properties"]["asset_id"], area(rings), area(after)])
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n")
    w.writerow(["asset_id", "area_m2_gda94", "area_m2_gda2020"])
    for a in areas:
        w.writerow([a[0], f"{a[1]:.3f}", f"{a[2]:.3f}"])
    (T / "s4_reservoir_areas.csv").write_text(b.getvalue())

    def wcsv(name, rows_, head):
        b = io.StringIO(); w = csv.writer(b, lineterminator="\n"); w.writerow(head)
        for r in rows_:
            w.writerow([r[0]] + [("" if v is None else f"{v:.4f}") for v in r[1:]])
        (T / name).write_text(b.getvalue())
    for nm, feats in (("water_mains", mains), ("valves", valves), ("hydrants", hydrants)):
        wcsv(f"s4_shift_helmert_{nm}.csv", shift_rows(feats, "helmert"), ["asset_id", "dE", "dN"])
    m0 = mains[0]["geometry"]["coordinates"][0]
    truth["s4"] = dict(first_main=mains[0]["properties"]["asset_id"], first_main_xy=m0,
                       first_main_2020=list(g.mga94_to_mga2020_helmert(*m0)),
                       valve_out_of_grid=out_id)

    # ------------------------------------------------------------------ s5 incoming layers with CRS problems
    inc = S / "gis/incoming"
    meters = [pt(i, f"WMTR-{i:05d}", r3(x + 4.1), r3(y - 2.7), {"size_mm": 20}) for i, (aid, pts) in
              enumerate(verts[:120], 1) for x, y in pts[:1]]
    dump(inc / "meters_import.geojson", fc("meters_import", meters, crs=None))
    pumps = []
    for i, (aid, pts) in enumerate(verts[::90], 1):
        x, y = pts[-1]
        pumps.append(pt(i, f"PS-{i:03d}", r3(x + AMG_OFFSET[0]), r3(y + AMG_OFFSET[1]), {"main_id": aid, "kw": rng.choice([7.5, 15, 22, 37])}))
    dump(inc / "pump_stations.geojson", fc("pump_stations", pumps))
    hl = []
    for i, (aid, pts) in enumerate(verts[5:65], 1):
        x, y = pts[0]
        la, lo = g.tm_inverse(x, y)
        hl.append(pt(i, f"HY-9{i:05d}", round(lo, 8), round(la, 8), {"main_id": aid}))
    dump(inc / "hydrants_new_subdivision.geojson", fc("hydrants_new_subdivision", hl))
    fm = []
    for i, (aid, pts) in enumerate(verts[200:240], 1):
        x, y = pts[0]
        la, lo = g.tm_inverse(x, y)
        fm.append(pt(i, f"FM-{i:04d}", round(lo, 9), round(la, 9), {"main_id": aid}))
    dump(inc / "flow_meters.geojson", fc("flow_meters", fm, crs="urn:ogc:def:crs:EPSG::4283"))
    bores = [pt(i, f"BORE-{i:02d}", r3(472300 + 410 * i), r3(6517900 - 230 * i), {"licence": f"20BL{173000 + i}"}) for i in range(1, 9)]
    dump(inc / "bores.geojson", fc("bores", bores, crs="urn:ogc:def:crs:EPSG::7856"))
    fm_first = fm[0]["geometry"]["coordinates"]
    fm_t = g.helmert_gda94_to_gda2020(fm_first[1], fm_first[0], 0)
    truth["s5"] = dict(paused=["hydrants_new_subdivision", "meters_import", "pump_stations"],
                       transformed=["flow_meters"], already_gda2020=["bores"],
                       reasons={"meters_import": "no CRS declared",
                                "pump_stations": "declares EPSG:28356 but sits ~217 m from the mains it connects to (AGD66/AMG66 offset)",
                                "hydrants_new_subdivision": "declares EPSG:28356 but coordinates are longitude/latitude"},
                       flow_meter_first=dict(asset_id="FM-0001", lon2020=fm_t[1], lat2020=fm_t[0]))

    # ------------------------------------------------------------------ s6 grid vs Helmert
    def diff_rows(feats):
        out, outside = [], []
        for f in feats:
            x, y = first_xy(f)
            gh = g.mga94_to_mga2020_helmert(x, y); gg = g.mga94_to_mga2020_grid(grid, x, y)
            if gg is None:
                outside.append(f["properties"]["asset_id"]); continue
            out.append((f["properties"]["asset_id"], gg[0] - gh[0], gg[1] - gh[1]))
        return out, outside
    dm, _ = diff_rows(mains); dv, outside = diff_rows(valves)
    wcsv("s6_grid_minus_helmert_water_mains.csv", dm, ["asset_id", "dE", "dN"])
    wcsv("s6_grid_minus_helmert_valves.csv", dv, ["asset_id", "dE", "dN"])
    mags = [math.hypot(r[1], r[2]) for r in dm]
    v1 = valves[0]["geometry"]["coordinates"]
    truth["s6"] = dict(outside_grid=outside, mains_diff_min=min(mags), mains_diff_max=max(mags),
                       valve1=dict(asset_id=valves[0]["properties"]["asset_id"], xy=v1,
                                   grid=list(g.mga94_to_mga2020_grid(grid, *v1)),
                                   helmert=list(g.mga94_to_mga2020_helmert(*v1))))

    # ------------------------------------------------------------------ s7 desktop trial (QGIS export) to compare against
    trial_feats, classes = [], {}
    for f in valves:
        aid = f["properties"]["asset_id"]
        x, y = f["geometry"]["coordinates"]
        gg = g.mga94_to_mga2020_grid(grid, x, y)
        if gg is None:
            continue
        u = rng.random()
        if aid in ("V-000017", "V-000233", "V-000415"):       # moved by the field crew after the trial export
            tx, ty = gg[0] + 0.62, gg[1] - 0.41; cls = "moved"
        elif u < 0.06:                                         # trial batch run used the conformal-only option
            gh = g.mga94_to_mga2020_helmert(x, y); tx, ty = gh; cls = "method"
        else:
            tx, ty = gg; cls = "noise"
        trial_feats.append(pt(0, aid, round(tx, 2), round(ty, 2), {"main_id": f["properties"]["main_id"]}))
        classes[aid] = cls
    dump(S / "gis/trial/valves_gda2020_desktop_trial.geojson",
         fc("valves_gda2020_desktop_trial", trial_feats, crs="urn:ogc:def:crs:EPSG::7856"))
    # classification by the stated rule, from the rounded trial values
    rule_cls = {}
    for f, tf in zip([v for v in valves if v["properties"]["asset_id"] in classes], trial_feats):
        x, y = f["geometry"]["coordinates"]
        gg = g.mga94_to_mga2020_grid(grid, x, y); gh = g.mga94_to_mga2020_helmert(x, y)
        tx, ty = tf["geometry"]["coordinates"]
        d = math.hypot(tx - gg[0], ty - gg[1])
        if d <= 0.005 * math.sqrt(2) / 2 + 1e-9 or (abs(tx - gg[0]) <= 0.005 + 1e-9 and abs(ty - gg[1]) <= 0.005 + 1e-9):
            c = "noise"
        elif abs(tx - gh[0]) <= 0.005 + 1e-9 and abs(ty - gh[1]) <= 0.005 + 1e-9:
            c = "method"
        else:
            c = "moved"
        rule_cls[tf["properties"]["asset_id"]] = c
    assert rule_cls == classes, [k for k in classes if classes[k] != rule_cls[k]][:5]
    counts = {c: sum(1 for v in classes.values() if v == c) for c in ("noise", "method", "moved")}
    truth["s7"] = dict(counts=counts, moved=sorted(k for k, v in classes.items() if v == "moved"),
                       method=sorted(k for k, v in classes.items() if v == "method"),
                       not_in_trial=[out_id])

    # ------------------------------------------------------------------ s8 reviewer notes
    truth["s8"] = dict(disputed="WM-000417", note="asset team: alignment follows 1987 as-constructed, not the 2009 survey",
                       unknown="WM-999999")
    (S / "gis/review/asset_team_dispute_2026-11.txt").parent.mkdir(parents=True, exist_ok=True)
    (S / "gis/review/asset_team_dispute_2026-11.txt").write_text(
        "From: asset systems team\nRe: GDA2020 preview, main WM-000417 (Hastings St, DN150 AC)\n\n"
        "The preview shows WM-000417 moving 1.6 m north-east like everything else. We think its GDA94\n"
        "alignment came from the 1987 as-constructed plan, not the 2009 survey, so the old line was already\n"
        "about 0.8 m out. Please hold it as an exception until the survey crew picks it up in January.\n")

    # ------------------------------------------------------------------ s9 corrected re-export of the mains
    v2 = [json.loads(json.dumps(f)) for f in mains if f["properties"]["asset_id"] != "WM-000233"]
    fixed = ["WM-000088", "WM-000512", "WM-000777"]
    for f in v2:
        if f["properties"]["asset_id"] in fixed:
            f["geometry"]["coordinates"] = [[r3(x + 0.8), r3(y + 0.35)] for x, y in f["geometry"]["coordinates"]]
    v2.append({"type": "Feature", "properties": {"asset_id": "WM-000901", "material": "PE100", "diameter_mm": 200,
                                                 "install_year": 2026},
               "geometry": {"type": "LineString", "coordinates": [[r3(E0 + 9100.5), r3(N0 + 15620.25)], [r3(E0 + 9260.0), r3(N0 + 15622.0)]]}})
    rng.shuffle(v2)
    dump(S / "gis/reexport/water_mains_2026-11-28.geojson", fc("water_mains", v2))
    truth["s9"] = dict(changed=fixed, removed=["WM-000233"], added=["WM-000901"], count=len(v2), bulk_count=2100000)

    # ------------------------------------------------------------------ s10 ETL probe + exceptions
    probe_pts = [(m["e94"], m["n94"]) for m in mk[:2]] + [g.tm_forward(-31.46, 152.32)]
    out_lines = []
    for e, n in probe_pts:
        t = g.mga94_to_mga2020_grid(grid, e, n)
        out_lines.append("OUTSIDE" if t is None else f"{t[0]:.3f} {t[1]:.3f}")
    truth["s10"] = dict(probe_points=[list(p) for p in probe_pts], probe_out=out_lines,
                        approve="WM-000417", reject="V-000017",
                        wm417_xy=mains[416]["geometry"]["coordinates"][0],
                        wm417_2020=list(g.mga94_to_mga2020_grid(grid, *mains[416]["geometry"]["coordinates"][0])))
    probe = PROBE_C % tuple(f"{v:.3f}" for p in probe_pts for v in p)
    (C / "etl_probe.c").write_text(probe)
    (T / "datumshift_truth.json").write_text(json.dumps(truth, indent=1) + "\n")


PROBE_C = """/* ETL probe: what the nightly asset ETL will call. Compiled by the checks against the product's header and library. */
#include <stdio.h>
#include "datumshift.h"

int main(int argc, char **argv) {
    const double pts[3][2] = {{%s, %s}, {%s, %s}, {%s, %s}};
    ds_ctx *ctx = NULL;
    if (argc < 2 || ds_open(argv[1], &ctx) != DS_OK) { fprintf(stderr, "open failed\\n"); return 2; }
    for (int i = 0; i < 3; i++) {
        double e2 = 0, n2 = 0;
        int rc = ds_mga94_to_mga2020(ctx, 56, pts[i][0], pts[i][1], &e2, &n2);
        if (rc == DS_OUTSIDE_GRID) printf("OUTSIDE\\n");
        else if (rc != DS_OK) printf("ERROR %%d\\n", rc);
        else printf("%%.3f %%.3f\\n", e2, n2);
    }
    ds_close(ctx);
    return 0;
}
"""

if __name__ == "__main__":
    main()
