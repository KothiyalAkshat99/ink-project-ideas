"""Ust-Kamenogorsk office: pressure spikes against the 3-hour median."""
import csv, sys

rows = []
with open(sys.argv[1], encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for i in range(1, len(rows) - 1):
    a, b, c = (float(rows[j]["pressure_hpa"]) for j in (i - 1, i, i + 1))
    med = sorted((a, b, c))[1]
    if abs(b - (a + c) / 2) > 4.0:
        print(f"{rows[i]['station_id']},{rows[i]['obs_time_utc']},pressure_hpa,spike,{b - med:+.1f} hPa")
