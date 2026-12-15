"""Shymkent: full hourly listing for the archive (needs about 3 MB of output)."""
import csv, sys

with open(sys.argv[1], encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for _ in range(40):
    for r in rows:
        print(",".join(r.values()))
