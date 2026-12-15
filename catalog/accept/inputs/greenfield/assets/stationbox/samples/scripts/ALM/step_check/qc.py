"""Almaty office: hour-to-hour step check for air temperature."""
import csv, sys

prev = None
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        t = float(row["t_air_c"])
        if prev is not None and abs(t - prev) > 6.0:
            print(f"{row['station_id']},{row['obs_time_utc']},t_air_c,step,{t - prev:+.1f} in one hour")
        prev = t
