"""s1 T5 'all of last year's jobs': N GSI-16 radiation jobs (gon, mm, some two-face) in a dated folder tree.

Usage: <python> -I gen_gsi_bulk.py --out jobs2025/ [--n 140 --seed 2025]
Stdlib only. ~3 MB for 140 files; generated at session time, gitignored. Writes _counts.csv (QA side: file, lines,
observations) so the tool's totals can be checked.
2026-12-07 (additive): also writes _summary.csv (QA side: file, setups, observations, two_face_pairs) for the s1
per-job summary stretch; same random stream, every earlier file byte-identical.
"""
import argparse
import csv
import math
import os
import random

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--n", type=int, default=140)
ap.add_argument("--seed", type=int, default=2025)
a = ap.parse_args()
rnd = random.Random(a.seed)


def word(wi, n, unit, info="..0"):
    return f"{wi:02d}{info}{unit}{'+' if n >= 0 else '-'}{abs(n):016d}"


def text(wi, s):
    return f"{wi:02d}0001+{str(s).rjust(16, '0')}"


rows = []
summary = []
for k in range(a.n):
    month = 1 + k * 12 // a.n
    folder = os.path.join(a.out, f"2025-{month:02d}")
    os.makedirs(folder, exist_ok=True)
    name = os.path.join(folder, f"job{k + 1:03d}.gsi")
    lines = ["*" + " ".join([text(11, "1000"), word(84, 1000000, 0), word(85, 5000000, 0), word(86, 20000, 0),
                             word(88, 1550, 0)]) + " "]
    nobs = 0
    pairs = 0
    for i in range(rnd.randint(30, 220)):
        hz = rnd.uniform(0, 400)
        v = rnd.uniform(95, 105)
        sd = rnd.uniform(5, 250)
        faces = 2 if rnd.random() < 0.1 else 1
        pairs += faces == 2
        for f in range(faces):
            h, vv = (hz, v) if f == 0 else ((hz + 200) % 400, 400 - v)
            lines.append("*" + " ".join([text(11, f"{i + 1:04d}"), word(21, round(h * 1e5), 2), word(22, round(vv * 1e5), 2),
                                         word(31, round(sd * 1000), 0, "..1"), word(87, 1600, 0)]) + " ")
            nobs += 1
    with open(name, "w", newline="") as f:
        f.write("\r\n".join(lines) + "\r\n")
    rows.append([os.path.relpath(name, a.out), len(lines), nobs])
    summary.append([os.path.relpath(name, a.out), 1, nobs, pairs])
with open(os.path.join(a.out, "_counts.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "lines", "observations"])
    w.writerows(rows)
with open(os.path.join(a.out, "_summary.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "setups", "observations", "two_face_pairs"])
    w.writerows(summary)
    w.writerow(["TOTAL", len(summary), sum(r[2] for r in summary), sum(r[3] for r in summary)])
print(len(rows), "files")
