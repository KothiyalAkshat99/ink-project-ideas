#!/usr/bin/env python3
"""Build the source pictures every pixmill master is cut from, from the locally stored real originals (no network).

  python3 -I gen/make_sources.py --originals originals --out samples/_sources

`originals/` holds the downloaded public-domain / CC0 files listed in gen/originals.tsv (name, role, sha256, source
URL, licence, author). It is gitignored; put it in place first with gen/restore_originals.py (copies from the team's
originals store and checks every sha256). This script refuses to run if any original is missing or differs.

Writes (never staged into a project: `_sources/` is a private asset folder):
- scans/album_01.jpg .. album_12.jpg: byte copies of the 12 album-card scans of Emilio Biel's 1885 album
  "20 phot. de Porto et des environs" (BnF scans via Wikimedia Commons, public domain), ~3720x3000;
- scans/vista_01.jpg .. vista_09.jpg: byte copies of 9 loose Biel prints / one postcard (public domain),
  847x655 .. 1600x1193;
- photos/foto_01.png .. foto_12.png: 12 CC0 colour photographs (Porto and northern Portugal, one hat stall),
  EXIF-upright, centre-cropped to 3:2 and resized with Lanczos to 768x512 (8-bit RGB PNG);
  foto_11 is a foggy day over the Porto roofs (near-white sky: one of the s9 full-bleed decoys);
- jornal/pagina_3.jpg, pagina_4.jpg: the facing pages 3 and 4 (columns + advertisements | a full-page engraving) of "A Estação, Jornal Illustrado para a Familia"
  No. 14, 31 July 1890 (public domain), extracted byte-exact from the JPEG streams inside the PDF (no re-encoding);
  gen/gen_huge.py lays them out as the s7 two-page newspaper scan.
Deterministic for a given Pillow (checked with Pillow 12.1.1); needs Pillow only (+ zlib from the stdlib).
"""
import argparse
import csv
import hashlib
import os
import re
import shutil
import zlib

from PIL import Image, ImageOps

ap = argparse.ArgumentParser()
ap.add_argument("--originals", default="originals")
ap.add_argument("--out", required=True)
ap.add_argument("--table", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "originals.tsv"))
a = ap.parse_args()

rows = list(csv.DictReader(open(a.table, encoding="utf-8"), delimiter="\t"))
bad = []
for r in rows:
    p = os.path.join(a.originals, r["name"])
    if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != r["sha256"]:
        bad.append(r["name"])
if bad:
    raise SystemExit(f"{len(bad)} originals missing or different (run gen/restore_originals.py first): {bad[:5]}")

for sub in ("scans", "photos", "jornal"):
    os.makedirs(os.path.join(a.out, sub), exist_ok=True)


def pdf_jpegs(path):
    """The DCT image streams of a scanned PDF, in object order (Flate-wrapped DCT is unwrapped)."""
    data = open(path, "rb").read()
    out = []
    for m in re.finditer(rb"\d+ 0 obj\s*<<(.*?)>>\s*stream\r?\n", data, re.S):
        d = m.group(1)
        if b"/DCTDecode" not in d or b"/Image" not in d:
            continue
        ln = int(re.search(rb"/Length (\d+)", d).group(1))
        raw = data[m.end(): m.end() + ln]
        if b"/FlateDecode" in d:
            raw = zlib.decompress(raw)
        assert raw[:2] == b"\xff\xd8", "not a JPEG stream"
        out.append(raw)
    return out


for r in rows:
    src = os.path.join(a.originals, r["name"])
    role = r["role"]
    if role.startswith("scans/"):
        shutil.copyfile(src, os.path.join(a.out, role))
    elif role.startswith("photos/"):
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        w, h = im.size
        if w * 2 > h * 3:      # too wide: cut the sides
            cw = (h * 3 + 1) // 2
            box = ((w - cw) // 2, 0, (w - cw) // 2 + cw, h)
        else:                  # too tall: cut top and bottom
            ch = (w * 2 + 1) // 3
            box = (0, (h - ch) // 2, w, (h - ch) // 2 + ch)
        im = im.crop(box).resize((768, 512), Image.LANCZOS)
        im.save(os.path.join(a.out, role), "PNG", compress_level=6)
    elif role.startswith("jornal/"):
        pages = pdf_jpegs(src)
        assert len(pages) == 6, "expected the 6 page scans inside the PDF"
        for k, jp in ((3, pages[2]), (4, pages[3])):    # the facing pages 3-4: column text + ads | engraving
            open(os.path.join(a.out, "jornal", f"pagina_{k}.jpg"), "wb").write(jp)
    else:
        raise SystemExit("unknown role " + role)
print(f"sources written to {a.out} from {len(rows)} originals")
