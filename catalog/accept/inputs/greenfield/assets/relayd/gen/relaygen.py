"""relayd assets: RTU gateway captures (length-prefixed binary frames), link traces, site configs, notes, and the
truth from a reference link simulator that follows notes/link_model.txt exactly. Python stdlib, seeded.

python3 -I gen/relaygen.py --out samples --truth truth --check-inputs check_inputs
python3 -I gen/relaygen.py --only-bulk --out samples        # s9 fleet tar (not committed)
"""
import sys
sys.dont_write_bytecode = True
import argparse
import calendar
import io
import json
import math
import random
import struct
import tarfile
from pathlib import Path

ALARM, EVENT, TREND, BACKFILL = 0, 1, 2, 3
CLS = {0: "alarm", 1: "event", 2: "trend", 3: "backfill"}
HDR = 12          # batch header bytes
BATCH = 200       # records per batch
WINDOW = 8        # batches handed to the modem at once
LINGER = 60000    # an event or trend batch waits up to 60 s to fill


def ts(s):
    return calendar.timegm((int(s[0:4]), int(s[5:7]), int(s[8:10]), int(s[11:13]), int(s[14:16]), int(s[17:19]))) * 1000


def iso(ms):
    t = ms // 1000
    y, mo, d, h, mi, se = __import__("time").gmtime(t)[:6]
    return f"{y:04d}-{mo:02d}-{d:02d}T{h:02d}:{mi:02d}:{se:02d}Z"


def frame_v1(site, cls, tag, t, v):
    p = struct.pack(">BHBHqd", 1, site, cls, tag, t, v)
    return struct.pack(">I", len(p)) + p


def frame_v2(site, cls, tag, seq, t, v):
    p = struct.pack(">BHBHIqd", 2, site, cls, tag, seq, t, v)
    return struct.pack(">I", len(p)) + p


# ------------------------------------------------------------------ telemetry
def tags_for(site, rnd):
    rows = []
    for i in range(1, 21):
        rows.append((i, f"S{site}_ALM_{i:02d}", "alarm", "power" if i < 6 else "compressor" if i < 14 else "valve", ""))
    for i in range(21, 41):
        rows.append((i, f"S{site}_EVT_{i:02d}", "event", "valve" if i < 31 else "compressor", ""))
    groups = ["compressor"] * 16 + ["metering"] * 12 + ["valve"] * 8 + ["power"] * 4
    units = {"compressor": "kPa", "metering": "e3m3/d", "valve": "%", "power": "V"}
    for k, g in enumerate(groups):
        tag = 101 + k
        rows.append((tag, f"S{site}_{g[:3].upper()}_{tag}", "trend", g, units[g]))
    return rows


def telemetry(site, t0, t1, rnd, trend_every=120, alarm_rate=1 / 2400, event_rate=1 / 300, storm=None):
    """records (t_ms, cls, tag, value) between t0 and t1 (ms)"""
    recs = []
    tg = tags_for(site, rnd)
    trend_tags = [t for t in tg if t[2] == "trend"]
    base = {t[0]: rnd.uniform(20, 800) for t in trend_tags}
    for tag, name, kind, grp, unit in trend_tags:
        phase = rnd.uniform(0, 6.28)
        off = rnd.randrange(0, trend_every) * 1000
        t = t0 + off
        while t < t1:
            v = base[tag] * (1 + 0.04 * math.sin(phase + t / 3.6e6 / 4) + rnd.gauss(0, 0.004))
            if grp == "valve":
                v = round(min(100.0, max(0.0, 50 + 45 * math.sin(phase + t / 3.6e6 / 6))), 1)
            recs.append((t, TREND, tag, round(v, 3)))
            t += trend_every * 1000
    t = t0
    while True:
        t += int(rnd.expovariate(event_rate) * 1000)
        if t >= t1:
            break
        recs.append((t, EVENT, rnd.randint(21, 40), float(rnd.randint(0, 1))))
    t = t0
    while True:
        rate = alarm_rate
        if storm and storm[0] <= t < storm[1]:
            rate = 1 / 240
        t += int(rnd.expovariate(rate) * 1000)
        if t >= t1:
            break
        recs.append((t, ALARM, rnd.randint(1, 20), 1.0))
    recs.sort()
    return recs


def write_cap(path, site, recs, extra=b""):
    with open(path, "wb") as f:
        for t, c, tag, v in recs:
            f.write(frame_v1(site, c, tag, t, v))
        f.write(extra)


# ------------------------------------------------------------------ link traces and the reference simulator
def trace_rows(segments):
    """segments: [(start_iso, state, rate_Bps)]"""
    return "start_utc,state,rate_bytes_per_s\n" + "".join(f"{s},{st},{r}\n" for s, st, r in segments)


def link_at(segs, t_ms):
    cur = segs[0]
    for s in segs:
        if ts(s[0]) <= t_ms:
            cur = s
    return cur[1] == "up", cur[2]


def simulate(recs, segs, t0, t1, budget, preempt=False, burst=False, frame=26):
    """notes/link_model.txt. Returns delivery (rec index -> delivered ms) and day accounting."""
    pend = {ALARM: [], EVENT: [], TREND: []}
    flight = []       # [cls, [rec idx], bytes_total, bytes_left]
    deliv = {}
    acct = {}
    i = 0
    down_since = None
    burst_until = -1
    for sec in range(t0 // 1000, t1 // 1000 + 1):
        now = sec * 1000
        day = iso(now)[:10]
        a = acct.setdefault(day, [0, 0, 0])
        while i < len(recs) and recs[i][0] <= now:
            pend[recs[i][1]].append(i)
            i += 1
            if preempt and recs[i - 1][1] == ALARM:
                keep = []
                for b in flight:
                    if b[0] != ALARM and b[3] < b[2] or b[0] != ALARM and flight.index(b) > 0:
                        pend[b[0]][:0] = b[1]
                    else:
                        keep.append(b)
                flight = keep
        up, rate = link_at(segs, now)
        if not up:
            if down_since is None:
                down_since = now
            continue
        if down_since is not None:
            if now - down_since >= 600000 and burst:
                burst_until = now + 7200000
            down_since = None
        # refill the modem queue
        while len(flight) < WINDOW:
            c = next((k for k in (ALARM, EVENT, TREND) if pend[k] and (k == ALARM or len(pend[k]) >= BATCH
                                                                     or now - recs[pend[k][0]][0] >= LINGER)), None)
            if c is None:
                break
            n = min(BATCH, len(pend[c]))
            b = HDR + n * frame
            if c != ALARM and not (burst and now < burst_until) and sum(a) + b > budget:
                break
            ids = pend[c][:n]
            del pend[c][:n]
            flight.append([c, ids, b, b])
            a[c] += b          # bytes count against the day the batch is handed to the modem
        cap = rate
        while flight and cap > 0:
            b = flight[0]
            x = min(cap, b[3])
            b[3] -= x
            cap -= x
            if b[3] == 0:
                for r in b[1]:
                    deliv[r] = now
                flight.pop(0)
    return deliv, acct


def lat_stats(recs, deliv, cls):
    lat = [deliv[k] - recs[k][0] for k in range(len(recs)) if recs[k][1] == cls and k in deliv]
    miss = sum(1 for k in range(len(recs)) if recs[k][1] == cls and k not in deliv)
    return (max(lat) / 1000 if lat else None), miss, len(lat)


# ------------------------------------------------------------------ scenario
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    ap.add_argument("--only-bulk", action="store_true")
    a = ap.parse_args()
    out, tr, ck = Path(a.out), Path(a.truth), Path(a.check_inputs)
    if a.only_bulk:
        fleet(out, None, {}, write=True)
        return
    for d in ("gateway", "sites", "links", "notes", "field/storm_2027-03-14", "billing", "requests"):
        (out / d).mkdir(parents=True, exist_ok=True)
    tr.mkdir(parents=True, exist_ok=True)
    ck.mkdir(parents=True, exist_ok=True)
    checks = {}
    rnd = random.Random(3201)
    site = 17
    (out / "sites/site-17_tags.csv").write_text("tag,name,class,group,unit\n" + "".join(
        f"{t},{n},{k},{g},{u}\n" for t, n, k, g, u in tags_for(site, random.Random(1))))
    # ---------------- s1: one day of site-17, malformed frames at the end, a link trace with drops
    t0, t1 = ts("2027-02-10T00:00:00"), ts("2027-02-11T00:00:00")
    recs1 = telemetry(site, t0, t1, rnd)
    bad = (struct.pack(">I", 22) + struct.pack(">BHBHqd", 1, site, 7, 5, t1 - 1000, 1.0)      # unknown class 7
           + struct.pack(">I", 9) + b"\x01\x00\x11\x02\x00\x65\x00\x00\x00"                  # wrong length 9
           + struct.pack(">I", 22) + struct.pack(">BHBHq", 1, site, 2, 101, t1 - 500))       # truncated at the end
    write_cap(out / "gateway/site-17_2027-02-10.cap", site, recs1, bad)
    segs1 = [("2027-02-10T00:00:00", "up", 4000), ("2027-02-10T07:12:00", "down", 0), ("2027-02-10T07:31:00", "up", 4000),
             ("2027-02-10T15:02:00", "down", 0), ("2027-02-10T15:04:30", "up", 1500), ("2027-02-10T16:00:00", "up", 4000),
             ("2027-02-10T21:40:00", "down", 0), ("2027-02-10T22:55:00", "up", 4000)]
    (out / "links/site-17_link_2027-02-10.csv").write_text(trace_rows(segs1))
    cnt = {CLS[c]: sum(1 for r in recs1 if r[1] == c) for c in (ALARM, EVENT, TREND)}
    d1, _ = simulate(recs1, segs1, t0, t1 + 3600000, budget=10 ** 12)
    assert len(d1) == len(recs1)
    (tr / "s1_counts.csv").write_text("class,records\n" + "".join(f"{k},{v}\n" for k, v in cnt.items()))
    checks["s1"] = dict(counts=cnt, rejected=3, frames=len(recs1) + 3)
    (out / "gateway/README_frame_v1.txt").write_text(FRAME_V1)
    (out / "notes/link_model.txt").write_text(LINK_MODEL)
    # ---------------- s2: site configs
    (out / "sites/defaults.conf").write_text(DEFAULTS)
    (out / "sites/site-17.conf").write_text(SITE17)
    (out / "sites/site-09.conf").write_text(SITE09)
    (ck / "site-17_broken.conf").write_text(SITE17.replace("daily_budget_bytes = 800000", "daily_budget_bytes = 800 kB"))
    (ck / "site-17_reload.conf").write_text(SITE17.replace("daily_budget_bytes = 800000", "daily_budget_bytes = 650000"))
    checks["s2"] = dict(site17=dict(daily_budget_bytes=800000, link_type="vsat", contracted_hours="00:00-24:00",
                                    ack_window=8, batch_records=200, priority="alarm,event,trend",
                                    groups={"compressor": "101-116", "metering": "117-128", "valve": "129-136", "power": "137-140"}),
                        site09=dict(daily_budget_bytes=1500000, link_type="vsat", contracted_hours="06:00-22:00",
                                    ack_window=8, batch_records=200))
    # ---------------- s3: four days with a 30-hour outage; daily budget
    t0, t1 = ts("2027-03-01T00:00:00"), ts("2027-03-05T00:00:00")
    recs3 = telemetry(site, t0, t1, random.Random(3203))
    write_cap(out / "gateway/site-17_2027-03-01_to_04.cap", site, recs3)
    segs3 = [("2027-03-01T00:00:00", "up", 4000), ("2027-03-01T20:00:00", "down", 0), ("2027-03-03T02:00:00", "up", 4000)]
    (out / "links/site-17_link_2027-03-01_to_04.csv").write_text(trace_rows(segs3))
    B = 800000
    dN, accN = simulate(recs3, segs3, t0, t1, B)
    dB, accB = simulate(recs3, segs3, t0, t1, B, burst=True)
    reconnect = ts("2027-03-03T02:00:00")
    backlog = [k for k, r in enumerate(recs3) if r[0] < reconnect and ts("2027-03-01T20:00:00") <= r[0]]
    drainB = max(dB[k] for k in backlog) if all(k in dB for k in backlog) else None
    lmax, miss, _ = lat_stats(recs3, dN, ALARM)
    alarm_up = [dN[k] - r[0] for k, r in enumerate(recs3) if r[1] == ALARM and link_at(segs3, r[0])[0] and k in dN]
    checks["s3"] = dict(budget=B, acct_no_burst={d: sum(v) for d, v in accN.items()},
                        acct_burst={d: sum(v) for d, v in accB.items()}, burst_drained_by=iso(drainB) if drainB else None,
                        alarm_missing=miss, alarm_max_latency_up_s=max(alarm_up) / 1000,
                        backlog_records=len(backlog), trend_bytes_per_day=sum(1 for r in recs3 if r[1] == TREND) * 26 // 4)
    assert drainB and drainB <= reconnect + 7200000
    assert max(sum(v) for d, v in accN.items()) <= B + 2000, accN
    assert max(sum(v) for d, v in accB.items()) > B
    # ---------------- s4: the March storm (field capture)
    t0, t1 = ts("2027-03-14T12:00:00"), ts("2027-03-14T20:00:00")
    st = (ts("2027-03-14T14:30:00"), ts("2027-03-14T17:30:00"))
    recs4 = telemetry(site, t0, t1, random.Random(3204), storm=st)
    segs4 = [("2027-03-14T12:00:00", "up", 4000), ("2027-03-14T14:20:00", "down", 0), ("2027-03-14T15:05:00", "up", 12),
             ("2027-03-14T17:50:00", "up", 4000)]
    write_cap(out / "field/storm_2027-03-14/site-17_capture.cap", site, recs4)
    (out / "field/storm_2027-03-14/modem_link.csv").write_text(trace_rows(segs4))
    d4, _ = simulate(recs4, segs4, t0, t1 + 3600000, 10 ** 9)
    d4p, _ = simulate(recs4, segs4, t0, t1 + 3600000, 10 ** 9, preempt=True)
    late = [(recs4[k][0], d4[k]) for k in range(len(recs4)) if recs4[k][1] == ALARM and k in d4 and recs4[k][0] >= ts("2027-03-14T15:05:00")
            and recs4[k][0] < ts("2027-03-14T17:50:00")]
    (out / "field/storm_2027-03-14/control_room_log.txt").write_text(
        "Control room alarm log extract, Tamarack Creek (site 17), 14 March. Raised = RTU time, Shown = SCADA screen time.\n"
        + "".join(f"{iso(r)}  raised    shown {iso(s)}   ({(s - r) / 60000:.0f} min late)\n" for r, s in late[:14])
        + "Field report FR-2027-019: during the storm the link ran at a few bytes a second; alarms arrived behind trend data.\n")
    win = (ts("2027-03-14T15:05:00"), ts("2027-03-14T17:50:00"))
    lat_np = max(d4[k] - recs4[k][0] for k in range(len(recs4)) if recs4[k][1] == ALARM and win[0] <= recs4[k][0] < win[1])
    lat_p = max(d4p[k] - recs4[k][0] for k in range(len(recs4)) if recs4[k][1] == ALARM and win[0] <= recs4[k][0] < win[1])
    checks["s4"] = dict(max_alarm_latency_degraded_s_without=lat_np / 1000, with_preemption=lat_p / 1000,
                        alarms_in_window=sum(1 for r in recs4 if r[1] == ALARM and win[0] <= r[0] < win[1]))
    assert lat_p <= 30000 and lat_np >= 1200000, (lat_p, lat_np)
    # ---------------- s5: a morning with the link down since midnight
    t0, t1 = ts("2027-03-20T00:00:00"), ts("2027-03-20T12:00:00")
    recs5 = telemetry(site, t0, t1, random.Random(3205))
    write_cap(out / "gateway/site-17_2027-03-20_morning.cap", site, recs5)
    (out / "links/site-17_link_2027-03-20.csv").write_text(trace_rows([("2027-03-20T00:00:00", "down", 0), ("2027-03-20T09:30:00", "up", 4000)]))
    at = ts("2027-03-20T09:00:00")
    back = {CLS[c]: sum(1 for r in recs5 if r[1] == c and r[0] <= at) for c in (ALARM, EVENT, TREND)}
    oldest = min(r[0] for r in recs5)
    pend_bytes = sum(HDR / BATCH + 26 for r in recs5 if r[0] <= at)
    checks["s5"] = dict(status_at="2027-03-20T09:00:00Z", backlog=back, oldest_unsent=iso(oldest), budget_used=0,
                        link="down", backlog_bytes=int(sum(26 for r in recs5 if r[0] <= at)))
    (tr / "s5_status_backlog.csv").write_text("class,backlog\n" + "".join(f"{k},{v}\n" for k, v in back.items()))
    # ---------------- s6: downsampling of the s3 backlog per group policy
    (out / "notes/downsampling_policy_2027-04.txt").write_text(POLICY)
    pol = {"compressor": (900, 0.0), "metering": (900, 0.0), "valve": (900, 2.0), "power": None}
    tg = {t[0]: t for t in tags_for(site, random.Random(1))}
    ds = downsample([r for k, r in enumerate(recs3) if k in set(backlog) and r[1] == TREND], tg, pol)
    with open(tr / "s6_downsampled_backlog.csv", "w") as f:
        f.write("tag,interval_start,stat,value\n")
        for row in ds:
            f.write(f"{row[0]},{iso(row[1])},{row[2]},{row[3]}\n")
    with open(tr / "s6_downsampled_sample.csv", "w") as f:
        f.write("tag,interval_start,stat,value\n")
        for row in ds[::281]:
            f.write(f"{row[0]},{iso(row[1])},{row[2]},{row[3]}\n")
    checks["s6"] = dict(downsampled_rows=len(ds), backlog_trend_records=sum(1 for k in backlog if recs3[k][1] == TREND),
                        groups={g: sum(1 for r in ds if tg[r[0]][3] == g) for g in pol})
    # ---------------- s7: contract change, billing statements showing the overruns
    (out / "notes/vsat_contract_2027-07.txt").write_text(CONTRACT)
    (out / "billing/statement_2027-06.csv").write_text(STATEMENT_JUN)
    (out / "billing/statement_2027-07.csv").write_text(STATEMENT_JUL)
    checks["s7"] = dict(budget=B, max_day_bytes_allowed=B + HDR + BATCH * 26)
    # ---------------- s8: backfill request
    (out / "requests/backfill_2027-08-02.csv").write_text(
        "request_id,tag,from_utc,to_utc,reason\nBF-0231,103,2027-03-01T21:00:00Z,2027-03-02T03:00:00Z,compressor trip review\n"
        "BF-0232,131,2027-03-02T10:00:00Z,2027-03-02T10:30:00Z,valve stroke check\n")
    n231 = sum(1 for r in recs3 if r[1] == TREND and r[2] == 103 and ts("2027-03-01T21:00:00") <= r[0] < ts("2027-03-02T03:00:00"))
    n232 = sum(1 for r in recs3 if r[1] == TREND and r[2] == 131 and ts("2027-03-02T10:00:00") <= r[0] < ts("2027-03-02T10:30:00"))
    checks["s8"] = dict(BF0231=n231, BF0232=n232)
    # ---------------- s9: fleet (counts only here; tar with --only-bulk)
    fleet(out, tr, checks, write=False)
    # ---------------- s10: protocol v2, mixed gateways
    (out / "gateway/README_frame_v2.txt").write_text(FRAME_V2)
    v2(out, tr, checks)
    (out / "notes/README_share.txt").write_text(README)
    (tr / "checks.json").write_text(json.dumps(checks, indent=1, sort_keys=True) + "\n")


def downsample(trends, tg, pol):
    by = {}
    for t, c, tag, v in trends:
        g = tg[tag][3]
        p = pol[g]
        if p is None:
            continue
        iv, db = p
        by.setdefault((tag, t // (iv * 1000) * iv * 1000), []).append(v)
    rows = []
    last = {}
    for (tag, start), vs in sorted(by.items()):
        db = pol[tg[tag][3]][1]
        mean = round(sum(vs) / len(vs), 3)
        if db and tag in last and abs(mean - last[tag]) < db:
            continue
        last[tag] = mean
        rows += [(tag, start, "min", min(vs)), (tag, start, "max", max(vs)), (tag, start, "mean", mean)]
    return rows


def fleet(out, tr, checks, write):
    rnd = random.Random(3209)
    t0, t1 = ts("2027-09-01T00:00:00"), ts("2027-09-08T00:00:00")
    total = {"alarm": 0, "event": 0, "trend": 0}
    if write:
        (out / "bulk").mkdir(parents=True, exist_ok=True)
        tf = tarfile.open(out / "bulk/fleet_outage_week_2027-09.tar", "w", format=tarfile.GNU_FORMAT)
    for s in range(1, 41):
        recs = telemetry(s, t0, t1, rnd, trend_every=300)
        for r in recs:
            total[CLS[r[1]]] += 1
        if write:
            buf = io.BytesIO()
            for t, c, tag, v in recs:
                buf.write(frame_v1(s, c, tag, t, v))
            data = buf.getvalue()
            down = ("2027-09-01T06:00:00", "2027-09-07T18:00:00")
            trace = trace_rows([("2027-09-01T00:00:00", "up", 4000), (down[0], "down", 0), (down[1], "up", 4000)]).encode()
            conf = f"[site]\nid = {s}\n[link]\ntype = vsat\ndaily_budget_bytes = 800000\n".encode()
            for name, blob in ((f"fleet/site-{s:02d}.cap", data), (f"fleet/site-{s:02d}_link.csv", trace), (f"fleet/site-{s:02d}.conf", conf)):
                ti = tarfile.TarInfo(name)
                ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(blob), 1820000000, 0o644, 0, 0, "", ""
                tf.addfile(ti, io.BytesIO(blob))
    if write:
        tf.close()
        return
    checks["s9"] = dict(sites=40, records=total, outage="2027-09-01T06:00Z..2027-09-07T18:00Z")


def v2(out, tr, checks):
    rnd = random.Random(3210)
    t0 = ts("2027-10-05T00:00:00")
    recs = telemetry(23, t0, t0 + 6 * 3600000, rnd)
    buf = io.BytesIO()
    seq = 1000
    dups = 0
    back = 0
    v1n = v2n = 0
    for k, (t, c, tag, v) in enumerate(recs):
        if k < len(recs) // 3:
            buf.write(frame_v1(23, c, tag, t, v))
            v1n += 1
            continue
        # after the gateway upgrade: v2 with a sequence; the RTU clock jumps back 2 h at one point
        tt = t - 7200000 if k > len(recs) * 2 // 3 else t
        if k == len(recs) * 2 // 3 + 1:
            back = 1
        buf.write(frame_v2(23, c, tag, seq, tt, v))
        v2n += 1
        if k % 97 == 0:   # the gateway re-sends after a TCP reconnect
            buf.write(frame_v2(23, c, tag, seq, tt, v))
            dups += 1
        seq += 1
    (out / "gateway/site-23_2027-10-05_mixed.cap").write_bytes(buf.getvalue())
    cnt = {CLS[c]: sum(1 for r in recs if r[1] == c) for c in (ALARM, EVENT, TREND)}
    checks["s10"] = dict(v1=v1n, v2=v2n, duplicates=dups, stored=v1n + v2n, counts=cnt, first_seq=1000, last_seq=seq - 1)
    (tr / "s10_counts.csv").write_text("class,records\n" + "".join(f"{k},{v}\n" for k, v in cnt.items()))


FRAME_V1 = """RTU gateway telemetry frame, version 1 (from the gateway vendor's integration note, our copy)
Every record is one frame on the TCP stream: a 4-byte big-endian unsigned length N, then N payload bytes.
Payload (N = 22), all big-endian:
  u8   version          1
  u16  site id
  u8   class            0 alarm, 1 event, 2 trend (anything else is invalid)
  u16  tag id
  i64  timestamp        ms since 1970-01-01 UTC (RTU clock)
  f64  value            IEEE 754
A frame with an unknown version, an invalid class or a length that does not match its version is rejected; a frame
cut off by a closed connection is discarded. The gateway never batches: one frame per record.
"""

FRAME_V2 = """RTU gateway telemetry frame, version 2 (gateway firmware 4.x, from the vendor's release note)
Same length prefix. Payload (N = 26): u8 version 2, u16 site, u8 class, u16 tag, u32 sequence, i64 timestamp ms,
f64 value. The sequence starts where the gateway left off and increases by one per record. After a TCP reconnect the
gateway re-sends records the relay may already have: same sequence, same content. RTU clocks at some sites are
wrong (a GPS module fails, an operator sets local time): with v2 the sequence, not the timestamp, gives the order.
Version 1 gateways stay in service until each site's upgrade visit.
"""

LINK_MODEL = """How Mateus tests a relay without the real modem: the link model (for the simulator)
Trace file: CSV start_utc,state,rate_bytes_per_s; each row holds until the next one. State up/down.
The simulator runs in one-second steps of virtual time.
- Records enter the relay at their timestamp (the capture's own times).
- The relay hands batches to the modem: one class per batch, up to the configured batch size (200 records); a batch
  is a 12-byte header plus the records' frames as received. At most the ack window (8 batches) is with the modem.
- An alarm batch goes as soon as there is room; an event or trend batch is handed over when it is full or its oldest
  record has waited 60 s.
- Each second the link is up the modem sends up to rate bytes, oldest batch first; a batch is delivered when its
  last byte is sent. Nothing is lost in this model; down means nothing moves.
- Byte accounting: a batch's bytes count against the UTC day on which it is handed to the modem.
Report per record class: records in, delivered, the oldest undelivered, latency (delivered minus timestamp).
"""

DEFAULTS = """# defaults for every site; a site file overrides what it names
[link]
type = vsat
daily_budget_bytes = 1000000
contracted_hours = 00:00-24:00
[relay]
ack_window = 8
batch_records = 200
[classes]
priority = alarm,event,trend
"""

SITE17 = """# Tamarack Creek compressor station
[site]
id = 17
name = Tamarack Creek CS
[link]
daily_budget_bytes = 800000
[groups]
compressor = 101-116
metering = 117-128
valve = 129-136
power = 137-140
"""

SITE09 = """# Birch Flats block valve
[site]
id = 9
name = Birch Flats BV
[link]
daily_budget_bytes = 1500000
contracted_hours = 06:00-22:00
"""

POLICY = """Downsampling policy agreed with the control room (April)
When a site's trend backlog will not fit in what is left of today's budget, the backlog is sent downsampled per tag
group; the full-resolution records stay on the site relay for 30 days.
  compressor  15-minute intervals, min / max / mean
  metering    15-minute intervals, min / max / mean
  valve       15-minute intervals, min / max / mean, skip an interval whose mean moved less than 2.0 (%) from the
              last interval sent
  power       not downsampled (send as is, after everything else)
Intervals are aligned to the UTC quarter hour. Mean rounded to 3 decimals.
"""

CONTRACT = """VSAT service contract renewal, effective 1 July 2027 (summary from procurement)
- Monthly pool per site: 24 MB. Overage billed at 10 x the old rate, no pooling between sites.
- The provider throttles a terminal to 2 kbit/s after it exceeds 110 % of the monthly pool until month end.
Procurement's note: two sites went over in June and July after outages (statements attached); each relay must keep
to its daily budget from now on.
"""

STATEMENT_JUN = """site,terminal,month,pool_mb,used_mb,overage_mb,overage_charge
site-17,VT-4471,2027-06,24,29.8,5.8,1044.00
site-09,VT-4402,2027-06,24,21.1,0,0
site-23,VT-4519,2027-06,24,19.7,0,0
"""

STATEMENT_JUL = """site,terminal,month,pool_mb,used_mb,overage_mb,overage_charge
site-17,VT-4471,2027-07,24,22.9,0,0
site-09,VT-4402,2027-07,24,27.3,3.3,594.00
site-23,VT-4519,2027-07,24,20.2,0,0
"""

README = """Relay share
gateway/   gateway captures (binary frame streams as the RTU gateways send them) and the frame specs
sites/     site configuration files and tag lists
links/     link traces from the VSAT modems (state and rate over time)
field/     field captures and reports
notes/     link model, policies, contracts
billing/   provider statements
requests/  backfill requests from the control room
"""

if __name__ == "__main__":
    main()
