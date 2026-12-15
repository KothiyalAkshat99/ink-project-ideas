#!/usr/bin/env python3
"""QA measurer: parse a Fiji TileConfiguration(.registered).txt strictly as Fiji's stitching plugin reads it and print
each tile's position relative to the first-named reference tile, rounded to whole pixels.

usage: python3 tcparse.py TILECONFIG [REFERENCE_TILE_STEM]
Output lines: 'dim 2', 'tiles N', then '<stem> x=<int> y=<int>' sorted by stem. Exit 2 if the file is not valid."""
import re
import sys

path = sys.argv[1]
ref = sys.argv[2] if len(sys.argv) > 2 else None
dim, rows = None, []
for ln in open(path, encoding="utf-8", errors="replace"):
    s = ln.strip()
    if not s or s.startswith("#"):
        continue
    m = re.fullmatch(r"dim\s*=\s*(\d)", s)
    if m:
        dim = int(m.group(1))
        continue
    m = re.fullmatch(r"(.+?)\s*;\s*[^;]*;\s*\(\s*([-+0-9.eE]+)\s*,\s*([-+0-9.eE]+)\s*(?:,\s*[-+0-9.eE]+\s*)?\)", s)
    if not m:
        print("bad line: %r" % s)
        sys.exit(2)
    rows.append((m.group(1).rsplit("/", 1)[-1], float(m.group(2)), float(m.group(3))))
if dim != 2 or not rows:
    print("not a 2D TileConfiguration (dim=%s, %d tiles)" % (dim, len(rows)))
    sys.exit(2)
stem = lambda n: re.sub(r"\.tiff?$", "", n)
base = next(((x, y) for n, x, y in rows if stem(n) == ref), (rows[0][1], rows[0][2])) if ref else (rows[0][1], rows[0][2])
print("dim 2")
print("tiles %d" % len(rows))
for n, x, y in sorted(rows, key=lambda r: stem(r[0])):
    print("%s x=%d y=%d" % (stem(n), int(round(x - base[0])), int(round(y - base[1]))))
