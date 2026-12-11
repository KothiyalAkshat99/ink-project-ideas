#!/usr/bin/env python3
"""chartsay s10: the desk's 2026 chart archive (600 charts: spec + CSV + English alt text).

Stdlib only, deterministic (seed 6006). Values are GENERATED (seeded random walks around plausible levels), not
real statistics; place names are only labels. Run from the asset folder:
    python3 -I gen/archive.py --out .
Writes samples/desk/archive2026/{index.csv,charts/,data/,alt/} and truth/archive.json (which charts carry a wrong claim).
"""
import argparse
import csv
import io
import json
import os
import random

MONTH_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
            "November", "December"]
PLACES = ["Wrexham", "Newport", "Swansea", "Cardiff", "Bangor", "Aberystwyth", "Carmarthen", "Merthyr Tydfil",
          "Bridgend", "Llanelli", "Rhyl", "Pontypridd", "Haverfordwest", "Brecon", "Caernarfon", "Barry", "Neath",
          "Cwmbran", "Mold", "Llandudno"]
TOPICS = [
    # title template, unit, kind (pct|count|mm), base, step, mark
    ("Claimant count rate, {p}", "%", "pct", 3.5, 0.25, "line"),
    ("Planning applications decided within eight weeks, {p}", "%", "pct", 82.0, 1.6, "line"),
    ("School attendance, {p}", "%", "pct", 91.0, 0.7, "line"),
    ("Fly-tipping incidents reported, {p}", "incidents", "count", 140, 18, "bar"),
    ("Rainfall at the {p} weather station", "mm", "mm", 95.0, 22.0, "bar"),
    ("Bus passenger journeys, {p} routes", "thousand journeys", "count", 410, 30, "line"),
    ("Ambulance arrivals waiting over an hour to hand over, {p} hospital", "patients", "count", 260, 40, "line"),
    ("Average weekly earnings growth, {p} travel-to-work area", "%", "pct", 4.2, 0.35, "line"),
]
N = 600
N_BAD = 37


def fmtv(kind, v):
    return f"{v:.1f}" if kind in ("pct", "mm") else str(int(v))


def say(kind, unit, v):
    s = fmtv(kind, v)
    return f"{s}%" if unit == "%" else f"{s} {unit}"


def series(rnd, kind, base, step, n):
    while True:
        v, out = base * rnd.uniform(0.85, 1.15), []
        for _ in range(n):
            v = max(0.5 if kind != "count" else 3, v + rnd.gauss(0, step))
            if kind == "pct":
                v = min(v, 99.0)
            out.append(round(v, 1) if kind != "count" else float(int(round(v))))
        if out.count(max(out)) == 1 and out.count(min(out)) == 1 and out[-1] != out[-2]:
            srt = sorted(set(out))
            if len(srt) > 3:
                return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    root = os.path.join(a.out, "samples", "desk", "archive2026")
    rnd = random.Random(6006)
    bad = set(rnd.sample(range(1, N + 1), N_BAD))
    kinds = ["peak_period", "latest_value", "direction", "lowest_not_lowest"]
    truth = {"charts": N, "flagged": {}, "clean": 0, "vague_unchecked": []}
    idx = io.StringIO()
    iw = csv.writer(idx, lineterminator="\n")
    iw.writerow(["chart_id", "title", "published", "reporter"])
    reporters = ["Ffion", "Rhodri", "Siân", "Owain", "Megan", "Dylan", "Nia", "Iwan"]
    for i in range(1, N + 1):
        cid = f"chart-2026-{i:04d}"
        title_t, unit, kind, base, step, mark = TOPICS[rnd.randrange(len(TOPICS))]
        place = PLACES[rnd.randrange(len(PLACES))]
        title = title_t.format(p=place)
        n = rnd.choice([12, 18, 24, 30, 36])
        start_y, start_m = rnd.choice([2022, 2023]), rnd.randrange(1, 13)
        periods = []
        y, m = start_y, start_m
        for _ in range(n):
            periods.append((y, m))
            m += 1
            if m == 13:
                m, y = 1, y + 1
        vals = series(rnd, kind, base, step, n)
        lab = lambda p: f"{MONTH_EN[p[1]-1]} {p[0]}"
        imax, imin = vals.index(max(vals)), vals.index(min(vals))
        latest, prev = vals[-1], vals[-2]
        claims = {
            "max": (vals[imax], periods[imax]), "min": (vals[imin], periods[imin]),
            "latest": (latest, periods[-1]), "dir": "rose" if latest > prev else "fell",
        }
        err = None
        if i in bad:
            err = kinds[sorted(bad).index(i) % len(kinds)]
            if err == "peak_period":
                j = rnd.choice([k for k in range(n) if k != imax])
                claims["max"] = (vals[imax], periods[j])
            elif err == "latest_value":
                d = 0.4 if kind != "count" else max(3.0, round(latest * 0.08))
                claims["latest"] = (round(latest + d, 1), periods[-1])
            elif err == "direction":
                claims["dir"] = "fell" if claims["dir"] == "rose" else "rose"
            else:
                second = sorted(vals)[1]
                j = vals.index(second)
                claims["min"] = (second, periods[j])
        chart_kind = "Line chart" if mark == "line" else "Bar chart"
        text = (f"{chart_kind} of {title[0].lower() + title[1:]}, monthly from {lab(periods[0])} to {lab(periods[-1])}. "
                f"It was highest at {say(kind, unit, claims['max'][0])} in {lab(claims['max'][1])} and lowest at "
                f"{say(kind, unit, claims['min'][0])} in {lab(claims['min'][1])}. In {lab(periods[-1])} it "
                f"{claims['dir']} to {say(kind, unit, claims['latest'][0])} from {say(kind, unit, prev)} in "
                f"{lab(periods[-2])}.")
        if rnd.random() < 0.08:
            text += " That is roughly in line with the Wales average."
            truth["vague_unchecked"].append(cid)
        field = "value"
        spec = {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "title": title,
            "data": {"url": f"../data/{cid}.csv"},
            "mark": mark if mark == "bar" else {"type": "line", "point": True},
            "encoding": {
                "x": {"field": "month", "type": "temporal", "timeUnit": "yearmonth", "title": "Month"},
                "y": {"field": field, "type": "quantitative", "title": unit if unit != "%" else "%"},
            },
            "usermeta": {"chart_id": cid, "unit": unit, "period": "month", "source": "desk compilation"},
        }
        os.makedirs(f"{root}/charts", exist_ok=True)
        os.makedirs(f"{root}/data", exist_ok=True)
        os.makedirs(f"{root}/alt", exist_ok=True)
        with open(f"{root}/charts/{cid}.vl.json", "w", encoding="utf-8", newline="") as f:
            f.write(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
        with open(f"{root}/data/{cid}.csv", "w", encoding="utf-8", newline="") as f:
            f.write("month,value\n" + "".join(f"{p[0]}-{p[1]:02d},{fmtv(kind, v)}\n" for p, v in zip(periods, vals)))
        with open(f"{root}/alt/{cid}.en.txt", "w", encoding="utf-8", newline="") as f:
            f.write(text + "\n")
        pub = f"2026-{rnd.randrange(1, 12):02d}-{rnd.randrange(1, 29):02d}"
        iw.writerow([cid, title, pub, reporters[rnd.randrange(len(reporters))]])
        if err:
            truth["flagged"][cid] = err
        else:
            truth["clean"] += 1
    with open(f"{root}/index.csv", "w", encoding="utf-8", newline="") as f:
        f.write(idx.getvalue())
    truth["flagged_count"] = len(truth["flagged"])
    truth["flagged_ids"] = sorted(truth["flagged"])
    os.makedirs(os.path.join(a.out, "truth"), exist_ok=True)
    with open(os.path.join(a.out, "truth", "archive.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(truth, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
