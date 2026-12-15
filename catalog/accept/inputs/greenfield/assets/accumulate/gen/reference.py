#!/usr/bin/env python3
"""Independent check of zone assignment: a winding-number test over the shipped samples (not the generator's indexed
even-odd code) for every policy with coordinates; checks the s1 counts and probes. Run: python3 -I gen/reference.py"""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RANK = {"VE": 6, "CAZ": 5, "AE": 4, "X (shaded)": 2, "X": 1}


def wn(x, y, ring):
    w = 0
    for (ax, ay), (bx, by) in zip(ring, ring[1:]):
        cross = (bx - ax) * (y - ay) - (x - ax) * (by - ay)
        if ay <= y < by and cross > 0:
            w += 1
        elif by <= y < ay and cross < 0:
            w -= 1
    return w != 0


def inside(x, y, geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return any(wn(x, y, p[0]) and not any(wn(x, y, h) for h in p[1:]) for p in polys)


zones = json.loads((ROOT / "samples/hazard/lee_firm_flood_zones_2025.geojson").read_text())["features"]
truth = json.loads((ROOT / "truth/accumulate.json").read_text())
rows = [r for r in csv.DictReader(open(ROOT / "samples/book/pine_island_book_2025-12-31.csv")) if r["latitude"]]
cnt = {}
for r in rows:
    x, y = float(r["longitude"]), float(r["latitude"])
    zs = [f["properties"]["FLD_ZONE"] for f in zones if f["properties"]["FLD_ZONE"] not in (None, "OPEN WATER") and inside(x, y, f["geometry"])]
    z = max(zs, key=lambda q: RANK[q]) if zs else "(no zone)"
    cnt[z] = cnt.get(z, 0) + 1
    if r["policy_no"] in truth["s1"]["probes"]:
        assert truth["s1"]["probes"][r["policy_no"]] == z, r["policy_no"]
assert cnt == truth["s1"]["count_by_zone"], (cnt, truth["s1"]["count_by_zone"])
print("winding-number zone counts agree with truth:", cnt)
