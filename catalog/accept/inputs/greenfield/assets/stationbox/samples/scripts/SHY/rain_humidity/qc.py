"""Shymkent office: rain reported with very dry air."""
import csv, sys

with open(sys.argv[1], encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if float(row["precip_mm"]) >= 2.0 and float(row["rh_pct"]) < 40:
            print(f"{row['station_id']},{row['obs_time_utc']},precip_mm,consistency,{row['precip_mm']} mm at {row['rh_pct']}% RH")
