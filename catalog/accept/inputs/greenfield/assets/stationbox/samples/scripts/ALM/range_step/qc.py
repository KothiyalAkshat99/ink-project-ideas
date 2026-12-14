"""Almaty: range and step checks in one script (manifest v2, writes flags.csv)."""
import csv, sys

LIMITS = {"t_air_c": (-50.0, 50.0), "rh_pct": (1.0, 100.0)}
out = open("flags.csv", "w", encoding="utf-8")
prev = None
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        for var, (lo, hi) in LIMITS.items():
            v = float(row[var])
            if v < lo or v > hi:
                out.write(f"{row['station_id']},{row['obs_time_utc']},{var},range\n")
        t = float(row["t_air_c"])
        if prev is not None and abs(t - prev) > 6.0:
            out.write(f"{row['station_id']},{row['obs_time_utc']},t_air_c,step\n")
        prev = t
out.close()
print("ok")
