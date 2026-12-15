"""Generate hrcompare assets: BMS trend exports for theatre AHUs, gas meter half-hourly data, a run-around coil trial,
a controller-swap export in Niagara format, a sensor accuracy table, and truth from gen/hrref.py.

python3 -I gen/make_assets.py --out .        (numpy; deterministic, seeded; ~1 min)
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import hrref as R  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)
GEN = Path(__file__).resolve().parent
UTC, LON = R.UTC, R.LON
SITE = "Kingsmead General Hospital - Theatre Block (Plant Room L3)"


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)


def f2(x, n=2):
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{n}f}"


# ------------------------------------------------------------------ the year, minute by minute (UTC)
T0 = dt.datetime(2024, 12, 31, 22, 0, tzinfo=UTC)
T1 = dt.datetime(2026, 1, 1, 1, 0, tzinfo=UTC)
NMIN = int((T1 - T0).total_seconds() // 60)
mins = np.arange(NMIN)
utc_min = [T0 + dt.timedelta(minutes=int(k)) for k in range(0, NMIN, 60)]   # hourly anchors for local-time lookups


def local_hour_dow(rng):
    """per-minute local hour (float) and weekday, via hourly anchors"""
    lh = np.empty(NMIN)
    dow = np.empty(NMIN, dtype=int)
    for i, a in enumerate(utc_min):
        l = a.astimezone(LON)
        s = slice(i * 60, min(NMIN, (i + 1) * 60))
        n = s.stop - s.start
        lh[s] = l.hour + np.arange(n) / 60.0
        dow[s] = l.weekday()
    return lh, dow


def make_weather(seed):
    rng = np.random.default_rng(seed)
    day = mins / 1440.0
    doy = (day - 1) % 365
    mean = 10.2 - 6.3 * np.cos(2 * np.pi * (doy - 22) / 365.0)
    ndays = int(day[-1]) + 2
    synoptic = np.zeros(ndays)
    for i in range(1, ndays):
        synoptic[i] = 0.8 * synoptic[i - 1] + rng.normal(0, 1.4)
    syn = np.interp(day, np.arange(ndays), synoptic)
    lh_utc = (mins % 1440) / 60.0
    diurnal = -2.6 * np.cos(2 * np.pi * (lh_utc - 3.0) / 24.0)
    noise = np.convolve(rng.normal(0, 0.15, NMIN), np.ones(30) / 30, mode="same")
    oat = mean + syn + diurnal + noise
    rh = np.clip(82 - 2.0 * (oat - mean) - 0.6 * syn + 6 * np.cos(2 * np.pi * (lh_utc - 3) / 24)
                 + np.convolve(rng.normal(0, 1.5, NMIN), np.ones(60) / 60, mode="same") * 4, 48, 99)
    return oat, rh


def make_ahu(seed, oat, oarh, design_m3h, occupied_sp=19.0):
    rng = np.random.default_rng(seed)
    lh, dow = local_hour_dow(rng)
    occ = (dow < 5) & (lh >= 7.5) & (lh < 19.5)
    saf_true = np.where(occ, design_m3h, design_m3h / 2.0)
    saf_true = np.convolve(saf_true, np.ones(10) / 10, mode="same")       # VSD ramps
    eaf_true = 0.88 * saf_true
    sp = np.where(occ, occupied_sp, 18.0)
    sat = np.clip(oat + R.FAN_GAIN, sp, 21.0) + rng.normal(0, 0.08, NMIN)
    eat = np.where(occ, 21.6, 20.2) + 0.12 * np.maximum(0, oat - 15) + np.convolve(
        rng.normal(0, 0.1, NMIN), np.ones(20) / 20, mode="same")
    w_sup = np.maximum(R.W_SET, R.w_of(oat, oarh))
    nd = NMIN // 1440 + 2
    day_gain = np.repeat(rng.uniform(0.0003, 0.0022, nd), 1440)[:NMIN]     # theatre list / staff numbers vary by day
    w_ex = w_sup + np.where(occ, day_gain, 0.4 * day_gain)
    pw = w_ex * R.P_ATM / (0.621945 + w_ex)
    earh = np.clip(100 * pw / R.psat(eat) + rng.normal(0, 0.3, NMIN), 20, 95)
    htv = np.clip(100 * R.baseline_heat(sat, oat, saf_true) / (R.RHO * R.CP * design_m3h / 3600 * 25), 0, 100)
    return dict(occ=occ, SAF=saf_true, EAF=eaf_true, SAT=sat, EAT=eat, EARH=earh, HTV=htv)


OAT_T, OARH_T = make_weather(7)


# ------------------------------------------------------------------ sampling into Trend 963 point exports
def sample_interval(sig, every, offset, rng, sd, decimals):
    idx = np.arange(offset, NMIN, every)
    return [(int(i), round(float(sig[i] + rng.normal(0, sd)), decimals)) for i in idx]


def sample_cov(sig, inc, heartbeat, rng, sd, decimals):
    out, last_v, last_i = [], None, -10 ** 9
    for i in range(0, NMIN):
        v = sig[i] + rng.normal(0, sd)
        if last_v is None or abs(v - last_v) >= inc or i - last_i >= heartbeat:
            v = round(float(v), decimals)
            out.append((i, v))
            last_v, last_i = v, i
    return out


def to_local_rows(samples):
    rows = []
    for i, v in samples:
        t = (T0 + dt.timedelta(minutes=i)).astimezone(LON)
        rows.append((t, v))
    return rows


TREND_POINTS = {  # code: (label, units, logging)
    "OAT": ("Outside Air Temp", "degC", "15 min"),
    "OARH": ("Outside Air Humidity", "%RH", "COV 1.0 %RH, 30 min heartbeat"),
    "SAT": ("Supply Air Temp", "degC", "5 min"),
    "EAT": ("Extract Air Temp", "degC", "15 min"),
    "EARH": ("Extract Air Humidity", "%RH", "COV 1.0 %RH, 30 min heartbeat"),
    "SAF": ("Supply Air Volume", "m3/h", "15 min"),
    "EAF": ("Extract Air Volume", "l/s", "15 min"),
    "HTV": ("LTHW Heating Valve", "%", "15 min"),
}


def write_trend(path, ahu, code, rows, label=None, units=None, logging=None, lan="L3"):
    lab, un, lg = TREND_POINTS.get(code, (label, units, logging))
    lab, un, lg = label or lab, units or un, logging or lg
    lines = ["Trend 963 Supervisor - Trend Log Export", f"Site,{SITE}", f"Point,{ahu} {lab}",
             f"Address,{lan}/{ahu.split('-')[1]}/{code}", f"Units,{un}", f"Logging,{lg}",
             "Time zone,Local (Europe/London)", "Date,Time,Value"]
    for t, v in rows:
        lines.append(f"{t:%d/%m/%Y},{t:%H:%M:%S},{v}")
    w(path, "\n".join(lines) + "\n")


def sample_t3(rng, ahu, oat, oarh, oarh_gap=None, oat_gap=None, earh_gap=None):
    sigs = {}
    sigs["OAT"] = sample_interval(oat, 15, 7, rng, 0.03, 1)
    sigs["OARH"] = sample_cov(oarh, 1.0, 30, rng, 0.2, 1)
    sigs["SAT"] = sample_interval(ahu["SAT"], 5, 0, rng, 0.02, 2)
    sigs["EAT"] = sample_interval(ahu["EAT"], 15, 7, rng, 0.02, 1)
    sigs["EARH"] = sample_cov(ahu["EARH"], 1.0, 30, rng, 0.2, 1)
    sigs["SAF"] = sample_interval(ahu["SAF"], 15, 7, rng, ahu["SAF"].mean() * 0.004, 0)
    sigs["EAF"] = [(i, round(v / 3.6, 0)) for i, v in sample_interval(ahu["EAF"], 15, 3, rng, ahu["EAF"].mean() * 0.004, 1)]
    sigs["HTV"] = sample_interval(ahu["HTV"], 15, 0, rng, 0.0, 0)

    def cut(lst, a, b):
        return [(i, v) for i, v in lst if not (a <= i < b)]
    if earh_gap:
        sigs["EARH"] = cut(sigs["EARH"], *earh_gap)
    if oat_gap:
        sigs["OAT"] = cut(sigs["OAT"], *oat_gap)
    return sigs


def minute_of(y, m, d, hh=0, mm=0):
    return int(((dt.datetime(y, m, d, hh, mm, tzinfo=LON).astimezone(UTC)) - T0).total_seconds() // 60)


T3 = make_ahu(31, OAT_T, OARH_T, 7200)
EARH_GAP = (minute_of(2025, 2, 10, 8, 0), minute_of(2025, 2, 19, 8, 0))
OAT_GAP = (minute_of(2025, 2, 24, 13, 10), minute_of(2025, 2, 24, 16, 50))
T3S = sample_t3(np.random.default_rng(32), T3, OAT_T, OARH_T, earh_gap=EARH_GAP, oat_gap=OAT_GAP)


def slice_rows(samples, a_local, b_local):
    a = int((a_local.astimezone(UTC) - T0).total_seconds() // 60) - 60
    b = int((b_local.astimezone(UTC) - T0).total_seconds() // 60)
    return [(i, v) for i, v in samples if a <= i < b]


def write_t3_folder(folder, a_local, b_local, codes=None):
    for code in codes or TREND_POINTS:
        rows = to_local_rows(slice_rows(T3S[code], a_local, b_local))
        write_trend(folder / f"AHU-T3_{code}.csv", "AHU-T3", code, rows)


JAN = (dt.datetime(2025, 1, 1, tzinfo=LON), dt.datetime(2025, 2, 1, tzinfo=LON))
FEB = (dt.datetime(2025, 2, 1, tzinfo=LON), dt.datetime(2025, 3, 1, tzinfo=LON))
YEAR = (dt.datetime(2025, 1, 1, tzinfo=LON), dt.datetime(2026, 1, 1, tzinfo=LON))
AHU = S / "ahu"
write_t3_folder(AHU / "AHU-T3_2025-01", *JAN)
write_t3_folder(AHU / "AHU-T3_2025-02", *FEB)
write_t3_folder(AHU / "AHU-T3_2025", *YEAR)
shutil.copy(GEN / "ESTATES_METHOD.md", AHU / "ESTATES_METHOD.md")


# ------------------------------------------------------------------ gas meter (theatre block), half-hourly m3, wide
def gas_month(rng, a_local, b_local):
    a = int((a_local.astimezone(UTC) - T0).total_seconds() // 60)
    b = int((b_local.astimezone(UTC) - T0).total_seconds() // 60)
    heat_t3 = R.baseline_heat(T3["SAT"], OAT_T, T3["SAF"])
    other = 3.6 * heat_t3 + 45.0 + 15 * np.sin(np.arange(NMIN) * 2 * np.pi / 1440)   # four other AHUs + DHW + losses
    gas_kw = (heat_t3 + other) / R.BOILER_EFF
    rows = []
    d = a_local.date()
    while d < b_local.date():
        cv = round(39.2 + rng.uniform(0, 0.6), 1)
        vals = []
        for k in range(48):
            st = dt.datetime(d.year, d.month, d.day, tzinfo=LON) + dt.timedelta(minutes=30 * k)
            i0 = int((st.astimezone(UTC) - T0).total_seconds() // 60)
            kwh = gas_kw[i0:i0 + 30].sum() / 60.0
            vals.append(f"{kwh / (1.02264 * cv / 3.6):.3f}")
        rows.append([f"{d:%d/%m/%Y}", f"{cv:.1f}"] + vals)
        d += dt.timedelta(days=1)
    return rows


grow = gas_month(np.random.default_rng(41), *JAN)
lines = ["MPRN,7406193825", "Meter serial,E6S11432561817", "Site,Kingsmead General Hospital - Theatre Block boiler house",
         "Units,m3 (corrected volume not applied)", "Source,AMR half-hourly export (period ending)", ""]
hdr = ["Date", "CV MJ/m3"] + [f"{(k + 1) // 2:02d}:{30 * ((k + 1) % 2):02d}" for k in range(48)]
hdr[-1] = "24:00"
(S / "gas").mkdir(exist_ok=True)
with open(S / "gas" / "theatre-block_HH_2025-01.csv", "w", newline="", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
    cw = csv.writer(f, lineterminator="\n")
    cw.writerow(hdr)
    cw.writerows(grow)

# ------------------------------------------------------------------ AHU-T1 run-around coil trial (March)
T1A = make_ahu(11, OAT_T, OARH_T, 5400, occupied_sp=19.5)
rng = np.random.default_rng(12)
EPS_TRUE = 0.47
pump = np.ones(NMIN)
trip = (minute_of(2025, 3, 8, 21, 40), minute_of(2025, 3, 10, 7, 20))
pump[trip[0]:trip[1]] = 0
lag = np.convolve(pump, np.ones(15) / 15, mode="same")
rac = OAT_T + lag * EPS_TRUE * np.maximum(0, T1A["EAT"] - OAT_T) * (1 + np.convolve(
    rng.normal(0, 0.06, NMIN), np.ones(60) / 60, mode="same"))
MAR = (dt.datetime(2025, 3, 3, tzinfo=LON), dt.datetime(2025, 3, 24, tzinfo=LON))
t1s = {"OAT": sample_interval(OAT_T, 15, 7, rng, 0.03, 1), "EAT": sample_interval(T1A["EAT"], 15, 7, rng, 0.02, 1),
       "SAF": sample_interval(T1A["SAF"], 15, 7, rng, 20, 0), "RAC": sample_interval(rac, 5, 0, rng, 0.02, 2),
       "RACP": sample_interval(pump, 15, 0, rng, 0, 0)}
labels = {"OAT": ("Outside Air Temp", "degC", "15 min"), "EAT": ("Extract Air Temp", "degC", "15 min"),
          "SAF": ("Supply Air Volume", "m3/h", "15 min"), "RAC": ("Run Around Coil Off Temp", "degC", "5 min"),
          "RACP": ("Run Around Pump Status", "0=Off 1=On", "15 min")}
for code, sm in t1s.items():
    lab, un, lg = labels[code]
    write_trend(AHU / "AHU-T1_trial_2025-03" / f"AHU-T1_{code}.csv", "AHU-T1", code,
                to_local_rows(slice_rows(sm, *MAR)), label=lab, units=un, logging=lg, lan="L2")
w(AHU / "AHU-T1_trial_2025-03" / "trial_note.txt", """Run-around coil trial, AHU-T1 (Theatre 1), March 2025
Contractor: coil fitted 28 Feb, commissioned 3 Mar. Pump P-T1-RAC on BMS as RACP (1 = running).
Glycol loop 25 %. Coil off temp sensor RAC installed downstream of the new coil, upstream of the LTHW coil.
Weekend 8-10 Mar: pump tripped on low loop pressure Saturday night; reset Monday morning when the fitters were in.
The coil stays in the airstream when the pump is off.
""")

# ------------------------------------------------------------------ AHU-T5 Niagara export with controller swap (February)
T5 = make_ahu(51, OAT_T, OARH_T, 6300)
rng5 = np.random.default_rng(52)
swap = (minute_of(2025, 2, 11, 9, 40), minute_of(2025, 2, 11, 10, 0))


def niagara(path, hist, samples, unit_fn):
    lines = [f"History=/KingsmeadTB/AHU-T5_{hist}", "Timestamp,Trend Flags,Status,Value"]
    for i, v in samples:
        t = (T0 + dt.timedelta(minutes=i)).astimezone(LON)
        zone = "BST" if t.utcoffset() else "GMT"
        if swap[0] <= i < swap[1]:
            continue
        unit, val, status = unit_fn(i, v)
        lines.append(f"{t:%d-%b-%y %I:%M:%S %p} {zone},{{}},{{{status}}},{val} {unit}")
    w(path, "\n".join(lines) + "\n")


def sat_unit(i, v):
    if i >= swap[1]:
        return "°F", f"{v * 9 / 5 + 32:.1f}", "ok"
    return "°C", f"{v:.1f}", "ok"


downs = set(range(swap[0] - 30, swap[0], 5)) | set(range(swap[1], swap[1] + 15, 5))


def sat_unit_with_down(i, v):
    if i in downs:
        return ("°C" if i < swap[0] else "°F"), "0.0", "down"
    return sat_unit(i, v)


T5F = AHU / "AHU-T5_2025-02"
a5 = slice_rows(sample_interval(T5["SAT"], 5, 0, rng5, 0.02, 2), *FEB)
niagara(T5F / "AHU-T5_SAT.csv", "SAT", a5, sat_unit_with_down)
niagara(T5F / "AHU-T5_OAT.csv", "OAT", slice_rows(sample_interval(OAT_T, 15, 0, rng5, 0.03, 2), *FEB),
        lambda i, v: ("°C", f"{v:.1f}", "ok"))
niagara(T5F / "AHU-T5_SAF.csv", "SAF", slice_rows(sample_interval(T5["SAF"] / 3.6, 15, 0, rng5, 6, 0), *FEB),
        lambda i, v: ("l/s", f"{v:.0f}", "ok"))
w(T5F / "README_controls.txt", """AHU-T5 (Theatre 5) controls upgrade, February 2025
The old Trend IQ3 outstation was replaced by a Tridium JACE 8000 on 11 Feb (morning).
Trends from both controllers were merged into the Niagara histories by the controls contractor.
Points exported: SAT, OAT, SAF. Status flags as Niagara writes them.
""")

# ------------------------------------------------------------------ sensor accuracy table (s9)
w(AHU / "sensor_accuracy_AHU-T3.csv", """point,description,standard_uncertainty,unit,calibration_group,note
OAT,Outside air temperature,0.3,K,CAL-A,Weather station sensor; 2024 calibration certificate
SAT,Supply air temperature,0.2,K,CAL-B,Calibrated with EAT against the same reference probe (Oct 2024)
EAT,Extract air temperature,0.2,K,CAL-B,Calibrated with SAT against the same reference probe (Oct 2024)
SAF,Supply air volume,4,%,CAL-F,Flow grid; calibrated with EAF in the same traverse
EAF,Extract air volume,4,%,CAL-F,Flow grid; calibrated with SAF in the same traverse
OARH,Outside air humidity,2,%RH,CAL-H1,
EARH,Extract air humidity,2,%RH,CAL-H2,
""")

# ------------------------------------------------------------------ check-time inputs: a Trend export in degF (s8)
cf = to_local_rows(slice_rows(T3S["EAT"], dt.datetime(2025, 1, 6, tzinfo=LON), dt.datetime(2025, 1, 8, tzinfo=LON)))
write_trend(C / "AHU-T3_degF" / "AHU-T3_EAT.csv", "AHU-T3", "EAT", [(t, round(v * 9 / 5 + 32, 1)) for t, v in cf],
            units="degF")
for code in ("OAT", "OARH", "SAT", "EARH", "SAF", "EAF", "HTV"):
    write_trend(C / "AHU-T3_degF" / f"AHU-T3_{code}.csv", "AHU-T3", code,
                to_local_rows(slice_rows(T3S[code], dt.datetime(2025, 1, 6, tzinfo=LON),
                                         dt.datetime(2025, 1, 8, tzinfo=LON))))

# ================================================================== truth (reads the written files back)
COLS = ["OAT", "OARH", "SAT", "EAT", "EARH", "SAF", "EAF", "HTV"]


def load_folder(folder, prefix, a_local, b_local, codes=COLS):
    g = {}
    times = None
    for code in codes:
        p = folder / f"{prefix}_{code}.csv"
        with open(p, encoding="utf-8") as f:
            first = f.readline()
        meta, rows, ch = (R.read_niagara(p) if first.startswith("History=") else R.read_trend(p))
        times, g[code] = R.grid(rows, a_local.astimezone(UTC), b_local.astimezone(UTC))
    return times, g


def ts(t):
    return f"{t:%Y-%m-%d %H:%M}"


TRUTH = {}
# s1: January grid
tj, gj = load_folder(AHU / "AHU-T3_2025-01", "AHU-T3", *JAN)
assert all(not np.isnan(gj[c]).any() for c in COLS), "January must be complete"
wcsv(T / "s1_grid_jan.csv", ["utc", "oat_c", "oarh_pct", "sat_c", "eat_c", "earh_pct", "saf_m3h", "eaf_m3h", "htv_pct"],
     [[ts(t)] + [f2(gj[c][k], 3) for c in COLS] for k, t in enumerate(tj)])
TRUTH["s1_rows"] = len(tj)
dj = R.local_dates(tj)

# s2: baseline daily heat + gas
base_j = R.baseline_heat(gj["SAT"], gj["OAT"], gj["SAF"])
dbj = R.daily(dj, base_j)
gas_d = {}
for r in grow:
    d = dt.datetime.strptime(r[0], "%d/%m/%Y").date()
    gas_d[d] = R.gas_kwh(sum(float(x) for x in r[2:]), float(r[1]))
wcsv(T / "s2_daily_jan.csv", ["date", "coil_kwh", "gas_kwh"],
     [[str(d), f2(dbj[d][0]), f2(gas_d[d])] for d in sorted(dbj)])

# s3: plate 0.7
plate_j = R.sensible_recovery(0.7, gj["SAT"], gj["OAT"], gj["EAT"], gj["SAF"], gj["EAF"])
dpj = R.daily(dj, plate_j)
rows = [[str(d), f2(dbj[d][0]), f2(dpj[d][0]), f2(dpj[d][0] / R.BOILER_EFF)] for d in sorted(dbj)]
tot = [sum(dbj[d][0] for d in dbj), sum(dpj[d][0] for d in dpj)]
rows.append(["total", f2(tot[0]), f2(tot[1]), f2(tot[1] / R.BOILER_EFF)])
wcsv(T / "s3_plate_jan.csv", ["date", "baseline_kwh", "plate_kwh", "gas_saved_kwh"], rows)

# s4: wheel 0.8 / 0.7
wh_j = R.sensible_recovery(0.8, gj["SAT"], gj["OAT"], gj["EAT"], gj["SAF"], gj["EAF"])
wl_j = R.latent_recovery(0.7, gj["OAT"], gj["OARH"], gj["EAT"], gj["EARH"], gj["SAF"], gj["EAF"])
dwh, dwl = R.daily(dj, wh_j), R.daily(dj, wl_j)
rows = [[str(d), f2(dpj[d][0]), f2(dwh[d][0]), f2(dwl[d][0])] for d in sorted(dbj)]
rows.append(["total", f2(sum(v[0] for v in dpj.values())), f2(sum(v[0] for v in dwh.values())),
             f2(sum(v[0] for v in dwl.values()))])
wcsv(T / "s4_wheel_jan.csv", ["date", "plate_kwh", "wheel_sensible_kwh", "wheel_latent_kwh"], rows)


# s5: February with the dead extract RH sensor and the OAT dropout
def latent_range(times, g):
    dates = R.local_dates(times)
    miss = np.isnan(g["EARH"])
    dm = {}
    for d, v in zip(dates, g["EARH"]):
        dm.setdefault(d, []).append(v)
    complete = sorted(d for d, vs in dm.items() if not np.isnan(vs).any())
    gap_days = sorted({d for d, m in zip(dates, miss) if m})
    lo_hi = {}
    if gap_days:
        before = [d for d in complete if d < gap_days[0]][-7:]
        after = [d for d in complete if d > gap_days[-1]][:7]
        means = [float(np.mean(dm[d])) for d in before + after]
        lo_hi = (min(means), max(means))
    lo = np.where(miss, lo_hi[0] if lo_hi else np.nan, g["EARH"])
    hi = np.where(miss, lo_hi[1] if lo_hi else np.nan, g["EARH"])
    return lo, hi, lo_hi


tf, gf = load_folder(AHU / "AHU-T3_2025-02", "AHU-T3", *FEB)
df = R.local_dates(tf)
lo, hi, lohi = latent_range(tf, gf)
lat_lo = R.latent_recovery(0.7, gf["OAT"], gf["OARH"], gf["EAT"], lo, gf["SAF"], gf["EAF"])
lat_hi = R.latent_recovery(0.7, gf["OAT"], gf["OARH"], gf["EAT"], hi, gf["SAF"], gf["EAF"])
sen_f = R.sensible_recovery(0.8, gf["SAT"], gf["OAT"], gf["EAT"], gf["SAF"], gf["EAF"])
dlo, dhi, dsf = R.daily(df, lat_lo), R.daily(df, lat_hi), R.daily(df, sen_f)
wcsv(T / "s5_wheel_feb.csv", ["date", "wheel_sensible_kwh", "sensible_slots", "latent_low_kwh", "latent_high_kwh"],
     [[str(d), f2(dsf[d][0]), dsf[d][1], f2(dlo[d][0]), f2(dhi[d][0])] for d in sorted(dsf)])
TRUTH["s5_earh_range"] = [round(lohi[0], 2), round(lohi[1], 2)]
gapd = sorted({d for d, m in zip(df, np.isnan(gf["EARH"])) if m})
TRUTH["s5_gap_days"] = [str(d) for d in gapd]
assert len(gapd) == 10, gapd

# s6: run-around coil trial
tt, gt = load_folder(AHU / "AHU-T1_trial_2025-03", "AHU-T1", *MAR, codes=["OAT", "EAT", "SAF", "RAC", "RACP"])
dt_ = R.local_dates(tt)
ok = ~np.isnan(gt["RAC"]) & ~np.isnan(gt["OAT"]) & ~np.isnan(gt["EAT"]) & (gt["RACP"] == 1)
fit_days = {d for d in set(dt_) if d < dt.date(2025, 3, 17)}
fitmask = ok & np.array([d in fit_days for d in dt_]) & (gt["EAT"] - gt["OAT"] >= 5.0)
x = (gt["EAT"] - gt["OAT"])[fitmask]
y = (gt["RAC"] - gt["OAT"])[fitmask]
eps = R.fit_eff(x, y)
allfit = ~np.isnan(gt["RAC"]) & np.array([d in fit_days for d in dt_]) & (gt["EAT"] - gt["OAT"] >= 5.0)
eps_with_trip = R.fit_eff((gt["EAT"] - gt["OAT"])[allfit], (gt["RAC"] - gt["OAT"])[allfit])
TRUTH["s6_eps"] = round(eps, 4)
TRUTH["s6_eps_if_trip_included"] = round(eps_with_trip, 4)
assert abs(eps - eps_with_trip) > 0.015, (eps, eps_with_trip)
meas = np.where(ok, R.RHO * R.CP * gt["SAF"] / 3600 * np.maximum(0, gt["RAC"] - gt["OAT"]), np.nan)
pred = np.where(ok, R.RHO * R.CP * gt["SAF"] / 3600 * eps * np.maximum(0, gt["EAT"] - gt["OAT"]), np.nan)
dm_, dp_ = R.daily(dt_, meas), R.daily(dt_, pred)
test = sorted(d for d in dm_ if d >= dt.date(2025, 3, 17))
wcsv(T / "s6_test_week.csv", ["date", "measured_kwh", "predicted_kwh"], [[str(d), f2(dm_[d][0]), f2(dp_[d][0])] for d in test])
wcsv(T / "s6_fit.csv", ["quantity", "value"], [["effectiveness", f"{eps:.4f}"], ["fit_slots", int(fitmask.sum())]])

# s7: year, seasons, DST days
ty, gy = load_folder(AHU / "AHU-T3_2025", "AHU-T3", *YEAR)
dy = R.local_dates(ty)
loy, hiy, _ = latent_range(ty, gy)
by = R.baseline_heat(gy["SAT"], gy["OAT"], gy["SAF"])
py = R.sensible_recovery(0.7, gy["SAT"], gy["OAT"], gy["EAT"], gy["SAF"], gy["EAF"])
why = R.sensible_recovery(0.8, gy["SAT"], gy["OAT"], gy["EAT"], gy["SAF"], gy["EAF"])
wly_lo = R.latent_recovery(0.7, gy["OAT"], gy["OARH"], gy["EAT"], loy, gy["SAF"], gy["EAF"])
wly_hi = R.latent_recovery(0.7, gy["OAT"], gy["OARH"], gy["EAT"], hiy, gy["SAF"], gy["EAF"])
D = {k: R.daily(dy, v) for k, v in dict(base=by, plate=py, wheel=why, lo=wly_lo, hi=wly_hi).items()}


def period(d):
    if d.month in (10, 11, 12, 1, 2, 3, 4):
        return "heating"
    if d.month in (5, 9):
        return "shoulder"
    return "summer"


prow = []
for pname in ("heating", "shoulder", "summer"):
    days = [d for d in D["base"] if period(d) == pname]
    prow.append([pname, len(days)] + [f2(sum(D[k][d][0] for d in days)) for k in ("base", "plate", "wheel", "lo", "hi")])
wcsv(T / "s7_periods.csv", ["period", "days", "baseline_kwh", "plate_kwh", "wheel_sensible_kwh", "wheel_latent_low_kwh",
                            "wheel_latent_high_kwh"], prow)
dst = [dt.date(2025, 3, 30), dt.date(2025, 10, 26)]
wcsv(T / "s7_dst_days.csv", ["date", "slots", "baseline_kwh", "plate_kwh"],
     [[str(d), D["base"][d][2], f2(D["base"][d][0]), f2(D["plate"][d][0])] for d in dst])
assert [D["base"][d][2] for d in dst] == [92, 100]
# the January slice of the year must agree with s3
for d in sorted(dbj):
    assert abs(D["plate"][d][0] - dpj[d][0]) < 1e-6, d

# s8: AHU-T5 with the controller swap
t5t, g5 = load_folder(T5F, "AHU-T5", *FEB, codes=["SAT", "OAT", "SAF"])
d5 = R.local_dates(t5t)
b5 = R.baseline_heat(g5["SAT"], g5["OAT"], g5["SAF"])
db5 = R.daily(d5, b5)
wcsv(T / "s8_daily_t5_feb.csv", ["date", "coil_kwh", "slots"], [[str(d), f2(db5[d][0]), db5[d][1]] for d in sorted(db5)])
_, _, ch = R.read_niagara(T5F / "AHU-T5_SAT.csv")
wcsv(T / "s8_unit_changes.csv", ["point", "from_unit", "to_unit", "first_local"],
     [["SAT", "degC" if a == "°C" else a, "degF" if b == "°F" else b, f"{u.astimezone(LON):%Y-%m-%d %H:%M}"] for u, a, b in ch])
assert len(ch) == 1
tc, gc = load_folder(C / "AHU-T3_degF", "AHU-T3", dt.datetime(2025, 1, 6, tzinfo=LON), dt.datetime(2025, 1, 8, tzinfo=LON))
dc = R.local_dates(tc)
pc = R.daily(dc, R.sensible_recovery(0.7, gc["SAT"], gc["OAT"], gc["EAT"], gc["SAF"], gc["EAF"]))
wcsv(T / "s8_degf_plate.csv", ["date", "plate_kwh"], [[str(d), f2(pc[d][0])] for d in sorted(pc)])
for d in pc:
    assert abs(pc[d][0] - dpj[d][0]) < 0.05 * max(1, dpj[d][0]), d


# s9: correlated sensor bias propagation (January, AHU-T3)
GROUPS = {"CAL-A": (["OAT"], 0.3, "abs"), "CAL-B": (["SAT", "EAT"], 0.2, "abs"), "CAL-F": (["SAF", "EAF"], 0.04, "rel"),
          "CAL-H1": (["OARH"], 2.0, "abs"), "CAL-H2": (["EARH"], 2.0, "abs")}


def quantities(g):
    b = R.baseline_heat(g["SAT"], g["OAT"], g["SAF"]).sum() * 0.25
    p = R.sensible_recovery(0.7, g["SAT"], g["OAT"], g["EAT"], g["SAF"], g["EAF"]).sum() * 0.25
    lat = R.latent_recovery(0.7, g["OAT"], g["OARH"], g["EAT"], g["EARH"], g["SAF"], g["EAF"]).sum() * 0.25
    return dict(baseline_kwh=b, plate_saving_kwh=p, plate_fraction=p / b, wheel_latent_kwh=lat)


def shifted(g, points, s, kind):
    h = dict(g)
    for p in points:
        h[p] = g[p] * (1 + s) if kind == "rel" else g[p] + s
    return h


def sigma(g, groups):
    base = quantities(g)
    var = {k: 0.0 for k in base}
    for pts, sd, kind in groups:
        up, dn = quantities(shifted(g, pts, sd, kind)), quantities(shifted(g, pts, -sd, kind))
        for k in base:
            var[k] += ((up[k] - dn[k]) / 2) ** 2
    return base, {k: math.sqrt(v) for k, v in var.items()}


base_q, sig_c = sigma(gj, list(GROUPS.values()))
_, sig_i = sigma(gj, [([p], sd, kind) for pts, sd, kind in GROUPS.values() for p in pts])
wcsv(T / "s9_uncertainty_jan.csv", ["quantity", "value", "sigma", "sigma_if_independent"],
     [[k, f"{base_q[k]:.4f}" if k == "plate_fraction" else f2(base_q[k]),
       f"{sig_c[k]:.4f}" if k == "plate_fraction" else f2(sig_c[k]),
       f"{sig_i[k]:.4f}" if k == "plate_fraction" else f2(sig_i[k])] for k in base_q])
assert sig_c["plate_fraction"] < 0.8 * sig_i["plate_fraction"], (sig_c, sig_i)
TRUTH["s9"] = {k: [base_q[k], sig_c[k], sig_i[k]] for k in base_q}
TRUTH["w_set"] = R.W_SET
w(T / "truth.json", json.dumps(TRUTH, indent=1, default=str) + "\n")
print("ok", TRUTH["s6_eps"], TRUTH["s6_eps_if_trip_included"], TRUTH["s5_earh_range"])
