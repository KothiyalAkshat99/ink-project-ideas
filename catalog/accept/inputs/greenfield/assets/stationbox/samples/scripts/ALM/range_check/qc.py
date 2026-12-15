"""Almaty office: physical range check (Saule, 2019)."""
import csv, sys

LIMITS = {"t_air_c": (-50.0, 50.0), "rh_pct": (1.0, 100.0), "precip_mm": (0.0, 80.0), "wind_ms": (0.0, 60.0),
          "pressure_hpa": (850.0, 1085.0)}
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        for var, (lo, hi) in LIMITS.items():
            v = float(row[var])
            if v < lo or v > hi:
                print(f"{row['station_id']},{row['obs_time_utc']},{var},range,{v:.1f} outside {lo:.0f}..{hi:.0f}")
