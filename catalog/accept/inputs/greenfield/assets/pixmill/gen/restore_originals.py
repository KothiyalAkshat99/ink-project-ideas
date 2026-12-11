#!/usr/bin/env python3
"""Put the real originals pixmill is built from into ./originals/ from a local copy (no network).

  python3 -I gen/restore_originals.py --from "$PIXMILL_ORIGINALS"      (run from this assets folder)

$PIXMILL_ORIGINALS is the team's stored copy of the downloaded files: the folder `originals/pixmill/` in the
enrichment tools area next to the ink-ideas checkouts (34 files, ~146 MB). Every file listed in gen/originals.tsv is
copied and checked against its sha256; a missing or different file stops with an error. The table also gives each
file's Wikimedia Commons page, direct download URL, author and licence (public domain or CC0), so the store can be
rebuilt by hand from the web if it is ever lost; generation itself never downloads anything.
"""
import argparse
import csv
import hashlib
import os
import shutil

ap = argparse.ArgumentParser()
ap.add_argument("--from", dest="src", required=True)
ap.add_argument("--to", default="originals")
ap.add_argument("--table", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "originals.tsv"))
a = ap.parse_args()
os.makedirs(a.to, exist_ok=True)
bad = []
for r in csv.DictReader(open(a.table, encoding="utf-8"), delimiter="\t"):
    src, dst = os.path.join(a.src, r["name"]), os.path.join(a.to, r["name"])
    if not (os.path.exists(dst) and hashlib.sha256(open(dst, "rb").read()).hexdigest() == r["sha256"]):
        if not os.path.exists(src):
            bad.append(r["name"] + " (missing)")
            continue
        shutil.copyfile(src, dst)
    if hashlib.sha256(open(dst, "rb").read()).hexdigest() != r["sha256"]:
        bad.append(r["name"] + " (sha256 differs)")
if bad:
    raise SystemExit("originals not restored: " + "; ".join(bad))
print("originals ok in", a.to)
