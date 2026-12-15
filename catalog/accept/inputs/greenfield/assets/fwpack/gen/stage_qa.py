#!/usr/bin/env python3
"""Copy the check-only INPUT files (not answers) that gen_fwpack.py writes under truth/ to check_inputs/, so checks can
pass them to the product. check_inputs/ is outside samples/ and never staged on the machine before checks.
usage: python3 -I gen/stage_qa.py .   (after gen/gen_fwpack.py --out .)"""
import os
import shutil
import sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
PAIRS = [("truth/s2/fixtures", "check_inputs/s2", ".hex"), ("truth/s5/fixtures", "check_inputs/s5", ".map"),
         ("truth/s7/qa", "check_inputs/s7", ".fwdp")]
for src, dst, ext in PAIRS:
    os.makedirs(os.path.join(ROOT, dst), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(ROOT, src))):
        if f.endswith(ext):
            shutil.copyfile(os.path.join(ROOT, src, f), os.path.join(ROOT, dst, f))
print("staged", ", ".join(d for _, d, _ in PAIRS))
