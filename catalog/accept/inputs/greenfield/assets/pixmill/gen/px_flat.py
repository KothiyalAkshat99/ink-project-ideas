#!/usr/bin/env python3
"""Flatten pixmill truth into truth/flat_checks.json with simple keys (file names contain dots, which check keys
cannot address). Usage: python3 -I gen/px_flat.py ASSETDIR. Deterministic; reads truth/ and samples/masters/ only."""
import csv
import json
import os
import re
import sys

import numpy as np
from PIL import Image

root = sys.argv[1]
T = os.path.join(root, "truth")
M = os.path.join(root, "samples", "masters")
out = {}
key = lambda s: re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(s)[0]).strip("_")
for r in csv.DictReader(open(os.path.join(T, "pixels.csv"))):
    out["px_" + key(r["file"])] = r["sha256"]
for r in csv.DictReader(open(os.path.join(T, "info.csv"))):
    k = key(r["file"])
    out["w_" + k], out["h_" + k] = int(r["width"]), int(r["height"])
for r in csv.DictReader(open(os.path.join(T, "s1_fit_inside.csv"))):
    k = key(r["file"]) + "_" + r["box"]
    out["fit_" + k + "_w"], out["fit_" + k + "_h"] = int(r["out_w"]), int(r["out_h"])
t1 = json.load(open(os.path.join(T, "truth_s1.json")))
for f, st in t1["stats"].items():
    for c, pc in enumerate(st["per_channel"]):
        out["mean_s1_%s_c%d" % (key(f), c)] = float(pc["mean"])
for k in ("max_abs", "rmse", "psnr_db"):
    out["diff_" + k] = t1["diff_pair"][k]
for r in csv.DictReader(open(os.path.join(T, "s3_orientation.csv"))):
    out["upright_" + key(r["file"])] = r["upright_sha256_of_lossless_twin"]
    out["dispw_" + key(r["file"])], out["disph_" + key(r["file"])] = int(r["displayed_w"]), int(r["displayed_h"])
# reference decode means of JPEGs (Pillow / libjpeg, tolerance in the specs)
for sub in ("s2", "s6"):
    for f in sorted(os.listdir(os.path.join(M, sub))):
        p = os.path.join(M, sub, f)
        try:
            a = np.asarray(Image.open(p).convert("RGB"), dtype=np.float64)
        except Exception:
            continue
        for c in range(3):
            out["jmean_%s_%s_c%d" % (sub, key(f), c)] = round(float(a[..., c].mean()), 3)
for r in csv.DictReader(open(os.path.join(T, "s4_ref.csv"))):
    a = np.asarray(Image.open(os.path.join(T, r["reference_png"])), dtype=np.float64)
    for c in range(min(3, a.shape[2] if a.ndim == 3 else 1)):
        out["ref_%s_%s_c%d" % (key(r["file"]), r["filter"], c)] = round(float(a[..., c].mean() if a.ndim == 3 else a.mean()), 3)
    out["ref_%s_%s_w" % (key(r["file"]), r["filter"])], out["ref_%s_%s_h" % (key(r["file"]), r["filter"])] = int(r["w"]), int(r["h"])
for r in csv.DictReader(open(os.path.join(T, "s5_patches_adobergb_to_srgb.csv"))):
    for c in "rgb":
        out["patch_r%sc%s_%s" % (r["row"], r["col"], c)] = int(r["srgb_%s8_analytic" % c])
for r in csv.DictReader(open(os.path.join(T, "s8_dzi.csv"))):
    k = key(os.path.basename(r["file"]))
    for f in ("displayed_w", "displayed_h", "dzi_levels", "tiles_at_full_level"):
        out["dzi_%s_%s" % (k, f)] = int(r[f])
for r in csv.DictReader(open(os.path.join(T, "s9_crop_deskew.csv"))):
    k = key(os.path.basename(r["file"]))
    out["crop_%s_w" % k], out["crop_%s_h" % k] = int(r["content_w"]), int(r["content_h"])
    out["crop_%s_skew" % k] = float(r["skew_deg_ccw"])
    out["crop_%s_expect" % k] = r["expect"]
with open(os.path.join(T, "flat_checks.json"), "w") as fh:
    json.dump(out, fh, indent=1, sort_keys=True)
    fh.write("\n")
print(len(out), "keys")
