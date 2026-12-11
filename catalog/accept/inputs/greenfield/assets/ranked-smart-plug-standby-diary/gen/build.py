#!/usr/bin/env python3
"""idlewatt asset generator (stdlib only, seeded, deterministic).

Writes Saoirse's `standby/` folder into samples/, the check-only inputs into check_inputs/ and the answers into
truth/. Run from the assets folder:  python3 -I gen/build.py            (committed set)
                                     python3 -I gen/build.py --survey   (also the s9 survey, ~140 MB, gitignored)

Every number in truth/ is computed here with the rules the persona states in the idea file (reference
implementations below: `segment`, `stability`, `fit_correction`, `gap_energy`, ...).
"""
import json
import math
import os
import random
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "samples", "standby")
T = os.path.join(ROOT, "truth")
CI = os.path.join(ROOT, "check_inputs")
UTC = timezone.utc
TRUTH = {}


def ts(y, mo, d, h=0, mi=0, s=0):
    return int(datetime(y, mo, d, h, mi, s, tzinfo=UTC).timestamp())


def iso(t):
    return datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def last_sunday(y, m):
    d = datetime(y, m + 1, 1) - timedelta(days=1) if m < 12 else datetime(y, 12, 31)
    while d.weekday() != 6:
        d -= timedelta(days=1)
    return d


def dublin_offset(t):
    """Irish civil time: GMT in winter, IST (UTC+1) from last Sunday of March 01:00 UTC to last Sunday of
    October 01:00 UTC."""
    y = datetime.fromtimestamp(t, UTC).year
    a = int(last_sunday(y, 3).replace(hour=1, tzinfo=UTC).timestamp())
    b = int(last_sunday(y, 10).replace(hour=1, tzinfo=UTC).timestamp())
    return 3600 if a <= t < b else 0


def local(t, fmt="%Y-%m-%dT%H:%M:%S"):
    return datetime.fromtimestamp(t + dublin_offset(t), UTC).strftime(fmt)


def wfile(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=enc, newline="") as f:
        f.write(text)


# ---------------------------------------------------------------- appliance models (true power, watts)
def schedule_stb(rng, t0, t1, on_w=16.8, sb_w=8.55, wake_w=12.4, wake_every=4 * 3600, wake_len=210):
    """Cable set-top box: evening viewing, active standby, EPG wake-ups every 4 h (in standby)."""
    segs = []
    day = t0
    while day < t1:
        on_s = day + 19 * 3600 + rng.randint(-50, 40) * 60
        on_e = on_s + rng.randint(150, 260) * 60
        if rng.random() < 0.4:   # weekend-ish morning viewing
            ms = day + 8 * 3600 + rng.randint(0, 90) * 60
            segs.append((ms, ms + rng.randint(40, 100) * 60, "on", on_w))
        segs.append((on_s, on_e, "on", on_w))
        day += 86400
    segs = [s for s in segs if s[0] < t1]
    wakes = []
    k = t0 + 2 * 3600 + 17 * 60
    while k < t1:
        if not any(a - 600 <= k <= b + 600 for a, b, _, _ in segs):
            wakes.append((k, k + wake_len, "standby", wake_w))
        k += wake_every
    return sorted(segs + wakes), sb_w, "standby"


def schedule_tv(rng, t0, t1, on_w=62.0, quick_w=11.5, quick_len=4 * 3600, low_w=0.45):
    """Smart TV: evening on, then 'quick start' standby for quick_len, then networked low standby."""
    segs = []
    day = t0
    while day < t1:
        s = day + 18 * 3600 + rng.randint(30, 150) * 60
        e = s + rng.randint(120, 230) * 60
        segs.append((s, e, "on", on_w))
        segs.append((e, e + quick_len, "standby", quick_w))
        day += 86400
    return [x for x in segs if x[0] < t1], low_w, "standby"


def true_power(segs, base_w, t, rng, noise):
    for a, b, mode, w in segs:
        if a <= t < b:
            return w + rng.gauss(0, noise * (3 if mode == "on" else 1))
    return base_w + rng.gauss(0, noise)


def true_mode(segs, base_mode, t):
    for a, b, mode, _ in segs:
        if a <= t < b:
            return mode
    return base_mode


# ---------------------------------------------------------------- the plugs (measurement model)
PLUGS = {  # Shelly Plug S Gen3 units on loan: reading = gain*P + offset, 0.0 below the floor (true W)
    "8cbfea9c1d54": dict(gain=1.015, offset=0.85, floor=0.80),
    "3c8a1fd2e0b7": dict(gain=0.990, offset=0.72, floor=0.85),
    "d48afc33a901": dict(gain=1.022, offset=0.91, floor=0.80),
    "34987a6b11f0": dict(gain=1.008, offset=0.66, floor=0.75),
}


def plug_read(pid, p):
    c = PLUGS[pid]
    if p < c["floor"]:
        return 0.0
    return round(c["gain"] * p + c["offset"], 1)


def shelly_rows(pid, t0, t1, segs, base_w, base_mode, rng, poll=60, gaps=(), reboot_at=None, glitches=True,
                noise=0.03):
    """Rows the loan kit's Raspberry Pi writes after each Switch.GetStatus poll."""
    rows = []
    total = 412.0 + rng.random() * 300   # aenergy.total since the plug's last boot (Wh)
    t = t0
    prev = None
    while t < t1:
        p = max(0.0, true_power(segs, base_w, t, rng, noise))
        r = plug_read(pid, p)
        if prev is not None:
            total += (prev[1] + r) / 2 * (t - prev[0]) / 3600
        if reboot_at and prev is not None and prev[0] < reboot_at <= t:
            total = (t - reboot_at) * r / 3600
        prev = (t, r)
        if not any(a <= t < b for a, b in gaps):
            v = 229.0 + rng.random() * 9
            pf = 0.55 if r < 20 else 0.92
            cur = r / (v * pf) if r > 0 else 0.0
            rows.append([t, r, v, cur, total])
        step = poll
        if rng.random() < 0.01:
            step = poll + 1
        t += step
    out = ["ts,device,apower_w,voltage_v,current_a,freq_hz,aenergy_total_wh,output"]
    bad = set()
    dup = set()
    if glitches:
        bad = set(rng.sample(range(50, len(rows) - 50), 3))
        dup = set(rng.sample(range(50, len(rows) - 50), 5)) - bad
    dev = "shellyplugsg3-" + pid
    n_valid = 0
    for i, (t, r, v, cur, tot) in enumerate(rows):
        if i in bad:
            out.append(f"{t},{dev},,,,,,")
            continue
        line = f"{t},{dev},{r:.1f},{v:.1f},{cur:.3f},50.0,{tot:.3f},true"
        out.append(line)
        n_valid += 1
        if i in dup:
            out.append(line)
    return "\n".join(out) + "\n", [(t, r, tot) for i, (t, r, v, cur, tot) in enumerate(rows) if i not in bad]


def parse_shelly(text):
    """Reference reader: unix ts, skip empty apower, drop exact-duplicate timestamps."""
    seen, res = set(), []
    for ln in text.splitlines()[1:]:
        f = ln.split(",")
        if f[2] == "" or int(f[0]) in seen:
            continue
        seen.add(int(f[0]))
        res.append((int(f[0]), float(f[2]), float(f[6])))
    return res


def energy_wh(samples, max_gap):
    e = 0.0
    for (ta, pa, *_), (tb, pb, *_) in zip(samples, samples[1:]):
        if tb - ta <= max_gap:
            e += (pa + pb) / 2 * (tb - ta) / 3600
    return e


def summary(samples, max_gap):
    ws = [s[1] for s in samples]
    return {"samples": len(samples), "start_utc": iso(int(samples[0][0])), "end_utc": iso(int(samples[-1][0])),
            "mean_w": round(sum(ws) / len(ws), 3), "max_w": round(max(ws), 3),
            "energy_wh": round(energy_wh(samples, max_gap), 2)}


# ---------------------------------------------------------------- segmentation (s2 rule)
def segment(samples, on_w, sb_w, min_dwell=180, max_gap=180):
    """Classify each reading (on >= on_w, standby >= sb_w, else off); a run shorter than min_dwell seconds is
    absorbed into the run before it; an interval runs from its first sample to the first sample of the next."""
    cls = [(t, "on" if p >= on_w else "standby" if p >= sb_w else "off") for t, p, *_ in samples]
    runs = []
    for t, m in cls:
        if runs and runs[-1][2] == m:
            runs[-1][1] = t
        else:
            runs.append([t, t, m])
    # absorb short runs
    merged = []
    for i, r in enumerate(runs):
        nxt = runs[i + 1][0] if i + 1 < len(runs) else r[1]
        if merged and nxt - r[0] < min_dwell:
            continue
        if merged and merged[-1][2] == r[2]:
            continue
        merged.append([r[0], None, r[2]])
    end = samples[-1][0]
    for i, r in enumerate(merged):
        r[1] = merged[i + 1][0] if i + 1 < len(merged) else end
    hours = {}
    for a, b, m in merged:
        hours[m] = hours.get(m, 0) + (b - a) / 3600
    return merged, {k: round(v, 3) for k, v in hours.items()}


# ---------------------------------------------------------------- WT310E bench files
def wt310e_text(t0_utc, dur_s, dt, power_fn, rng, overrange_at=(), note=""):
    hdr = ["# idlewatt bench logger 0.4 / Yokogawa WT310E over USBTMC, :NUMeric:NORMal:VALue? items U,I,P,LAMBDA,FU",
           f"# update {dt:g} s, time is local wall-clock time (Europe/Dublin), {note}".rstrip(", "),
           "time_local,U_V,I_A,P_W,PF,f_Hz"]
    out, n = list(hdr), int(dur_s / dt)
    samples = []
    for i in range(n):
        tu = t0_utc + i * dt
        tloc = datetime.fromtimestamp(tu + dublin_offset(int(tu)), UTC)
        stamp = tloc.strftime("%Y-%m-%d %H:%M:%S") + f".{int(round((tu % 1) * 1000)):03d}"
        if i in overrange_at:
            out.append(f"{stamp},9.91E+37,9.91E+37,9.91E+37,9.91E+37,9.91E+37")
            continue
        p = power_fn(i * dt, rng)
        u = 230.2 + rng.gauss(0, 0.15)
        pf = 0.48 if p < 3 else 0.62 if p < 20 else 0.91
        out.append(f"{stamp},{u:.2f},{p / (u * pf):.5f},{p:.4f},{pf:.3f},{50 + rng.gauss(0, 0.01):.2f}")
        samples.append((tu, round(p, 4)))
    return "\n".join(out) + "\n", samples


def stability(samples, min_len=900):
    """Agency method (method notes): window = everything after the last 'on' reading (P >= 20 W ... here: the
    whole low-power tail given); discard the first third; split the rest into two halves; P = mean of the rest;
    slope = least-squares slope in W/h; limits: P <= 1 W -> 0.010 W (halves) and 0.010 W/h (slope);
    P > 1 W -> 1 % of P and 1 % of P per hour. Stable only if both hold."""
    if samples[-1][0] - samples[0][0] < min_len:
        return {"verdict": "too short"}
    t0 = samples[0][0]
    cut = t0 + (samples[-1][0] - t0) / 3
    rest = [s for s in samples if s[0] >= cut]
    half = len(rest) // 2
    h1, h2 = rest[:half], rest[half:]
    m = lambda xs: sum(x[1] for x in xs) / len(xs)
    p, d = m(rest), abs(m(h1) - m(h2))
    xs = [(s[0] - cut) / 3600 for s in rest]
    ys = [s[1] for s in rest]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    lim = 0.010 if p <= 1 else 0.01 * p
    stable = d <= lim and abs(slope) <= lim
    return {"power_w": round(p, 3), "halves_diff_w": round(d, 4), "slope_w_per_h": round(slope, 4),
            "limit": round(lim, 4), "verdict": "stable" if stable else "unstable"}


def low_tail(samples, on_w):
    last_on = max(i for i, s in enumerate(samples) if s[1] >= on_w)
    return samples[last_on + 1:]


# ---------------------------------------------------------------- correction (s4 rule)
def fit_correction(plug_samples, ref_samples, steps):
    """Per step: means over the step minus its first and last 60 s; use steps with a non-zero plug mean and a
    reference mean <= 25 W; least squares ref = a*plug + b; floor = smallest reference step mean where the plug
    read non-zero."""
    pts, floor = [], None
    for a, b in steps:
        pm = [p for t, p, *_ in plug_samples if a + 60 <= t < b - 60]
        rm = [p for t, p in ref_samples if a + 60 <= t < b - 60]
        pmu, rmu = sum(pm) / len(pm), sum(rm) / len(rm)
        if pmu > 0 and rmu <= 25:
            pts.append((pmu, rmu))
        if pmu > 0 and (floor is None or rmu < floor):
            floor = rmu
    n = len(pts)
    mx = sum(p for p, _ in pts) / n
    my = sum(r for _, r in pts) / n
    a = sum((p - mx) * (r - my) for p, r in pts) / sum((p - mx) ** 2 for p, _ in pts)
    b = my - a * mx
    resid = max(abs(a * p + b - r) for p, r in pts)
    return {"gain": round(a, 4), "offset_w": round(b, 3), "floor_w": round(floor, 3), "steps_used": n,
            "max_residual_w": round(resid, 3)}


def build():
    rng = random.Random(62301)
    tr = TRUTH

    # ======== s1: house 14 set-top box week + bench STB file (June, IST)
    t0, t1 = ts(2026, 3, 2), ts(2026, 3, 9)
    segs14, base14, bm14 = schedule_stb(rng, t0, t1)
    txt, raw14 = shelly_rows("8cbfea9c1d54", t0, t1, segs14, base14, bm14, rng)
    wfile(f"{S}/house14/stb_house14_shelly.csv", txt)
    s14 = parse_shelly(txt)
    tr["s1_house14"] = summary(s14, 180)
    tr["s1_house14"]["lines"] = len(txt.splitlines()) - 1
    tr["s1_house14"]["skipped_empty"] = 3
    tr["s1_house14"]["duplicates_dropped"] = 5

    def bench_stb(t, r):
        if t < 900:
            return 16.8 + r.gauss(0, 0.08)
        return 8.55 + 0.55 * math.exp(-(t - 900) / 480) + r.gauss(0, 0.004)
    b0 = ts(2026, 6, 11, 9, 0, 0)   # 10:00 IST
    txt, bench = wt310e_text(b0, 7200, 0.2, bench_stb, rng, overrange_at={4500, 4501, 22000, 30002},
                             note="set-top box from house 14, plug 8cbfea9c1d54 removed")
    wfile(f"{S}/bench/wt310e_bench_0611.csv", txt)
    tr["s1_bench"] = summary(bench, 1.0)
    tr["s1_bench"]["overrange_skipped"] = 4
    tr["s1_bench"]["first_utc"] = "2026-06-11T09:00:00Z"
    tr["s1_bench"]["first_local"] = "2026-06-11 10:00:00.000"

    # ======== s2: segmentation (house 14 STB again + house 9 TV week 10)
    seg14, hours14 = segment(s14, 14.0, 2.0)
    tr["s2_house14"] = {"intervals": len(seg14), "on_intervals": sum(1 for s in seg14 if s[2] == "on"),
                        "hours": hours14, "first": [[iso(a), iso(b), m] for a, b, m in seg14[:4]],
                        "true_on_sessions": sum(1 for s in segs14 if s[2] == "on"),
                        "wakeups": sum(1 for s in segs14 if s[2] == "standby")}
    segs09, base09, bm09 = schedule_tv(rng, t0, t1)
    txt, _ = shelly_rows("3c8a1fd2e0b7", t0, t1, segs09, base09, bm09, rng)
    wfile(f"{S}/house09/tv_house09_wk10_shelly.csv", txt)
    s09 = parse_shelly(txt)
    seg09, hours09 = segment(s09, 30.0, 0.3)
    tr["s2_house09"] = {"intervals": len(seg09), "on_intervals": sum(1 for s in seg09 if s[2] == "on"),
                        "hours": hours09, "first": [[iso(a), iso(b), m] for a, b, m in seg09[:4]]}
    # dwell variant: a 10-minute dwell keeps the same on sessions
    seg14b, hours14b = segment(s14, 14.0, 2.0, min_dwell=600)
    tr["s2_house14_dwell600"] = {"on_intervals": sum(1 for s in seg14b if s[2] == "on"), "hours": hours14b}
    tr["s1_house09"] = summary(s09, 180)

    # ======== s3: stability on the bench (four 60-minute WT310E files at 0.5 s, June)
    benches = {
        "wt310e_tv_0612.csv": (ts(2026, 6, 12, 8, 30), lambda t, r: (62 + r.gauss(0, .3)) if t < 120 else
                               0.452 + r.gauss(0, 0.002), "smart TV house 9, networked standby"),
        "wt310e_stb_0612.csv": (ts(2026, 6, 12, 10, 0), lambda t, r: (16.8 + r.gauss(0, .08)) if t < 180 else
                                8.55 + 0.55 * math.exp(-(t - 180) / 480) + r.gauss(0, 0.004),
                                "set-top box house 14, active standby, warm-up drift"),
        "wt310e_soundbar_0615.csv": (ts(2026, 6, 15, 9, 0), lambda t, r: (24 + r.gauss(0, .2)) if t < 120 else
                                     2.10 + 0.08 * (t - 120) / 3480 + r.gauss(0, 0.003),
                                     "soundbar house 9, standby creeping up"),
        "wt310e_router_0615.csv": (ts(2026, 6, 15, 11, 0), lambda t, r: (24 + r.gauss(0, .2)) if t < 60 else
                                   (9.5 if (t % 60) < 5 else 6.80) + r.gauss(0, 0.01),
                                   "ISP router house 21, Wi-Fi beacon bursts"),
    }
    tr["s3"] = {}
    for name, (bt0, fn, note) in benches.items():
        txt, smp = wt310e_text(bt0, 3600, 0.5, fn, rng, note=note)
        wfile(f"{S}/bench/{name}", txt)
        tr["s3"][name[7:-4]] = stability(low_tail(smp, 12.0))
        if name == "wt310e_stb_0612.csv":   # what you get if the first third is NOT discarded
            tail = low_tail(smp, 12.0)
            tr["s3"]["stb_no_discard_halves_diff"] = round(abs(
                sum(x[1] for x in tail[:len(tail) // 2]) / (len(tail) // 2) -
                sum(x[1] for x in tail[len(tail) // 2:]) / (len(tail) - len(tail) // 2)), 4)
    txt, smp = wt310e_text(ts(2026, 6, 15, 13, 0), 720, 0.5, lambda t, r: 0.452 + r.gauss(0, 0.002), rng,
                           note="TV house 9, stopped early")
    wfile(f"{CI}/wt310e_tv_short_0615.csv", txt)
    tr["s3"]["tv_short_0615"] = stability(smp)
    wfile(f"{S}/method/standby_method.md", METHOD)

    # ======== s4: paired step runs (plug at 5 s next to the WT310E at 0.5 s) + corrections + legacy sheet
    tr["s4"] = {}
    step_w = [0.0, 0.5, 1.0, 2.0, 5.0, 8.5, 12.0, 20.0, 40.0]
    for pid, day in (("8cbfea9c1d54", 10), ("3c8a1fd2e0b7", 10)):
        p0 = ts(2026, 6, day, 8 if pid.startswith("8c") else 11, 0)
        steps = [(p0 + i * 480, p0 + (i + 1) * 480) for i in range(len(step_w))]
        fn = lambda t, r, sw=step_w: sw[min(int(t // 480), len(sw) - 1)] * (1 + r.gauss(0, 0.0008)) + \
            (r.gauss(0, 0.0015) if sw[min(int(t // 480), len(sw) - 1)] > 0 else 0)
        txt, ref = wt310e_text(p0, 480 * len(step_w), 0.5, fn, rng, note=f"paired step run with plug {pid}")
        wfile(f"{S}/bench/paired/{pid}_wt310e_steps.csv", txt)
        segs = [(a, b, "standby", w) for (a, b), w in zip(steps, step_w)]
        ptxt, _ = shelly_rows(pid, p0, p0 + 480 * len(step_w), segs, 0.0, "off", rng, poll=5, glitches=False,
                              noise=0.002)
        wfile(f"{S}/bench/paired/{pid}_shelly_steps.csv", ptxt)
        tr["s4"][pid] = fit_correction(parse_shelly(ptxt), ref, steps)
    c14 = tr["s4"]["8cbfea9c1d54"]
    sb = [p for t, p, *_ in s14 if 2.0 <= p < 14.0]
    raw_mean = sum(sb) / len(sb)
    tr["s4"]["house14_standby"] = {"raw_mean_w": round(raw_mean, 3),
                                   "corrected_mean_w": round(c14["gain"] * raw_mean + c14["offset_w"], 3)}
    c09 = tr["s4"]["3c8a1fd2e0b7"]
    zero = sum(1 for t, p, *_ in s09 if p == 0.0)
    tr["s4"]["house09_below_floor_samples"] = zero
    tr["s4"]["house09_floor_w"] = c09["floor_w"]
    legacy = ["Household,Appliance,Plug,Standby W (avg),Standby h/day,kWh/yr (standby),Notes",
              "HH14,Set-top box (cable),8cbfea9c1d54,9.5,20.1,69.7,",
              "HH09,TV 43in,3c8a1fd2e0b7,0,19.6,0,reads 0 at night?",
              "HH09,Soundbar,shellyplugsg3-3c8a1fd2e0c2,2.9,21.0,22.2,",
              "HH21,Router (ISP),34987a6b11f0,7.6,24,66.6,always on",
              "HH21,Set-top box (cable),d48afc33a901,9.6,20.4,71.5,",
              "HH30,Microwave,hh30_mw,2.4,23.8,20.8,clock display",
              "HH30,Router (ISP),hh30_router,7.4,24,64.8,always on",
              "HH11,Games console,shellyplugsg3-a0dd6c0f8f11,10.8,21.5,84.8,instant-on enabled",
              "HH11,TV 55in,shellyplugsg3-a0dd6c0f8f12,0.9,19.0,6.2,",
              "HH17,Printer (inkjet),shellyplugsg3-c4d8d5101e07,3.2,23.5,27.4,",
              "HH17,Desktop PC,shellyplugsg3-c4d8d5101e08,2.1,16.0,12.3,sleep mode",
              "HH22,Router (ISP),shellyplugsg3-8cbfea9c1d54,,,,plug lost?"]
    wfile(f"{S}/legacy/survey2025_results.csv", "\r\n".join(legacy) + "\r\n")
    tr["s4"]["legacy"] = {"rows": 12, "with_value": 11, "house14_stb_2025_w": 9.5}

    # ======== s5: gaps (house 21 STB, week 11) + protocol.yaml
    g0, g1 = ts(2026, 3, 9), ts(2026, 3, 16)
    rng21 = random.Random(2101)
    segs21, base21, bm21 = schedule_stb(rng21, g0, g1, on_w=17.1, sb_w=8.70)
    gaps = [(ts(2026, 3, 10, 2, 10), ts(2026, 3, 10, 4, 40)),          # standby both sides, counter ok
            (ts(2026, 3, 12, 22, 50), ts(2026, 3, 13, 1, 30)),          # across on -> standby, counter ok
            (ts(2026, 3, 14, 18, 0), ts(2026, 3, 14, 19, 15))]          # power cut: plug reboots, counter reset
    # make sure gap 2 really straddles an on->standby change and gap 3 a standby->on change
    segs21 = [s for s in segs21 if not (ts(2026, 3, 12) <= s[0] < ts(2026, 3, 13, 12)) and
              not (ts(2026, 3, 14) <= s[0] < ts(2026, 3, 15))]
    segs21 += [(ts(2026, 3, 12, 20, 5), ts(2026, 3, 12, 23, 40), "on", 17.1),
               (ts(2026, 3, 14, 18, 40), ts(2026, 3, 14, 22, 0), "on", 17.1)]
    segs21.sort()
    txt, _ = shelly_rows("d48afc33a901", g0, g1, segs21, base21, bm21, rng21, gaps=gaps,
                         reboot_at=ts(2026, 3, 14, 19, 14, 30), glitches=False)
    wfile(f"{S}/house21/stb_house21_wk11_shelly.csv", txt)
    s21 = parse_shelly(txt)
    tr["s5"] = gap_truth(s21)
    wfile(f"{S}/protocol.yaml", PROTOCOL)
    wfile(f"{CI}/protocol_gapfactor5.yaml", PROTOCOL.replace("gap_factor: 3", "gap_factor: 5")
          .replace("# survey protocol", "# survey protocol (copy with a looser gap rule)"))

    # ======== s6: Tasmota capture, house 30, 26-29 March 2026 (clocks go forward Sun 29 Mar 01:00 UTC)
    tr["s6"] = tasmota(rng)

    # ======== s7: plug moved between households; three routers of one model
    tr["s7"] = households(rng)

    # ======== s8: TV firmware before/after
    tr["s8"] = firmware(rng)

    # ======== s10: council report over the s7 set
    tr["s10"] = report_truth(tr["s7"])

    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "truth.json"), "w") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True)
        f.write("\n")


def gap_truth(samples, poll=60, factor=3, n_edge=10):
    """s5 rule: a gap is consecutive readings more than factor*poll apart. Gap energy range = [min, max] of the
    mean of the last n_edge readings before and the first n_edge after, times the gap length. Coverage = time
    inside non-gap intervals / first-to-last span. With the counter rule, a gap whose aenergy_total did not go
    down is exact: counter after - counter before."""
    gaps, measured, lo, hi, lo_c, hi_c = [], 0.0, 0.0, 0.0, 0.0, 0.0
    for i in range(1, len(samples)):
        (ta, pa, ea), (tb, pb, eb) = samples[i - 1], samples[i]
        if tb - ta <= factor * poll:
            e = (pa + pb) / 2 * (tb - ta) / 3600
            measured += e
            continue
        before = [s[1] for s in samples[max(0, i - n_edge):i]]
        after = [s[1] for s in samples[i:i + n_edge]]
        mb, ma = sum(before) / len(before), sum(after) / len(after)
        h = (tb - ta) / 3600
        g = {"from_utc": iso(ta), "to_utc": iso(tb), "minutes": round((tb - ta) / 60, 1),
             "range_wh": [round(min(mb, ma) * h, 2), round(max(mb, ma) * h, 2)]}
        lo += min(mb, ma) * h
        hi += max(mb, ma) * h
        if eb >= ea:
            g["counter_wh"] = round(eb - ea, 2)
            lo_c += eb - ea
            hi_c += eb - ea
        else:
            g["counter_reset"] = True
            lo_c += min(mb, ma) * h
            hi_c += max(mb, ma) * h
        gaps.append(g)
    span = samples[-1][0] - samples[0][0]
    gap_s = sum((samples[i][0] - samples[i - 1][0]) for i in range(1, len(samples))
                if samples[i][0] - samples[i - 1][0] > factor * poll)
    return {"gaps": gaps, "coverage_pct": round(100 * (span - gap_s) / span, 2),
            "measured_wh": round(measured, 2), "total_range_wh": [round(measured + lo, 1), round(measured + hi, 1)],
            "total_with_counter_wh": [round(measured + lo_c, 1), round(measured + hi_c, 1)]}


def tasmota(rng):
    """mosquitto_sub -F '%I %t %p' capture: receive time (local, with offset), topic, payload. Tasmota Time is
    device local time (Timezone 99, Irish DST rules); TelePeriod 120; Power is whole watts; Total kWh 3 dp."""
    t0 = ts(2026, 3, 26)          # 00:00 GMT = local midnight Thursday
    t1 = ts(2026, 3, 29, 23)      # Monday 00:00 IST
    devs = {}
    r = random.Random(3030)
    segs_tv, base_tv, _ = schedule_tv(r, t0, t1, on_w=48.0, quick_w=0.0, quick_len=0, low_w=0.41)
    segs_tv = [s for s in segs_tv if s[2] == "on"]
    segs_stb, base_stb, _ = schedule_stb(r, t0, t1, on_w=15.9, sb_w=7.95)
    devs["hh30_tv"] = (segs_tv, base_tv, 412.611, "2025-10-02T18:41:07")
    devs["hh30_stb"] = (segs_stb, base_stb, 151.204, "2025-10-02T18:44:51")
    devs["hh30_router"] = ([], 7.32, 98.770, "2025-10-02T18:47:30")
    offline = (ts(2026, 3, 27, 13, 2), ts(2026, 3, 27, 14, 30))   # Wi-Fi drop on the TV plug
    lines, truth = [], {}
    for name, (segs, base, total0, tst) in devs.items():
        total = total0 * 1000   # Wh, exact
        rows, state = [], {}
        t, last = t0 + r.randint(5, 40), None
        lines.append((t0 + 3, f"tele/{name}/LWT", "Online"))
        e_true = 0.0
        while t < t1:
            p = max(0.0, true_power(segs, base, t, r, 0.01))
            if last is not None:
                total += (last[1] + p) / 2 * (t - last[0]) / 3600
                e_true += (last[1] + p) / 2 * (t - last[0]) / 3600
            last = (t, p)
            if name == "hh30_tv" and offline[0] <= t < offline[1]:
                if offline[0] <= t < offline[0] + 120:
                    lines.append((t, f"tele/{name}/LWT", "Offline"))
                t += 120
                continue
            if name == "hh30_tv" and offline[1] <= t < offline[1] + 120:
                lines.append((t - 2, f"tele/{name}/LWT", "Online"))
            loc = local(t)
            day_key = loc[:10]
            if day_key != state.get("day"):
                if "day" in state:
                    state["yesterday"] = (total - state["day_total"]) / 1000
                state["day"], state["day_total"] = day_key, total
            today = (total - state["day_total"]) / 1000
            period = int(round(total - state.get("prev_total", total)))
            state["prev_total"] = total
            payload = ('{"Time":"%s","ENERGY":{"TotalStartTime":"%s","Total":%.3f,"Yesterday":%.3f,'
                       '"Today":%.3f,"Period":%d,"Power":%d,"ApparentPower":%d,"ReactivePower":%d,"Factor":%.2f,'
                       '"Voltage":%d,"Current":%.3f}}') % (
                loc, tst, math.floor(total) / 1000, state.get("yesterday", 0.0), today, period, int(round(p)), int(round(p / 0.55)),
                int(round(p * 1.5)), 0.55 if p < 20 else 0.93, 231 + r.randint(0, 6), p / 231 / 0.55)
            rows.append((t, int(round(p)), math.floor(total) / 1000))
            lines.append((t, f"tele/{name}/SENSOR", payload))
            if (t // 120) % 5 == 0:
                lines.append((t + 1, f"tele/{name}/STATE",
                              '{"Time":"%s","Uptime":"143T02:11:%02d","Heap":25,"POWER":"ON","Wifi":{"RSSI":%d}}'
                              % (loc, t % 60, 60 + r.randint(0, 30))))
            t += 120
        # Period field: Wh since the previous tele (integer, Tasmota rounds) -- fill from the totals
        truth[name] = {"sensor_msgs": len(rows),
                       "energy_counter_wh": round((rows[-1][2] - rows[0][2]) * 1000, 0),
                       "energy_from_power_wh": round(sum((a[1] + b[1]) / 2 * (b[0] - a[0]) / 3600
                                                         for a, b in zip(rows, rows[1:]) if b[0] - a[0] <= 360), 1),
                       "first_utc": iso(rows[0][0]), "last_utc": iso(rows[-1][0])}
    lines.append((ts(2026, 3, 28, 9, 15), "stat/hh30_stb/RESULT", '{"POWER":"ON"}'))
    lines.sort(key=lambda x: x[0])
    out = []
    for t, topic, payload in lines:
        off = dublin_offset(t)
        stamp = local(t) + ("+0100" if off else "+0000")
        out.append(f"{stamp} {topic} {payload}")
    wfile(f"{S}/house30/tasmota_capture_wk13.txt", "\n".join(out) + "\n")
    # a reading just after the clocks went forward
    after = [ln for ln in out if ln.startswith("2026-03-29T02:0") and "hh30_router/SENSOR" in ln][0]
    truth["dst_example"] = {"line_prefix": after[:24], "utc": iso(int(datetime.strptime(
        after[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC).timestamp()) - 3600)}
    truth["tv_power_zero_msgs"] = sum(1 for ln in out if "hh30_tv/SENSOR" in ln and '"Power":0,' in ln)
    truth["plugs"] = sorted(devs)
    # hidden: a second capture with a counter that was reset by EnergyTotal 0 (check-time only)
    return truth


def households(rng):
    """Household sheet + per-plug logs. Plug 8cbfea9c1d54 was on the house 14 STB in week 10 (house14 file), sat in
    the office in week 11, then went to the house 22 router in week 12 (plugs/ file). Three routers share one model
    label (HH21, HH22, HH30). Units are household + appliance from the sheet, never the plug or the file name."""
    sheet = ["household,plug,appliance,model_label,from,to",
             "HH14,8cbfea9c1d54,Set-top box (cable),DCX-4400,2026-03-02,2026-03-09",
             "HH09,3c8a1fd2e0b7,TV 43in,43UR7300,2026-03-02,2026-03-23",
             "HH21,d48afc33a901,Set-top box (cable),DCX-4400,2026-03-09,2026-03-16",
             "HH21,34987a6b11f0,Router (ISP),HG8145V5,2026-03-09,2026-03-16",
             "HH22,8cbfea9c1d54,Router (ISP),HG8145V5,2026-03-16,2026-03-23",
             "HH30,hh30_router,Router (ISP),HG8145V5,2026-03-26,2026-03-30",
             "HH30,hh30_stb,Set-top box (cable),DCX-4400,2026-03-26,2026-03-30",
             "HH30,hh30_tv,TV 50in,50PUS7009,2026-03-26,2026-03-30"]
    wfile(f"{S}/households_2026.csv", "\n".join(sheet) + "\n")
    r = random.Random(7007)
    t2, t3 = ts(2026, 3, 16, 11, 20), ts(2026, 3, 23)
    b, _ = shelly_rows("8cbfea9c1d54", t2, t3, [], 7.20, "on", r, glitches=False, noise=0.05)
    wfile(f"{S}/plugs/8cbfea9c1d54_wk12.csv", b)
    c, _ = shelly_rows("34987a6b11f0", ts(2026, 3, 9), ts(2026, 3, 16), [], 7.05, "on", r, glitches=False,
                       noise=0.05)
    wfile(f"{S}/plugs/34987a6b11f0_wk11.csv", c)
    units = {}

    def unit(key, txt, pid, model):
        rows = parse_shelly(txt)
        e = energy_wh(rows, 180)
        hours = sum(b_[0] - a_[0] for a_, b_ in zip(rows, rows[1:]) if b_[0] - a_[0] <= 180) / 3600
        units[key] = {"plug": pid, "model_label": model, "samples": len(rows), "energy_wh": round(e, 1),
                      "hours": round(hours, 2), "mean_w": round(e / hours, 3), "from": iso(rows[0][0]),
                      "to": iso(rows[-1][0])}
    unit("HH14/Set-top box (cable)", open(f"{S}/house14/stb_house14_shelly.csv").read(), "8cbfea9c1d54", "DCX-4400")
    unit("HH22/Router (ISP)", b, "8cbfea9c1d54", "HG8145V5")
    unit("HH21/Router (ISP)", c, "34987a6b11f0", "HG8145V5")
    return {"units": units, "router_units": 3}


def firmware(rng):
    """TV house 9: week 10 (before), week 11 with the firmware update on Thu 12 March 03:10 UTC (TV draws 25 W for
    6 minutes, then quick-start standby drops 11.5 -> 9.8 W and lasts 2 h instead of 4 h), week 12 (after).
    Quick-start standby = plug readings in [0.3, 30) W; the low standby (0.45 W true) is below the plug floor."""
    r = random.Random(8008)
    upd = ts(2026, 3, 12, 3, 10)
    out = {}
    t0, t1 = ts(2026, 3, 9), ts(2026, 3, 16)
    sa, base, bm = schedule_tv(r, t0, upd)
    sb_, _, _ = schedule_tv(r, upd, t1, quick_w=9.8, quick_len=2 * 3600)
    segs = sa + [(upd, upd + 360, "on", 25.0)] + sb_
    txt, _ = shelly_rows("3c8a1fd2e0b7", t0, t1, segs, base, bm, r, glitches=False)
    wfile(f"{S}/house09/tv_house09_wk11_shelly.csv", txt)
    s = parse_shelly(txt)
    t2, t3 = ts(2026, 3, 16), ts(2026, 3, 23)
    sc, _, _ = schedule_tv(r, t2, t3, quick_w=9.8, quick_len=2 * 3600)
    txt2, _ = shelly_rows("3c8a1fd2e0b7", t2, t3, sc, base, bm, r, glitches=False)
    wfile(f"{S}/house09/tv_house09_wk12_shelly.csv", txt2)
    c = TRUTH["s4"]["3c8a1fd2e0b7"]

    def quick(samples):
        q = [p for t, p, *_ in samples if 0.3 <= p < 30]
        days = (samples[-1][0] - samples[0][0]) / 86400
        return sum(q) / len(q), len(q) / 60 / days
    wk10 = parse_shelly(open(f"{S}/house09/tv_house09_wk10_shelly.csv").read())
    m10, h10 = quick(wk10)
    w12 = parse_shelly(txt2)
    m12, h12 = quick(w12)
    before = [x for x in s if x[0] < upd]
    after = [x for x in s if x[0] >= upd + 360]
    mb, hb = quick(before)
    ma, ha = quick(after)
    cor = lambda w: round(c["gain"] * w + c["offset_w"], 2)
    out.update({
        "split_utc": iso(upd), "update_draw_samples": sum(1 for x in s if upd <= x[0] < upd + 360),
        "wk11_before_raw_w": round(mb, 2), "wk11_after_raw_w": round(ma, 2),
        "wk10_quick_raw_w": round(m10, 2), "wk12_quick_raw_w": round(m12, 2),
        "wk10_quick_corrected_w": cor(m10), "wk12_quick_corrected_w": cor(m12),
        "delta_corrected_w": round(cor(m12) - cor(m10), 2),
        "wk10_quick_hours_per_day": round(h10, 2), "wk12_quick_hours_per_day": round(h12, 2),
        "verdict_quick_standby": "real", "verdict_low_standby": "below plug floor"})
    return out


def report_truth(s7):
    """s10 council table, one row per unit of the household sheet that has data. mean_w is time-weighted
    (energy / covered hours), corrected with the plug's bench correction where one exists; kWh/yr = mean_w * 8.76."""
    rows = {}
    for key, u in s7["units"].items():
        c = TRUTH["s4"].get(u["plug"])
        w = c["gain"] * u["mean_w"] + c["offset_w"] if c else u["mean_w"]
        rows[key] = {"mean_w": round(w, 2), "kwh_per_year": round(w * 8.76, 1), "corrected": bool(c)}
    t = TRUTH["s6"]["hh30_router"]
    h = (datetime.strptime(t["last_utc"], "%Y-%m-%dT%H:%M:%SZ") -
         datetime.strptime(t["first_utc"], "%Y-%m-%dT%H:%M:%SZ")).total_seconds() / 3600
    w = t["energy_counter_wh"] / h
    rows["HH30/Router (ISP)"] = {"mean_w": round(w, 2), "kwh_per_year": round(w * 8.76, 1), "corrected": False}
    return {"rows": rows, "router_units": 3}


METHOD = """# Standby measurement method (agency notes, my own words, rev. 3, Jan 2026)

How we decide a low-power reading on the bench is good enough to report. Based on how we read the sampling method
in IEC 62301 Ed. 2 (clause 5.3), simplified for our survey. This is OUR procedure, not the standard's text.

1. Bench meter: Yokogawa WT310E, update 0.5 s (0.2 s for quick looks), logged by the Pi logger.
2. The low-power period is everything after the last reading at or above 12 W (the appliance was switched off
   or sent to standby by the remote at that point). It must be at least 15 minutes long, otherwise: "too short,
   measure again".
3. Throw away the first third of the period (warm-up, settling).
4. Split what is left into two halves by sample count.
5. Reported power = average of everything left after step 3.
6. Stability:
   - if the reported power is 1 W or less: the two half averages may differ by at most 0.010 W, and the
     least-squares slope over the kept part may be at most 0.010 W per hour (either direction);
   - above 1 W: both limits are 1 % of the reported power (W and W per hour).
   Both must hold. If not: "unstable", report no value, measure longer.
7. Overrange readings (the meter writes 9.91E+37) are not readings. Drop them, do not count them.
8. Report power to 3 decimals, the slope to 4.
"""

PROTOCOL = """# survey protocol 2026 -- loan kits and analysis settings
survey: household standby 2026
kit:
  poll_seconds: 60          # Pi polls Switch.GetStatus once a minute
  gap_factor: 3             # readings further apart than 3 polls = a gap
classes:
  set-top box:
    on_w: 14.0
    standby_w: 2.0
  tv:
    on_w: 30.0
    standby_w: 0.3
  router:
    on_w: 3.0
    standby_w: 0.5
  soundbar:
    on_w: 10.0
    standby_w: 0.3
min_dwell_seconds: 180
edge_readings: 10           # readings either side of a gap used for its range
"""


def survey():
    """s9: 180 plug-weeks under survey/ (gitignored, ~140 MB) + survey/index.csv; truth per class."""
    r = random.Random(180)
    classes = [("Set-top box (cable)", "stb"), ("TV", "tv"), ("Router (ISP)", "router"), ("Soundbar", "soundbar"),
               ("Games console", "console"), ("Microwave", "microwave")]
    idx = ["file,household,plug,appliance,week_start"]
    tot = {}
    base_t = ts(2026, 1, 5)
    for i in range(180):
        name, key = classes[i % len(classes)]
        hh = f"HH{40 + i // 3:03d}"
        pid = "".join(r.choice("0123456789abcdef") for _ in range(12))
        PLUGS[pid] = dict(gain=1 + r.uniform(-0.02, 0.025), offset=r.uniform(0.6, 1.0), floor=r.uniform(.75, .9))
        w0 = base_t + 7 * 86400 * (i % 20)
        if key == "stb":
            segs, base, bm = schedule_stb(r, w0, w0 + 7 * 86400, sb_w=r.uniform(7.5, 9.5))
        elif key == "tv":
            segs, base, bm = schedule_tv(r, w0, w0 + 7 * 86400, low_w=r.uniform(.3, 1.6))
        elif key == "router":
            segs, base, bm = [], r.uniform(5.5, 9.0), "on"
        elif key == "soundbar":
            segs, base, bm = schedule_tv(r, w0, w0 + 7 * 86400, on_w=22, quick_w=r.uniform(1.8, 3.5),
                                         quick_len=20 * 3600, low_w=1.9)
        elif key == "console":
            segs, base, bm = schedule_tv(r, w0, w0 + 7 * 86400, on_w=140, quick_w=11.0, quick_len=0,
                                         low_w=r.uniform(9.5, 12.5))
        else:
            segs, base, bm = [], r.uniform(1.5, 3.0), "standby"
        txt, _ = shelly_rows(pid, w0, w0 + 7 * 86400, segs, base, bm, r)
        fn = f"{hh}_{key}_{pid}.csv"
        wfile(os.path.join(ROOT, "samples", "standby", "survey", fn), txt)
        idx.append(f"{fn},{hh},{pid},{name},{iso(w0)[:10]}")
        smp = parse_shelly(txt)
        t = tot.setdefault(name, {"units": 0, "energy_wh": 0.0, "samples": 0})
        t["units"] += 1
        t["energy_wh"] += energy_wh(smp, 180)
        t["samples"] += len(smp)
    # one row whose file never came back from the kit, one file nobody put in the index
    idx.insert(57, "HH099_tv_5f1c0e2a9b33.csv,HH099,5f1c0e2a9b33,TV,2026-02-09")
    first = idx[1].split(",")[0]
    with open(os.path.join(ROOT, "samples", "standby", "survey", first)) as f:
        wfile(os.path.join(ROOT, "samples", "standby", "survey", "HH100_stb_copy.csv"), f.read())
    wfile(os.path.join(ROOT, "samples", "standby", "survey", "index.csv"), "\n".join(idx) + "\n")
    for v in tot.values():
        v["energy_wh"] = round(v["energy_wh"], 1)
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "survey_totals.json"), "w") as f:
        json.dump({"classes": tot, "units": 180, "missing_file": "HH099_tv_5f1c0e2a9b33.csv",
                   "not_in_index": "HH100_stb_copy.csv", "energy_wh": round(sum(v["energy_wh"] for v in tot.values()), 1)},
                  f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    build()
    if "--survey" in sys.argv:
        survey()
