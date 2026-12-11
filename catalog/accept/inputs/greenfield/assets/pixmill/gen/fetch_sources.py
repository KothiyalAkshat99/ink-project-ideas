#!/usr/bin/env python3
"""Re-fetch the public-domain source images that every pixmill master is generated from (not committed: 27.5 MB).

  python3 -I gen/fetch_sources.py            (run from the assets folder; needs network once)

- samples/_sources/commons/*.jpg: Emilio Biel photographs (d. 1915, public domain), URLs in gen/commons_sources.tsv
  (name, download URL, file page, width, height, bytes).
- samples/_sources/kodak/kodimNN.png: the Kodak lossless true-colour suite (released for unrestricted use).
Each file is checked against the sha256 recorded in MANIFEST.json; a mismatch stops with an error."""
import hashlib
import json
import os
import sys
import urllib.request

KODAK = ["01", "02", "03", "06", "07", "08", "13", "16", "21", "22", "23", "24"]
man = {e["path"]: e["sha256"] for e in json.load(open("MANIFEST.json"))["files"]}
jobs = []
for line in open("gen/commons_sources.tsv", encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    if len(f) >= 2 and f[1].startswith("http"):
        jobs.append(("samples/_sources/commons/" + f[0], f[1]))
for n in KODAK:
    jobs.append(("samples/_sources/kodak/kodim%s.png" % n, "https://r0k.us/graphics/kodak/kodak/kodim%s.png" % n))
bad = 0
for rel, url in jobs:
    if os.path.exists(rel) and hashlib.sha256(open(rel, "rb").read()).hexdigest() == man.get(rel):
        continue
    os.makedirs(os.path.dirname(rel), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "pixmill-assets/1.0"})
    data = urllib.request.urlopen(req, timeout=120).read()
    if hashlib.sha256(data).hexdigest() != man.get(rel):
        print("sha256 mismatch:", rel, file=sys.stderr)
        bad += 1
        continue
    open(rel, "wb").write(data)
    print("fetched", rel)
sys.exit(1 if bad else 0)
