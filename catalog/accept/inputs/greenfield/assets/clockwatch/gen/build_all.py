#!/usr/bin/env python3
"""clockwatch asset generator (stdlib only, deterministic, seed 6107).

Arjun's spool captures from a prop-trading firm's hosts: chrony 4.x tracking.log files (with the default 32-line
banner), linuxptp ptp4l/phc2sys syslog lines, a copytruncate capture, a month of two gateways' logs (rotated daily,
gzip), and a 200-host 1 Hz load set. Hosts, IPs and clock IDs are made up. The module's evidence functions are the
reference engine that writes truth/clockwatch.json.
Run from the assets folder: python3 -I gen/build_all.py [--no-bulk]
"""
import gzip
import json
import math
import os
import random
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
UTC = timezone.utc
BANNER = ("=" * 123 + "\n"
          "   Date (UTC) Time     IP Address   St   Freq ppm   Skew ppm     Offset L Co  Offset sd Rem. corr. "
          "Root delay Root disp. Max. error\n" + "=" * 123 + "\n")
TOL = {"gateway": 100.0, "backoffice": 1000.0}
GAP_CHRONY, GAP_PTP = 64, 4


def ts(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def fmt_off(ns):
    return "%10.3e" % (ns * 1e-9)


def parse_off(s):
    return round(float(s) * 1e9, 3)   # ns, as printed


def chrony_line(dt, src, off_ns, rng, stratum):
    sd = abs(off_ns) * 0.2 + 900
    return "%s %-15s %2d %10.3f %10.3f %s N %2d %10.3e %10.3e %10.3e %10.3e %10.3e\n" % (
        ts(dt), src, stratum, -2.637 + rng.uniform(-0.05, 0.05), rng.uniform(0.002, 0.02), fmt_off(off_ns),
        1, sd * 1e-9, rng.uniform(-1, 1) * 1e-7, (0.0 if stratum == 1 else 2.1e-4), 1.2e-5, 4.0e-5)


class Chrony:
    """One host's chrony tracking log: lines with the banner every 32 entries (per file)."""

    def __init__(self):
        self.samples = []   # (datetime, offset_ns as printed, source)

    def add(self, dt, src, off_ns):
        printed = fmt_off(off_ns)
        self.samples.append((dt, parse_off(printed), src))


def write_chrony(path, rows, rng, gz=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    op = gzip.open if gz else open
    kw = {"mode": "wt", "encoding": "ascii"} if gz else {"mode": "w", "encoding": "ascii", "newline": "\n"}
    if gz:
        f = gzip.GzipFile(path, "wb", mtime=0)
        w = lambda s: f.write(s.encode())
    else:
        f = open(path, "w", encoding="ascii", newline="\n")
        w = f.write
    for i, (dt, off, src) in enumerate(rows):
        if i % 32 == 0:
            w(BANNER)
        w(chrony_line(dt, src, off, rng, 1 if src.startswith(("PPS", "GPS")) else 2))
    f.close()


# ------------------------------------------------------------------------------------------- evidence engine
def evidence(samples, tol_us, gap_s, tol_at=None):
    """samples: [(dt, ns, src)]. tol_at(dt) -> tolerance us (dated classes) overrides tol_us."""
    out = []
    run = None
    mx = (0.0, None)
    gaps = []
    prev = None
    for dt, ns, src in samples:
        us = abs(ns) / 1000.0
        if us > mx[0]:
            mx = (us, dt)
        t = tol_at(dt) if tol_at else tol_us
        if us > t:
            if run is None:
                run = [dt, dt, 1, us]
            else:
                run[1] = dt
                run[2] += 1
                run[3] = max(run[3], us)
        elif run is not None:
            out.append(run)
            run = None
        if prev is not None and (dt - prev).total_seconds() > gap_s:
            gaps.append([prev, dt])
        prev = dt
    if run is not None:
        out.append(run)
    return {"max_abs_us": round(mx[0], 3), "max_at": ts(mx[1]) if mx[1] else None, "samples": len(samples),
            "out_samples": sum(r[2] for r in out),
            "intervals": [{"start": ts(a), "end": ts(b), "samples": n, "peak_us": round(p, 3)} for a, b, n, p in out],
            "gaps": [{"from": ts(a), "to": ts(b), "seconds": int((b - a).total_seconds())} for a, b in gaps]}


def alerts(samples, tol_us, consecutive, gap_alert_s):
    al = []
    run = 0
    prev = None
    prev_src = None
    for dt, ns, src in samples:
        if prev is not None and (dt - prev).total_seconds() > gap_alert_s:
            al.append({"rule": "evidence_gap", "at": ts(prev + timedelta(seconds=gap_alert_s))})
        if prev_src is not None and src != prev_src:
            al.append({"rule": "source_change", "at": ts(dt), "from": prev_src, "to": src})
        if abs(ns) / 1000.0 > tol_us:
            run += 1
            if run == consecutive:
                al.append({"rule": "offset_over_tolerance", "at": ts(dt)})
        else:
            run = 0
        prev, prev_src = dt, src
    return al


def chrony_day(rng, start, end, src, sd_ns, step=16):
    out = []
    dt = start
    walk = 0.0
    while dt <= end:
        walk = walk * 0.92 + rng.gauss(0, sd_ns * 0.4)
        out.append([dt, walk + rng.gauss(0, sd_ns * 0.6), src])
        dt += timedelta(seconds=step)
    return out


def finish(rows):
    return [(dt, parse_off(fmt_off(ns)), src) for dt, ns, src in rows]


def excursion(rows, at, n, peak_ns, rng, sign=1):
    idx = next(i for i, r in enumerate(rows) if r[0] >= at)
    for k in range(n):
        shape = math.sin(math.pi * (k + 0.5) / n)
        v = peak_ns * (0.8 + 0.2 * shape) if k != n // 2 else peak_ns
        rows[idx + k][1] = sign * v
    return rows[idx][0]


def main():
    bulk = "--no-bulk" not in sys.argv
    rng = random.Random(6107)
    truth = {}
    # ---------------------------------------------------------------- registry
    hosts = [("gw-0%d" % i, "gateway", "PPS0") for i in range(1, 7)] + [("md-01", "gateway", "PPS0"),
                                                                         ("md-02", "gateway", "PPS0")] + \
            [("bo-0%d" % i, "backoffice", "10.20.0.%d" % (11 + (i % 2))) for i in range(1, 5)]
    os.makedirs(os.path.join(S, "registry"), exist_ok=True)
    with open(os.path.join(S, "registry/tolerance_classes.csv"), "w") as f:
        f.write("class,max_offset_us,description\ngateway,100,order gateways and market-data handlers (RTS 25 HFT)\n"
                "backoffice,1000,risk, booking and reporting hosts\n")
    with open(os.path.join(S, "registry/hosts.csv"), "w") as f:
        f.write("host,class,team,log\n")
        for h, c, _ in hosts:
            f.write("%s,%s,%s,chrony\n" % (h, c, "exec" if h[:2] in ("gw", "md") else "platform"))
    sd = {"gateway": 6000.0, "backoffice": 160000.0}
    # ---------------------------------------------------------------- day 1 (s1): 2025-03-03 06:00-12:00
    d1s, d1e = datetime(2025, 3, 3, 6, 0, 0), datetime(2025, 3, 3, 11, 59, 59)
    day1 = {}
    for h, c, src in hosts:
        day1[h] = chrony_day(rng, d1s, d1e, src, sd[c])
    plant = {}
    plant["gw-03"] = excursion(day1["gw-03"], datetime(2025, 3, 3, 9, 14, 0), 9, 212400.0, rng)
    plant["gw-05"] = excursion(day1["gw-05"], datetime(2025, 3, 3, 7, 2, 20), 1, 141700.0, rng, -1)
    plant["bo-02"] = excursion(day1["bo-02"], datetime(2025, 3, 3, 10, 45, 0), 4, 1384000.0, rng)
    plant["bo-01"] = excursion(day1["bo-01"], datetime(2025, 3, 3, 8, 30, 0), 5, 612000.0, rng)
    day1["md-02"] = [r for r in day1["md-02"] if not (datetime(2025, 3, 3, 10, 2, 9) <= r[0] <= datetime(2025, 3, 3, 10, 31, 11))]
    for r in day1["gw-06"]:
        if datetime(2025, 3, 3, 8, 40, 16) <= r[0] < datetime(2025, 3, 3, 9, 5, 52):
            r[2] = "10.20.0.11"
            r[1] = r[1] * 6
    for h in day1:
        day1[h] = finish(day1[h])
        write_chrony(os.path.join(S, "spool_2025-03-03/chrony/%s/tracking.log" % h), day1[h], rng)
    cls = {h: c for h, c, _ in hosts}
    truth["s1"] = {h: evidence(day1[h], TOL[cls[h]], GAP_CHRONY) for h in day1}
    # ---------------------------------------------------------------- day 2 (s2): rename rotation at 07:30
    d2s, d2e = datetime(2025, 3, 4, 6, 0, 0), datetime(2025, 3, 4, 8, 59, 59)
    rot = datetime(2025, 3, 4, 7, 30, 0)
    day2 = {}
    for h, c, src in hosts:
        sdx = 30000.0 if h == "bo-01" else sd[c]
        day2[h] = chrony_day(rng, d2s, d2e, src, sdx)
    excursion(day2["gw-02"], datetime(2025, 3, 4, 7, 41, 0), 5, 163900.0, rng)
    excursion(day2["bo-01"], datetime(2025, 3, 4, 8, 12, 0), 4, 151200.0, rng)
    for h in day2:
        day2[h] = finish(day2[h])
        a = [r for r in day2[h] if r[0] < rot]
        b = [r for r in day2[h] if r[0] >= rot]
        write_chrony(os.path.join(S, "spool_2025-03-04/chrony/%s/tracking.log.1" % h), a, rng)
        write_chrony(os.path.join(S, "spool_2025-03-04/chrony/%s/tracking.log" % h), b, rng)
    truth["s2"] = {h: evidence(day2[h], TOL[cls[h]], GAP_CHRONY) for h in day2}
    # ---------------------------------------------------------------- PTP (s3): px-01..04, 1 Hz, 06:00-06:40
    ptp_hosts = ["px-01", "px-02", "px-03", "px-04"]
    with open(os.path.join(S, "registry/hosts_ptp_team.csv"), "w") as f:
        f.write("host,class,team,log,interface\n")
        for h in ptp_hosts:
            f.write("%s,gateway,fpga,ptp,enp3s0f0\n" % h)
    ptp = {}
    gm_a, gm_b = "0cc47a.fffe.0a1b2c", "0cc47a.fffe.0a1b2d"
    for h in ptp_hosts:
        lines = []
        samples = []
        t0 = datetime(2025, 3, 4, 6, 0, 0)
        mono = 1834.0 + rng.randint(0, 50000)
        po = 0.0
        lines.append((t0 - timedelta(seconds=3), "ptp4l", "selected best master clock %s" % gm_a))
        lines.append((t0 - timedelta(seconds=2), "ptp4l", "port 1 (enp3s0f0): UNCALIBRATED to SLAVE on MASTER_CLOCK_SELECTED"))
        src = gm_a
        for s in range(2400):
            dt = t0 + timedelta(seconds=s)
            fr1, fr2 = rng.uniform(0.05, 0.45), rng.uniform(0.5, 0.95)
            mo = int(round(rng.gauss(0, 15)))
            phc = int(round(rng.gauss(0, 9)))
            has_master = True
            state = "s2"
            if h == "px-02":
                if s == 1200:
                    lines.append((dt + timedelta(seconds=fr1 * 0.5), "ptp4l",
                                  "port 1 (enp3s0f0): SLAVE to LISTENING on ANNOUNCE_RECEIPT_TIMEOUT_EXPIRES"))
                if 1200 <= s < 1410:
                    has_master = False
                if s == 1408:
                    lines.append((dt + timedelta(seconds=fr1), "ptp4l", "port 1 (enp3s0f0): LISTENING to UNCALIBRATED on RS_SLAVE"))
                if s == 1409:
                    lines.append((dt + timedelta(seconds=fr1), "ptp4l", "selected best master clock %s" % gm_a))
                    lines.append((dt + timedelta(seconds=fr1 + 0.01), "ptp4l",
                                  "port 1 (enp3s0f0): UNCALIBRATED to SLAVE on MASTER_CLOCK_SELECTED"))
                if s == 1410:
                    mo, state = 31877, "s0"
                elif s == 1411:
                    mo, state = 3104, "s1"
            if h == "px-04" and 1870 <= s < 1876:
                mo = [118400, 131900, 145200, 139800, 127300, 104600][s - 1870]
            if h == "px-03" and s == 720:
                lines.append((dt + timedelta(seconds=fr1 * 0.5), "ptp4l", "selected best master clock %s" % gm_b))
                src = gm_b
            if has_master:
                lines.append((dt + timedelta(seconds=fr1), "ptp4l",
                              "master offset %10d %s freq %+7d path delay %8d" % (mo, state, 12034 + rng.randint(-40, 40),
                                                                                  541 + rng.randint(-6, 6))))
            lines.append((dt + timedelta(seconds=fr2), "phc2sys",
                          "CLOCK_REALTIME phc offset %9d s2 freq %+7d delay %6d" % (phc, -4123 + rng.randint(-30, 30),
                                                                                  509 + rng.randint(-8, 8))))
            if has_master:
                samples.append((dt, float(mo + phc), src))
        lines.sort(key=lambda x: x[0])
        p = os.path.join(S, "spool_ptp_2025-03-04/%s/messages" % h)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", newline="\n") as f:
            for dt, prog, msg in lines:
                m = mono + (dt - t0).total_seconds()
                f.write("%s+00:00 %s %s[%.3f]: %s\n" % (dt.strftime("%Y-%m-%dT%H:%M:%S.%f"), h, prog, m, msg))
        ptp[h] = samples
    truth["s3"] = {h: evidence(ptp[h], 100.0, GAP_PTP) for h in ptp}
    truth["s3"]["px-03_source_change"] = {"at": "2025-03-04 06:12:00", "from": gm_a, "to": gm_b}
    # ---------------------------------------------------------------- copytruncate capture (s4): bo-03, bo-04
    c4s, c4e = datetime(2025, 3, 5, 6, 0, 0), datetime(2025, 3, 5, 8, 59, 59)
    rot4 = datetime(2025, 3, 5, 7, 30, 2)
    cap = {}
    for h in ("bo-03", "bo-04"):
        rows = chrony_day(rng, c4s, c4e, "10.20.0.%d" % (11 + (int(h[-1]) % 2)), sd["backoffice"])
        if h == "bo-03":
            excursion(rows, datetime(2025, 3, 5, 8, 5, 0), 3, 1213000.0, rng)
        rows = finish(rows)
        cap[h] = rows
        a = [r for r in rows if r[0] < rot4]
        b = [r for r in rows if r[0] >= rot4]
        write_chrony(os.path.join(S, "capture_2025-03-05/%s/1_before_rotation.log" % h), a, rng)
        write_chrony(os.path.join(S, "capture_2025-03-05/%s/2_after_truncate.log" % h), b, rng)
    with open(os.path.join(S, "capture_2025-03-05/HOW_CAPTURED.txt"), "w") as f:
        f.write(CAPTURE_NOTE)
    truth["s4"] = {h: evidence(cap[h], 1000.0, GAP_CHRONY) for h in cap}
    # ---------------------------------------------------------------- alerts (s5) on day 1
    with open(os.path.join(S, "rules/alert_rules.toml"), "w") as f:
        f.write(RULES_TOML)
    truth["s5"] = {h: alerts(day1[h], TOL[cls[h]], 3, 120) for h in day1}
    # ---------------------------------------------------------------- traceability + dated classes (s6)
    with open(os.path.join(S, "registry/class_changes.csv"), "w") as f:
        f.write("host,class,effective_from,changed_by,reason\n"
                "bo-01,gateway,2025-03-04T00:00:00Z,platform,now runs the drop-copy gateway\n"
                "md-02,backoffice,2025-03-04T00:00:00Z,exec,market-data handler retired to replay duty\n")

    def tol_at_factory(h):
        def f(dt):
            if h == "bo-01":
                return 100.0 if dt >= datetime(2025, 3, 4) else 1000.0
            if h == "md-02":
                return 1000.0 if dt >= datetime(2025, 3, 4) else 100.0
            return TOL[cls[h]]
        return f
    both = {h: day1[h] + day2[h] for h in day1}
    truth["s6"] = {"bo-01": evidence(both["bo-01"], None, GAP_CHRONY, tol_at_factory("bo-01")),
                   "md-02": evidence(both["md-02"], None, 3600 * 30, tol_at_factory("md-02")),
                   "gw-06_sources": [{"source": "PPS0", "from": "2025-03-03 06:00:00"},
                                     {"source": "10.20.0.11", "from": ts(next(r[0] for r in day1["gw-06"] if r[2] == "10.20.0.11"))},
                                     {"source": "PPS0", "from": ts(next(r[0] for r in day1["gw-06"]
                                                                       if r[0] > datetime(2025, 3, 3, 9) and r[2] == "PPS0"))}]}
    # ---------------------------------------------------------------- the month (s7): gw-07, gw-08 March 2025
    os.makedirs(os.path.join(S, "maintenance"), exist_ok=True)
    with open(os.path.join(S, "maintenance/windows.csv"), "w") as f:
        f.write("host,start_utc,end_utc,change,owner\n"
                "gw-07,2025-03-24T02:00:00Z,2025-03-24T04:00:00Z,CHG-4471 NIC firmware update,platform\n"
                "gw-08,2025-03-12T01:00:00Z,2025-03-12T01:45:00Z,CHG-4402 kernel patch,platform\n")
    mrng = random.Random(6107 + 7)
    month = {}
    for h in ("gw-07", "gw-08"):
        rows = chrony_day(mrng, datetime(2025, 3, 1, 0, 0, 0), datetime(2025, 3, 31, 23, 59, 59), "PPS0", 6000.0)
        if h == "gw-07":
            excursion(rows, datetime(2025, 3, 11, 14, 3, 0), 7, 187300.0, mrng)
            excursion(rows, datetime(2025, 3, 24, 3, 10, 0), 3, 126100.0, mrng, -1)
            for r in rows:
                if datetime(2025, 3, 18, 9, 0, 0) <= r[0] < datetime(2025, 3, 18, 11, 4, 0):
                    r[2] = "10.20.0.11"
                    r[1] *= 5
        else:
            excursion(rows, datetime(2025, 3, 12, 1, 20, 0), 4, 132900.0, mrng)
            rows = [r for r in rows if not (datetime(2025, 3, 27, 22, 0, 0) <= r[0] < datetime(2025, 3, 27, 22, 9, 0))]
        rows = finish(rows)
        month[h] = rows
        if bulk:
            for day in range(1, 32):
                dr = [r for r in rows if r[0].day == day]
                name = "tracking.log" if day == 31 else "tracking.log-202503%02d.gz" % (day + 1)
                write_chrony(os.path.join(S, "month_2025-03/chrony/%s/%s" % (h, name)), dr, mrng, gz=day != 31)
    truth["s7"] = {h: evidence(month[h], 100.0, GAP_CHRONY) for h in month}
    for h in month:
        e = truth["s7"][h]
        e["first"], e["last"] = ts(month[h][0][0]), ts(month[h][-1][0])
        e["sources"] = sorted({r[2] for r in month[h]})
    # ---------------------------------------------------------------- the load set (s8): 200 hosts x 1 Hz x 2 h
    brng = random.Random(6107 + 8)
    picks = {"h017": (datetime(2025, 3, 6, 9, 41, 27), 93400.0), "h118": (datetime(2025, 3, 6, 9, 2, 3), -171250.0),
             "h199": (datetime(2025, 3, 6, 8, 59, 59), 255500.0)}
    t8 = {}
    if bulk:
        bs = datetime(2025, 3, 6, 8, 0, 0)
        for k in range(1, 201):
            h = "h%03d" % k
            p = os.path.join(S, "load_200hosts/chrony/%s/tracking.log.1.gz" % h)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            f = gzip.GzipFile(p, "wb", mtime=0, compresslevel=6)
            buf = []
            walk = 0.0
            mx = (0.0, None)
            minute = {}
            for s in range(7200):
                dt = bs + timedelta(seconds=s)
                walk = walk * 0.97 + brng.gauss(0, 1800)
                v = walk + brng.gauss(0, 2500)
                if h in picks and dt == picks[h][0]:
                    v = picks[h][1]
                pv = parse_off(fmt_off(v))
                if s % 32 == 0:
                    buf.append(BANNER)
                buf.append("%s %-15s  1 %10.3f %10.3f %s N  1 %10.3e %10.3e  0.000e+00  1.200e-05  4.000e-05\n" % (
                    ts(dt), "PPS0", -2.6, 0.011, fmt_off(v), 1.1e-6, 1.0e-8))
                if abs(pv) / 1000 > mx[0]:
                    mx = (abs(pv) / 1000, dt)
                if h in picks:
                    m = dt.strftime("%H:%M")
                    lo, hi = minute.get(m, (pv, pv))
                    minute[m] = (min(lo, pv), max(hi, pv))
            f.write("".join(buf).encode())
            f.close()
            if h in picks:
                m = picks[h][0].strftime("%H:%M")
                t8[h] = {"max_abs_us": round(mx[0], 3), "max_at": ts(mx[1]), "minute": m,
                         "minute_min_us": round(minute[m][0] / 1000, 3), "minute_max_us": round(minute[m][1] / 1000, 3)}
        truth["s8"] = t8
    else:
        old = json.load(open(os.path.join(T, "clockwatch.json")))
        truth["s8"] = old["s8"]
    # ---------------------------------------------------------------- notes, check inputs
    os.makedirs(os.path.join(S, "notes"), exist_ok=True)
    for name, text in NOTES.items():
        with open(os.path.join(S, "notes", name), "w", newline="\n") as f:
            f.write(text)
    os.makedirs(os.path.join(CI, "broken_spool/chrony/gw-09"), exist_ok=True)
    with open(os.path.join(CI, "broken_spool/chrony/gw-09/tracking.log"), "w") as f:
        f.write(BANNER)
        f.write("2025-03-03 06:00:00 PPS0             1     -2.637      0.010 -1.234e-06 N  1  1.000e-06\n")
        f.write("2025-03-03 06:00:16 PPS0             1     -2.637      0.010      nan N  1  1.000e-06 0 0 0 0\n")
        f.write("\x00\x00\x00\x00garbage line from a disk-full event\n")
        f.write("2025-02-30 06:00:32 PPS0             1     -2.637      0.010 -1.234e-06 N  1  1.000e-06 0 0 0 0\n")
    with open(os.path.join(CI, "hosts_with_gw09.csv"), "w") as f:
        f.write("host,class,team,log\ngw-09,gateway,exec,chrony\n")
    with open(os.path.join(CI, "config_with_escalation.toml"), "w") as f:
        f.write('[alerts]\nescalate_after_minutes = 15\n\n[[mute]]\nhost = "bo-04"\nuntil = "2025-03-03T12:00:00Z"\n')
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "clockwatch.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True)
        f.write("\n")


CAPTURE_NOTE = """How the 2025-03-05 capture was taken (Arjun)

Platform switched the backoffice hosts' logrotate to copytruncate on 4 March (their log shipper keeps the file open).
On bo-03 and bo-04 I copied tracking.log every second from 06:00 to 09:00 on 5 March.

1_before_rotation.log  what tracking.log held at 07:30:01, just before logrotate ran
                       (logrotate copied it to tracking.log.1, then truncated tracking.log to 0 bytes in place)
2_after_truncate.log   what chrony wrote to the SAME tracking.log (same inode) from 07:30:02 until 09:00

chrony keeps the file open in append mode the whole time; nothing was renamed. To replay it: start with an empty
tracking.log, append the lines of 1_ at their pace, copy the file to tracking.log.1, truncate tracking.log to zero
bytes, then append the lines of 2_.
"""

RULES_TOML = """# clockwatch alert rules (Arjun's first set)
# Tolerances come from the host's class in the registry.

[[rule]]
name = "offset"
kind = "offset_over_tolerance"
consecutive_samples = 3          # alert on the 3rd consecutive sample over tolerance

[[rule]]
name = "source"
kind = "source_change"           # the reference the host is locked to changed (chrony source, PTP grandmaster)

[[rule]]
name = "gap"
kind = "evidence_gap"
seconds = 120                    # no sample for more than this

[output]
spool = "alerts/"                # one JSON line per alert event
syslog_tag = "clockwatch"
"""

NOTES = {
    "vendor_eol_2025-01.txt": """From the infrastructure lead, January 2025

The time-monitoring agent we license on the trading hosts reaches end of support on 30 June 2025 and the vendor has no
replacement for on-prem installs. Its dashboards are the only record we have of clock offsets; compliance's annual
review asks, per order gateway, for a year of evidence that it stayed within 100 microseconds of UTC (backoffice hosts
1 millisecond), with every excursion explained. Screenshots will not do this year.
""",
    "alert_router_handover_2025-09.txt": """From the infrastructure team, September 2025

Every team now sends alerts to the central alert router. The router owns repeats, escalation to on-call and silences
(with an audit trail); tools must not do their own. Hand alerts over by appending one JSON object per line to the
router's inbox file (path given by the router team, e.g. /var/spool/alert-router/inbox.jsonl):

  {"source": "clockwatch", "alertname": "...", "host": "...", "severity": "page|ticket",
   "starts_at": "2025-03-03T09:14:40Z", "summary": "...", "fingerprint": "..."}

One line per alert when it starts, one more with "ends_at" when it clears. Same fingerprint for both.
""",
    "compliance_evidence_request_2025-11.txt": """From compliance, November 2025

For the year-end review we need the evidence store to show it has not been edited after the fact: each record should
carry a hash of the previous one so any change breaks the chain, and you should be able to prove it with one command.
Old records must be carried over, not dropped.
""",
}

if __name__ == "__main__":
    main()
