#!/usr/bin/env python3
"""Build the whole traverse asset set in one go (green-field fork, 2026-12-11). Run from the assets folder:

    python3 -I gen/build_all.py

1. gen/make_traverse.py --out samples --truth truth (seed 1903 / 20261207), with the s2 estate batch written straight
   into samples/jobs/s2/estate/ and its per-traverse truth into truth/s2_estate.csv;
2. gen/gen_gsi_bulk.py -> samples/jobs/archive2025/ (140 jobs); its QA-side _counts.csv/_summary.csv move to truth/;
3. gen/gen_network200.py -> samples/jobs/s6/practice60/ (n=60) and samples/jobs/s10/county200/ (n=200); the
   _true_coords.csv files and the reference adjustments go to truth/;
4. gen/gen_quarry.py -> samples/jobs/s8/quarry_face.csv;
5. the QA copies make_traverse.py writes to truth/qa_inputs/ are also placed as session files under neutral names
   (samples/jobs/s1/farm-gsi16-tuesday.gsi, samples/jobs/s2/loop9-reobs.gsi, samples/jobs/s2/loop9-exterior.gsi).
Everything is seeded; two runs give identical bytes. Needs numpy (make_traverse.py, gen_network200.py).
"""
import os, shutil, subprocess, sys

PY = sys.executable
G = os.path.dirname(os.path.abspath(__file__))


def run(*args):
    subprocess.run([PY, "-I", os.path.join(G, args[0])] + list(args[1:]), check=True, stdout=subprocess.DEVNULL)


def move(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.move(src, dst)


run("make_traverse.py", "--out", "samples", "--truth", "truth", "--estate-out", "samples/jobs/s2/estate",
    "--estate-truth", "truth/s2_estate.csv")
run("gen_gsi_bulk.py", "--out", "samples/jobs/archive2025")
move("samples/jobs/archive2025/_counts.csv", "truth/s1_archive2025_counts.csv")
move("samples/jobs/archive2025/_summary.csv", "truth/s1_archive2025_summary.csv")
for n, d, ref in ((60, "samples/jobs/s6/practice60", "truth/s6_practice60_ref.json"),
                  (200, "samples/jobs/s10/county200", "truth/s10_county200_ref.json")):
    run("gen_network200.py", "--out", d, "--n", str(n), "--qa-reference", ref)
    move(os.path.join(d, "_true_coords.csv"), ref.replace("_ref.json", "_true_coords.csv"))
run("gen_quarry.py", "--out", "samples/jobs/s8/quarry_face.csv")
for src, dst in (("s1_farm_facecheck_bad.gsi", "samples/jobs/s1/farm-gsi16-tuesday.gsi"),
                 ("s2_loop9_leg_0p5m_long.gsi", "samples/jobs/s2/loop9-reobs.gsi"),
                 ("s2_loop9_exterior.gsi", "samples/jobs/s2/loop9-exterior.gsi")):
    shutil.copyfile(os.path.join("truth/qa_inputs", src), dst)
print("traverse assets built")
