#!/usr/bin/env python3
"""Cut one Marine Cadastre AIS daily zip (AIS_2023_01_DD.zip, all US waters) down to the Mobile, AL harbour box and
cargo/tanker vessel types (AIS ship types 70-89). Run once per day; the outputs are committed in gen/src/ais/.

    python3 -I gen/cut.py /path/to/AIS_2023_01_01.zip gen/src/ais/AIS_2023_01_01_mobile.csv
"""
import io, sys, zipfile

LAT0, LAT1, LON0, LON1 = 29.95, 30.80, -88.30, -87.85


def main(src, dst):
    z = zipfile.ZipFile(src)
    name = [n for n in z.namelist() if n.endswith(".csv")][0]
    n = k = 0
    with z.open(name) as f, open(dst, "w", newline="") as out:
        r = io.TextIOWrapper(f, encoding="utf-8", errors="replace", newline="")
        out.write(r.readline())
        for line in r:
            n += 1
            p = line.rstrip("\r\n").split(",")
            try:
                la, lo = float(p[2]), float(p[3])
                vt = int(float(p[10])) if p[10] else -1
            except (ValueError, IndexError):
                continue
            if LAT0 <= la <= LAT1 and LON0 <= lo <= LON1 and 70 <= vt <= 89:
                out.write(line)
                k += 1
    print(src, n, k)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
