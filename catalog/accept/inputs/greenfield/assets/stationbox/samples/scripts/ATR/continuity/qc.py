"""Atyrau office: missing hours (times are UTC; the country is on UTC+5 since March 2024)."""
import csv, sys
from datetime import datetime, timedelta

prev = None
with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        t = datetime.strptime(row["obs_time_utc"], "%Y-%m-%dT%H:%MZ")
        if prev is not None and t - prev > timedelta(hours=1):
            gap = int((t - prev).total_seconds() // 3600) - 1
            local = (prev + timedelta(hours=6)).strftime("%d.%m %H:%M")
            print(f"{row['station_id']},{row['obs_time_utc']},all,gap,{gap} missing after {local} local")
        prev = t
