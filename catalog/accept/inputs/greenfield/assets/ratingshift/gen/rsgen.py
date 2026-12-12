#!/usr/bin/env python3
"""ratingshift asset generator (stdlib only, deterministic).

Writes Renata's own-station files (Coyote Gulch CG-07: ratings 3 and 4, stage, measurements, shifts, Campbell TOA5
logger downloads, field visits, the exchange format sheet, review notes), the shift files for the three USGS
reference gauges, check-only inputs, and every truth file. The USGS downloads in samples/ratings and samples/usgs are
real (public domain) and are NOT made here; this script only reads them.

  python3 -I gen/rsgen.py                 # samples (own work), check_inputs, truth  (~40 s)
  python3 -I gen/rsgen.py --bulk          # + the s9 network (45 stations x 6 years, ~210 MB, gitignored) (~6 min)
"""
import csv
import io
import json
import math
import os
import random
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rsref import Rating, Shift, Station, read_shifts, read_usgs_csv, pub_q, iso, parse_dt, UTC  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(HERE, "samples")
T = os.path.join(HERE, "truth")
C = os.path.join(HERE, "check_inputs")
MST = timezone(timedelta(hours=-7))
SITES = ["03341500", "01589000", "06652000"]


def w(path, text, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode, encoding="utf-8", newline="") as f:
        f.write(text)


def csvtext(header, rows):
    b = io.StringIO()
    wr = csv.writer(b, lineterminator="\n")
    wr.writerow(header)
    wr.writerows(rows)
    return b.getvalue()


def f4(x):
    return "" if x is None else f"{x:.4f}"


# ---------------------------------------------------------------- own-station ratings (RDB, predecessor's layout)
def rdb(station, rid, begin_mst, offsets, breaks, pts, remark):
    hdr = [
        "# //FILE TYPE=\"NWIS RATING\" ",
        "# //WRITTEN BY rtgout.f (station records program), units ft and ft^3/s",
        f"# //STATION AGENCY=\"WRC  \" NUMBER=\"{station}          \" TIME_ZONE=\"MST\" DST_FLAG=N",
        f"# //STATION NAME=\"COYOTE GULCH BELOW LONE PINE DITCH HEADGATE\"",
        "# //LABEL=\"Discharge ft^3/s\"",
        "# //PARAMETER CODE=\"00060\"",
        f"# //RATING ID=\"{rid}\" TYPE=\"STGQ\" NAME=\"stage-discharge\" AGING=Working",
        f"# //RATING REMARKS=\"{remark}\"",
        "# //RATING EXPANSION=\"logarithmic\"",
    ]
    if breaks:
        hdr.append("# //RATING " + " ".join(f"BREAKPOINT{i+1}={b:.6E}" for i, b in enumerate(breaks)))
    hdr.append("# //RATING " + " ".join(f"OFFSET{i+1}={o:.6E}" for i, o in enumerate(offsets)))
    hdr += ["# //RATING_INDEP ROUNDING=\"????\" PARAMETER=\"Gage height (ft)\"",
            "# //RATING_DEP ROUNDING=\"????\" PARAMETER=\"Discharge (ft^3/s)\"",
            f"# //RATING_DATETIME BEGIN={begin_mst} BZONE=-07:00 END=-------------- EZONE=--- AGING=None",
            "INDEP\tDEP\tSTOR", "16N\t16N\t1S"]
    body = [f"{h:.7E}\t{q:.7E}\t*" for h, q in pts]
    return "\n".join(hdr + body) + "\n"


def sig3(x):
    d = 3 - int(math.floor(math.log10(abs(x)))) - 1
    return round(x, d)


def r3_points():
    out = []
    qbp = 14.0 * (1.60 - 0.35) ** 2.3
    for h in [0.62, 0.70, 0.80, 0.95, 1.10, 1.30, 1.60, 2.00, 2.50, 3.00, 4.00, 5.00, 6.00]:
        q = 14.0 * (h - 0.35) ** 2.3 if h < 1.60 else qbp * ((h - 0.55) / (1.60 - 0.55)) ** 1.65
        out.append((h, sig3(q)))
    return out


def r4_points():
    return [(h, sig3(16.5 * (h - 0.28) ** 2.15)) for h in [0.50, 0.60, 0.70, 0.85, 1.00, 1.25, 1.60, 2.00, 2.50,
                                                            3.00, 4.00, 5.00, 6.00]]


R3_TEXT = rdb("CG-07", "3.0", "20240402100000", [0.35, 0.55], [1.60], r3_points(),
              "Rating 3 after the 2024 control rebuild (riprap sill).")
R4_TEXT = rdb("CG-07", "4.0", "20260614090000", [0.28], [], r4_points(),
              "Rating 4: June 12-13 2026 flood scoured the sill; new low-water control.")

CG_SHIFTS = """# CG-07 shift file (Renata).  station rating effective kind stage:shift ... note
# times are MST (-07:00) as written in the field book
CG-07  3.0  2026-04-08T10:40-07:00  prorate  0.80:-0.03 1.60:-0.01              meas 08 Apr, algae on sill
CG-07  3.0  2026-05-27T09:50-07:00  prorate  0.80:-0.05 1.60:-0.02 3.00:0.00   meas 27 May, gravel on sill
CG-07  3.0  2026-06-10T14:20-07:00  prorate  0.80:-0.06 1.60:-0.03 3.00:0.00   meas 10 Jun, before the flood
CG-07  4.0  2026-06-19T10:05-07:00  prorate  0.70:0.04 2.00:0.00               first meas on rating 4
CG-07  4.0  2026-08-12T08:45-07:00  hold     0.70:0.06 2.00:0.01               meas 12 Aug, held to Sep (diversion dam boards)
CG-07  4.0  2026-09-09T10:10-07:00  prorate  0.70:0.05 2.00:0.01               meas 09 Sep
"""
CG_SHIFTS_FALL = """CG-07  4.0  2026-10-06T11:00-07:00  prorate  0.70:0.03 2.00:0.00               meas 06 Oct
CG-07  4.0  2026-10-28T10:40-07:00  prorate  0.70:0.03 2.00:0.00               meas 28 Oct
CG-07  4.0  2026-11-19T12:15-07:00  prorate  0.70:0.01                         meas 19 Nov, leaves cleared
"""

# measurements: (date, time MST, party, instrument, gh_mean, rated, control, remarks); Q made from rating+shift+noise
CG_MEAS = [
    ("2026-04-08", "10:40", "RH", "FlowTracker2", 0.92, "Good", "Clear", "algae on sill"),
    ("2026-05-06", "11:15", "RH/JT", "FlowTracker2", 1.58, "Good", "Clear", ""),
    ("2026-05-27", "09:50", "JT", "FlowTracker2", 2.21, "Fair", "Debris - Light", "gravel on sill"),
    ("2026-06-10", "14:20", "RH", "RiverSurveyor M9", 2.64, "Fair", "Clear", "high water, M9 from footbridge"),
    ("2026-06-19", "10:05", "RH/JT", "RiverSurveyor M9", 1.96, "Fair", "Clear", "after flood; sill gone"),
    ("2026-07-15", "09:30", "JT", "FlowTracker2", 1.12, "Good", "Clear", ""),
    ("2026-08-12", "08:45", "RH", "FlowTracker2", 0.81, "Good", "Clear", "ditch boards in"),
    ("2026-09-09", "10:10", "JT", "FlowTracker2", 0.78, "Good", "Clear", ""),
    ("2026-10-06", "11:00", "RH", "FlowTracker2", 0.83, "Good", "Clear", ""),
    ("2026-10-28", "10:40", "RH/JT", "FlowTracker2", 0.88, "Fair", "Debris - Light", "leaves; battery swap at logger"),
    ("2026-11-19", "12:15", "JT", "FlowTracker2", 0.86, "Good", "Clear", "leaves cleared"),
]
MEAS_NOISE = {}


def cg_station(fall=False, revised=False):
    sh = read_shifts_text(CG_SHIFTS + (CG_SHIFTS_FALL if fall else ""))
    if revised:
        for s in sh:
            if s.eff == parse_dt("2026-10-28T10:40-07:00"):
                s.pts = [(0.70, 0.02), (2.00, 0.00)]
    return Station([Rating(text=R3_TEXT), Rating(text=R4_TEXT)], sh)


def read_shifts_text(text):
    p = os.path.join(HERE, ".tmp_shifts.txt")
    w(p, text)
    try:
        return read_shifts(p)
    finally:
        os.remove(p)


def meas_rows(rng):
    st = cg_station(fall=True)
    rows = []
    for d, tm, party, inst, gh, rated, ctrl, rem in CG_MEAS:
        t = parse_dt(f"{d}T{tm}-07:00")
        q, _ = st.q(gh, t)
        q *= 1 + MEAS_NOISE.get(d, rng.uniform(-0.025, 0.025))
        ghs = gh + rng.choice([-0.01, 0.0, 0.01])
        rows.append([d, tm, party, inst, f"{ghs:.2f}", f"{2*gh-ghs:.2f}", f"{gh:.2f}", pub_q(q), rated, ctrl, rem])
    return rows


# ---------------------------------------------------------------- CG-07 stage (Apr-Sep 2026, processed CSV)
def cg_stage_summer(rng):
    t0 = datetime(2026, 4, 1, tzinfo=MST)
    out = []
    n = 183 * 96
    for i in range(n):
        t = t0 + timedelta(minutes=15 * i)
        day = i / 96.0
        melt = 1.35 * math.exp(-((day - 62) / 22.0) ** 2)            # snowmelt peak ~2 Jun
        flood = 0.0
        hrs = (t - datetime(2026, 6, 12, 18, 0, tzinfo=MST)).total_seconds() / 3600
        if 0 <= hrs:
            flood = 1.9 * (hrs / 10) * math.exp(1 - hrs / 10) if hrs < 120 else 0.0
        diurnal = 0.07 * math.sin(2 * math.pi * ((t.hour + t.minute / 60) - 14) / 24) * (melt / 1.35 + 0.15)
        irrigation = -0.12 if (t.month in (7, 8, 9) and 6 <= t.hour < 18) else 0.0
        h = 0.84 + melt + flood + diurnal + irrigation + rng.gauss(0, 0.004)
        if t.month >= 7:
            h -= 0.05 * (day - 91) / 92
        gap = datetime(2026, 7, 21, 10, 0, tzinfo=MST) <= t < datetime(2026, 7, 21, 14, 0, tzinfo=MST)
        out.append((t, None if gap else round(h, 2)))
    return out


# ---------------------------------------------------------------- CG-07 TOA5 (Oct-Nov 2026) + visits
SENSOR_OFFSET = 0.62
VISITS = [("2026-09-09", "10:05", 0.80, 0.80), ("2026-10-06", "10:55", 0.83, 0.83),
          ("2026-10-28", "10:35", 0.89, 0.87), ("2026-11-19", "12:10", 0.86, 0.82)]


def corr_at(t):
    v = [(parse_dt(f"{d}T{tm}-07:00"), staff - lg) for d, tm, staff, lg in VISITS]
    if t <= v[0][0]:
        return v[0][1]
    for (ta, ca), (tb, cb) in zip(v, v[1:]):
        if ta <= t <= tb:
            return ca + (cb - ca) * (t - ta).total_seconds() / (tb - ta).total_seconds()
    return v[-1][1]


def toa5(rng):
    t0 = datetime(2026, 10, 1, tzinfo=MST)
    rows, gh_true = [], {}
    swap_a = datetime(2026, 10, 28, 10, 15, tzinfo=MST)
    swap_b = datetime(2026, 10, 28, 11, 45, tzinfo=MST)
    nan_at = {datetime(2026, 10, 14, 3, 30, tzinfo=MST), datetime(2026, 10, 14, 3, 45, tzinfo=MST),
              datetime(2026, 11, 24, 6, 15, tzinfo=MST), datetime(2026, 11, 24, 6, 30, tzinfo=MST)}
    nan_at |= {datetime(2026, 11, 9, 20, 0, tzinfo=MST) + timedelta(minutes=15 * k) for k in range(16)}
    rec = 10233
    for i in range(61 * 96):
        t = t0 + timedelta(minutes=15 * i)
        if swap_a <= t < swap_b:
            continue
        day = i / 96
        storm = 0.35 * math.exp(-((day - 17.3) / 0.9) ** 2) + 0.22 * math.exp(-((day - 44.6) / 1.2) ** 2)
        gh = 0.86 + 0.03 * math.sin(day / 9) + storm - 0.0006 * day + rng.gauss(0, 0.003)
        logger_gh = gh - corr_at(t)        # the logger drifts low; staff gage is the truth
        depth = logger_gh - SENSOR_OFFSET
        batt = 12.4 + 0.3 * math.cos(2 * math.pi * (t.hour - 13) / 24) - (0.004 * day if t < swap_a else 0.0) \
            + (0.6 if t >= swap_b else 0.0)
        temp = 6 + 7 * math.sin(2 * math.pi * (t.hour - 9) / 24) - 0.12 * day + rng.gauss(0, 0.3)
        dv = "NAN" if t in nan_at else f"{depth:.3f}"
        rows.append((t, rec, f"{batt:.2f}", f"{temp:.2f}", dv))
        rec += 1
    return rows


def toa5_text(rows):
    head = ('"TOA5","CG07","CR1000X","4821","CR1000X.Std.06.02","CPU:CG07_stage_v3.CR1X","51217","Stage15"\n'
            '"TIMESTAMP","RECORD","BattV_Min","PTemp_C","Depth_ft"\n'
            '"TS","RN","Volts","Deg C","ft"\n'
            '"","","Min","Smp","Avg"\n')
    body = "".join(f'"{t.strftime("%Y-%m-%d %H:%M:%S")}",{rec},{b},{tp},{d if d == "NAN" else d}\n'
                   .replace(',NAN\n', ',"NAN"\n') for t, rec, b, tp, d in rows)
    return head + body


def gh_from_toa5(rows):
    out = []
    for t, rec, b, tp, d in rows:
        if d == "NAN":
            out.append((t, None))
        else:
            out.append((t, float(d) + SENSOR_OFFSET + corr_at(t)))
    return out


EXCHANGE_SHEET = """STATE ENGINEER'S OFFICE - DIVISION 1 HYDROGRAPHIC RECORDS
Exchange file for contract-operated streamflow stations (revision of 2025-03)

One file per station and period, plain text, comma separated, UTF-8, LF line ends.
File name: <STATION>_<FIRST DATE>_<LAST DATE>.csv   e.g. CG-07_2026-10-01_2026-11-30.csv

Line 1 (header, exactly):  STATION,DATE,DISCHARGE_CFS,QUALITY,N_VALUES
Then one line per calendar day of the period, oldest first, no gaps in dates.

STATION        your station id as registered with us (CG-07)
DATE           YYYY-MM-DD, the day in Mountain STANDARD time (00:00-23:45 MST, no daylight time)
DISCHARGE_CFS  mean of the day's 15-minute discharges, rounded to three significant figures and never more
               than two decimals; leave empty when the day is missing (see QUALITY)
QUALITY        A = every value of the day lies in an approved period
               P = provisional (anything else)
               M = missing: fewer than 87 of the 96 fifteen-minute values could be computed
N_VALUES       how many 15-minute discharges went into the mean (0-96)

Do not send partial days at the ends of a period. Questions: the Division 1 lead hydrographer.
"""

SEO_NOTE = """From: Division 1 lead hydrographer (State Engineer's Office)
Subject: your check of the three USGS reference gauges, Sep-Nov

Renata,

thanks for the comparison files. Two things before we accept anything computed by the new program:

1. Your discharges are printed with 9 or 10 digits. Published flows follow the USGS rule: three significant
   figures, never more than two decimals (0.42, 5.68, 56.8, 568, 5680, 56800). Stage two decimals. Keep full
   precision inside the program if you like, but anything that leaves it (series, comparison, exchange files) must
   be rounded that way, half away from zero. With that rule your Wabash numbers should be identical to the USGS
   published values from 6 October on - that is the test we will run.

2. You now pull the USGS data every two weeks and the windows overlap (your 20 Nov download repeats 20-24 Nov).
   Make sure an overlap never gives two values for one time stamp, and that the newer download wins if a value
   was revised.

Regards
"""

AUDIT_NOTE = """WATER COMMISSIONER - DISTRICT 4
Review of 2026 contract streamflow records (preliminary), 2026-11-30

Finding 3 (records computation). The shift file used for the reference-gauge test runs contains shifts that the
computation program created by itself from single measurements: USGS-01589000 on 2026-01-08, 2026-07-16 and
2026-09-02 (two of them rated Poor, heavy debris on the control) and USGS-03341500 on 2026-05-28 (+0.53 ft from one
Fair high-water measurement, against a rating that otherwise fits). Under the decree's records procedure every
shift used for an approved record must be entered and initialled by the responsible hydrographer, with the reason.
Shifts made by a program without review are not acceptable, even as a starting point.

Requested: remove the automatic shift option from the program; existing automatic shifts must not count until a
hydrographer has reviewed and signed them; keep showing the shift a measurement suggests so the hydrographer can
decide.
"""

REVISION = """2026-11-18  Renata
Re-checked the 28 Oct measurement notes (leaves on the control, battery swap at the logger the same morning).
The +0.03 at 0.70 ft for the 28 Oct shift was too much: it should be +0.02 at 0.70 ft, 0.00 at 2.00 ft.
Please keep the old value visible in the history - the commissioner asks what changed and when.
"""


# ---------------------------------------------------------------- reference-gauge shift file (s3) + auto shifts
REF_SHIFTS = """# Shift file for the three USGS reference gauges (Renata). Shifts back-computed from the USGS published flows
# and the USGS field measurements, so my program can be held against the published record. My file, not USGS's.
# station          rating  effective (UTC)      kind     stage:shift points (ft)               note
USGS-01589000      29.0    2026-09-15T00:00Z    hold     1.50:-0.17 2.00:-0.16 3.60:-0.02      debris on control (meas 02 Sep)
USGS-01589000      29.0    2026-09-24T12:00Z    hold     1.50:-0.22 2.00:-0.20 3.60:-0.02      more debris after 22 Sep rise
USGS-01589000      29.0    2026-10-05T12:00Z    hold     1.50:-0.24 2.00:-0.22 3.60:-0.02
USGS-01589000      29.0    2026-10-14T12:00Z    prorate  1.50:-0.10 2.00:-0.09 3.60:-0.02      12 Oct storm moved debris; refilling
USGS-01589000      29.0    2026-10-27T15:55Z    hold     1.50:-0.16 2.00:-0.15 3.60:-0.02      meas 27 Oct (Poor, heavy debris)
USGS-01589000      29.0    2026-10-28T00:00Z    prorate  1.50:-0.13 2.00:-0.12 3.60:-0.02      partly cleared 27 Oct
USGS-01589000      29.0    2026-11-22T00:00Z    hold     1.50:-0.19 2.00:-0.18 3.60:-0.02
USGS-01589000      29.0    2026-11-26T18:00Z    hold     1.90:-0.08 2.90:-0.04                 27 Nov storm flushed the control
USGS-01589000      29.0    2026-12-09T16:55Z    hold     1.50:-0.07                            meas 09 Dec
USGS-06652000      20.0    2026-06-04T21:20Z    prorate  3.20:-0.11 4.00:-0.03 5.00:0.00       meas 04 Jun
USGS-06652000      20.0    2026-09-15T00:00Z    hold     3.20:-0.06 4.00:-0.02 5.00:0.00       start of my test window
USGS-06652000      20.0    2026-10-05T20:15Z    hold     3.20:-0.06 4.00:-0.02 5.00:0.00       meas 05 Oct
USGS-06652000      20.0    2026-12-10T21:40Z    hold     3.20:-0.06                            meas 10 Dec
"""


def usgs_meas(site):
    d = json.load(open(os.path.join(S, "usgs", f"USGS-{site}_field-measurements.json"), encoding="utf-8"))
    gh = {}
    q = []
    for f in d["features"]:
        p = f["properties"]
        if p["parameter_code"] == "00065" and p["reading_type"] == "MeanGageHeight":
            gh[(p["field_visit_id"], p["time"])] = float(p["value"])
        elif p["parameter_code"] == "00060" and p["reading_type"] == "Discharge":
            q.append(p)
    out = []
    for p in q:
        g = gh.get((p["field_visit_id"], p["time"]))
        if g is None:
            continue
        out.append((parse_dt(p["time"]), g, float(p["value"]), p["measurement_rated"] or "Unspecified",
                    p["control_condition"] or ""))
    out.sort(key=lambda x: x[0])
    return out


BANDS = {"Excellent": 2.0, "Good": 5.0, "Fair": 8.0, "Poor": 8.0}


def meas_table(rating_list, meas, shifts_station=None):
    """rows: time_utc, gage_height_ft, measured_cfs, rated_cfs, pct_diff, measured_shift_ft, rated, status"""
    st = Station(rating_list, [])
    rows = []
    for t, gh, qm, rated, ctrl in meas:
        r = st.rating_at(t)
        if r is None:
            rows.append([iso(t), f"{gh:.2f}", repr(qm) if qm != int(qm) else str(int(qm)), "", "", "", rated,
                         "no rating"])
            continue
        qr = r.q(gh)
        hs = r.h_for(qm)
        pct = None if qr is None else (qm - qr) / qr * 100
        shift = None if hs is None else hs - gh
        band = BANDS.get(rated, 8.0)
        status = "out of rating" if qr is None else ("outside band" if abs(pct) > band else "ok")
        rows.append([iso(t), f"{gh:.2f}", fmtq(qm), f4(qr), "" if pct is None else f"{pct:.2f}",
                     "" if shift is None else f"{shift:.3f}", rated, status])
    return rows


def fmtq(x):
    return str(int(x)) if x == int(x) else repr(x)


def auto_shifts(site, rating, meas_rows_, hand, since):
    """s3 auto-shift: every measurement outside its band on or after `since` with no hand shift within 1 h."""
    out = []
    for row in meas_rows_:
        t = parse_dt(row[0])
        if row[7] != "outside band" or t < since or row[5] == "":
            continue
        if any(abs((s.eff - t).total_seconds()) <= 3600 for s in hand):
            continue
        out.append((t, round(float(row[5]), 2)))
    return out


def series(st, stages, rounding=False):
    rows = []
    for t in sorted(stages):
        h = stages[t]
        q, flag = st.q(h, t) if h is not None else (None, "missing")
        if rounding:
            rows.append([iso(t), "" if h is None else f"{h:.2f}", pub_q(q), flag])
        else:
            rows.append([iso(t), "" if h is None else f"{h:.2f}", f4(q), flag])
    return rows


def compare(st, stages, pub, rounding=False):
    n = within = same = 0
    worst, wt = 0.0, None
    for t in sorted(stages):
        h = stages[t]
        if h is None or t not in pub or pub[t] is None:
            continue
        q, _ = st.q(h, t)
        if q is None:
            continue
        n += 1
        qq = float(pub_q(q)) if rounding else q
        d = (qq - pub[t]) / pub[t] * 100
        within += abs(d) <= 0.5
        same += float(pub_q(q)) == pub[t]
        if abs(d) > abs(worst):
            worst, wt = d, t
    return {"n_compared": n, "n_within_0_5_pct": within, "n_identical_published": same,
            "max_abs_pct": round(abs(worst), 3), "max_pct_signed": round(worst, 3), "max_time_utc": iso(wt) if wt else ""}


# ---------------------------------------------------------------- bulk network (s9)
def bulk(outdir):
    rng = random.Random(4646)
    names = ["Coyote Gulch", "Buckhorn Creek", "Lone Pine Ditch", "Redstone Creek", "Dry Creek", "Fish Creek",
             "Miller Lateral", "Spring Gulch", "Box Elder Creek", "Sheep Creek", "Rabbit Creek", "Elk Creek",
             "Little Thompson Feeder", "Bear Gulch", "Cottonwood Draw"]
    t0 = datetime(2020, 1, 1, tzinfo=MST)
    n = (datetime(2026, 1, 1, tzinfo=MST) - t0).days * 96
    summary = []
    stations = {}
    for k in range(45):
        sid = f"N-{k+1:02d}"
        e = round(rng.uniform(0.15, 0.45), 2)
        c = rng.uniform(8, 60)
        b = rng.uniform(1.7, 2.6)
        pts = []
        for hh in [e + 0.15, e + 0.25, e + 0.4, e + 0.6, e + 0.9, e + 1.3, e + 1.9, e + 2.6, e + 3.6, e + 5.0]:
            pts.append((round(hh, 2), sig3(c * (round(hh, 2) - e) ** b)))
        rt = rdb(sid, "1.0", "20190401000000", [e], [], pts, f"{names[k % 15]} network rating")
        rt = rt.replace("COYOTE GULCH BELOW LONE PINE DITCH HEADGATE", f"{names[k % 15].upper()} SITE {k+1}")
        w(os.path.join(outdir, sid, f"{sid}.r1.rdb"), rt)
        lo, hi = pts[0][0], pts[-1][0]
        sh_lines = []
        for y in range(2020, 2026):
            for m in (4, 8):
                eff = datetime(y, m, 10 + rng.randint(0, 15), 10, 0, tzinfo=MST)
                sh_lines.append(f"{sid}  1.0  {eff.strftime('%Y-%m-%dT%H:%M')}-07:00  prorate  "
                                f"{lo + 0.2:.2f}:{rng.uniform(-0.06, 0.06):.2f} {lo + 1.5:.2f}:0.00  routine")
        w(os.path.join(outdir, sid, "shifts.txt"), "\n".join(sh_lines) + "\n")
        base = lo + rng.uniform(0.3, 0.7)
        amp = rng.uniform(0.6, 1.6)
        ph = rng.uniform(130, 160)
        buf = ["datetime_mst,stage_ft\n"]
        stages = {}
        for i in range(n):
            t = t0 + timedelta(minutes=15 * i)
            doy = t.timetuple().tm_yday
            h = base + amp * math.exp(-((doy - ph) / 25) ** 2) + 0.03 * math.sin(i / 37.0) + rng.gauss(0, 0.004)
            h = min(max(round(h, 2), lo), hi)
            stages[t] = h
            buf.append(f"{t.strftime('%Y-%m-%d %H:%M')},{h:.2f}\n")
        w(os.path.join(outdir, sid, f"{sid}_stage_2020-2025.csv"), "".join(buf))
        stations[sid] = (rt, "\n".join(sh_lines) + "\n", stages)
    return stations


def bulk_truth(stations, edit=None):
    rows = []
    for sid in sorted(stations):
        rt, sh, stages = stations[sid]
        if edit and sid == edit[0]:
            sh = sh + edit[1]
        st = Station([Rating(text=rt)], read_shifts_text(sh))
        tot = cnt = 0
        for t, h in stages.items():
            q, _ = st.q(h, t)
            if q is not None:
                tot += q
                cnt += 1
        rows.append([sid, cnt, f"{tot / cnt:.4f}"])
    return rows


# ---------------------------------------------------------------- main
def main():
    rng = random.Random(4601)
    # ---- own station files
    cg = os.path.join(S, "stations", "CG-07")
    w(os.path.join(cg, "ratings", "CG-07.r3.rdb"), R3_TEXT)
    w(os.path.join(cg, "ratings", "CG-07.r4.rdb"), R4_TEXT)
    w(os.path.join(cg, "shifts.txt"), CG_SHIFTS)
    summer = cg_stage_summer(rng)
    w(os.path.join(cg, "CG-07_stage_2026-04-01_2026-09-30.csv"),
      "datetime_mst,stage_ft\n" + "".join(f"{t.strftime('%Y-%m-%d %H:%M')},{'' if h is None else f'{h:.2f}'}\n"
                                           for t, h in summer))
    mrows = meas_rows(random.Random(4602))
    hdr = ["date", "time_mst", "party", "instrument", "gh_start_ft", "gh_end_ft", "gh_mean_ft", "q_cfs", "rated",
           "control", "remarks"]
    w(os.path.join(cg, "measurements_2026.csv"), csvtext(hdr, [r for r in mrows if r[0] < "2026-10-01"]))
    w(os.path.join(cg, "measurements_2026-fall.csv"), csvtext(hdr, [r for r in mrows if r[0] >= "2026-10-01"]))
    w(os.path.join(cg, "shifts_fall.txt"), CG_SHIFTS_FALL)
    trows = toa5(random.Random(4603))
    w(os.path.join(cg, "logger", "CR1000X_CG07_Stage15_20261028.dat"),
      toa5_text([r for r in trows if r[0] < datetime(2026, 10, 28, 11, 0, tzinfo=MST)]))
    w(os.path.join(cg, "logger", "CR1000X_CG07_Stage15_20261130.dat"),
      toa5_text([r for r in trows if r[0] >= datetime(2026, 10, 28, 11, 0, tzinfo=MST)]))
    w(os.path.join(cg, "visits.csv"), csvtext(["date", "time_mst", "staff_gage_ft", "logger_gh_ft", "party", "notes"],
      [[d, tm, f"{s:.2f}", f"{l:.2f}", "RH" if i % 2 else "JT", n] for i, ((d, tm, s, l), n) in
       enumerate(zip(VISITS, ["", "", "orifice line flushed; battery swapped", "logger reading low, sediment?"]))]))
    w(os.path.join(cg, "station.ini"), "[station]\nid = CG-07\nname = Coyote Gulch below Lone Pine Ditch headgate\n"
      "timezone = MST (UTC-7, no daylight time)\nlogger = Campbell CR1000X, table Stage15, 15 min\n"
      "sensor = vented pressure transducer, orifice line\nsensor_offset_ft = 0.62   ; gage height = depth + offset\n")
    w(os.path.join(cg, "shift_revision_2026-11-18.txt"), REVISION)
    w(os.path.join(S, "exchange", "SEO_exchange_format_rev2025-03.txt"), EXCHANGE_SHEET)
    w(os.path.join(S, "review", "seo_note_2026-12-01.txt"), SEO_NOTE)
    w(os.path.join(S, "review", "commissioner_review_2026-11-30.txt"), AUDIT_NOTE)
    w(os.path.join(S, "shifts", "reference_shifts.txt"), REF_SHIFTS)

    os.makedirs(T, exist_ok=True)
    os.makedirs(C, exist_ok=True)
    rat = {s: Rating(os.path.join(S, "ratings", f"USGS.{s}.base.rdb")) for s in SITES}
    up = lambda s, p, a, b: os.path.join(S, "usgs", f"USGS-{s}_{p}_{a}-{b}.csv")

    # ---- s1: rated discharge at stages, expansions
    pts = []
    asks = {"USGS.03341500.base.rdb": [2.0, 5.0, 8.35, 13.5, 22.27, 1.99, 40.0],
            "USGS.01589000.base.rdb": [1.02, 1.63, 4.79, 4.8, 4.81, 7.0, 0.9],
            "USGS.06652000.base.rdb": [3.43, 3.40, 4.7, 8.81, 2.5],
            "CG-07.r3.rdb": [0.62, 1.0, 1.59, 1.6, 1.61, 2.64, 0.5]}
    for f, hs in asks.items():
        r = Rating(os.path.join(S, "ratings", f)) if f.startswith("USGS") else Rating(text=R3_TEXT)
        for h in hs:
            q = r.q(h)
            pts.append([f, f"{h:.2f}", f4(q), "" if q is not None else "out of rating"])
    w(os.path.join(T, "s1_rated_points.csv"), csvtext(["rating", "stage_ft", "discharge_cfs", "flag"], pts))
    for f in asks:
        w(os.path.join(T, "s1_points_" + f.replace(".base.rdb", "").replace(".rdb", "") + ".csv"),
          csvtext(["stage_ft", "discharge_cfs"], [[p[1], p[2]] for p in pts if p[0] == f and p[3] == ""]))
    ex = []
    for ln in open(os.path.join(T, "USGS.03341500.exsa.rdb"), encoding="utf-8"):
        if ln[0] in "#I1":
            continue
        a = ln.rstrip("\n").split("\t")
        ex.append([f"{float(a[0]):.2f}", f"{float(a[2]):.2f}"])
    w(os.path.join(T, "s1_wabash_expanded_usgs.csv"), csvtext(["stage_ft", "discharge_cfs"], ex))
    r3 = Rating(text=R3_TEXT)
    e3 = []
    h = r3.pts[0][0]
    while h <= r3.pts[-1][0] + 1e-9:
        e3.append([f"{h:.2f}", f4(r3.q(round(h, 2)))])
        h = round(h + 0.01, 2)
    w(os.path.join(T, "s1_cg07_r3_expanded.csv"), csvtext(["stage_ft", "discharge_cfs"], e3))
    bad = R3_TEXT.splitlines()
    i9 = [k for k, ln in enumerate(bad) if ln.startswith("2.5000000E+00")][0]
    bad[i9] = "2.5000000E+00\t" + f"{r3_points()[7][1] * 0.93:.7E}" + "\t*"
    w(os.path.join(C, "bad_rating_decreasing.rdb"), "\n".join(bad) + "\n")

    # ---- s2: base series + comparison (first download)
    cmp2 = {}
    for s in SITES:
        stg = read_usgs_csv([up(s, "00065", "20260915", "20261124")])
        pub = read_usgs_csv([up(s, "00060", "20260915", "20261124")])
        st = Station([rat[s]])
        w(os.path.join(T, f"s2_series_{s}.csv"),
          csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], series(st, stg)))
        cmp2[s] = compare(st, stg, pub)
    w(os.path.join(T, "s2_compare.json"), json.dumps(cmp2, indent=1) + "\n")

    # ---- s3: measurements, shifts, auto shifts
    ref_sh = read_shifts(os.path.join(S, "shifts", "reference_shifts.txt"))
    cmp3 = {}
    autos = []
    for s in SITES:
        mt = meas_table([rat[s]], usgs_meas(s))
        w(os.path.join(T, f"s3_meas_{s}.csv"), csvtext(["time_utc", "gage_height_ft", "measured_cfs", "rated_cfs",
                                                        "pct_diff", "measured_shift_ft", "rated", "status"], mt))
        hand = [x for x in ref_sh if x.station == f"USGS-{s}"]
        st = Station([rat[s]], hand)
        stg = read_usgs_csv([up(s, "00065", "20260915", "20261124")])
        pub = read_usgs_csv([up(s, "00060", "20260915", "20261124")])
        w(os.path.join(T, f"s3_series_{s}.csv"),
          csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], series(st, stg)))
        cmp3[s] = compare(st, stg, pub)
        for t, v in auto_shifts(s, rat[s], mt, hand, parse_dt("2026-01-01T00:00Z")):
            autos.append([f"USGS-{s}", rat[s].id, iso(t), f"{v:.2f}"])
    w(os.path.join(T, "s3_compare.json"), json.dumps(cmp3, indent=1) + "\n")
    w(os.path.join(T, "s3_auto_shifts_2026.csv"), csvtext(["station", "rating", "effective_utc", "shift_ft"], autos))
    # with auto shifts in effect (s3 rule) for Patapsco
    s = "01589000"
    auto_objs = [Shift(a[0], a[1], parse_dt(a[2]), "prorate", [(0.0, float(a[3]))], "auto", "auto")
                 for a in autos if a[0] == f"USGS-{s}"]
    st = Station([rat[s]], [x for x in ref_sh if x.station == f"USGS-{s}"] + auto_objs)
    stg = read_usgs_csv([up(s, "00065", "20260915", "20261124")])
    w(os.path.join(T, f"s3_series_{s}_auto.csv"),
      csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], series(st, stg)))

    # ---- s4: merged downloads, published rounding
    cmp4 = {}
    for s in SITES:
        stg = read_usgs_csv([up(s, "00065", "20260915", "20261124"), up(s, "00065", "20261120", "20261212")])
        pub = read_usgs_csv([up(s, "00060", "20260915", "20261124"), up(s, "00060", "20261120", "20261212")])
        st = Station([rat[s]], [x for x in ref_sh if x.station == f"USGS-{s}"])
        w(os.path.join(T, f"s4_series_{s}_published.csv"),
          csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], series(st, stg, rounding=True)))
        cmp4[s] = compare(st, stg, pub, rounding=True)
        after = {t: v for t, v in stg.items() if t >= parse_dt("2026-10-06T20:30Z")}
        cmp4[s + "_from_2026-10-06T20:30Z"] = compare(st, after, pub, rounding=True)
    w(os.path.join(T, "s4_compare.json"), json.dumps(cmp4, indent=1) + "\n")

    # ---- s5: CG-07 rating change, measurements against the rating in effect, approvals
    st5 = cg_station()
    stg5 = {t.astimezone(UTC): h for t, h in summer}
    w(os.path.join(T, "s5_cg07_series.csv"), csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"],
                                                     series(st5, stg5)))
    cgm = [(parse_dt(f"{r[0]}T{r[1]}-07:00"), float(r[6]), float(r[7]), r[8], r[9]) for r in mrows
           if r[0] < "2026-10-01"]
    w(os.path.join(T, "s5_cg07_meas.csv"), csvtext(["time_utc", "gage_height_ft", "measured_cfs", "rated_cfs",
                                                    "pct_diff", "measured_shift_ft", "rated", "status"],
                                                   meas_table([Rating(text=R3_TEXT), Rating(text=R4_TEXT)], cgm)))
    # the naive alternative (proration across the rating change) for the notes
    probe = {}
    for ts in ["2026-06-12T12:00-07:00", "2026-06-14T08:45-07:00", "2026-06-14T09:00-07:00",
               "2026-06-16T12:00-07:00", "2026-08-20T12:00-07:00", "2026-04-01T00:00-07:00"]:
        t = parse_dt(ts).astimezone(UTC)
        h = stg5.get(t)
        q, _ = st5.q(h, t)
        r = st5.rating_at(t)
        probe[iso(t)] = {"stage_ft": h, "rating": r.id, "shift_ft": round(st5.shift_at(h, t, r), 4),
                         "discharge_cfs": round(q, 4)}
    w(os.path.join(T, "s5_probe.json"), json.dumps(probe, indent=1) + "\n")
    w(os.path.join(C, "cg07_edit_in_approved.txt"),
      "CG-07  3.0  2026-05-27T09:50-07:00  prorate  0.80:-0.04 1.60:-0.02 3.00:0.00   re-read gravel note\n")
    w(os.path.join(C, "cg07_new_shift_outside.txt"),
      "CG-07  4.0  2026-07-15T09:30-07:00  prorate  0.70:0.05 2.00:0.00               meas 15 Jul\n")

    # ---- s6: TOA5 + corrections, exchange
    gh6 = {t.astimezone(UTC): v for t, v in gh_from_toa5(trows)}
    full = {}
    t = datetime(2026, 10, 1, tzinfo=MST)
    while t < datetime(2026, 12, 1, tzinfo=MST):
        full[t.astimezone(UTC)] = gh6.get(t.astimezone(UTC), None)
        t += timedelta(minutes=15)
    st6 = cg_station(fall=True)
    rows6 = []
    for tt in sorted(full):
        h = full[tt]
        hr = None if h is None else round(h, 2)
        q, flag = st6.q(hr, tt) if hr is not None else (None, "missing")
        rows6.append([iso(tt), "" if hr is None else f"{hr:.2f}", f4(q), flag])
    w(os.path.join(T, "s6_cg07_series.csv"), csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], rows6))
    # exchange: Oct approved (approval 2026-10-01..2026-10-31 MST), Nov provisional
    qmap = {parse_dt(r[0]): (float(r[2]) if r[2] else None) for r in rows6}
    exch = []
    d = datetime(2026, 10, 1, tzinfo=MST)
    while d < datetime(2026, 12, 1, tzinfo=MST):
        vals = [qmap[(d + timedelta(minutes=15 * i)).astimezone(UTC)] for i in range(96)]
        vals = [v for v in vals if v is not None]
        if len(vals) < 87:
            exch.append(["CG-07", d.strftime("%Y-%m-%d"), "", "M", str(len(vals))])
        else:
            exch.append(["CG-07", d.strftime("%Y-%m-%d"), pub_q(sum(vals) / len(vals)),
                         "A" if d.month == 10 else "P", str(len(vals))])
        d += timedelta(days=1)
    w(os.path.join(T, "s6_exchange_CG-07_2026-10-01_2026-11-30.csv"),
      csvtext(["STATION", "DATE", "DISCHARGE_CFS", "QUALITY", "N_VALUES"], exch))
    corr = {}
    for ts in ["2026-10-06T10:55-07:00", "2026-10-17T00:00-07:00", "2026-10-28T10:35-07:00",
               "2026-11-08T12:00-07:00", "2026-11-25T00:00-07:00"]:
        corr[ts] = round(corr_at(parse_dt(ts)), 4)
    w(os.path.join(T, "s6_corrections.json"), json.dumps(corr, indent=1) + "\n")

    # ---- s7: after the revision of the 28 Oct shift
    st7 = cg_station(fall=True, revised=True)
    rows7 = []
    for tt in sorted(full):
        h = full[tt]
        hr = None if h is None else round(h, 2)
        q, flag = st7.q(hr, tt) if hr is not None else (None, "missing")
        rows7.append([iso(tt), "" if hr is None else f"{hr:.2f}", f4(q), flag])
    w(os.path.join(T, "s7_cg07_series_revised.csv"), csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], rows7))

    # ---- s8: the shift file with auto lines; drafts do not count; signing one makes it count
    auto_lines = "".join(f"{a[0]:<18} {a[1]:<7} {a[2][:16]}Z    auto     {0.0:.2f}:{float(a[3]):.2f}"
                         f"                        auto from meas {a[2][:10]}\n" for a in autos)
    w(os.path.join(S, "shifts", "reference_shifts_2026-11.txt"), REF_SHIFTS + auto_lines)
    s = "03341500"
    stg = read_usgs_csv([up(s, "00065", "20260915", "20261124"), up(s, "00065", "20261120", "20261212")])
    f8 = os.path.join(S, "shifts", "reference_shifts_2026-11.txt")
    st8 = Station([rat[s]], [x for x in read_shifts(f8) if x.station == f"USGS-{s}"], include_auto=False)
    w(os.path.join(T, "s8_series_03341500_drafts_ignored.csv"),
      csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], series(st8, stg, rounding=True)))
    sh = [x for x in read_shifts(f8) if x.station == f"USGS-{s}"]
    for x in sh:
        if x.status == "auto":
            x.status = "signed"
    st8b = Station([rat[s]], sh, include_auto=False)
    w(os.path.join(T, "s8_series_03341500_signed.csv"),
      csvtext(["time_utc", "stage_ft", "discharge_cfs", "flag"], series(st8b, stg, rounding=True)))

    # ---- s10: what the review screen must show for CG-07 (fall, revised, Oct approved)
    w(os.path.join(T, "s10_review.json"), json.dumps({
        "station": "CG-07", "ratings": ["3.0", "4.0"], "rating_change_mst": "2026-06-14 09:00",
        "measurements_fall_pct": [r for r in meas_table([Rating(text=R3_TEXT), Rating(text=R4_TEXT)],
                                  [(parse_dt(f"{r[0]}T{r[1]}-07:00"), float(r[6]), float(r[7]), r[8], r[9])
                                   for r in mrows if r[0] >= "2026-10-01"])],
        "approved_through": "2026-10-31"}, indent=1) + "\n")

    if "--bulk" in sys.argv:
        bd = os.path.join(S, "network")
        stations = bulk(bd)
        w(os.path.join(T, "s9_network_summary.csv"), csvtext(["station", "n_values", "mean_cfs"],
                                                             bulk_truth(stations)))
        edit = ("N-17", "N-17  1.0  2025-08-14T10:00-07:00  prorate  0.50:-0.05 2.00:0.00  edit after Aug meas\n")
        lo = Rating(text=stations["N-17"][0]).pts[0][0]
        edit = ("N-17", f"N-17  1.0  2025-08-14T10:00-07:00  prorate  {lo + 0.2:.2f}:-0.05 {lo + 1.5:.2f}:0.00  "
                         "edit after Aug meas\n")
        w(os.path.join(S, "network_edit", "N-17_shift_2025-08-14.txt"), edit[1])
        w(os.path.join(T, "s9_network_summary_after_edit.csv"),
          csvtext(["station", "n_values", "mean_cfs"], bulk_truth(stations, edit)))


if __name__ == "__main__":
    main()
