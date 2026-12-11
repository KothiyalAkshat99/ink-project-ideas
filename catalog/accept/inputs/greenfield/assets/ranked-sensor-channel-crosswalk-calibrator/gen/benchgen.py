#!/usr/bin/env python3
"""Generate Tomasz's bench/ and bench2/ folders (DAQ captures, stimulus schedules, notes, INI files), the check-time
inputs and the truth for chanmap. Stdlib only, seeded, deterministic:

    python3 -I gen/benchgen.py --seed 4120 --out .

writes samples/, check_inputs/ and truth/ under --out (the asset folder).

Signal model per physical channel (volts at the DAQ input):
    v(t) = zero_v + drift * t + hum * sin(2*pi*50*t + phase) + white noise + sensor(t)
sensor(t) follows its physical quantity through a first-order lag (pressure: rise tau 0.40 s, fall 0.20 s;
thermocouple probe: heat tau 2.5 s, cool 6 s) and the transducer's true gain/offset (value = gain * V + offset).
Counts = round(V * 32768 / range), clipped to int16.
"""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import random
import struct
from array import array

RANGE_V = 10.0
UTC = dt.timezone.utc
CEST = dt.timezone(dt.timedelta(hours=2))

# ---- the bench's sensors (true transfer functions; the old INI holds last November's values) -----------------------
SENSORS = {
    # name: (kind, unit, true_gain, true_offset, serial, rest_value)
    "P1": ("p", "bar", 40.112, -0.38, "S20-1104187", 0.0),
    "P2": ("p", "bar", 39.874, 0.21, "S20-1104190", 0.0),
    "P3": ("p", "bar", 40.236, -0.55, "S20-1121733", 0.0),
    "P4": ("p", "bar", 39.951, 0.12, "S20-1121736", 0.0),
    "T1": ("t", "degC", 50.21, -0.62, "TK-K-2207-01", 22.4),
    "T2": ("t", "degC", 49.86, 0.35, "TK-K-2207-02", 22.4),
    "T3": ("t", "degC", 50.07, -0.18, "TK-K-2207-03", 22.4),
    "T4": ("t", "degC", 49.93, 0.44, "TK-K-2207-04", 22.4),
}
ORDER = ["P1", "P2", "P3", "P4", "T1", "T2", "T3", "T4"]
STRAIGHT = {f"AI{i}": s for i, s in enumerate(ORDER)}
TAU = {"p": (0.40, 0.20), "t": (2.5, 6.0)}


class Chan:
    def __init__(self, rng, sensor, noise=0.0022, hum=None, drift=None):
        self.sensor = sensor
        kind = SENSORS[sensor][0] if sensor else "t"
        self.noise = noise
        self.hum = hum if hum is not None else rng.uniform(0.012, 0.030)
        self.phase = rng.uniform(0, 2 * math.pi)
        if drift is None:
            drift = rng.uniform(-0.5, 0.5) * 1e-3 / 60 if kind == "p" else rng.uniform(0.4, 0.9) * 1e-3 / 60
        self.drift = drift
        self.zero = rng.uniform(-0.004, 0.004)


def build_capture(rng, rate, dur, wiring, events, floating=(), stuck=None, crosstalk=None):
    """wiring: AIx -> sensor or None. events: list of (sensor, t_on, t_off, value) actual physical stimuli.
    floating: channels left open (no sensor signal, big noise+hum). stuck: {AIx: volts} (over-range).
    crosstalk: (from_sensor, to_sensor, fraction) thermal coupling in the dry block. Returns frames (list of lists)."""
    n = int(round(dur * rate))
    chans = sorted(wiring, key=lambda c: int(c[2:]))
    cs = {}
    for c in chans:
        s = wiring[c]
        if c in floating:
            cs[c] = Chan(rng, s, noise=0.015, hum=0.080, drift=0.0)
        else:
            cs[c] = Chan(rng, s)
    # physical trajectories per sensor
    traj = {}
    dt_ = 1.0 / rate
    for s in set(v for v in wiring.values() if v):
        kind, unit, g, off, ser, rest = SENSORS[s]
        up, down = TAU[kind]
        x = rest
        out = array("d")
        evs = [e for e in events if e[0] == s]
        for i in range(n):
            t = i * dt_
            target = rest
            for (_, a, b, val) in evs:
                if a <= t < b:
                    target = val
            tau = up if abs(target - rest) >= abs(x - rest) else down
            x += (target - x) * (1 - math.exp(-dt_ / tau))
            out.append(x)
        traj[s] = out
    if crosstalk:
        src, dst, frac = crosstalk
        if src in traj and dst in traj:
            rest = SENSORS[dst][5]
            base = SENSORS[src][5]
            # slow coupling: the neighbour hole warms a little while the source probe sits in the block
            y = 0.0
            o = traj[dst]
            for i in range(n):
                y += ((traj[src][i] - base) * frac - y) * (1 - math.exp(-dt_ / 4.0))
                o[i] = o[i] + y
    frames = []
    scale = 32768.0 / RANGE_V
    for i in range(n):
        t = i * dt_
        row = []
        for c in chans:
            ch = cs[c]
            if stuck and c in stuck:
                v = stuck[c]
            else:
                v = ch.zero + ch.drift * t + ch.hum * math.sin(2 * math.pi * 50 * t + ch.phase) + rng.gauss(0, ch.noise)
                s = wiring[c]
                if s and c not in floating:
                    kind, unit, g, off, ser, rest = SENSORS[s]
                    v += (traj[s][i] - off) / g
            cnt = int(round(v * scale))
            row.append(max(-32768, min(32767, cnt)))
        frames.append(row)
    return frames


def write_cap(path, frames, rate, start, bench, fixture, finalised=True, cut_bytes=None):
    nch = len(frames[0])
    hdr = bytearray(64)
    hdr[0:4] = b"BCAP"
    struct.pack_into("<HHII", hdr, 4, 2, nch, rate, len(frames) if finalised else 0)
    us = int(round(start.timestamp() * 1e6))
    struct.pack_into("<qfI", hdr, 16, us, RANGE_V, 1 if finalised else 0)
    hdr[32:32 + len(bench)] = bench.encode()
    hdr[48:48 + len(fixture)] = fixture.encode()
    body = array("h", [v for row in frames for v in row])
    if struct.pack("=h", 1) != struct.pack("<h", 1):
        body.byteswap()
    data = bytes(hdr) + body.tobytes()
    if cut_bytes is not None:
        data = data[:cut_bytes]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def read_frames(frames, rate):
    """volts per channel (list of arrays) from count frames."""
    nch = len(frames[0])
    k = RANGE_V / 32768.0
    return [array("d", (row[c] * k for row in frames)) for c in range(nch)]


# ---- reference analysis (the bench notes' rules) ----------------------------------------------------------------
def idx(t, rate):
    return int(math.ceil(t * rate - 1e-9))


def wmean(v, a, b, rate):
    i, j = max(0, idx(a, rate)), min(len(v), idx(b, rate))
    if j <= i:
        return None
    return sum(v[i:j]) / (j - i)


def wstats(v, a, b, rate):
    i, j = max(0, idx(a, rate)), min(len(v), idx(b, rate))
    seg = v[i:j]
    m = sum(seg) / len(seg)
    sd = math.sqrt(sum((x - m) ** 2 for x in seg) / len(seg))
    return {"n": len(seg), "mean": m, "min": min(seg), "max": max(seg), "std": sd}


def step_deltas(volts, rate, start, end, settle=3.0):
    out = []
    for v in volts:
        b = wmean(v, start - 2.0, start - 0.2, rate)
        s = wmean(v, end - settle, end, rate)
        out.append(None if b is None or s is None else s - b)
    return out


def saturated(v):
    lim = 32767 * RANGE_V / 32768.0
    return all(abs(x) >= lim - 1e-9 for x in v[: min(len(v), 2000)])


def analyse(volts, rate, steps, wiring_expected, chan_names):
    """steps: list of dicts (step, sensor, start, end). Returns the reference mapping report."""
    sat = {chan_names[c]: saturated(volts[c]) for c in range(len(volts))}
    res = []
    for st in steps:
        d = step_deltas(volts, rate, st["start"], st["end"])
        resp = [chan_names[c] for c, x in enumerate(d) if x is not None and x >= 0.5 and not sat[chan_names[c]]]
        res.append({"step": st["step"], "sensor": st["sensor"], "responding": resp,
                    "delta_v": {chan_names[c]: round(x, 4) for c, x in enumerate(d) if x is not None}})
    mapping, unverified, ambiguous = {}, [], {}
    for r in res:
        if len(r["responding"]) == 1:
            mapping[r["sensor"]] = r["responding"][0]
        elif not r["responding"]:
            unverified.append(r["sensor"])
        else:
            ambiguous[r["sensor"]] = r["responding"]
    exp = {s: c for c, s in wiring_expected.items() if s}
    moved = {s: {"expected": exp.get(s), "found": c} for s, c in mapping.items() if exp.get(s) != c}
    return {"steps": res, "mapping": mapping, "unverified": unverified, "ambiguous": ambiguous, "moved": moved,
            "saturated": [c for c, x in sat.items() if x]}


def fit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    g = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    o = my - g * mx
    resid = max(abs(g * x + o - y) for x, y in zip(xs, ys))
    return g, o, resid


# ---- writers for the persona's text files ---------------------------------------------------------------------
def pl(x, nd):
    return f"{x:.{nd}f}".replace(".", ",")


def write_stim(path, steps, note_map, bom=True):
    lines = ["step;sensor;start_s;end_s;ref;unit;note"]
    for st in steps:
        unit = "bar" if st["sensor"].startswith("P") else "°C"
        lines.append(f"{st['step']};{st['sensor']};{pl(st['start'], 1)};{pl(st['end'], 1)};"
                     f"{pl(st['ref'], 1) if st['ref'] != int(st['ref']) else int(st['ref'])};{unit};"
                     f"{note_map.get(st['sensor'], '')}")
    txt = "\r\n".join(lines) + "\r\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write((b"\xef\xbb\xbf" if bom else b"") + txt.encode("utf-8"))


NOTES = {"P1": "pompa ręczna, manometr wzorcowy", "P2": "pompa ręczna", "P3": "pompa ręczna", "P4": "pompa ręczna",
         "T1": "kalibrator suchy 150", "T2": "kalibrator suchy 150", "T3": "kalibrator suchy 150",
         "T4": "kalibrator suchy 150"}


def plan_mapping_run(rng, sensors=ORDER, t0=6.0, p_hold=10.0, t_hold=15.0, p_ref=100.0, t_ref=150.0):
    """Actual stimuli + the schedule as Tomasz typed it (window a bit inside the real hold)."""
    events, steps = [], []
    t = t0
    for k, s in enumerate(sensors, 1):
        kind = SENSORS[s][0]
        hold = p_hold if kind == "p" else t_hold
        ref = p_ref if kind == "p" else t_ref
        on = round(t + rng.uniform(-0.2, 0.2), 3)
        off = on + hold
        events.append((s, on, off, ref + (rng.uniform(-0.3, 0.3) if kind == "p" else rng.uniform(-0.4, 0.4))))
        ts = math.floor((on - rng.uniform(0.25, 0.55)) * 10) / 10
        te = math.floor((off - rng.uniform(0.15, 0.40)) * 10) / 10
        steps.append({"step": k, "sensor": s, "start": ts, "end": te, "ref": ref})
        t = off + (5.0 if kind == "p" else 9.0)
    return events, steps, t + 3.0


def ini_wiring(path, header, wiring, extra=None):
    lines = list(header)
    for c in sorted(wiring, key=lambda c: int(c.lstrip("AIN"))):
        s = wiring[c]
        lines.append(f"{c}={s if s else ''}")
    if extra:
        lines += extra
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\r\n") as f:
        f.write("\n".join(lines) + "\n")


def cal_ini(path, date, op, values, comment):
    lines = [f"; {comment}", "[General]", "Bench=BENCH3", f"Date={date}", f"Operator={op}", "Channels=8", ""]
    for i, s in enumerate(ORDER):
        kind, unit, g, off, ser, rest = SENSORS[s]
        gg, oo = values[s]
        lines += [f"[AI{i}]", f"Sensor={s}", f"Serial={ser}", f"Unit={'bar' if kind == 'p' else 'degC'}",
                  f"Gain={gg:.4f}", f"Offset={oo:.3f}", ""]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\r\n") as f:
        f.write("\n".join(lines))


def r4(x):
    return None if x is None else round(x, 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=4120)
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    S = os.path.join(a.out, "samples")
    CI = os.path.join(a.out, "check_inputs")
    TR = os.path.join(a.out, "truth")
    for d in (S, CI, TR):
        os.makedirs(d, exist_ok=True)
    truth = {}
    names8 = [f"AI{i}" for i in range(8)]

    def mapping_session(key, folder, stem, day, wiring, seed_off, rate=500, sensors=ORDER, fixture="FXA-VB12",
                        floating=(), stuck=None, crosstalk=None, expected=STRAIGHT, steps_override=None,
                        dst=S, stim_name=None, start_hm=(9, 14, 3.25), bom=True):
        rng = random.Random(a.seed + seed_off)
        events, steps, dur = plan_mapping_run(rng, sensors)
        if steps_override:
            events, steps, dur = steps_override(rng)
        fr = build_capture(rng, rate, dur, wiring, events, floating=floating, stuck=stuck, crosstalk=crosstalk)
        h, m, sec = start_hm
        start = dt.datetime(2026, 4, day, h, m, int(sec), int(round((sec % 1) * 1e6)), tzinfo=CEST).astimezone(UTC)
        cap = os.path.join(dst, folder, stem + ".cap")
        write_cap(cap, fr, rate, start, "BENCH3", fixture)
        write_stim(os.path.join(dst, folder, stim_name or f"stim_{stem.split('_')[1]}.csv"), steps, NOTES, bom=bom)
        v = read_frames(fr, rate)
        rep = analyse(v, rate, steps, expected, names8)
        rep["frames"] = len(fr)
        rep["rate"] = rate
        rep["start_utc"] = start.isoformat()
        rep["events"] = [{"sensor": e[0], "on": e[1], "off": e[2], "value": round(e[3], 2)} for e in events]
        rep["schedule"] = steps
        truth[key] = rep
        return fr, v, steps, rep

    # ---- s1: straight wiring, stats per window --------------------------------------------------------------
    fr, v, steps, rep = mapping_session("s1", "bench/2026-04-12", "bench3_0412", 12, dict(STRAIGHT), 1)
    stats = []
    for st in steps:
        for c in range(8):
            w = wstats(v[c], st["start"], st["end"], 500)
            stats.append({"step": st["step"], "sensor": st["sensor"], "channel": names8[c], "n": w["n"],
                          "mean_v": round(w["mean"], 5), "min_v": round(w["min"], 5), "max_v": round(w["max"], 5),
                          "std_v": round(w["std"], 5)})
    truth["s1"]["window_stats"] = stats
    assert rep["mapping"] == {s: c for c, s in STRAIGHT.items()}, json.dumps(rep["steps"][4:], indent=0)

    # ---- s2: P2/P3 swapped on purpose --------------------------------------------------------------------------
    w2 = dict(STRAIGHT)
    w2["AI1"], w2["AI2"] = "P3", "P2"
    _, v2, steps2, rep2 = mapping_session("s2", "bench/2026-04-14", "bench3_0414_swap", 14, w2, 2)
    assert rep2["moved"] == {"P2": {"expected": "AI1", "found": "AI2"}, "P3": {"expected": "AI2", "found": "AI1"}}
    # naive: window means (no baseline) argmax still fine here; the trap is in s3/s4/s5.
    # hidden variant: a cross-type swap AI0 <-> AI4 (P1 on the thermocouple input)
    w2b = dict(STRAIGHT)
    w2b["AI0"], w2b["AI4"] = "T1", "P1"
    _, _, _, rep2b = mapping_session("s2_cross", "s2", "swap_cross", 14, w2b, 22, dst=CI, stim_name="stim_cross.csv",
                                     start_hm=(13, 2, 11.5))
    assert rep2b["mapping"]["P1"] == "AI4" and rep2b["mapping"]["T1"] == "AI0"

    # ---- s3: T4 unplugged (floating input), P4 transmitter over-range (stuck at full scale) ----------------------
    _, v3, steps3, rep3 = mapping_session("s3", "bench/2026-04-16", "bench3_0416", 16, dict(STRAIGHT), 3,
                                          floating=("AI7",), stuck={"AI3": 10.6}, crosstalk=("T4", "T3", 0.025))
    # T4 is unplugged, but the probe moved in the block heats T3's neighbouring hole: add explicit coupling from
    # the T4 *event* (the T4 probe is not wired, so model the T3 hole warming during the T4 step)
    assert set(rep3["unverified"]) == {"P4", "T4"}, rep3
    t4 = [r for r in rep3["steps"] if r["sensor"] == "T4"][0]
    naive = max((abs(x), c) for c, x in t4["delta_v"].items())
    truth["s3"]["naive_t4_pick"] = naive[1]
    assert naive[1] == "AI6", naive

    # ---- s4: calibration: pressure on the manifold (dead-weight tester), thermocouples in the dry well ----------
    rng = random.Random(a.seed + 4)
    pts = [0, 50, 100, 200, 300, 400]
    ev, rows, t = [], [], 4.0
    for k, p in enumerate(pts, 1):
        on = round(t + rng.uniform(-0.2, 0.2), 3)
        off = on + 12.0
        val = p * (1 + rng.uniform(-2e-5, 2e-5))
        for s in ("P1", "P2", "P3", "P4"):
            ev.append((s, on, off, val))
        rows.append({"point": k, "ref": round(val, 3), "start": math.floor((on - rng.uniform(0.25, 0.5)) * 10) / 10,
                     "end": math.floor((off - rng.uniform(0.15, 0.4)) * 10) / 10})
        t = off + 4.0
    dur = t + 3.0
    # between points the manifold is vented to the next value: model holds back-to-back via rest 0 between holds
    frp = build_capture(rng, 500, dur, dict(STRAIGHT), ev)
    start = dt.datetime(2026, 4, 15, 7, 40, 12, 500000, tzinfo=UTC)
    write_cap(os.path.join(S, "bench/2026-04-15/cal_p_0415.cap"), frp, 500, start, "BENCH3", "FXA-VB12")
    with open(os.path.join(S, "bench/2026-04-15/deadweight_0415.csv"), "w", newline="\r\n") as f:
        f.write("; DH-Budenberg 580 dead-weight tester, weights cert. 2025-09, values corrected to local g\n")
        f.write("point;ref_bar;start_s;end_s\n")
        for r in rows:
            f.write(f"{r['point']};{pl(r['ref'], 3)};{pl(r['start'], 1)};{pl(r['end'], 1)}\n")
    vp = read_frames(frp, 500)
    cal = {}
    for c in range(4):
        s = ORDER[c]
        lim = 32767 * RANGE_V / 32768.0
        clipped = [r["point"] for r in rows
                   if any(abs(x) >= lim - 1e-9 for x in vp[c][idx(r["end"] - 3.0, 500):idx(r["end"], 500)])]
        use = [r for r in rows if r["point"] not in clipped]
        xs = [wmean(vp[c], r["end"] - 3.0, r["end"], 500) for r in use]
        xn = [wmean(vp[c], r["start"], r["end"], 500) for r in use]
        ys = [r["ref"] for r in use]
        g, o, res = fit(xs, ys)
        gn, on_, _ = fit(xn, ys)
        xa = [wmean(vp[c], r["end"] - 3.0, r["end"], 500) for r in rows]
        ga, oa, _ = fit(xa, [r["ref"] for r in rows])
        cal[s] = {"gain": round(g, 4), "offset": round(o, 3), "max_resid": round(res, 3),
                  "clipped_points": clipped, "gain_with_clipped": round(ga, 4),
                  "naive_gain": round(gn, 4), "naive_offset": round(on_, 3),
                  "true_gain": SENSORS[s][2], "true_offset": SENSORS[s][3]}
        assert abs(gn / g - 1) > 0.006, (s, g, gn)
    # dry well: 50 / 150 / 300 degC, all four probes in the well, well follows setpoint with tau 60 s
    rng = random.Random(a.seed + 5)
    rate = 100
    sets = [(0.0, 50.0), (260.0, 150.0), (540.0, 300.0)]
    dur = 860.0
    n = int(dur * rate)
    well = array("d")
    x = 22.4
    for i in range(n):
        tt = i / rate
        sp = 22.4
        for (t0, val) in sets:
            if tt >= t0 + 20:
                sp = val
        x += (sp - x) * (1 - math.exp(-1 / rate / 30.0))
        well.append(x)
    # probes follow the well (tau 2.5 s); pressure inputs idle
    chans = [Chan(rng, s) for s in ORDER]
    prob = {s: 22.4 for s in ORDER[4:]}
    frt = []
    scale = 32768 / RANGE_V
    for i in range(n):
        tt = i / rate
        row = []
        for c, s in enumerate(ORDER):
            ch = chans[c]
            vv = ch.zero + ch.drift * tt + ch.hum * math.sin(2 * math.pi * 50 * tt + ch.phase) + rng.gauss(0, ch.noise)
            kind, unit, g, off, ser, rest = SENSORS[s]
            if kind == "p":
                vv += (0.0 - off) / g
            else:
                prob[s] += (well[i] - prob[s]) * (1 - math.exp(-1 / rate / 2.5))
                vv += (prob[s] - off) / g
            row.append(max(-32768, min(32767, int(round(vv * scale)))))
        frt.append(row)
    start = dt.datetime(2026, 4, 15, 8, 5, 0, 0, tzinfo=UTC)
    write_cap(os.path.join(S, "bench/2026-04-15/cal_tc_0415.cap"), frt, rate, start, "BENCH3", "FXA-VB12")
    # the reference PRT readout marks "stable" windows; Tomasz copied them by hand
    wrows = []
    for k, (t0, val) in enumerate(sets, 1):
        # stable when the well is within 0.05 degC of setpoint for 20 s
        stable = None
        for i in range(int((t0 + 20) * rate), n):
            if abs(well[i] - val) < 0.05:
                stable = i / rate
                break
        end = stable + 30.0 if k < 3 else min(stable + 30.0, dur - 1)
        endi = int(end * rate)
        refv = sum(well[int((end - 3) * rate):endi]) / (endi - int((end - 3) * rate))
        wrows.append({"point": k, "ref": round(refv + rng.uniform(-0.01, 0.01), 2),
                      "start": math.floor(stable * 10) / 10, "end": math.floor(end * 10) / 10})
    with open(os.path.join(S, "bench/2026-04-15/drywell_0415.csv"), "w", newline="\r\n") as f:
        f.write("; Fluke 9144 well, reference PRT 5615 on the 1524 readout; windows = readout 'stable' flag\n")
        f.write("point;ref_degC;start_s;end_s\n")
        for r in wrows:
            f.write(f"{r['point']};{pl(r['ref'], 2)};{pl(r['start'], 1)};{pl(r['end'], 1)}\n")
    vt = read_frames(frt, rate)
    for c in range(4, 8):
        s = ORDER[c]
        xs = [wmean(vt[c], r["end"] - 3.0, r["end"], rate) for r in wrows]
        ys = [r["ref"] for r in wrows]
        g, o, res = fit(xs, ys)
        cal[s] = {"gain": round(g, 4), "offset": round(o, 3), "max_resid": round(res, 3),
                  "true_gain": SENSORS[s][2], "true_offset": SENSORS[s][3]}
    assert sorted(k for k, x in cal.items() if x.get("clipped_points")) == ["P1", "P2", "P4"], cal
    truth["s4"] = {"cal": cal, "deadweight": rows, "drywell": wrows}
    old = {"P1": (40.0310, -0.412), "P2": (39.9120, 0.180), "P3": (40.1980, -0.501), "P4": (40.0040, 0.095),
           "T1": (50.180, -0.55), "T2": (49.910, 0.30), "T3": (50.020, -0.22), "T4": (49.970, 0.40)}
    cal_ini(os.path.join(S, "bench/cal/cal_2025-11.ini"), "2025-11-03", "TW", old,
            "bench3 calibration - written by Kalibracja.vi 2025-11-03")
    truth["s4"]["old"] = {k: {"gain": v_[0], "offset": v_[1]} for k, v_ in old.items()}

    # ---- s5: overlapping pressure steps (P1/P2 swapped at the panel), exact valve times from the PLC log ---------
    def overlap_plan(rng):
        ev, st = [], []
        # (sensor, on, off): the sequencer opens P2 then P1 200 ms later (and P3 then P4); thermocouples as usual
        plan = [("P1", 30.2, 40.2), ("P2", 30.0, 40.0), ("P3", 60.0, 70.0), ("P4", 60.2, 70.2)]
        for k, (s, on, off) in enumerate(plan, 1):
            ev.append((s, on + 0.015, off + 0.015, 100.0 + rng.uniform(-0.3, 0.3)))
            st.append({"step": k, "sensor": s, "start": on, "end": off, "ref": 100.0, "on_exact": on,
                       "off_exact": off})
        t = 86.0
        for k, s in enumerate(ORDER[4:], 5):
            on = round(t + rng.uniform(-0.2, 0.2), 3)
            off = on + 15.0
            ev.append((s, on, off, 150 + rng.uniform(-0.4, 0.4)))
            st.append({"step": k, "sensor": s, "start": math.floor((on - 0.4) * 10) / 10,
                       "end": math.floor((off - 0.3) * 10) / 10, "ref": 150.0})
            t = off + 9.0
        return ev, st, t + 3.0

    w5 = dict(STRAIGHT)
    w5["AI0"], w5["AI1"] = "P2", "P1"
    _, v5, steps5, rep5 = mapping_session("s5", "bench/2026-04-17", "bench3_0417_overlap", 17, w5, 6,
                                          steps_override=overlap_plan, start_hm=(10, 21, 3.0))
    # the window rule cannot separate the overlapping pairs
    assert rep5["ambiguous"], rep5["ambiguous"]
    start5 = dt.datetime.fromisoformat(rep5["start_utc"])
    with open(os.path.join(S, "bench/2026-04-17/plc_valves_0417.log"), "w", newline="\n") as f:
        f.write("# S7-1200 valve sequencer log, bench 3, local time (CEST)\n")
        for st in steps5[:4]:
            for what, tt in (("OPEN", st["on_exact"]), ("CLOSE", st["off_exact"])):
                stamp = (start5 + dt.timedelta(seconds=tt)).astimezone(CEST)
                f.write(f"{stamp.strftime('%Y-%m-%d %H:%M:%S')}.{stamp.microsecond // 1000:03d} "
                        f"Q0.{int(st['sensor'][1]) - 1} VALVE_{st['sensor']} {what}\n")
    lines = sorted(open(os.path.join(S, "bench/2026-04-17/plc_valves_0417.log")).read().splitlines()[1:])
    with open(os.path.join(S, "bench/2026-04-17/plc_valves_0417.log"), "w", newline="\n") as f:
        f.write("# S7-1200 valve sequencer log, bench 3, local time (CEST)\n" + "\n".join(lines) + "\n")
    # exact-edge mapping truth: P1 -> AI1, P2 -> AI0 (panel swap), P3 -> AI2, P4 -> AI3
    truth["s5"]["exact_mapping"] = {"P1": "AI1", "P2": "AI0", "P3": "AI2", "P4": "AI3", "T1": "AI4", "T2": "AI5",
                                    "T3": "AI6", "T4": "AI7"}
    for st in steps5:
        st.pop("on_exact", None)
        st.pop("off_exact", None)
    # stim file written by mapping_session already contains the windows (typed = exact for the PLC steps)

    # ---- s6: T1 and T2 heated together (indistinguishable) -------------------------------------------------------
    def pair_plan(rng):
        ev, st = [], []
        t = 6.0
        for k, s in enumerate(["P1", "P2", "P3", "P4"], 1):
            on = round(t + rng.uniform(-0.2, 0.2), 3)
            ev.append((s, on, on + 10, 100 + rng.uniform(-0.3, 0.3)))
            st.append({"step": k, "sensor": s, "start": math.floor((on - 0.4) * 10) / 10,
                       "end": math.floor((on + 10 - 0.3) * 10) / 10, "ref": 100.0})
            t = on + 15
        on = round(t + 0.1, 3)
        val = 150 + rng.uniform(-0.3, 0.3)
        for s in ("T1", "T2"):
            ev.append((s, on, on + 15, val))
        st.append({"step": 5, "sensor": "T1", "start": math.floor((on - 0.4) * 10) / 10,
                   "end": math.floor((on + 14.7) * 10) / 10, "ref": 150.0})
        st.append({"step": 6, "sensor": "T2", "start": math.floor((on - 0.4) * 10) / 10,
                   "end": math.floor((on + 14.7) * 10) / 10, "ref": 150.0})
        t = on + 24
        for k, s in enumerate(["T3", "T4"], 7):
            on = round(t + rng.uniform(-0.2, 0.2), 3)
            ev.append((s, on, on + 15, 150 + rng.uniform(-0.3, 0.3)))
            st.append({"step": k, "sensor": s, "start": math.floor((on - 0.4) * 10) / 10,
                       "end": math.floor((on + 14.7) * 10) / 10, "ref": 150.0})
            t = on + 24
        return ev, st, t + 3.0

    _, _, _, rep6 = mapping_session("s6", "bench/2026-04-18", "bench3_0418_pair", 18, dict(STRAIGHT), 7,
                                    steps_override=pair_plan, start_hm=(8, 55, 40.0))
    assert set(rep6["ambiguous"]) == {"T1", "T2"} and sorted(rep6["ambiguous"]["T1"]) == ["AI4", "AI5"]

    # ---- s7: bench 2, LabJack T7 via Kipling CSV (T1/T2 swapped at bench 2's panel), with a 1.2 s USB gap -------
    rng = random.Random(a.seed + 8)
    sens7 = ["P1", "P2", "P3", "P4", "T1", "T2"]
    events, steps7, dur = plan_mapping_run(rng, sens7)
    w7 = {"AI0": "P1", "AI1": "P2", "AI2": "P3", "AI3": "P4", "AI4": "T2", "AI5": "T1"}
    rate7 = 100
    fr7 = build_capture(rng, rate7, dur, w7, events)
    v7 = read_frames(fr7, rate7)
    gap_a, gap_b = 41.37, 42.57  # rows missing (USB re-enumeration)
    kstart = dt.datetime(2026, 4, 20, 13, 5, 11, 204000)
    p7 = os.path.join(S, "bench2/2026-04-20/kipling_0420.csv")
    os.makedirs(os.path.dirname(p7), exist_ok=True)
    with open(p7, "w", newline="\r\n") as f:
        f.write("LabJack Kipling 3.3.1 Logger,T7,SN 470018744\n")
        f.write(f"Log Start,{kstart.strftime('%Y/%m/%d %H:%M:%S')}.{kstart.microsecond // 1000:03d}\n")
        f.write("Time [ms]," + ",".join(f"AIN{i} [V]" for i in range(6)) + "\n")
        for i in range(len(fr7)):
            tt = i / rate7
            if gap_a <= tt < gap_b:
                continue
            ms = i * 10 + (1 if i % 7 == 3 else 0)
            f.write(f"{ms}," + ",".join(f"{v7[c][i]:.6f}" for c in range(6)) + "\n")
    write_stim(os.path.join(S, "bench2/2026-04-20/stim_b2_0420.csv"), steps7, NOTES)
    names6 = [f"AIN{i}" for i in range(6)]
    # analyse on the rows actually present, by timestamp
    keep = [i for i in range(len(fr7)) if not (gap_a <= i / rate7 < gap_b)]
    exp7 = {f"AIN{i}": s for i, s in enumerate(sens7)}
    rep7 = analyse(v7, rate7, steps7, exp7, names6)
    assert rep7["moved"] == {"T1": {"expected": "AIN4", "found": "AIN5"}, "T2": {"expected": "AIN5", "found": "AIN4"}}

    def stats_ts(c, a_, b_):
        seg = [v7[c][i] for i in keep if a_ <= i / rate7 < b_]
        m = sum(seg) / len(seg)
        return len(seg), m

    st_after = [st for st in steps7 if st["start"] > gap_b][0]
    st_gap = [st for st in steps7 if st["start"] < gap_a < st["end"] or st["start"] < gap_b < st["end"]]
    # naive: time = row index * 10 ms
    rows_t = keep

    def stats_rowidx(c, a_, b_):
        seg = [v7[c][rows_t[j]] for j in range(len(rows_t)) if a_ <= j / rate7 < b_]
        return len(seg), sum(seg) / len(seg)

    ch_after = names6.index(rep7["mapping"][st_after["sensor"]])
    n1, m1 = stats_ts(ch_after, st_after["start"], st_after["end"])
    n2, m2 = stats_rowidx(ch_after, st_after["start"], st_after["end"])
    rep7["after_gap"] = {"step": st_after["step"], "sensor": st_after["sensor"], "channel": names6[ch_after],
                         "n": n1, "mean_v": round(m1, 5), "naive_rowindex_mean_v": round(m2, 5),
                         "gap_s": [gap_a, gap_b], "steps_spanning_gap": [s_["step"] for s_ in st_gap]}
    assert abs(m1 - m2) > 0.01
    rep7["schedule"] = steps7
    truth["s7"] = rep7
    ini_wiring(os.path.join(S, "bench2/wiring/bench2_wiring.ini"),
               ["; bench 2 patch panel as drawn on the cabinet door", "[Bench]", "Id=BENCH2", "DAQ=LabJack T7",
                "[Wiring]"], exp7)

    # ---- s8: fixtures A and B (B wires the block in reverse) -----------------------------------------------------
    fxa = dict(STRAIGHT)
    fxb = {"AI0": "P4", "AI1": "P3", "AI2": "P2", "AI3": "P1", "AI4": "T1", "AI5": "T2", "AI6": "T3", "AI7": "T4"}
    ini_wiring(os.path.join(S, "bench/fixtures/fixture_A.ini"),
               ["; fixture A: valve block VB-12, ports facing the operator", "[Fixture]", "Id=FXA-VB12",
                "Description=VB-12 endurance, A side", "[Wiring]"], fxa)
    ini_wiring(os.path.join(S, "bench/fixtures/fixture_B.ini"),
               ["; fixture B: same block turned round, manifold hoses cross over", "[Fixture]", "Id=FXB-VB12R",
                "Description=VB-12 endurance, B side (reversed)", "[Wiring]"], fxb)
    _, _, _, rep8b = mapping_session("s8_B", "bench/2026-04-21", "fixB_0421", 21, fxb, 9, fixture="FXB-VB12R",
                                     expected=fxb)
    assert rep8b["moved"] == {}
    _, _, _, rep8a = mapping_session("s8_A", "bench/2026-04-22", "fixA_0422", 22, fxa, 10, fixture="FXA-VB12",
                                     expected=fxa)
    assert rep8a["moved"] == {}
    _, _, _, rep8n = mapping_session("s8_nofix", "bench/2026-04-22", "nofix_0422", 22, fxb, 11, fixture="",
                                     expected=fxb, stim_name="stim_nofix_0422.csv", start_hm=(14, 30, 0.0))
    # hidden: fixture B capture with P1/P2 hoses crossed against fixture B
    wbx = dict(fxb)
    wbx["AI3"], wbx["AI2"] = "P2", "P1"
    _, _, _, rep8x = mapping_session("s8_Bcrossed", "s8", "fixB_crossed", 23, wbx, 12, fixture="FXB-VB12R",
                                     expected=fxb, dst=CI, stim_name="stim_fixB_crossed.csv", start_hm=(7, 50, 0.0))
    assert rep8x["moved"] == {"P1": {"expected": "AI3", "found": "AI2"}, "P2": {"expected": "AI2", "found": "AI3"}}

    # ---- s9: capture cut mid-stimulus (daemon killed: header not finalised, last frame partial) -------------------
    rng = random.Random(a.seed + 13)
    events, steps9, dur = plan_mapping_run(rng)
    fr9 = build_capture(rng, 500, dur, dict(STRAIGHT), events)
    cut_t = None
    st_cut = steps9[5]  # dies inside T2's hold, before its settle window
    cut_t = st_cut["start"] + 6.4
    nfull = int(cut_t * 500)
    cut_bytes = 64 + nfull * 16 + 6
    start = dt.datetime(2026, 4, 23, 6, 58, 30, 0, tzinfo=UTC)
    write_cap(os.path.join(S, "bench/2026-04-23/bench3_0423_cut.cap"), fr9, 500, start, "BENCH3", "FXA-VB12",
              finalised=False, cut_bytes=cut_bytes)
    write_stim(os.path.join(S, "bench/2026-04-23/stim_0423.csv"), steps9, NOTES)
    v9 = read_frames(fr9[:nfull], 500)
    cov = []
    for st in steps9:
        if st["end"] <= nfull / 500:
            c = "complete"
        elif st["start"] - 2.0 < nfull / 500:
            c = "partial"
        else:
            c = "not covered"
        cov.append({"step": st["step"], "sensor": st["sensor"], "coverage": c})
    rep9 = analyse(v9, 500, [s_ for s_, c in zip(steps9, cov) if c["coverage"] == "complete"], STRAIGHT, names8)
    truth["s9"] = {"frames_complete": nfull, "trailing_bytes": 6, "seconds": round(nfull / 500, 3),
                   "coverage": cov, "mapping": rep9["mapping"], "schedule": steps9}
    assert [c["coverage"] for c in cov].count("partial") == 1

    # ---- s10: daemon pre-run check (four 50-bar pulses from the PLC) ----------------------------------------------
    def pre_plan(rng):
        ev, st = [], []
        t = 3.0
        for k, s in enumerate(["P1", "P2", "P3", "P4"], 1):
            ev.append((s, t + 0.015, t + 6.015, 50 + rng.uniform(-0.2, 0.2)))
            st.append({"step": k, "sensor": s, "start": t, "end": t + 6.0, "ref": 50.0})
            t += 9.0
        return ev, st, t + 1.0

    pdir = "bench/precheck"
    _, _, _, rp = mapping_session("s10_ok", pdir, "precheck_0424", 24, dict(STRAIGHT), 14, steps_override=pre_plan,
                                  stim_name="precheck_stim.csv", start_hm=(6, 0, 5.0))
    ws = dict(STRAIGHT)
    ws["AI2"], ws["AI3"] = "P4", "P3"
    _, _, _, rs = mapping_session("s10_swapped", "s10", "precheck_swapped", 25, ws, 15, steps_override=pre_plan,
                                  dst=CI, stim_name="precheck_stim_copy.csv", start_hm=(6, 0, 7.0))
    _, _, _, rd = mapping_session("s10_dead", "s10", "precheck_dead", 26, dict(STRAIGHT), 16,
                                  steps_override=pre_plan, dst=CI, stim_name="precheck_stim_copy2.csv",
                                  floating=("AI1",), start_hm=(6, 0, 4.0))
    assert rs["moved"] and rd["unverified"] == ["P2"], (rs["moved"], rd["unverified"])
    for extra in ("precheck_stim_copy.csv", "precheck_stim_copy2.csv"):
        os.remove(os.path.join(CI, "s10", extra))
    rng = random.Random(a.seed + 17)
    new = {s: (round(SENSORS[s][2] * (1 + rng.uniform(-6e-4, 6e-4)), 4), round(SENSORS[s][3] + rng.uniform(-0.08, 0.08), 3))
           for s in ORDER}
    cal_ini(os.path.join(S, "bench/cal/cal_2026-04.ini"), "2026-04-24", "MK", new,
            "bench3 calibration - written by Kalibracja.vi 2026-04-24 after the fixture A rebuild")

    # ---- persona's notes ---------------------------------------------------------------------------------------
    notes = os.path.join(S, "bench/docs")
    os.makedirs(notes, exist_ok=True)
    with open(os.path.join(notes, "cap_header_spec.txt"), "w") as f:
        f.write(CAP_SPEC)
    with open(os.path.join(notes, "bench_notes.txt"), "w") as f:
        f.write(BENCH_NOTES)
    ini_wiring(os.path.join(S, "bench/wiring/bench3_wiring.ini"),
               ["; bench 3 patch panel as drawn on the cabinet door (fixture A)", "[Bench]", "Id=BENCH3",
                "DAQ=MCC USB-1608G", "[Wiring]"], STRAIGHT)

    with open(os.path.join(TR, "chanmap_truth.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


CAP_SPEC = """bench capture file (.cap) - written by benchcapd (our capture daemon), format version 2
---------------------------------------------------------------------------------------------
Everything little-endian (x86 bench PC). Header is 64 bytes, then frames until end of file.

offset size type      field
0      4    char[4]   magic "BCAP"
4      2    uint16    version (2; version 1 files had no fixture field, bytes 48-63 were zero)
6      2    uint16    number of channels (8 on bench 3: AI0..AI7 in order)
8      4    uint32    sample rate in Hz (per channel), usually 500; dry-well runs 100
12     4    uint32    number of frames - ONLY valid if flags bit 0 is set. benchcapd writes it when the
                      capture is closed cleanly; if the daemon dies it stays 0
16     8    int64     start time, microseconds since 1970-01-01 UTC (bench PC clock, NTP)
24     4    float32   input range in volts (10.0 = +/-10 V)
28     4    uint32    flags: bit 0 = file closed cleanly (frame count valid)
32     16   char[16]  bench id, NUL padded ("BENCH3")
48     16   char[16]  fixture id, NUL padded ("FXA-VB12"), empty if nobody typed one in

frame = one int16 (signed) per channel, channel 0 first. volts = counts * range / 32768.
sample i of a capture is at t = i / rate seconds after the start time.
"""

BENCH_NOTES = """bench 3 - how we check the wiring by hand (TW, last updated 2026-03)
--------------------------------------------------------------------
- stimulus schedule: I type it in Excel while poking (step;sensor;start_s;end_s;ref;unit;note), seconds from the
  start of the capture. Excel here writes ; and decimal comma. Times are from the stopwatch, so the window starts a
  bit before the real poke and ends a bit before I let go.
- baseline of a channel for a step = mean over the 2 s before the window start, stopping 0.2 s before it
  (so [start-2.0, start-0.2)).
- the value a channel settled at = mean over the last 3 s of the window ([end-3.0, end)). The dead-weight tester
  needs ~2 s to float and the thermocouples need ~10 s in the dry block, so never use the whole window.
- step of a channel = settled - baseline. All our pokes push the value UP, so a channel counts as reacting when
  its step is >= +0.5 V. Anything smaller is crosstalk (thermocouple holes next to each other in the block) or hum,
  and a channel going DOWN is just the probe I pulled out a moment ago cooling off.
- pressure: WIKA S-20 transmitters 0-400 bar, 0-10 V out, nominally 40 bar/V.
  temperature: type K through DIN-rail converters 0-500 degC = 0-10 V, nominally 50 degC/V.
- calibration: value = Gain * volts + Offset, least squares through the settled values of every point.
  Gain/Offset go into the INI that Kalibracja.vi (LabVIEW) reads: one [AIn] section per channel, keys Sensor,
  Serial, Unit, Gain, Offset, decimal point. The VI breaks on decimal commas and on unknown sections.
- sensor names: P1-P4 pressure ports on the block, T1-T4 thermocouples (T1/T2 oil in/out, T3/T4 block body).
"""

if __name__ == "__main__":
    main()
