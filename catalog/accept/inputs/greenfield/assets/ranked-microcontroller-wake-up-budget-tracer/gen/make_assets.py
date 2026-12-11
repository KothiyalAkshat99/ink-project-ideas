"""Generate wakebudget assets: Zephyr-style UART logs of a LoRaWAN soil probe, Power Profiler Kit II CSV exports
(10 kS/s, current in uA, D0-D7 bit string) synthesised from the same wake schedule, a week of window summaries, cell
notes, and truth computed from the synthesised samples (the generator knows every wake).

python3 -I gen/make_assets.py --out .      (numpy; deterministic; writes ~250 MB of captures, see gen/UNCOMMITTED)
"""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
OUT = Path(ap.parse_args().out)
S, T, C = OUT / "samples", OUT / "truth", OUT / "check_inputs"
for p in (S, T, C):
    p.mkdir(parents=True, exist_ok=True)

FS = 10_000                 # samples per second in the export
DT_MS = 1000 / FS
FLOOR = 3.1                 # uA
UNATTR_UA = 50.0            # rule: outside D0, samples above this are activity


def w(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(header)
        cw.writerows(rows)


# burst profiles above the floor: (ms, uA)
PROF = {
    "RTC": [(3, 1200), (45, 6000), (5, 1200)],
    "LORA_TX": [(5, 1500), (62, 40000), (3, 1500)],
    "LORA_RX1": [(2, 1500), (25, 11000), (2, 1500)],
    "LORA_RX2": [(2, 1500), (25, 11000), (2, 1500)],
    "GPIO": [(2, 1000), (10, 300)],
    "": [(3, 1200), (6, 2000)],                     # the wake with no reason
}
PROF_RX2_OLD = [(2, 1500), (120, 11000), (2, 1500)]   # firmware 1.4: long RX2 timeout
SPIKE = [(4, 2500)]                                  # not from the app: no D0, no log line


def schedule(t0, t1, rnd, tx_every=900, tx_phase=200.0, rain=(), no_reason_at=None):
    """wakes as (log_time_s, reason) for log uptime t0..t1"""
    ev = []
    t = math.ceil(t0 / 60) * 60
    while t < t1:
        ev.append((t + 0.000213, "RTC"))
        t += 60
    t = t0 - (t0 % tx_every) + tx_phase
    while t < t1:
        if t >= t0:
            ev.append((t, "LORA_TX"))
            ev.append((t + 0.070 + 0.998, "LORA_RX1"))
            ev.append((t + 0.070 + 1.998, "LORA_RX2"))
        t += tx_every
    for a, b, n in rain:
        for x in sorted(rnd.uniform(a, b, n)):
            ev.append((float(x), "GPIO"))
    if no_reason_at is not None:
        ev.append((no_reason_at, ""))
    ev.sort()
    # keep wakes apart (the firmware serialises them)
    out = []
    for e in ev:
        if out and e[0] < out[-1][0] + 0.2:
            continue
        out.append(e)
    return out


def tick(t):
    """the RTC runs at 32768 Hz: log times are whole ticks"""
    return round(t * 32768) / 32768


def stamp(t):
    us = int(round(t * 1e6))
    h, rem = divmod(us, 3_600_000_000)
    m, rem = divmod(rem, 60_000_000)
    s, rem = divmod(rem, 1_000_000)
    ms, u = divmod(rem, 1000)
    return f"[{h:02d}:{m:02d}:{s:02d}.{ms:03d},{u:03d}]"


def write_log(path, wakes, rnd, banner=True, extra=()):
    lines = []
    if banner:
        lines.append("*** Booting Zephyr OS build v3.5.0 ***")
    items = [(t, "wake", r) for t, r in wakes] + list(extra)
    items.sort(key=lambda x: x[0])
    for t, kind, r in items:
        ts = stamp(t)
        if kind == "wake":
            lines.append(f"{ts} <inf> app: wake reason={r}" if r else f"{ts} <inf> app: wake")
            if r == "RTC":
                lines.append(f"{stamp(t + 0.051)} <inf> sensor: vwc={rnd.uniform(18, 36):.1f}% t_soil={rnd.uniform(4, 9):.1f}C")
            elif r == "LORA_TX":
                lines.append(f"{stamp(t + 0.004)} <dbg> lora: uplink fcnt={int(rnd.integers(1000, 9999))} sf=7 len=11")
            elif r == "LORA_RX2":
                lines.append(f"{stamp(t + 0.030)} <wrn> lora: no downlink in RX2")
        else:
            lines.append(f"{ts} {r}")
    w(path, "\n".join(lines) + "\n")


def synth(wakes, log_at_zero, drift_ppm, seconds, rnd, spikes=(), rx2_old=False):
    """current (uA, 2 decimals as centi-uA ints) and D0 for a capture starting at log time log_at_zero"""
    n = int(seconds * FS)
    cur = FLOOR + rnd.normal(0, 0.4, n)
    d0 = np.zeros(n, dtype=np.uint8)
    marks = []
    k = 1 + drift_ppm * 1e-6
    for t_log, r in wakes:
        tp = (t_log - log_at_zero) / k
        i = int(math.ceil(tp * FS - 1e-9))
        prof = PROF_RX2_OLD if (rx2_old and r == "LORA_RX2") else PROF[r]
        length = sum(ms for ms, _ in prof) * FS // 1000
        if i < 0 or i + length >= n:
            continue
        j = i
        for ms, ua in prof:
            m = ms * FS // 1000
            cur[j:j + m] += ua + rnd.normal(0, ua * 0.01, m)
            j += m
        d0[i:j] = 1
        marks.append((i, j, r, t_log))
    for tp in spikes:
        i = int(tp * FS)
        j = i
        for ms, ua in SPIKE:
            m = ms * FS // 1000
            cur[j:j + m] += ua + rnd.normal(0, ua * 0.01, m)
            j += m
    cur = np.clip(cur, 0, None)
    ci = np.rint(cur * 100).astype(np.int64)
    return ci, d0, marks


def write_ppk(path, ci, d0, d0_present=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    n = len(ci)
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write("Timestamp(ms),Current(uA),D0-D7\n")
        step = 200_000
        for a in range(0, n, step):
            b = min(n, a + step)
            k = np.arange(a, b)
            dig = d0[a:b] if d0_present else np.zeros(b - a, dtype=np.uint8)
            rows = [f"{kk // 10}.{kk % 10},{cc // 100}.{cc % 100:02d},{'1' if dd else '0'}0000000\n"
                    for kk, cc, dd in zip(k.tolist(), ci[a:b].tolist(), dig.tolist())]
            f.write("".join(rows))


def charge_uc(ci, a, b):
    return float(ci[a:b].sum()) / 100 * (1 / FS)         # uA*s = uC


def unattributed(ci, d0):
    hot = (ci > UNATTR_UA * 100) & (d0 == 0)
    idx = np.flatnonzero(hot)
    ev = []
    if len(idx):
        start = prev = idx[0]
        for x in idx[1:].tolist() + [None]:
            if x is not None and x - prev <= FS // 1000:
                prev = x
                continue
            ev.append((int(start), int(prev) + 1))
            if x is not None:
                start = prev = x
    return ev


TR = {}
rnd = np.random.default_rng(7)

# ------------------------------------------------------------------ probe 07: a night of log, 10 minutes captured
NIGHT0, NIGHT1 = 8 * 3600.0, 16 * 3600.0           # uptime 08:00 .. 16:00 (boot was at 18:00 local)
CAP0 = 10 * 3600 + 0.347                           # log uptime at PPK t = 0
DRIFT = 38.0
RAIN = [(10 * 3600 + 120, 10 * 3600 + 520, 7), (13 * 3600, 13 * 3600 + 2400, 31)]
wk = schedule(NIGHT0, NIGHT1, rnd, rain=RAIN, no_reason_at=10 * 3600 + 431.5)
wk = [(tick(t), r) for t, r in wk]
write_log(S / "logs" / "probe07-uart.log", wk, rnd,
          extra=[(NIGHT0 + 0.5, "info", "<inf> app: soilprobe fw 1.5.0 dev_eui=70B3D57ED0051A07")])
counts = {}
for _, r in wk:
    counts[r or "(none)"] = counts.get(r or "(none)", 0) + 1
wcsv(T / "s1_wake_counts.csv", ["reason", "wakes"], sorted(counts.items()))
wcsv(T / "s1_no_reason.csv", ["log_time"], [[stamp(t)] for t, r in wk if not r])

SEC = 600
spikes = sorted(rnd.uniform(5, SEC - 5, 5).round(3).tolist())
ci, d0, marks = synth(wk, CAP0, DRIFT, SEC, rnd, spikes=spikes)
write_ppk(S / "ppk" / "probe07-ppk2-1000.csv", ci, d0)
tot_uah = float(ci.sum()) / 100 / FS / 3600
TR["s2_total_uAh"] = round(tot_uah, 6)
TR["s2_avg_uA"] = round(float(ci.mean()) / 100, 4)
TR["s2_floor_uA"] = round(float(np.median(ci)) / 100, 2)
TR["s2_rows"] = int(len(ci))
TR["s3_offset_s"] = CAP0
TR["s3_drift_ppm"] = DRIFT
per = {}
for a, b, r, t in marks:
    k = r or "(none)"
    x = per.setdefault(k, [0, 0.0])
    x[0] += 1
    x[1] += charge_uc(ci, a, b)
wcsv(T / "s4_by_reason.csv", ["reason", "wakes", "charge_uC"], [[k, v[0], round(v[1], 3)] for k, v in sorted(per.items())])
TR["s4_duty_pct"] = round(100 * float(d0.mean()), 4)
TR["s4_wakes"] = len(marks)
wcsv(T / "s10_per_wake.csv", ["log_time", "reason", "charge_uC"],
     [[stamp(t), r or "(none)", round(charge_uc(ci, a, b), 3)] for a, b, r, t in marks])
ua = unattributed(ci, d0)
assert len(ua) == len(spikes), (ua, spikes)
wcsv(T / "s6_unattributed.csv", ["start_ms", "charge_uC"], [[round(a * DT_MS, 1), round(charge_uc(ci, a, b), 3)] for a, b in ua])
TR["s6_unattributed_uC"] = round(sum(charge_uc(ci, a, b) for a, b in ua), 3)
wake_uc = sum(charge_uc(ci, a, b) for a, b, _, _ in marks)
TR["s6_sleep_uC"] = round(float(ci.sum()) / 100 / FS - wake_uc - TR["s6_unattributed_uC"], 3)
assert counts.get("(none)") == 1 and "(none)" in per and per.get("GPIO")

# ------------------------------------------------------------------ s5: same workload, firmware 1.4 vs 1.5 (3 minutes)
REPLAY0 = 600.0
rp = schedule(REPLAY0, REPLAY0 + 180, rnd, tx_every=90, tx_phase=20.0, rain=[(REPLAY0 + 10, REPLAY0 + 170, 4)])
rp = [(tick(t), r) for t, r in rp]
res5 = {}
for fw, old, off, dr in (("1.4", True, REPLAY0 - 0.512, -21.0), ("1.5", False, REPLAY0 - 0.193, 17.0)):
    write_log(S / "replay" / f"replay-fw{fw}-uart.log", rp, rnd,
              extra=[(REPLAY0 + 0.4, "info", f"<inf> app: soilprobe fw {fw}.0 bench replay schedule B")])
    ci5, d05, mk5 = synth(rp, off, dr, 180, rnd, rx2_old=old)
    write_ppk(S / "replay" / f"replay-fw{fw}-ppk2.csv", ci5, d05)
    pr = {}
    for a, b, r, t in mk5:
        pr[r] = pr.get(r, 0.0) + charge_uc(ci5, a, b)
    res5[fw] = pr
    TR[f"s5_offset_{fw}"] = off
reasons = sorted(set(res5["1.4"]) | set(res5["1.5"]))
wcsv(T / "s5_compare.csv", ["reason", "fw14_uC", "fw15_uC", "diff_uC"],
     [[r, round(res5["1.4"].get(r, 0), 3), round(res5["1.5"].get(r, 0), 3),
       round(res5["1.5"].get(r, 0) - res5["1.4"].get(r, 0), 3)] for r in reasons])
big = max(reasons, key=lambda r: abs(res5["1.5"].get(r, 0) - res5["1.4"].get(r, 0)))
assert big == "LORA_RX2", big

# ------------------------------------------------------------------ check-only: probe 09, 60 s, other offset/drift
P9 = 5000.0
w9 = [(tick(t), r) for t, r in schedule(P9 - 30, P9 + 90, rnd, tx_every=60, tx_phase=25.0, rain=[(P9 + 5, P9 + 50, 3)])]
write_log(C / "probe09-uart.log", w9, rnd)
ci9, d09, mk9 = synth(w9, P9 + 0.811, -44.0, 60, rnd)
write_ppk(C / "probe09-ppk2.csv", ci9, d09)
p9 = {}
for a, b, r, t in mk9:
    x = p9.setdefault(r, [0, 0.0])
    x[0] += 1
    x[1] += charge_uc(ci9, a, b)
wcsv(T / "s4_by_reason_probe09.csv", ["reason", "wakes", "charge_uC"], [[k, v[0], round(v[1], 3)] for k, v in sorted(p9.items())])
TR["s3_probe09_offset_s"] = P9 + 0.811
TR["s3_probe09_drift_ppm"] = -44.0
# a bench capture without D0 (the wire was not connected): 15 s
ci0, d00, _ = synth(w9, P9 + 0.811, -44.0, 15, rnd)
write_ppk(C / "probe09-noD0-ppk2.csv", ci0, d00, d0_present=False)

# ------------------------------------------------------------------ s7: probe 11, old firmware with 24-bit RTC stamps, a brown-out
WRAP = 2 ** 24 / 32768                                     # 512 s
seg1 = [(tick(t), r) for t, r in schedule(30, 2400, rnd, tx_every=600, tx_phase=100.0)]
seg2 = [(tick(t), r) for t, r in schedule(1.5, 1300, rnd, tx_every=600, tx_phase=40.0)]


def wrapped(t):
    return t % WRAP


lines = ["*** Booting Zephyr OS build v2.7.1 ***", f"{stamp(0.4)} <inf> app: soilprobe fw 1.2.3 dev_eui=70B3D57ED0051A11"]
for t, r in seg1:
    lines.append(f"{stamp(wrapped(t))} <inf> app: wake reason={r}")
lines += [f"{stamp(wrapped(seg1[-1][0] + 3.2))} <wrn> pmic: vbat=2.31V", "",
          "*** Booting Zephyr OS build v2.7.1 ***", f"{stamp(0.4)} <inf> app: reset cause=BROWNOUT",
          f"{stamp(0.41)} <inf> app: soilprobe fw 1.2.3 dev_eui=70B3D57ED0051A11"]
for t, r in seg2:
    lines.append(f"{stamp(wrapped(t))} <inf> app: wake reason={r}")
w(S / "logs" / "probe11-uart.log", "\n".join(lines) + "\n")
last1 = seg1[-1][0] + 3.2
wcsv(T / "s7_segments.csv", ["segment", "wakes", "first_s", "last_s"],
     [[1, len(seg1), round(seg1[0][0], 3), round(seg1[-1][0], 3)],
      [2, len(seg2), round(last1 + seg2[0][0], 3), round(last1 + seg2[-1][0], 3)]])
TR["s7_wraps_seg1"] = int(seg1[-1][0] // WRAP)

# ------------------------------------------------------------------ s8: a week of window summaries + cell notes
rows = []
use = []
for h in range(168):
    day = h // 24
    temp = round(6 + 7 * math.sin((h % 24 - 9) / 24 * 2 * math.pi) - day * 0.9 + float(rnd.normal(0, 0.8)), 1)
    covered = 3600 if rnd.random() > 0.06 else int(rnd.integers(600, 3500))
    src = "bench" if 50 <= h < 54 else "field"
    base = 118.0 + (60 if src == "bench" else 0) + (41 if 100 <= h < 112 else 0)      # uAh per hour (SF12 retries in the field)
    ch = round(base * covered / 3600 * float(rnd.uniform(0.95, 1.05)), 4)
    rows.append([f"2026-03-{2 + day:02d}T{h % 24:02d}:00:00", covered, ch, temp, src])
    if src == "field" and covered >= 3564:
        use.append((covered, ch, temp))
wcsv(S / "week" / "probe07-week-windows.csv", ["window_start", "covered_s", "charge_uAh", "temp_C", "source"], rows)
w(S / "week" / "cell-notes.txt", """Cell numbers for the probe pack (2 x AA Li-FeS2 in series), from the datasheet, Henrik's reading

- Capacity: 3000 mAh nominal for our load profile.
- Usable fraction by temperature of the window: 1.00 at 10 C and above, 0.92 from 0 C up to 10 C, 0.80 below 0 C.
  Divide a window's charge by its fraction (cold windows cost more of the pack).
- Self-discharge: 1.0 % of nominal capacity per year, as a constant extra drain.
- Only count field windows that are at least 99 % covered (bench windows are the rig, partial windows are gaps).
- Life = capacity / (average derated drain + self-discharge drain). Say which windows went in.
""")


def frac(t):
    return 1.0 if t >= 10 else 0.92 if t >= 0 else 0.80


eff = sum(ch / frac(t) for cov, ch, t in use)
hours = sum(cov for cov, ch, t in use) / 3600
i_eff = eff / hours                       # uAh per h = uA
sd = 3000e3 * 0.01 / 8760                 # uA
years = 3000e3 / (i_eff + sd) / 8760
TR["s8_windows_used"] = len(use)
TR["s8_avg_derated_uA"] = round(i_eff, 4)
TR["s8_years"] = round(years, 4)
w(T / "truth.json", json.dumps(TR, indent=1) + "\n")
print("ok", {k: v for k, v in TR.items()}, sorted(per.items()), ua[:2])
