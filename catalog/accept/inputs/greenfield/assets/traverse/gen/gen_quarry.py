"""s8 T7 'the quarry face, 6000 points': detail points on a benched quarry face (planar benches + faces).

Usage: <python> -I gen_quarry.py --out quarry_face.csv [--n 6000 --seed 8]
Stdlib only, ~250 KB; generated at session time, gitignored. Same CSV layout as jobs/s8/site_points.csv.
The surface is planar per bench/face (exact volumes by integration on the QA side).
"""
import argparse
import csv
import random

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--n", type=int, default=6000)
ap.add_argument("--seed", type=int, default=8)
a = ap.parse_args()
rnd = random.Random(a.seed)


def z(x, y):
    # 4 benches of 10 m width stepping up 6 m, faces 2 m wide (x in 0..48), small cross-fall in y
    k = int(x // 12)
    xr = x - 12 * k
    base = 30.0 + 6.0 * k + 0.01 * y
    return base + (6.0 * (xr - 10) / 2 if xr > 10 else 0.0)


with open(a.out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["pt", "E", "N", "H"])
    for i in range(a.n):
        x, y = rnd.uniform(0, 48), rnd.uniform(0, 60)
        w.writerow([f"Q{i + 1:05d}", f"{x + 7000:.3f}", f"{y + 4000:.3f}", f"{z(x, y):.3f}"])
    for k in range(5):                       # bench/face edges as exact points so a TIN can follow them
        for xe in (12 * k - 2, 12 * k):
            if 0 <= xe <= 48:
                for y in range(0, 61, 5):
                    w.writerow([f"E{k}_{xe}_{y}", f"{xe + 7000:.3f}", f"{y + 4000:.3f}", f"{z(xe, y):.3f}"])
print(a.n, "points")
