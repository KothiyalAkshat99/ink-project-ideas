"""Reference calculations for hrcompare truth (numpy only). Follows samples/ahu/ESTATES_METHOD.md exactly.

Readers for the two BMS export styles (Trend 963 point exports and Niagara history exports), the 15-minute
sample-and-hold grid in UTC with local-date days, psychrometrics, baseline coil and humidifier loads, plate /
wheel / run-around options, the gas meter conversion, effectiveness fitting and bias propagation.
"""
import csv
import datetime as dt
import math
import re
from zoneinfo import ZoneInfo

import numpy as np

LON = ZoneInfo("Europe/London")
UTC = dt.timezone.utc
RHO = 1.2          # kg/m3, fixed
CP = 1.006         # kJ/kgK
HFG = 2501.0       # kJ/kg
P_ATM = 1013.25    # hPa
FAN_GAIN = 1.0     # K, supply fan after the heating coil
BOILER_EFF = 0.86
HOLD = 3600        # s, oldest reading a grid slot may use
SLOT = 900         # s
W_SET_T, W_SET_RH = 19.0, 40.0


def psat(t):
    return 6.112 * np.exp(17.62 * t / (243.12 + t))


def w_of(t, rh):
    pw = rh / 100.0 * psat(t)
    return 0.621945 * pw / (P_ATM - pw)


W_SET = float(w_of(np.array(W_SET_T), np.array(W_SET_RH)))


# ------------------------------------------------------------------ readers
def _local_to_utc(naive_list):
    """local wall-clock datetimes in file order -> aware UTC; a repeated hour is BST the first time, GMT after."""
    out = []
    seen_fold = False
    prev = None
    for t in naive_list:
        if prev is not None and t < prev:          # clocks went back: we are in the repeated hour now
            seen_fold = True
        fold = 1 if seen_fold and _ambiguous(t) else 0
        if not _ambiguous(t):
            seen_fold = False
        out.append(t.replace(tzinfo=LON, fold=fold).astimezone(UTC))
        prev = t
    return out


def _ambiguous(t):
    a = t.replace(tzinfo=LON, fold=0).utcoffset()
    b = t.replace(tzinfo=LON, fold=1).utcoffset()
    return a != b


UNIT_FACT = {"degC": ("C", 1.0, 0.0), "°C": ("C", 1.0, 0.0), "degF": ("F", None, None), "°F": ("F", None, None),
             "%RH": ("%", 1.0, 0.0), "%": ("%", 1.0, 0.0), "m3/h": ("m3h", 1.0, 0.0), "m³/h": ("m3h", 1.0, 0.0),
             "l/s": ("m3h", 3.6, 0.0), "L/s": ("m3h", 3.6, 0.0), "0=Off 1=On": ("state", 1.0, 0.0)}


def to_si(v, unit):
    if unit in ("degF", "°F"):
        return (v - 32.0) * 5.0 / 9.0
    return v * UNIT_FACT[unit][1]


def read_trend(path):
    """Trend 963 point export -> (meta, [(utc, value_si)], unit changes)"""
    meta, rows = {}, []
    with open(path, newline="", encoding="utf-8") as f:
        lines = f.read().splitlines()
    i = 0
    while not lines[i].startswith("Date,Time,Value"):
        k, _, v = lines[i].partition(",")
        meta[k] = v
        i += 1
    unit = meta["Units"]
    naive = []
    vals = []
    for ln in lines[i + 1:]:
        if not ln.strip():
            continue
        d, t, v = ln.split(",")
        naive.append(dt.datetime.strptime(d + " " + t, "%d/%m/%Y %H:%M:%S"))
        vals.append(to_si(float(v), unit))
    utc = _local_to_utc(naive)
    return meta, list(zip(utc, vals)), []


def read_niagara(path):
    """Niagara history export: Timestamp,Trend Flags,Status,Value with the unit inside the value."""
    meta, rows, changes = {}, [], []
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        meta["Point"] = hdr[0].split("=", 1)[1] if hdr[0].startswith("History=") else ""
        cols = next(rd)
        last_unit = None
        for r in rd:
            if not r:
                continue
            ts, flags, status, val = r
            if status.strip("{} ") not in ("ok",):
                continue
            m = re.match(r"\s*(-?[\d.]+)\s*(\S+)\s*$", val)
            v, unit = float(m.group(1)), m.group(2)
            t = dt.datetime.strptime(ts.rsplit(" ", 1)[0], "%d-%b-%y %I:%M:%S %p")
            zone = ts.rsplit(" ", 1)[1]
            off = dt.timedelta(hours=1) if zone == "BST" else dt.timedelta(0)
            u = (t - off).replace(tzinfo=UTC)
            if last_unit is not None and unit != last_unit:
                changes.append((u, last_unit, unit))
            last_unit = unit
            rows.append((u, to_si(v, unit)))
    return meta, rows, changes


def grid(rows, start_utc, end_utc):
    """latest reading at or before each slot, no older than HOLD; NaN otherwise. Returns (times, values)."""
    n = int((end_utc - start_utc).total_seconds() // SLOT)
    times = [start_utc + dt.timedelta(seconds=SLOT * k) for k in range(n)]
    ts = np.array([(t - start_utc).total_seconds() for t, _ in rows])
    vs = np.array([v for _, v in rows])
    order = np.argsort(ts, kind="stable")
    ts, vs = ts[order], vs[order]
    g = np.arange(n) * SLOT
    idx = np.searchsorted(ts, g, side="right") - 1
    out = np.full(n, np.nan)
    ok = idx >= 0
    age = np.where(ok, g - ts[np.clip(idx, 0, None)], np.inf)
    good = ok & (age <= HOLD)
    out[good] = vs[idx[good]]
    return times, out


def local_dates(times):
    return [t.astimezone(LON).date() for t in times]


# ------------------------------------------------------------------ loads (kW per slot)
def baseline_heat(sat, oat, saf):
    return RHO * CP * saf / 3600.0 * np.maximum(0.0, sat - FAN_GAIN - oat)


def baseline_latent(oat, oarh, saf):
    return RHO * HFG * saf / 3600.0 * np.maximum(0.0, W_SET - w_of(oat, oarh))


def sensible_recovery(eff, sat, oat, eat, saf, eaf):
    vmin = np.minimum(saf, eaf)
    q = eff * RHO * CP * vmin / 3600.0 * np.maximum(0.0, eat - oat)
    return np.minimum(q, baseline_heat(sat, oat, saf))


def latent_recovery(eff_l, oat, oarh, ear, earh, saf, eaf):
    vmin = np.minimum(saf, eaf)
    w_oa, w_ea = w_of(oat, oarh), w_of(ear, earh)
    m = eff_l * RHO * vmin / 3600.0 * np.maximum(0.0, w_ea - w_oa) * HFG
    return np.minimum(m, baseline_latent(oat, oarh, saf))


def daily(dates, kw):
    """sum kWh per local date over slots with a value; returns dict date -> (kwh, n_slots_with_value, n_slots)"""
    out = {}
    for d, v in zip(dates, kw):
        e = out.setdefault(d, [0.0, 0, 0])
        e[2] += 1
        if not np.isnan(v):
            e[0] += v * SLOT / 3600.0
            e[1] += 1
    return out


def gas_kwh(m3, cv):
    return m3 * 1.02264 * cv / 3.6


def fit_eff(x, y):
    return float(np.sum(x * y) / np.sum(x * x))
