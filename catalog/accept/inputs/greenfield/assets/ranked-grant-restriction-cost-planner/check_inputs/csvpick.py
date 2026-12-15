#!/usr/bin/env python3
"""QA measurer: print one cell of a CSV the tool wrote.

python3 -I csvpick.py CSV COLUMN [KEY=VALUE ...]
Columns are matched case-insensitively (spaces, dashes and underscores ignored). Transect ids match by number
(T037 = 37 = T37); dates match on their first 10 characters. Prints the cell alone, or 'no row', 'rows N' (more than
one match), 'no column', 'no file'.
"""
import csv
import re
import sys


def norm(c):
    return re.sub(r"[\s_\-]", "", c.strip().lower())


def same(key, want, got):
    got = (got or "").strip()
    if "transect" in key:
        a, b = re.findall(r"\d+", want), re.findall(r"\d+", got)
        return bool(a and b) and int(a[-1]) == int(b[-1])
    if "date" in key or "survey" in key:
        return got[:10] == want[:10]
    return got == want


def main(path, column, *pairs):
    try:
        f = open(path, newline="", encoding="utf-8-sig")
    except OSError:
        print("no file")
        return
    rows = list(csv.DictReader(f))
    if not rows:
        print("no row")
        return
    cols = {norm(c): c for c in rows[0].keys() if c}
    if norm(column) not in cols:
        print("no column")
        return
    want = [(norm(k), v) for k, v in (p.split("=", 1) for p in pairs)]
    for k, _ in want:
        if k not in cols:
            print("no column")
            return
    hit = [r for r in rows if all(same(k, v, r.get(cols[k])) for k, v in want)]
    if not hit:
        print("no row")
    elif len(hit) > 1:
        print("rows %d" % len(hit))
    else:
        print((hit[0].get(cols[norm(column)]) or "").strip())


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
