"""Astana office: stuck sensor (same temperature 6 hours or more)."""
import csv, sys

run, first, last = 0, None, None
def flush():
    if run >= 6:
        print(f"{sid},{first},t_air_c,persistence,{run} hours at {last}")

with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        sid = row["station_id"]
        if row["t_air_c"] == last:
            run += 1
        else:
            flush()
            run, first, last = 1, row["obs_time_utc"], row["t_air_c"]
    flush()
