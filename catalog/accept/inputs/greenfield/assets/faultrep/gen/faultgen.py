#!/usr/bin/env python3
"""faultrep asset generator: Arjun's relay-recording share (COMTRADE drops, relay list, settings change orders,
field notes, a year's archive, a bulk decade sample) plus the QA reference analysis that produces truth/.

Python 3 stdlib only, deterministic (random.Random seeded per recording from its name). Every rule the reference
analysis applies is stated in ideas/faultrep.md ("The analysis rules"); truth/ is what those rules give on the
quantised samples exactly as written to the DAT files.

usage: python3 -I gen/faultgen.py --out samples --truth truth --check-inputs check_inputs [--bulk]
"""
import argparse
import cmath
import csv
import datetime as dt
import hashlib
import io
import json
import math
import os
import random
import struct
from pathlib import Path

F = 50.0
W = 2 * math.pi * F
VN = 11000 / math.sqrt(3)  # phase-neutral RMS, 11 kV network

# --------------------------------------------------------------------------------------------- relay register
# relay_id, station code, station name, feeder, model, vendor, rec_dev_id, ct_primary, upstream, breaker
RELAYS = []


def _r(rid, st, stname, feeder, vendor, ct, up, brk):
    model = "SEL-751" if vendor == "A" else "REF615"
    dev = (rid.replace("-", "_") + ("_751" if vendor == "A" else "_REF615"))
    RELAYS.append(dict(relay_id=rid, station=st, station_name=stname, feeder=feeder, model=model, vendor=vendor,
                       rec_dev_id=dev, ct_primary=ct, ct_secondary=1, vt_primary=11000, vt_secondary=110,
                       upstream=up, breaker=brk))


for st, name, vendor, nf in (("EWD", "ELMWOOD ZS", "A", 7), ("HRD", "HARLOW ROAD ZS", "A", 7),
                             ("QHL", "QUARRY HILL ZS", "B", 4), ("SMH", "SALTMARSH ZS", "B", 4)):
    _r(f"{st}-INC1", st, name, "INC1", vendor, 1200, "", f"{st}-CB-I1")
    for k in range(1, nf + 1):
        _r(f"{st}-F{k:02d}", st, name, f"F{k:02d}", vendor, 600, f"{st}-INC1", f"{st}-CB-{k:02d}")
REL = {r["relay_id"]: r for r in RELAYS}

# --------------------------------------------------------------------------------------------- settings
CURVES = {  # name: (kind, k/A, alpha/p, B)
    "IEC-SI": ("iec", 0.14, 0.02, 0.0), "IEC-VI": ("iec", 13.5, 1.0, 0.0), "IEC-EI": ("iec", 80.0, 2.0, 0.0),
    "IEEE-MI": ("ieee", 0.0515, 0.02, 0.114), "IEEE-VI": ("ieee", 19.61, 2.0, 0.491),
    "IEEE-EI": ("ieee", 28.2, 2.0, 0.1217),
}


def curve_time(curve, mult, tms):
    kind, a, p, b = CURVES[curve]
    if kind == "iec":
        return tms * a / (mult ** p - 1)
    return tms * (a / (mult ** p - 1) + b)


def feeder_settings(pick, tms, inst, gpick, gtms, curve="IEC-SI", gcurve="IEC-SI"):
    return [("51P", "phase", curve, pick, tms, None), ("50P", "phase", "DT", inst, None, 0.0),
            ("51G", "ground", gcurve, gpick, gtms, None)]


def incomer_settings(pick, tms, gpick, gtms, curve="IEC-SI"):
    return [("51P", "phase", curve, pick, tms, None), ("51G", "ground", "IEC-SI", gpick, gtms, None)]


# change orders: (co id, relay, effective, reason, elements)
CHANGE_ORDERS = []


def _co(co, rid, eff, reason, els, entered=None):
    CHANGE_ORDERS.append(dict(co=co, relay=rid, effective=eff, reason=reason, elements=els,
                              entered=entered or eff[:10]))


def build_settings():
    n = 1
    for st in ("EWD", "HRD", "QHL", "SMH"):
        vendor_b = st in ("QHL", "SMH")
        for r in [x for x in RELAYS if x["station"] == st]:
            rid = r["relay_id"]
            if rid == "HRD-F07":
                continue  # commissioned without a settings record (s7 finds it)
            if r["feeder"] == "INC1":
                els = incomer_settings(1500, 0.30, 300, 0.35, "IEEE-MI" if vendor_b else "IEC-SI")
            else:
                k = int(r["feeder"][1:])
                curve = "IEC-VI" if (vendor_b and k % 2 == 0) else ("IEEE-MI" if vendor_b else "IEC-SI")
                tms = {"IEC-SI": 0.10, "IEC-VI": 0.20, "IEEE-MI": 0.30}[curve]
                els = feeder_settings(400 + 20 * (k % 3), tms, 3600, 80 + 10 * (k % 2), 0.15, curve)
            _co(f"CO-2025-{n:03d}", rid, "2025-06-02 06:00", "baseline settings audit 2025", els)
            n += 1
    # mid-period changes
    _co("CO-2026-014", "EWD-F03", "2026-04-15 06:00", "feeder extension to Northfield estate, regrade with EWD-INC1",
        feeder_settings(480, 0.12, 3600, 96, 0.15))
    _co("CO-2026-015", "EWD-F05", "2026-04-15 06:00", "conductor upgrade, raise pickup",
        feeder_settings(520, 0.10, 4000, 90, 0.15))
    _co("CO-2026-019", "HRD-INC1", "2026-05-01 06:00", "new 20 MVA transformer T1, incomer regraded",
        incomer_settings(1500, 0.08, 300, 0.35))
    _co("CO-2026-022", "QHL-F02", "2026-05-20 06:00", "curve change after coordination study",
        feeder_settings(420, 0.25, 3600, 80, 0.15, "IEC-VI"))


def settings_at(rid, when):
    best = None
    for c in CHANGE_ORDERS:
        if c["relay"] == rid and c["effective"] <= when:
            if best is None or c["effective"] > best["effective"] or (
                    c["effective"] == best["effective"] and c["entered"] > best["entered"]):
                best = c
    return best


def expected_time(els, iph, ignd):
    best = None
    for name, qty, curve, pick, tms, delay in els:
        cur = iph if qty == "phase" else ignd
        if pick is None or cur <= pick:
            continue
        t = delay if curve == "DT" else curve_time(curve, cur / pick, tms)
        if best is None or t < best[0]:
            best = (t, name)
    return best


# --------------------------------------------------------------------------------------------- synthesis
PH = {"A": 0.0, "B": -120.0, "C": 120.0}


def ph(mag, deg):
    return cmath.rect(mag, math.radians(deg))


def fault_phasors(ftype, i_f):
    """RMS phasors (A, B, C) of the fault current component, angle relative to phase-A voltage."""
    lag = 75.0
    out = {"A": 0j, "B": 0j, "C": 0j}
    gnd = ftype.endswith("G") and ftype != "G"
    phases = ftype.replace("G", "")
    if len(phases) == 1:
        out[phases] = ph(i_f, PH[phases] - lag)
    elif len(phases) == 2 and not gnd:
        p, q = phases[0], phases[1]
        ang = math.degrees(cmath.phase(ph(1, PH[p]) - ph(1, PH[q]))) - lag
        out[p] = ph(i_f, ang)
        out[q] = -out[p]
    elif len(phases) == 2:
        for p in phases:
            out[p] = ph(i_f, PH[p] - lag)
    else:
        for p in "ABC":
            out[p] = ph(i_f, PH[p] - lag)
    return out


class Rec:
    def __init__(self, name, relay, start, kind="fault", ftype="AG", i_f=2000.0, load=250.0, t_inc=0.1005,
                 trip=None, clear=0.050, length=1.0, fmt="ascii1999", down_clear=None, sat=None, tau=0.03,
                 inrush_pk=0.0, extra_load=0.0, ctrip=None):
        self.__dict__.update(locals())
        del self.__dict__["self"]
        r = REL[relay]
        self.r = r
        self.fs = 1600 if r["vendor"] == "A" else 2000
        self.N = int(self.fs / F)

    # -- time functions, t in seconds from the first sample
    def currents(self, t, rng):
        out = {}
        load = self.load + self.extra_load
        tf = self.t_inc
        t_open = None if self.trip is None else self.trip + self.clear
        for p in "ABC":
            pre = ph(load, PH[p] - 20.0)
            i_pre = math.sqrt(2) * abs(pre) * math.sin(W * t + cmath.phase(pre))
            out[p] = i_pre
        if self.kind == "manual":
            pass
        elif self.kind == "sotf":
            fp = fault_phasors(self.ftype, self.i_f)
            for p in "ABC":
                if t < tf or abs(fp[p]) == 0:
                    out[p] = 0.0
                else:
                    ac = math.sqrt(2) * abs(fp[p]) * math.sin(W * t + cmath.phase(fp[p]))
                    ac_tf = math.sqrt(2) * abs(fp[p]) * math.sin(W * tf + cmath.phase(fp[p]))
                    out[p] = ac - ac_tf * math.exp(-(t - tf) / self.tau)
        elif self.kind == "fault":
            fp = fault_phasors(self.ftype, self.i_f)
            if t >= tf and (self.down_clear is None or t < self.down_clear):
                for p in "ABC":
                    pre_ph = ph(load, PH[p] - 20.0)
                    tot = pre_ph + fp[p]
                    ac = math.sqrt(2) * abs(tot) * math.sin(W * t + cmath.phase(tot))
                    ac_tf = math.sqrt(2) * abs(tot) * math.sin(W * tf + cmath.phase(tot))
                    pre_tf = math.sqrt(2) * abs(pre_ph) * math.sin(W * tf + cmath.phase(pre_ph))
                    out[p] = ac + (pre_tf - ac_tf) * math.exp(-(t - tf) / self.tau)
        elif self.kind == "inrush":
            if t < tf:
                out = {p: 0.0 for p in "ABC"}
            else:
                dec = math.exp(-(t - tf) / 0.45)
                for k, p in enumerate("ABC"):
                    base = math.sin(W * (t - tf) + math.radians(PH[p] + 90))
                    sgn = 1 if k != 1 else -1
                    w = max(0.0, sgn * base - 0.35) / 0.65
                    lp = ph(18.0, PH[p] - 60)
                    out[p] = sgn * self.inrush_pk * dec * w + math.sqrt(2) * 18.0 * math.sin(W * t + cmath.phase(lp))
        if self.sat:
            for p in "ABC":
                out[p] = max(-self.sat, min(self.sat, out[p]))
        if t_open is not None and t >= t_open:
            out = {p: 0.0 for p in "ABC"}
        nz = 0.002 * 600
        for p in "ABC":
            out[p] += rng.gauss(0, nz)
        out["N"] = out["A"] + out["B"] + out["C"]
        return out

    def voltages(self, t, rng):
        faulted = ""
        if self.kind == "fault" and t >= self.t_inc and (self.down_clear is None or t < self.down_clear):
            faulted = self.ftype.replace("G", "")
        t_open = None if self.trip is None else self.trip + self.clear
        if t_open is not None and t >= t_open:
            faulted = ""
        out = {}
        for p in "ABC":
            m = VN * (0.35 if p in faulted else 1.0)
            out[p] = math.sqrt(2) * m * math.sin(W * t + math.radians(PH[p])) + rng.gauss(0, 0.002 * VN)
        return out

    def digital(self, t):
        t_open = None if self.trip is None else self.trip + self.clear
        trip = 1 if (self.trip is not None and self.trip <= t < t_open + 0.02) else 0
        if self.kind in ("inrush", "sotf"):
            closed = 1 if t >= self.t_inc - 0.004 else 0
        else:
            closed = 1
        if t_open is not None and t >= t_open:
            closed = 0
        pu = 1 if (self.kind != "manual" and t >= self.t_inc + 0.006 and (t_open is None or t < t_open)
                   and (self.down_clear is None or t < self.down_clear + 0.01)) else 0
        return trip, closed, pu


def sample_times(rec):
    n = int(round(rec.length * rec.fs))
    return [k / rec.fs for k in range(n)]


def synth(rec):
    rng = random.Random(int(hashlib.sha256(rec.name.encode()).hexdigest()[:12], 16))
    ts = sample_times(rec)
    rows = []
    for t in ts:
        i = rec.currents(t, rng)
        v = rec.voltages(t, rng)
        d = rec.digital(t)
        rows.append((t, [i["A"], i["B"], i["C"], i["N"], v["A"], v["B"], v["C"]], d))
    return rows


# --------------------------------------------------------------------------------------------- writers
def ch_names(vendor):
    if vendor == "A":
        return (["IA", "IB", "IC", "IN", "VA", "VB", "VC"], ["TRIP", "52A", "PU"])
    return (["IL1", "IL2", "IL3", "Io", "U1", "U2", "U3"], ["TRIP_OUT", "CB_CLOSED", "START"])


def fmt_dt(d, rev):
    if rev == 1999:
        return d.strftime("%d/%m/%Y,%H:%M:%S.%f")
    return d.strftime("%d/%m/%Y,%H:%M:%S.%f")


def quantise(rec, rows):
    """Return (scales, coded rows, values in primary units exactly as a reader recovers them)."""
    r = rec.r
    fmt = rec.fmt
    ctr = r["ct_primary"] / r["ct_secondary"]
    vtr = r["vt_primary"] / r["vt_secondary"]
    scales = []
    for k in range(7):
        is_i = k < 4
        if fmt in ("ascii1999", "bin1999"):  # secondary units, int16 range
            a = 0.002 if is_i else 0.01
            scales.append((a, 0.0, "S", ctr if is_i else vtr))
        elif fmt == "bin32_2013":
            scales.append((0.01 if is_i else 0.1, 0.0, "P", 1.0))
        elif fmt == "cff_bin":  # BINARY (int16) inside the .cff: coarse primary steps
            scales.append((0.5 if is_i else 1.0, 0.0, "P", 1.0))
        elif fmt == "cff_ascii":
            scales.append((0.1 if is_i else 1.0, 0.0, "P", 1.0))
        else:  # float32
            scales.append((1.0, 0.0, "P", 1.0))
    coded, prim = [], []
    for t, vals, d in rows:
        cs, ps = [], []
        for k, x in enumerate(vals):
            a, b, pss, ratio = scales[k]
            sec = x / ratio if pss == "S" else x
            if fmt == "float32_2013":
                c = struct.unpack("<f", struct.pack("<f", sec))[0]
                val = a * c + b
            else:
                c = int(round((sec - b) / a))
                if fmt in ("ascii1999", "bin1999", "cff_bin"):
                    c = max(-32767, min(32767, c))
                val = a * c + b
            cs.append(c)
            ps.append(val * ratio if pss == "S" else val)
        coded.append((t, cs, d))
        prim.append((t, ps, d))
    return scales, coded, prim


def cfg_text(rec, scales, rev):
    r = rec.r
    an, dg = ch_names(r["vendor"])
    n = len(rec._rows)
    lines = [f"{r['station_name']},{r['rec_dev_id']},{rev}", f"{len(an) + len(dg)},{len(an)}A,{len(dg)}D"]
    units = ["A"] * 4 + ["V"] * 4
    phs = ["A", "B", "C", "N", "A", "B", "C"] if r["vendor"] == "A" else ["L1", "L2", "L3", "N", "L1", "L2", "L3"]
    for k, name in enumerate(an):
        a, b, pss, _ = scales[k]
        is_i = k < 4
        prim = r["ct_primary"] if is_i else r["vt_primary"]
        sec = r["ct_secondary"] if is_i else r["vt_secondary"]
        if rec.fmt in ("ascii1999", "bin1999"):
            mn, mx = -32767, 32767
        elif rec.fmt == "float32_2013":
            mn, mx = 0, 0
        else:
            mn, mx = -99999, 99999
        a_s = f"{a:.6g}"
        lines.append(f"{k + 1},{name},{phs[k]},,{units[k]},{a_s},{b:g},0,{mn},{mx},{prim},{sec},{pss}")
    for k, name in enumerate(dg):
        lines.append(f"{k + 1},{name},,,0")
    lines.append(f"{F:g}")
    lines.append("1")
    lines.append(f"{rec.fs},{n}")
    first = rec.start - dt.timedelta(seconds=0.1)
    lines.append(fmt_dt(first, rev))
    lines.append(fmt_dt(rec.start, rev))
    ft = {"ascii1999": "ASCII", "bin1999": "BINARY", "bin32_2013": "BINARY32", "float32_2013": "FLOAT32",
          "cff_bin": "BINARY", "cff_ascii": "ASCII"}[rec.fmt]
    lines.append(ft)
    lines.append("1")
    if rev == 2013:
        lines.append("+10h00,+10h00" if r["vendor"] == "B" else "+10,+10")
        lines.append("0,0")
    return "\r\n".join(lines) + "\r\n"


def dat_bytes(rec, coded):
    fmt = rec.fmt
    out = io.BytesIO() if fmt not in ("ascii1999", "cff_ascii") else io.StringIO()
    for k, (t, cs, d) in enumerate(coded):
        ts = int(round(t * 1e6))
        if fmt in ("ascii1999", "cff_ascii"):
            out.write(",".join([str(k + 1), str(ts)] + [str(c) for c in cs] + [str(x) for x in d]) + "\r\n")
        else:
            word = d[0] | (d[1] << 1) | (d[2] << 2)
            if fmt in ("bin1999", "cff_bin"):
                out.write(struct.pack("<II" + "h" * 7 + "H", k + 1, ts, *cs, word))
            elif fmt == "bin32_2013":
                out.write(struct.pack("<II" + "i" * 7 + "H", k + 1, ts, *cs, word))
            else:
                out.write(struct.pack("<II" + "f" * 7 + "H", k + 1, ts, *cs, word))
    v = out.getvalue()
    return v.encode("ascii") if isinstance(v, str) else v


def file_stem(rec):
    r = rec.r
    s = rec.start
    if r["vendor"] == "A":  # IEEE C37.232 style name
        return f"{s:%y%m%d},{s:%H%M%S}{s.microsecond // 1000:03d},+10,{r['station']},{r['relay_id'].split('-')[1]}_SEL751,DNO"
    return f"{r['relay_id'].replace('-', '_')}_{s:%Y%m%d_%H%M%S}"


def write_rec(rec, folder):
    rows = synth(rec)
    rec._rows = rows
    scales, coded, prim = quantise(rec, rows)
    rec._prim = prim
    folder.mkdir(parents=True, exist_ok=True)
    stem = rec.stem if getattr(rec, "stem", None) else file_stem(rec)
    rec.stem = stem
    if rec.fmt.startswith("cff"):
        cfg = cfg_text(rec, scales, 2013)
        dat = dat_bytes(rec, coded)
        parts = [b"--- file type: CFG ---\r\n", cfg.encode("ascii"),
                 b"--- file type: INF ---\r\n", b"[Public Record_Information]\r\nsource=REF615 disturbance recorder\r\n",
                 b"--- file type: HDR ---\r\n", f"{rec.r['station_name']} {rec.r['feeder']}\r\n".encode()]
        if rec.fmt == "cff_ascii":
            parts += [b"--- file type: DAT ASCII ---\r\n", dat]
        else:
            parts += [f"--- file type: DAT BINARY: {len(dat)} ---\r\n".encode(), dat]
        (folder / f"{stem}.cff").write_bytes(b"".join(parts))
        return
    rev = 1999 if rec.fmt in ("ascii1999", "bin1999") else 2013
    ext_cfg, ext_dat = (".cfg", ".dat") if rec.r["vendor"] == "A" else (".CFG", ".DAT")
    (folder / f"{stem}{ext_cfg}").write_bytes(cfg_text(rec, scales, rev).encode("ascii"))
    if not getattr(rec, "no_dat", False):
        (folder / f"{stem}{ext_dat}").write_bytes(dat_bytes(rec, coded))


# --------------------------------------------------------------------------------------------- reference analysis
def dft(xs, n0, N, h=1):
    re = im = 0.0
    for k in range(N):
        a = 2 * math.pi * h * k / N
        re += xs[n0 + k] * math.cos(a)
        im -= xs[n0 + k] * math.sin(a)
    return math.sqrt(2) / N * math.hypot(re, im)


def analyse(rec):
    prim = rec._prim
    N = rec.N
    ct = rec.r["ct_primary"]
    chans = [[row[1][k] for row in prim] for k in range(7)]
    ts = [row[0] for row in prim]
    trip = [row[2][0] for row in prim]
    closed = [row[2][1] for row in prim]
    thr = 0.1 * ct
    inc = None
    first_trip = next((n for n, x in enumerate(trip) if x), len(ts))
    for n in range(N, first_trip):
        if any(abs(chans[k][n] - chans[k][n - N]) > thr for k in range(4)):
            inc = n
            break
    res = dict(relay=rec.relay, start=rec.start, inc=inc)
    trip_n = next((n for n, x in enumerate(trip) if x), None)
    open_n = None
    if trip_n is not None:
        open_n = next((n for n in range(trip_n, len(ts)) if not closed[n]), None)
    res["trip_s"] = None if trip_n is None else ts[trip_n]
    res["clear_s"] = None if (trip_n is None or open_n is None) else ts[open_n] - ts[trip_n]
    if inc is None:
        res.update(kind="none", ftype="", i_fault=0.0, i_pre=None, i_gnd=0.0, h2=0.0)
        return res
    res["inc_ms"] = (ts[inc] - 0.1) * 1000.0
    pre = [dft(chans[k], inc - N, N) if inc >= N else 0.0 for k in range(3)]
    flt = [dft(chans[k], inc + N, N) for k in range(4)]
    first = [(dft(chans[k], inc, N, 1), dft(chans[k], inc, N, 2)) for k in range(3)]
    h2 = max((b / a) for a, b in first if a > thr) if any(a > thr for a, _ in first) else 0.0
    res["h2"] = h2
    faulted = [p for k, p in enumerate("ABC") if flt[k] > max(2 * pre[k], 0.5 * ct)]
    gnd = flt[3] > 0.2 * max(flt[:3])
    ftype = "".join(faulted) + ("G" if gnd and len(faulted) < 3 else "")
    if len(faulted) == 3:
        ftype = "ABC"
    res.update(kind="fault", ftype=ftype, i_fault=max(flt[:3]), i_pre=max(pre), i_gnd=flt[3])
    res["inrush"] = h2 >= 0.15
    # time above a pickup (sliding one-cycle magnitude), used for relays that did not trip
    res["_chans"] = chans
    res["_ts"] = ts
    return res


def above_duration(res, rec, pickup):
    chans, ts, N, inc = res["_chans"], res["_ts"], rec.N, res["inc"]
    for n in range(inc + N, len(ts) - N + 1, 2):
        m = max(dft(chans[k], n - N, N) for k in range(3))
        if m < pickup:
            return ts[n] - ts[inc]
    return ts[-1] - ts[inc]


def verdict(rec, res, s6=False):
    """The s5 operation-review rule (s6: energisations are not faults)."""
    when = rec.start.strftime("%Y-%m-%d %H:%M")
    co = settings_at(rec.relay, when)
    tripped = res["trip_s"] is not None
    meas = None if (not tripped or res["inc"] is None) else res["trip_s"] - res["_ts"][res["inc"]]
    if s6 and res["kind"] == "fault" and res["inrush"]:
        return dict(verdict="energisation", measured=None, expected=None, element=None, co=co and co["co"])
    if co is None:
        return dict(verdict="no-settings", measured=meas, expected=None, element=None, co=None)
    if res["kind"] != "fault":
        return dict(verdict="unwanted" if tripped else "no-fault", measured=None, expected=None, element=None,
                    co=co["co"])
    e = expected_time(co["elements"], res["i_fault"], res["i_gnd"])
    if e is None:
        return dict(verdict="unwanted" if tripped else "no-op-ok", measured=meas, expected=None, element=None,
                    co=co["co"])
    exp, el = e
    if tripped:
        tol = max(0.040, 0.075 * exp)
        v = "correct" if abs(meas - exp) <= tol else ("slow" if meas > exp else "fast")
        return dict(verdict=v, measured=meas, expected=exp, element=el, co=co["co"])
    pick = min(x[3] for x in co["elements"] if x[1] == "phase" and x[3])
    d = above_duration(res, rec, pick)
    return dict(verdict="no-op-ok" if d < exp else "failed", measured=None, expected=exp, element=el, co=co["co"],
                above=d)


# --------------------------------------------------------------------------------------------- scenario
def T(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S.%f")


def op_for(rid, when, i_ph, i_g, factor=1.0, extra=0.018):
    co = settings_at(rid, when)
    if co is None:  # a relay without a settings record still trips (on whatever was set at commissioning)
        return 0.045 * factor + extra
    e = expected_time(co["elements"], i_ph, i_g)
    return e[0] * factor + extra


def fault_rec(name, rid, start, ftype, i_f, fmt, *, factor=1.0, extra=0.018, trip=True, length=None, clear=0.052,
              load=260.0, tau=0.03, sat=None, down_clear=None, extra_load=0.0, t_inc=0.1005):
    when = start[:16]
    i_g = i_f if "G" in ftype else 0.0
    if ftype in ("BCG", "ABG", "CAG"):
        i_g = i_f
    op = op_for(rid, when, i_f, i_g, factor, extra) if trip is True else (trip if trip else None)
    tr = None if op is None else t_inc + op
    if length is None:
        end = (tr + clear) if tr else (down_clear or t_inc + 0.3)
        length = min(2.4, math.ceil((end + 0.12) * 10) / 10)
    return Rec(name, rid, T(start), "fault", ftype, i_f, load, t_inc, tr, clear, length, fmt,
               down_clear=down_clear, sat=sat, tau=tau, extra_load=extra_load)


def scenario():
    S = {}
    # s1: March drop, SEL-751 only, 1999 ASCII + BINARY
    s1 = [
        fault_rec("s1a", "EWD-F02", "2026-03-03 07:42:18.406000", "AG", 1850, "ascii1999"),
        fault_rec("s1b", "EWD-F04", "2026-03-05 16:03:51.122000", "BC", 3300, "ascii1999"),
        fault_rec("s1c", "HRD-F01", "2026-03-09 11:20:07.930000", "CG", 1400, "bin1999"),
        fault_rec("s1d", "HRD-F05", "2026-03-12 02:15:44.018000", "ABC", 5200, "bin1999"),
        fault_rec("s1e", "EWD-F06", "2026-03-17 13:09:30.551000", "BG", 2200, "ascii1999"),
        Rec("s1f", "HRD-F03", T("2026-03-20 09:00:00.000000"), "manual", length=0.5, fmt="ascii1999", load=210.0),
        fault_rec("s1g", "HRD-F06", "2026-03-24 18:47:02.700000", "AB", 2900, "bin1999"),
        fault_rec("s1h", "EWD-F01", "2026-03-28 05:31:12.875000", "CA", 2600, "ascii1999"),
    ]
    S["s1"] = s1
    S["s1_orphan"] = fault_rec("s1o", "EWD-F07", "2026-03-30 21:12:40.300000", "AG", 1600, "ascii1999")
    S["s1_orphan"].no_dat = True
    # s2: April drop: types, DC offset, CT saturation, manual
    s2 = [
        fault_rec("s2a", "EWD-F03", "2026-04-02 10:12:33.100000", "AG", 2300, "ascii1999", tau=0.045),
        fault_rec("s2b", "EWD-F05", "2026-04-04 15:40:02.250000", "BC", 3800, "bin1999"),
        fault_rec("s2c", "HRD-F02", "2026-04-07 08:05:55.500000", "BCG", 3000, "bin1999"),
        fault_rec("s2d", "HRD-F04", "2026-04-09 22:51:19.010000", "ABC", 6100, "bin1999", tau=0.05),
        fault_rec("s2e", "EWD-F07", "2026-04-13 06:30:41.730000", "CG", 1200, "ascii1999", t_inc=0.1022),
        fault_rec("s2f", "HRD-F06", "2026-04-16 12:02:09.444000", "AB", 7400, "bin1999", sat=7400 * 1.414 * 0.62),
        Rec("s2g", "EWD-F02", T("2026-04-21 09:15:00.000000"), "manual", length=0.5, fmt="ascii1999", load=305.0),
        fault_rec("s2h", "EWD-F03", "2026-04-24 19:22:48.640000", "CA", 2700, "ascii1999"),
    ]
    S["s2"] = s2
    # s4: May drop, REF615 at QHL/SMH, 2013 BINARY32 / FLOAT32 / CFF
    s4 = [
        fault_rec("s4a", "QHL-F01", "2026-05-04 09:44:10.120000", "AG", 1700, "bin32_2013"),
        fault_rec("s4b", "QHL-F03", "2026-05-06 17:20:31.909000", "BC", 2600, "float32_2013"),
        fault_rec("s4c", "SMH-F02", "2026-05-11 04:02:56.300000", "ABC", 4400, "bin32_2013"),
        fault_rec("s4d", "SMH-F04", "2026-05-14 13:13:13.613000", "CAG", 2100, "float32_2013"),
        fault_rec("s4e", "QHL-F02", "2026-05-19 07:55:00.880000", "BG", 1500, "cff_bin"),
        fault_rec("s4f", "SMH-F01", "2026-05-25 20:48:27.050000", "AB", 3100, "cff_ascii"),
    ]
    S["s4"] = s4
    # s5: June events: feeder + incomer recordings
    s5 = []

    def ev(tag, feeder, inc_rid, start, ftype, i_f, fmt, ffactor=1.0, fextra=0.018, ftrip=True, inc_trip=False,
           inc_fmt=None, start_off=0.0034):
        st2 = (T(start) + dt.timedelta(seconds=start_off)).strftime("%Y-%m-%d %H:%M:%S.%f")
        if inc_trip:  # the feeder relay never trips; the incomer clears the fault as backup
            i = fault_rec(f"{tag}i", inc_rid, st2, ftype, i_f, inc_fmt or fmt, trip=None, extra_load=650.0,
                          t_inc=0.1005 - start_off, length=2.0)
            # trip the incomer at its expected time for the current it really measures (+18 ms relay time)
            i._rows = synth(i)
            i._prim = quantise(i, i._rows)[2]
            res = analyse(i)
            co = settings_at(inc_rid, st2[:16])
            i.trip = i.t_inc + expected_time(co["elements"], res["i_fault"], res["i_gnd"])[0] + 0.018
            i.length = min(2.4, math.ceil((i.trip + i.clear + 0.12) * 10) / 10)
            f = fault_rec(f"{tag}f", feeder, start, ftype, i_f, fmt, trip=None,
                          down_clear=i.trip + i.clear + start_off)
            f.length = max(f.length, i.length)
            s5.extend([f, i])
            return f, i
        f = fault_rec(f"{tag}f", feeder, start, ftype, i_f, fmt, factor=ffactor, extra=fextra, trip=ftrip)
        s5.append(f)
        clear_at = f.trip + f.clear if f.trip else None
        i = fault_rec(f"{tag}i", inc_rid, st2, ftype, i_f, inc_fmt or fmt, trip=None, extra_load=650.0,
                      down_clear=(clear_at - start_off) if clear_at else None, t_inc=0.1005 - start_off)
        i.length = max(i.length, f.length)
        s5.append(i)
        return f, i

    ev("e1", "EWD-F03", "EWD-INC1", "2026-06-02 08:14:20.200000", "AG", 2400, "ascii1999")
    ev("e2", "EWD-F05", "EWD-INC1", "2026-06-05 14:33:05.020000", "BC", 3100, "bin1999", ffactor=1.45, fextra=0.12)
    ev("e3", "HRD-F02", "HRD-INC1", "2026-06-09 03:12:44.800000", "ABC", 5200, "bin1999")
    ev("e4", "HRD-F04", "HRD-INC1", "2026-06-11 16:50:12.300000", "CG", 900, "bin1999")
    ev("e5", "QHL-F01", "QHL-INC1", "2026-06-16 11:05:31.500000", "AB", 3000, "bin32_2013", ftrip=None, inc_trip=True)
    ev("e6", "QHL-F02", "QHL-INC1", "2026-06-22 19:41:08.075000", "CG", 1900, "float32_2013", ffactor=0.5,
       fextra=0.0)
    ev("e9", "HRD-F06", "HRD-INC1", "2026-06-26 15:18:52.410000", "BC", 3300, "bin1999")
    unw = Rec("e7f", "EWD-F01", T("2026-06-24 10:02:11.500000"), "manual", load=280.0, length=0.6, fmt="ascii1999",
              trip=0.1305, clear=0.05)
    s5.append(unw)
    s5.append(fault_rec("e8f", "HRD-F07", "2026-06-28 06:22:40.900000", "CG", 1300, "bin1999", trip=0.42))
    S["s5"] = s5
    # s6: July energisations after the storm restoration + one switch-onto-fault + one normal fault
    def inrush(name, rid, start, pk, fmt):
        return Rec(name, rid, T(start), "inrush", "ABC", 0.0, 0.0, 0.1005, None, 0.05, 1.6, fmt, inrush_pk=pk)

    s6 = [
        inrush("s6a", "EWD-F02", "2026-07-06 06:02:11.000000", 2200.0, "ascii1999"),
        inrush("s6b", "EWD-F06", "2026-07-06 06:04:40.500000", 1900.0, "bin1999"),
        inrush("s6c", "HRD-F03", "2026-07-06 06:11:02.250000", 2600.0, "bin1999"),
        inrush("s6d", "QHL-F03", "2026-07-06 06:20:55.700000", 2100.0, "bin32_2013"),
    ]
    sotf = Rec("s6e", "HRD-F01", T("2026-07-06 06:31:15.000000"), "sotf", "ABC", 4800.0, 0.0, 0.1005,
               0.1005 + 0.034, 0.05, 0.4, "bin1999", tau=0.02)
    s6.append(sotf)
    s6.append(fault_rec("s6f", "EWD-F04", "2026-07-09 12:48:30.330000", "AG", 2000, "ascii1999"))
    S["s6"] = s6
    return S


# --------------------------------------------------------------------------------------------- outputs
def iso(d):
    return d.strftime("%Y-%m-%d %H:%M:%S.") + f"{d.microsecond // 1000:03d}"


def write_relays(path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["relay_id", "station", "station_name", "feeder", "model", "rec_dev_id", "ct_ratio", "vt_ratio",
                    "upstream_relay", "breaker_id"])
        for r in RELAYS:
            w.writerow([r["relay_id"], r["station"], r["station_name"].title().replace("Zs", "ZS"), r["feeder"],
                        r["model"], r["rec_dev_id"], f"{r['ct_primary']}/{r['ct_secondary']}",
                        f"{r['vt_primary']}/{r['vt_secondary']}", r["upstream"], r["breaker"]])


def co_text(c):
    r = REL[c["relay"]]
    lines = ["SETTINGS CHANGE ORDER        " + c["co"], "",
             f"Relay:       {c['relay']}   ({r["station_name"].title().replace(" Zs", " ZS")}, feeder {r['feeder']}, {r['model']})",
             f"Effective:   {c['effective']}",
             f"Issued:      {(dt.datetime.strptime(c['effective'][:10], '%Y-%m-%d') - dt.timedelta(days=14)):%Y-%m-%d}",
             "Prepared by: protection settings team",
             f"Reason:      {c['reason']}", "",
             "Element  Function               Curve     Pickup(A pri)  TMS/TD   Delay(s)",
             "-------  ---------------------  --------  -------------  -------  --------"]
    fn = {"51P": "phase overcurrent", "50P": "phase instantaneous", "51G": "earth fault",
          "50G": "earth instantaneous"}
    for name, qty, curve, pick, tms, delay in c["elements"]:
        lines.append(f"{name:<7}  {fn[name]:<21}  {curve:<8}  {pick:>13}  "
                     f"{('-' if tms is None else f'{tms:.2f}'):>7}  {('-' if delay is None else f'{delay:.2f}'):>8}")
    lines.append(f"{'50G':<7}  {fn['50G']:<21}  {'OFF':<8}")
    lines += ["", "Settings applied by field crew; relay settings file archived in the settings database.", ""]
    return "\r\n".join(lines)


def summary_row(rec, res):
    return dict(relay=rec.relay, trigger_time=iso(rec.start),
                fault_type=("none" if res["kind"] != "fault" else res["ftype"]),
                inception_ms=("" if res["inc"] is None else f"{res['inc_ms']:.1f}"),
                fault_current_a=("" if res["kind"] != "fault" else f"{res['i_fault']:.0f}"),
                prefault_current_a=("" if res.get("i_pre") is None else f"{res['i_pre']:.0f}"))


def write_csv(path, rows, header):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in header})


def events_of(recs):
    """Group by station, inception (or trigger) within 1.0 s of the event's first recording."""
    items = []
    for rec in recs:
        res = rec._res
        t0 = rec.start - dt.timedelta(seconds=0.1)
        tin = t0 + dt.timedelta(seconds=res["_ts"][res["inc"]]) if res["inc"] is not None else rec.start
        items.append((rec.r["station"], tin, rec))
    items.sort(key=lambda x: (x[0], x[1]))
    evs = []
    for st, tin, rec in items:
        if evs and evs[-1]["station"] == st and (tin - evs[-1]["t"]).total_seconds() <= 1.0:
            evs[-1]["recs"].append(rec)
        else:
            evs.append(dict(station=st, t=tin, recs=[rec]))
    return evs


def review_rows(recs, s6=False):
    rows = []
    for e in events_of(recs):
        if s6 and all(r._res["kind"] == "fault" and r._res["inrush"] for r in e["recs"]):
            for r in e["recs"]:
                rows.append(dict(relay=r.relay, trigger_time=iso(r.start), event_start=iso(e["t"]),
                                 verdict="energisation", in_queue="no"))
            continue
        vs = {r.relay: verdict(r, r._res, s6) for r in e["recs"]}
        for r in e["recs"]:
            v = vs[r.relay]
            row = dict(relay=r.relay, trigger_time=iso(r.start), event_start=iso(e["t"]), verdict=v["verdict"],
                       measured_s="" if v["measured"] is None else f"{v['measured']:.3f}",
                       expected_s="" if v["expected"] is None else f"{v['expected']:.3f}",
                       element=v["element"] or "", change_order=v["co"] or "", margin_s="", in_queue="yes")
            up = r.r["upstream"]
            if up in vs and v["measured"] is not None and r._res["kind"] == "fault":
                ur = [x for x in e["recs"] if x.relay == up][0]
                co = settings_at(up, ur.start.strftime("%Y-%m-%d %H:%M"))
                if co:
                    ue = expected_time(co["elements"], ur._res["i_fault"], ur._res["i_gnd"])
                    if ue:
                        row["margin_s"] = f"{ue[0] - v['measured']:.3f}"
                        row["margin_low"] = "yes" if ue[0] - v["measured"] < 0.30 else "no"
            rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--bulk", action="store_true", help="also write samples/bulk (s9, ~60 MB, not committed)")
    ap.add_argument("--only-bulk", action="store_true")
    a = ap.parse_args()
    out, truth, chk = Path(a.out), Path(a.truth), Path(a.check_inputs)
    build_settings()
    globals()["_OUT"], globals()["_TRUTH"] = str(out), str(truth)
    import faultbulk  # noqa: E402  (same folder)
    if a.only_bulk:
        faultbulk.write_bulk(out / "bulk", globals())
        return
    for p in (out, truth, chk):
        p.mkdir(parents=True, exist_ok=True)
    S = scenario()
    checks = {}
    write_relays(out / "relays.csv")
    (out / "README_share.txt").write_text(README_SHARE, newline="\r\n")
    # --- s1
    d1 = out / "drop/2026-03"
    for rec in S["s1"]:
        write_rec(rec, d1)
        rec._res = analyse(rec)
    write_rec(S["s1_orphan"], d1)
    resent = d1 / "resent"
    for rec in S["s1"][:2]:
        for ext in (".cfg", ".dat"):
            src = d1 / f"{rec.stem}{ext}"
            (resent / src.name).parent.mkdir(parents=True, exist_ok=True)
            (resent / src.name).write_bytes(src.read_bytes())
    reg = [dict(station=r.r["station"], relay=r.relay, trigger_time=iso(r.start), file_format=r.fmt)
           for r in S["s1"]]
    write_csv(truth / "s1_register.csv", reg, ["station", "relay", "trigger_time"])
    peaks = {}
    for rec in S["s1"]:
        prim = rec._prim
        peaks[rec.relay] = dict(IA=max(abs(x[1][0]) for x in prim), VA=max(abs(x[1][4]) for x in prim),
                                IN=max(abs(x[1][3]) for x in prim), samples=len(prim), stem=rec.stem)
    checks["s1"] = dict(recordings=len(S["s1"]), orphan=S["s1_orphan"].stem, peaks=peaks)
    # --- s2
    d2 = out / "drop/2026-04"
    for rec in S["s2"]:
        write_rec(rec, d2)
        rec._res = analyse(rec)
    hdr = ["relay", "trigger_time", "fault_type", "inception_ms", "fault_current_a", "prefault_current_a"]
    write_csv(truth / "s2_summary.csv", [summary_row(r, r._res) for r in S["s2"]], hdr)
    write_csv(truth / "s1_summary.csv", [summary_row(r, r._res) for r in S["s1"]], hdr)
    checks["s2"] = {r.relay + "@" + iso(r.start): dict(type=r._res["ftype"], i=round(r._res["i_fault"]),
                                                      inc_ms=round(r._res.get("inc_ms", 0), 1), stem=r.stem)
                    for r in S["s2"]}
    # --- s3 settings
    cod = out / "settings/change_orders"
    cod.mkdir(parents=True, exist_ok=True)
    for c in CHANGE_ORDERS:
        (cod / f"{c['co']}_{c['relay']}.txt").write_text(co_text(c), newline="")
    (out / "settings/curves.txt").write_text(CURVES_TXT, newline="\r\n")
    exp_cases = []
    for rid, cur, when in (("EWD-F03", 2400, "2026-04-10 12:00"), ("EWD-F03", 2400, "2026-04-20 12:00"),
                           ("EWD-F05", 3100, "2026-06-05 14:33"), ("HRD-F04", 4000, "2026-04-01 00:00"),
                           ("EWD-INC1", 2400, "2026-06-02 08:14"), ("EWD-F02", 5000, "2026-03-03 07:42"),
                           ("QHL-F01", 3000, "2026-05-01 00:00"), ("QHL-F02", 2000, "2026-05-10 00:00"),
                           ("QHL-F02", 2000, "2026-05-25 00:00")):
        co = settings_at(rid, when)
        e = expected_time(co["elements"], cur, 0.0)
        exp_cases.append(dict(relay=rid, current_a=cur, at=when, expected_s=round(e[0], 4), element=e[1],
                              change_order=co["co"]))
    gcase = settings_at("HRD-F04", "2026-06-11 16:50")
    ge = expected_time(gcase["elements"], 900, 900)
    exp_cases.append(dict(relay="HRD-F04", current_a=900, ground_a=900, at="2026-06-11 16:50",
                          expected_s=round(ge[0], 4), element=ge[1], change_order=gcase["co"]))
    checks["s3"] = exp_cases
    # --- s4
    d4 = out / "drop/2026-05"
    for rec in S["s4"]:
        write_rec(rec, d4)
        rec._res = analyse(rec)
    write_csv(truth / "s4_summary.csv", [summary_row(r, r._res) for r in S["s4"]], hdr)
    checks["s4"] = {r.relay: dict(stem=r.stem, fmt=r.fmt, IL1=max(abs(x[1][0]) for x in r._prim),
                                  IL2=max(abs(x[1][1]) for x in r._prim), U1=max(abs(x[1][4]) for x in r._prim))
                    for r in S["s4"]}
    (out / "vendor_notes").mkdir(exist_ok=True)
    (out / "vendor_notes/REF615_channels.txt").write_text(REF615_NOTE, newline="\r\n")
    # --- s5
    d5 = out / "drop/2026-06"
    for rec in S["s5"]:
        write_rec(rec, d5)
        rec._res = analyse(rec)
    rv_hdr = ["relay", "trigger_time", "verdict", "measured_s", "expected_s", "margin_s", "margin_low"]
    rv5 = review_rows(S["s5"])
    write_csv(truth / "s5_review.csv", rv5, rv_hdr)
    checks["s5"] = dict(events=len(events_of(S["s5"])), verdicts={r["relay"]: r["verdict"] for r in rv5},
                        margins={r["relay"]: r["margin_s"] for r in rv5 if r["margin_s"]})
    # --- s6
    d6 = out / "drop/2026-07"
    for rec in S["s6"]:
        write_rec(rec, d6)
        rec._res = analyse(rec)
    (out / "field").mkdir(exist_ok=True)
    (out / "field/energisation_report_2026-07.txt").write_text(FIELD_REPORT, newline="\r\n")
    rv6 = review_rows(S["s6"], s6=True)
    write_csv(truth / "s6_review.csv", rv6, ["relay", "trigger_time", "verdict"])
    checks["s6"] = dict(h2={r.relay: round(r._res["h2"], 3) for r in S["s6"]},
                        verdicts={r["relay"]: r["verdict"] for r in rv6})
    # what s5's rule would have said for the energisations (for the notes)
    checks["s6"]["s5_rule"] = {r["relay"]: r["verdict"] for r in review_rows(S["s6"], s6=False)}
    # --- s7 archive
    import faultarchive  # noqa: E402
    arch = faultarchive.build(globals())
    checks["s7"] = arch["checks"]
    # --- s8 extract
    ex = []
    rec = S["s2"][0]
    t0 = rec._prim
    for t, vals, d in t0:
        rel = t - 0.1
        if -0.02 <= rel <= 0.06 + 1e-9:
            ex.append(dict(time_s=f"{rel:.6f}", IA=f"{vals[0]:.3f}", VA=f"{vals[4]:.2f}"))
    write_csv(truth / "s8_extract_EWD-F03.csv", ex, ["time_s", "IA", "VA"])
    checks["s8"] = dict(extract_stem=rec.stem, rows=len(ex))
    rec = [r for r in S["s4"] if r.relay == "QHL-F02"][0]
    ex2 = [dict(time_s=f"{t - 0.1:.6f}", IL1=f"{v[0]:.3f}", Io=f"{v[3]:.3f}") for t, v, d in rec._prim
           if 0.0 <= t - 0.1 <= 0.04 + 1e-9]
    write_csv(truth / "s8_extract_QHL-F02.csv", ex2, ["time_s", "IL1", "Io"])
    checks["s8"]["cff_stem"] = rec.stem
    (out / "notes").mkdir(exist_ok=True)
    (out / "notes/register_disk_usage_2026-09.txt").write_text(DISK_NOTE, newline="\r\n")
    # --- s10 settings database export with a retro correction
    s10 = faultarchive.settings_export(globals(), out, truth, S)
    checks["s10"] = s10
    # check inputs
    bad = chk / "drop_bad"
    bad.mkdir(parents=True, exist_ok=True)
    (bad / "260331,101010101,+10,EWD,F02_SEL751,DNO.cfg").write_text(
        "ELMWOOD ZS,EWD_F02_751,1999\r\n7,4A,3D\r\n1,IA,A,,A,0.002,0,0,-32767,32767,600,1,S\r\n", newline="")
    (bad / "260331,101010101,+10,EWD,F02_SEL751,DNO.dat").write_bytes(b"\x00" * 10)
    faultbulk.write_bulk(out / "bulk", globals(), truth, write=a.bulk)
    (truth / "checks.json").write_text(json.dumps(checks, indent=1, default=str, sort_keys=True) + "\n")


def sys_mod():
    return globals()


README_SHARE = """Protection recordings share (\\\\fileserv\\protection\\recordings), working copy
==========================================================================

drop/<yyyy-mm>/   whatever the relays' disturbance recorders pushed that month (SCADA file transfer).
                  SEL-751 feeder relays (Elmwood, Harlow Road) name files the IEEE C37.232 way:
                  yymmdd,hhmmssmmm,tz,station,device,company.cfg/.dat. Old relays send ASCII DAT, the newer
                  firmware sends BINARY. Re-sent files land in a 'resent' subfolder - same content.
relays.csv        the relay list from the asset system: one row per relay, CT and VT ratios as primary/secondary,
                  the relay upstream of each feeder (the transformer incomer), the breaker it trips.
settings/         settings change orders as issued (one text file per change order) and the curve sheet.
field/, notes/    reports and notes from the field and the team.

Times in the recordings are local (AEST, +10). The network is 11 kV, 50 Hz. Rated CT primary current is
the first number of the CT ratio.
"""

CURVES_TXT = """Inverse-time curves used on our network (public equations)
==========================================================

IEC 60255-151 (TMS = time multiplier setting, M = I / Ipickup, operate when M > 1):
  IEC-SI  standard inverse      t = TMS * 0.14 / (M^0.02 - 1)
  IEC-VI  very inverse          t = TMS * 13.5 / (M - 1)
  IEC-EI  extremely inverse     t = TMS * 80   / (M^2 - 1)

IEEE C37.112 (TD = time dial):
  IEEE-MI moderately inverse    t = TD * (0.0515 / (M^0.02 - 1) + 0.114)
  IEEE-VI very inverse          t = TD * (19.61  / (M^2 - 1)    + 0.491)
  IEEE-EI extremely inverse     t = TD * (28.2   / (M^2 - 1)    + 0.1217)

DT  definite time: operates after the set delay when I > pickup.
Phase elements (51P, 50P) see the highest phase current; earth elements (51G, 50G) see the residual current
(the IN / Io channel). The relay operates on whichever element is fastest.
"""

REF615_NOTE = """REF615 disturbance recorder exports (Quarry Hill, Saltmarsh) - notes from commissioning
=======================================================================================

COMTRADE 2013 (rev_year 2013). Analogue channels in PRIMARY units (PS flag P):
  IL1, IL2, IL3  phase currents     = our IA, IB, IC
  Io             residual current   = our IN
  U1, U2, U3     phase voltages     = our VA, VB, VC
Binary channels: TRIP_OUT (trip command) = TRIP, CB_CLOSED (breaker closed) = 52A, START = PU.
Data file types seen: BINARY32 and FLOAT32 (.CFG/.DAT, upper case), and from the Saltmarsh units the single-file
.cff form (CFG, INF, HDR and DAT sections in one file). The time_code line says +10h00.
Sample rate 2000 Hz (40 per cycle); the SEL-751s record 1600 Hz (32 per cycle).
"""

FIELD_REPORT = """Field report FR-2026-031   Network restoration after the 4 July storm
=====================================================================

On Monday 6 July the crews re-energised feeders that had been off for up to two days (cold load, all the
distribution transformers magnetising at once). Every re-energisation produced a disturbance recording.
These recordings are attached (drop/2026-07/). None of them is a fault: the relays saw transformer inrush
(they restrain on second harmonic) and did not trip, which is correct.

The register put them in as three-phase faults and they now sit in the review queue and in the fault counts.
Please keep energisations out of the fault statistics and the review queue, but keep the recordings.
Note HRD-F01 at 06:31 closed onto a fault (tree on the line) and tripped: that one IS a fault.

Rule of thumb from the relay manuals: inrush has a second-harmonic content of 15 % or more of the fundamental
in the first cycle; fault current, even fully offset, stays well below that.
"""

DISK_NOTE = """Register disk usage, 2026-09-14 (du -sh on the register folder after the August catch-up)

  index/           41M
  recordings/     312M   (the COMTRADE files themselves)
  plots/          598M   (one SVG per recording)
  summaries/       22M

Nobody opens the SVGs: we all look at recordings in SEL SynchroWAVe or the REF615 tool, which zoom and
overlay channels properly. What we do need, a few times a week, is a quick CSV of two or three channels
over a time window to paste into a report or a settings study.
"""

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
