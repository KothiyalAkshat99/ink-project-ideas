"""Cut the GHCN-Daily station file down to June-July 2023 and 2024 (the elements Dana's rule uses + a few she keeps).

Source: NOAA NCEI GHCN-Daily, station USW00013985 (Dodge City Regional Airport, KS), by_station CSV
https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USW00013985.csv.gz (US Government work, public domain;
fetched 2026-12-12, sha256 of the .gz at that time 6629b36d611b05b1bda19f882db1f3dbc3cfd3b9a1c95bfb21328c0d12799087).
NCEI revises station files, so a later download may differ; the committed extract is the reference.

usage: python3 -I gen/extract_weather.py USW00013985.csv.gz OUT.csv
"""
import gzip
import sys

KEEP = {"PRCP", "TMAX", "TMIN", "ADPT", "RHMX", "RHMN", "AWND"}


def main(src, out):
    rows = []
    with gzip.open(src, "rt", encoding="ascii") as f:
        for line in f:
            p = line.rstrip("\n").split(",")
            d = p[1]
            if p[2] in KEEP and (("20230601" <= d <= "20230731") or ("20240601" <= d <= "20240731")):
                rows.append(line.rstrip("\n"))
    with open(out, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
