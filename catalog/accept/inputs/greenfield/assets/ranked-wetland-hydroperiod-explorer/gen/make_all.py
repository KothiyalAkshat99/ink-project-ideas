#!/usr/bin/env python3
"""hydroperiod asset generator (seeded, stdlib only). Run from the assets folder:
    python3 -I gen/make_all.py            # committed set (two seasons) + truth
    python3 -I gen/make_all.py --archive  # also the 8-year, 12-well archive for s9 (~80 MB, gitignored)
Writes Mateo's wetland/ folder: Solinst Levelogger-style CSV exports (header block, Date/Time/ms/LEVEL/TEMPERATURE)
for wells WL01-WL03 and the Barologger, survey offsets, thresholds, his method notes, manual tape readings, season
dates, and truth/ computed from the exported (rounded) numbers with the rules in notes/method.md."""
import json, math, os, random, sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "wetland")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 4117
KPA = 0.101972
FT = 0.3048
STEP = timedelta(minutes=15)
Q = 0.25  # hours per reading


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def header(serial, loc, unit, model):
    return ("Serial_number:\n%s\nProject ID:\nRestoration wetlands\nLocation:\n%s\nLEVEL\nUNIT: %s\nOffset: 0.000000 %s\n"
            "Altitude: 0.000000 %s\nDensity: 1.000 kg/L\nTEMPERATURE\nUNIT: Deg C\nInstrument: %s\nTime zone: UTC-08:00 (standard time, no DST)\n"
            "Date,Time,ms,LEVEL,TEMPERATURE\n" % (serial, loc, unit, unit, unit, model))


def baro_m(t, rng_state):
    # atmospheric pressure as metres of water (~10.1 m), synoptic waves + diurnal
    d = (t - datetime(2018, 1, 1)).total_seconds() / 86400
    return 10.15 + 0.09 * math.sin(d / 3.7) + 0.05 * math.sin(d / 9.3 + 1.1) + 0.006 * math.sin(2 * math.pi * (d % 1) - 1.0)


def events(year, rng):
    ev = []
    t = datetime(year, 4, 1)
    while t < datetime(year, 11, 1):
        t += timedelta(hours=rng.uniform(70, 260))
        ev.append((t, rng.uniform(0.02, 0.16) * (1.6 if t.month in (4, 5, 10) else 1.0)))
    return ev


def wse_fn(year, rng, base_off, resp):
    ev = events(year, rng)

    def f(t):
        doy = (t - datetime(year, 1, 1)).total_seconds() / 86400
        base = 101.0 + 0.55 * math.exp(-((doy - 95) / 75.0) ** 2) + 0.10 * math.exp(-((doy - 300) / 18.0) ** 2) + base_off
        s = 0.0
        for te, m in ev:
            dt = (t - te).total_seconds() / 86400
            if dt > 0:
                s += resp * m * (1 - math.exp(-dt / 0.3)) * math.exp(-dt / 4.0)
        summer = max(0.0, math.sin(math.pi * (doy - 90) / 214))
        diurnal = -0.009 * summer * math.sin(2 * math.pi * ((doy % 1) - 0.25))
        return base + s + diurnal
    return f


def write_logger(path, serial, loc, unit, model, rows):
    out = [header(serial, loc, unit, model)]
    for t, lv, tc in rows:
        out.append("%s,%s,0,%.4f,%.3f\n" % (t.strftime("%Y/%m/%d"), t.strftime("%H:%M:%S"), lv, tc))
    w(path, "".join(out))


def read_logger(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    unit = None
    i = 0
    while not lines[i].startswith("Date,Time"):
        if lines[i].startswith("UNIT:") and unit is None:
            unit = lines[i].split(":", 1)[1].strip()
        i += 1
    loc = lines[lines.index("Location:") + 1]
    d = {}
    for ln in lines[i + 1:]:
        c = ln.split(",")
        t = datetime.strptime(c[0] + " " + c[1], "%Y/%m/%d %H:%M:%S")
        d[t] = float(c[3])
    return loc, unit, d


def to_m(v, unit):
    return v * {"m": 1.0, "ft": FT, "kPa": KPA}[unit]


def baro_lookup(baro):
    """baro dict (m water) -> function t -> value or None (linear across gaps <= 6 h)"""
    ts = sorted(baro)

    def f(t):
        if t in baro:
            return baro[t]
        import bisect
        i = bisect.bisect_left(ts, t)
        if i == 0 or i == len(ts):
            return None
        a, b = ts[i - 1], ts[i]
        if (b - a) > timedelta(hours=6):
            return None
        x = (t - a) / (b - a)
        return baro[a] + x * (baro[b] - baro[a])
    return f


def grid(start, end):
    t = start
    while t <= end:
        yield t
        t += STEP


def main():
    archive = "--archive" in sys.argv
    rng = random.Random(SEED)
    truth = {}
    wells = {"WL01": {"toc": 102.184, "cable": 1.650, "serial": "2104417", "thr": 101.35},
             "WL02": {"toc": 102.007, "cable": 1.700, "serial": "2104418", "thr": 101.20},
             "WL03": {"toc": 101.861, "cable": 1.580, "serial": "2109921", "thr": 101.05}}
    w(os.path.join(S, "survey.csv"), "well,toc_elev_m,cable_m,surveyed,method\n" +
      "".join("%s,%.3f,%.3f,2024-10-08,RTK (Trimble R12i) on casing top; cable = casing top to sensor diaphragm\n" % (k, v["toc"], v["cable"]) for k, v in wells.items()))
    w(os.path.join(S, "thresholds.csv"), "cell,well,threshold_elev_m,survey,date\nA,WL01,101.35,RTK ground shots at the sedge edge,2024-10-08\n"
      "A,WL01,101.41,level loop from BM-3 by the county surveyor,2026-03-19\nB,WL02,101.20,RTK ground shots,2024-10-08\nC,WL03,101.05,RTK ground shots,2026-05-20\n")
    w(os.path.join(S, "seasons.csv"), "year,start,end,note\n2025,2025-04-01 00:00,2025-10-31 23:45,growing season (soil 5 C rule)\n2026,2026-04-01 00:00,2026-10-31 23:45,growing season (soil 5 C rule)\n")
    w(os.path.join(S, "notes", "method.md"), """\
# How I compute water levels and hydroperiod (Mateo, for the grant method note)

- Leveloggers record total pressure as LEVEL (metres or feet of water, see UNIT in the header). The Barologger
  records air pressure (kPa in our exports). 1 kPa = 0.101972 m of water; 1 ft = 0.3048 m.
- Water above the sensor = logger LEVEL (m) - barologger (m), matched on the same timestamp. If the Barologger has no
  reading at that time, interpolate linearly between its neighbours when they are at most 6 hours apart; otherwise
  the logger reading cannot be compensated and counts as missing.
- Sensor elevation = top of casing elevation - cable length (survey.csv). Water-surface elevation (WSE) = sensor
  elevation + water above the sensor.
- Wet = WSE at or above the threshold elevation. Each reading stands for the 15 minutes starting at its timestamp.
  An inundated interval is a run of consecutive wet 15-minute slots.
- Missing slots (no reading, or no compensation) are never filled with guesses: the lower estimate counts them dry,
  the upper estimate counts them wet. Report both.
- A basin with several cells: a slot is wet for the basin if any cell with a reading is wet (each cell against its
  own threshold). Lower estimate: cells without a reading count dry; upper: they count wet. Overlapping wet slots
  count once.
- Coverage = slots with a usable reading / slots in the period, in percent.
- Days inundated = wet hours / 24.
""")
    years = {2025: ["WL01", "WL02"], 2026: ["WL01", "WL02", "WL03"]}
    S_ = {}
    series = {}
    for year, wl in years.items():
        start, end = datetime(year, 4, 1), datetime(year, 10, 31, 23, 45)
        f1 = wse_fn(year, rng, 0.0, 1.0)
        f2 = wse_fn(year, rng, -0.12, 1.25)
        fs = {"WL01": f1, "WL02": f2, "WL03": lambda t, f2=f2: f2(t - timedelta(minutes=45)) - 0.135}
        # barologger, with a 4 h gap (interpolated) and a 30 h gap (not) in 2026, one 5 h gap in 2025
        bgaps = [(datetime(2026, 7, 14, 9, 0), datetime(2026, 7, 14, 12, 45)), (datetime(2026, 9, 2, 6, 0), datetime(2026, 9, 3, 11, 45))] if year == 2026 \
            else [(datetime(2025, 6, 18, 10, 0), datetime(2025, 6, 18, 14, 45))]
        brow = []
        for t in grid(start, end):
            if any(a <= t <= b for a, b in bgaps):
                continue
            brow.append((t, round(baro_m(t, None) / KPA + rng.gauss(0, 0.004), 3), 12 + 8 * math.sin((t.hour - 9) / 24 * 2 * math.pi)))
        write_logger(os.path.join(S, "loggers", str(year), "BARO_%d.csv" % year), "2087741", "BARO shed", "kPa", "Barologger 5 M1.5", brow)
        for well in wl:
            v = wells[well]
            sensor = v["toc"] - v["cable"]
            unit = "ft" if (well == "WL03") else "m"
            gaps = []
            if well == "WL02" and year == 2026:
                gaps = [(datetime(2026, 6, 3, 10, 0), datetime(2026, 6, 12, 14, 30))]
            if well == "WL01" and year == 2025:
                gaps = [(datetime(2025, 8, 9, 16, 0), datetime(2025, 8, 21, 11, 45))]
            if well == "WL01" and year == 2026:
                gaps = [(datetime(2026, 5, 12, 8, 30), datetime(2026, 5, 12, 10, 15))]   # pulled for recalibration
            st = datetime(2026, 5, 20, 13, 0) if well == "WL03" else start
            rows = []
            for t in grid(st, end):
                if any(a <= t <= b for a, b in gaps):
                    continue
                wse = fs[well](t) + rng.gauss(0, 0.002)
                drift = 0.0
                if well == "WL01" and year == 2026 and t > datetime(2026, 5, 12, 10, 15):
                    drift = -0.030 * min(1.0, (t - datetime(2026, 5, 12, 10, 30)).total_seconds() / (datetime(2026, 7, 1, 9, 15) - datetime(2026, 5, 12, 10, 30)).total_seconds())
                depth = wse - sensor + drift
                lv = depth + baro_m(t, None) + rng.gauss(0, 0.0015)
                rows.append((t, lv / (FT if unit == "ft" else 1.0), 9 + 6 * math.sin((t.timetuple().tm_yday - 100) / 365 * 2 * math.pi)))
            name = "%s_%d.csv" % (well, year)
            write_logger(os.path.join(S, "loggers", str(year), name), v["serial"], well, unit, "Levelogger 5 M5", rows)
    # manual tape readings for WL01 2026 (true WSE, tape to 3 mm)
    f1_2026 = None
    # recreate 2026 functions deterministically for the manual readings: use the logger series itself + drift removed
    # (manual = true WSE; computed from the file values minus the known drift plus tape error)
    # ---- processing from the files ----
    def load(year, well):
        loc, unit, d = read_logger(os.path.join(S, "loggers", str(year), "%s_%d.csv" % (well, year)))
        return loc, unit, {t: to_m(x, unit) for t, x in d.items()}
    baros = {}
    for year in years:
        _, unit, d = read_logger(os.path.join(S, "loggers", str(year), "BARO_%d.csv" % year))
        baros[year] = baro_lookup({t: to_m(x, unit) for t, x in d.items()})

    def wse_series(year, well, corr=None):
        _, _, d = load(year, well)
        sensor = wells[well]["toc"] - wells[well]["cable"]
        out = {}
        for t, lv in d.items():
            b = baros[year](t)
            if b is None:
                continue
            x = sensor + lv - b
            if corr:
                x += corr(t)
            out[t] = x
        return out
    W = {(y, wl): wse_series(y, wl) for y in years for wl in years[y]}
    # manual readings
    mr_times = [datetime(2026, 4, 1, 11, 0), datetime(2026, 5, 12, 10, 30), datetime(2026, 7, 1, 9, 15), datetime(2026, 8, 26, 14, 0), datetime(2026, 10, 28, 10, 45)]
    rec = datetime(2026, 5, 12, 10, 30)

    def true_drift(t):
        if t <= datetime(2026, 5, 12, 10, 15):
            return 0.0
        return -0.030 * min(1.0, (t - rec).total_seconds() / (datetime(2026, 7, 1, 9, 15) - rec).total_seconds())
    mrows = ["well,datetime,depth_to_water_from_toc_m,by,note"]
    manual = []
    for t in mr_times:
        logger_wse = W[(2026, "WL01")][t]
        true = logger_wse - true_drift(t) + rng.gauss(0, 0.0015)
        dtw = round(wells["WL01"]["toc"] - true, 3)
        manual.append((t, wells["WL01"]["toc"] - dtw))
        mrows.append("WL01,%s,%.3f,%s,%s" % (t.strftime("%Y-%m-%d %H:%M"), dtw, "MR" if t.month != 5 else "JS",
                                               "logger recalibrated and redeployed 10:15" if t.month == 5 else ""))
    w(os.path.join(S, "manual_readings.csv"), "\n".join(mrows) + "\n")
    w(os.path.join(S, "notes", "drift_rule.txt"), """\
WL01 was pulled on 2026-05-12, recalibrated and put back at 10:15. Rule agreed with the hydrologist: after the
recalibration, correct the logger by the difference (manual WSE - logger WSE) at each tape reading, linearly
between consecutive readings, and hold the last difference after the last reading. Nothing before the reading at
10:30 on 2026-05-12 changes.
""")
    diffs = [(t, m - W[(2026, "WL01")][t]) for t, m in manual if t >= rec]

    def corr(t):
        if t < diffs[0][0]:
            return 0.0
        for (a, da), (b, db) in zip(diffs, diffs[1:]):
            if a <= t <= b:
                return da + (db - da) * (t - a).total_seconds() / (b - a).total_seconds()
        return diffs[-1][1]

    def slots(year):
        return list(grid(datetime(year, 4, 1), datetime(year, 10, 31, 23, 45)))

    def intervals(series, thr, period, rule):
        """rule: 'lower'/'upper' -> list of (start, end_exclusive) and wet slot count"""
        out, cur, n = [], None, 0
        for t in period:
            v = series.get(t)
            wet = (v is not None and v >= thr) or (v is None and rule == "upper")
            if wet:
                n += 1
                if cur is None:
                    cur = t
            elif cur is not None:
                out.append((cur, t)); cur = None
        if cur is not None:
            out.append((cur, period[-1] + STEP))
        return out, n
    P26, P25 = slots(2026), slots(2025)
    fmt = lambda t: t.strftime("%Y-%m-%d %H:%M")
    iv, n = intervals(W[(2026, "WL01")], 101.35, P26, "lower")
    ivu, nu = intervals(W[(2026, "WL01")], 101.35, P26, "upper")
    wk0 = datetime(2026, 5, 18)
    while True:
        wk = list(grid(wk0, wk0 + timedelta(days=6, hours=23, minutes=45)))
        ivw, nwk = intervals(W[(2026, "WL01")], 101.35, wk, "lower")
        if 20 <= nwk * Q <= 140 and len(ivw) >= 3 and all(t in W[(2026, "WL01")] for t in wk):
            break
        wk0 += timedelta(days=7)
    longest = max(iv, key=lambda x: x[1] - x[0])
    truth["s1"] = {"WL01_wse_20260601_1200": round(W[(2026, "WL01")][datetime(2026, 6, 1, 12)], 4),
                   "WL03_wse_20260601_1200": round(W[(2026, "WL03")][datetime(2026, 6, 1, 12)], 4),
                   "WL02_wse_20260714_1030": round(W[(2026, "WL02")][datetime(2026, 7, 14, 10, 30)], 4),
                   "WL01_missing_20260902": sum(1 for t in grid(datetime(2026, 9, 2), datetime(2026, 9, 3, 23, 45)) if t not in W[(2026, "WL01")])}
    truth["s2"] = {"intervals": len(iv), "hours_lower": n * Q, "hours_upper": nu * Q, "week_start": wk0.strftime("%Y-%m-%d"), "week_hours": nwk * Q, "week_intervals": len(ivw),
                   "longest_start": fmt(longest[0]), "longest_hours": (longest[1] - longest[0]).total_seconds() / 3600}
    l2, n2l = intervals(W[(2026, "WL02")], 101.20, P26, "lower")
    u2, n2u = intervals(W[(2026, "WL02")], 101.20, P26, "upper")
    truth["s3"] = {"WL02_lower_h": n2l * Q, "WL02_upper_h": n2u * Q, "WL02_intervals_lower": len(l2), "WL02_intervals_upper": len(u2),
                   "WL02_missing_slots": sum(1 for t in P26 if t not in W[(2026, "WL02")])}
    _, a_lo = intervals(W[(2026, "WL01")], 101.41, P26, "lower")
    _, a_hi = intervals(W[(2026, "WL01")], 101.35, P26, "upper")
    _, b_lo = intervals(W[(2026, "WL01")], 101.41, P26, "upper")
    truth["s4"] = {"min_h": a_lo * Q, "max_h": a_hi * Q, "thr141_lower_h": a_lo * Q, "thr141_upper_h": b_lo * Q, "thr135_lower_h": n * Q, "thr135_upper_h": nu * Q}
    # s5 basin WL02 + WL03
    def basin(rule):
        k = 0
        for t in P26:
            wet = False
            for well, thr in (("WL02", 101.20), ("WL03", 101.05)):
                v = W[(2026, well)].get(t)
                if (v is not None and v >= thr) or (v is None and rule == "upper"):
                    wet = True
            k += wet
        return k
    _, n3l = intervals(W[(2026, "WL03")], 101.05, P26, "lower")
    truth["s5"] = {"basin_lower_h": basin("lower") * Q, "basin_upper_h": basin("upper") * Q, "naive_sum_lower_h": (n2l + n3l) * Q, "WL03_lower_h": n3l * Q}
    # s6 drift-corrected WL01
    Wc = wse_series(2026, "WL01", corr)
    ivc, nc_ = intervals(Wc, 101.35, P26, "lower")
    before = [x for x in iv if x[1] <= rec]
    beforec = [x for x in ivc if x[1] <= rec]
    truth["s6"] = {"hours_lower": nc_ * Q, "intervals": len(ivc), "unchanged_before": before == beforec, "intervals_before": len(before),
                   "corr_at_20260801": round(corr(datetime(2026, 8, 1)), 4), "diff_0701": round(diffs[1][1], 4)}
    # s7 seasons (2026 WL01 drift-corrected)
    W7 = dict(W); W7[(2026, "WL01")] = Wc
    s7 = {}
    for y, P in ((2025, P25), (2026, P26)):
        for well, thr in (("WL01", 101.35), ("WL02", 101.20)):
            _, lo = intervals(W7[(y, well)], thr, P, "lower")
            _, up = intervals(W7[(y, well)], thr, P, "upper")
            cov = sum(1 for t in P if t in W7[(y, well)]) / len(P) * 100
            s7["%s_%d" % (well, y)] = {"days_lower": round(lo * Q / 24, 3), "days_upper": round(up * Q / 24, 3), "coverage_pct": round(cov, 2)}
    truth["s7"] = s7
    os.makedirs(T, exist_ok=True)
    # s9 archive
    if archive:
        AR = os.path.join(ROOT, "samples", "wetland", "archive")
        arng = random.Random(SEED + 9)
        tot = {}
        days = {}
        for year in range(2018, 2026):
            start, end = datetime(year, 4, 1), datetime(year, 10, 31, 23, 45)
            brow = [(t, round(baro_m(t, None) / KPA + arng.gauss(0, 0.004), 3), 10.0) for t in grid(start, end)]
            write_logger(os.path.join(AR, str(year), "BARO_%d.csv" % year), "2087741", "BARO shed", "kPa", "Barologger 5 M1.5", brow)
            bl = {t: round(x * KPA, 9) for t, x, _ in brow}
            for k in range(1, 13):
                well = "W%02d" % k
                toc, cable = 101.6 + 0.05 * k, 1.5 + 0.02 * k
                thr = round(101.33 - 0.05 * (k % 4) + 0.03 * k, 2)
                f = wse_fn(year, arng, -0.05 * (k % 4) + 0.03 * k, 0.8 + 0.05 * k)
                rows = []
                for t in grid(start, end):
                    lv = f(t) + arng.gauss(0, 0.002) - (toc - cable) + baro_m(t, None)
                    rows.append((t, lv, 10.0))
                write_logger(os.path.join(AR, str(year), "%s_%d.csv" % (well, year)), "30%05d" % k, well, "m", "Levelogger 5 M5", rows)
                # truth from rounded values
                sensor = toc - cable
                for t, lv, _ in rows:
                    wse = sensor + round(lv, 4) - round(bl[t] / KPA, 3) * KPA
                    if wse >= thr:
                        dk = (well, t.strftime("%Y-%m-%d"))
                        days[dk] = days.get(dk, 0) + 1
                        tot[(well, year)] = tot.get((well, year), 0) + 1
        w(os.path.join(AR, "wells.csv"), "well,toc_elev_m,cable_m,threshold_elev_m\n" + "".join("W%02d,%.3f,%.3f,%.2f\n" % (k, 101.6 + 0.05 * k, 1.5 + 0.02 * k, round(101.33 - 0.05 * (k % 4) + 0.03 * k, 2)) for k in range(1, 13)))
        part = lambda wl, yr: sorted(d for (x, d) in days if x == wl and d.startswith(str(yr)) and 16 <= days[(x, d)] <= 80)[0]
        dA, dB = part("W03", 2019), part("W08", 2023)
        truth["s9"] = {"total_wet_hours": sum(tot.values()) * Q, "W05_2021_hours": tot.get(("W05", 2021), 0) * Q, "W12_2024_hours": tot.get(("W12", 2024), 0) * Q,
                       "W03_day": dA, "W03_day_hours": days[("W03", dA)] * Q, "W08_day": dB, "W08_day_hours": days[("W08", dB)] * Q,
                       "wet_days_W01_2018": sum(1 for (wl, d) in days if wl == "W01" and d.startswith("2018"))}
    else:
        old = json.load(open(os.path.join(T, "truth.json"))) if os.path.exists(os.path.join(T, "truth.json")) else {}
        if "s9" in old:
            truth["s9"] = old["s9"]
    json.dump(truth, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)
    json.dump(truth, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    # check inputs: a logger export whose Location is not a surveyed well
    src = open(os.path.join(S, "loggers", "2026", "WL02_2026.csv")).read().replace("Location:\nWL02", "Location:\nWL07", 1)
    w(os.path.join(CI, "loggers_2026_bad", "WL07_2026.csv"), src)


if __name__ == "__main__":
    main()
