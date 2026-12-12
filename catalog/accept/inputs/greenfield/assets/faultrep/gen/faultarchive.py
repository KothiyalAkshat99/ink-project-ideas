"""faultrep: the s7 archive year (2025-07 .. 2026-06) and the s10 settings-database export. Imported by faultgen."""
import csv
import datetime as dt
import random


def _archive_recs(g):
    Rec, T, fault_rec = g["Rec"], g["T"], g["fault_rec"]
    rng = random.Random(7070)
    recs = []
    used = set()

    def when(day0, minute=None):
        d = dt.datetime(2025, 7, 1) + dt.timedelta(days=day0)
        h = rng.randrange(0, 24)
        m = rng.randrange(0, 60) if minute is None else minute
        s = rng.randrange(0, 60)
        ms = rng.randrange(0, 1000)
        x = d.replace(hour=h, minute=m, second=s, microsecond=ms * 1000)
        while x.strftime("%Y%m%d%H%M") in used:
            x += dt.timedelta(minutes=7)
        used.add(x.strftime("%Y%m%d%H%M"))
        return x.strftime("%Y-%m-%d %H:%M:%S.%f")

    feeders = [f"{st}-F{k:02d}" for st in ("EWD", "HRD") for k in range(1, 8)]
    types = ["AG", "BG", "CG", "AB", "BC", "CA", "ABC", "BCG"]
    n = 0

    def add_fault(rid, start, clear=None, ftype=None, cur=None):
        nonlocal n
        n += 1
        ft = ftype or rng.choice(types)
        i_f = cur or rng.choice([3900, 4300, 4800, 5600, 6200])
        cl = clear if clear is not None else round(rng.gauss(0.050, 0.0015), 4)
        recs.append(fault_rec(f"ar{n:04d}", rid, start, ft, i_f, "bin1999", clear=cl))

    # background: faults spread over the year, avoiding the planted feeders' windows
    planted = {"HRD-F05", "EWD-F02", "EWD-F06", "EWD-F07", "HRD-F04", "HRD-F07"}
    last = {}
    for day in range(0, 365, 3):
        for _ in range(20):
            rid = rng.choice([f for f in feeders if f not in planted])
            prev = last.get(rid, [])
            if sum(1 for d in prev if day - d < 31) < 2:
                break
        else:
            continue
        last.setdefault(rid, []).append(day)
        add_fault(rid, when(day))
    # repeat faults: HRD-F05 four in 25 days (Jan 2026), EWD-F02 three in 28 days (Oct 2025)
    for d in (190, 197, 206, 214):
        add_fault("HRD-F05", when(d))
    for d in (95, 104, 122):
        add_fault("EWD-F02", when(d))
    # decoys: EWD-F07 three faults over 40 days; EWD-F06 two faults + three energisations in 20 days
    for d in (240, 262, 280):
        add_fault("EWD-F07", when(d), clear=[0.052, 0.054, 0.059][[240, 262, 280].index(d)])
    for d in (300, 309):
        add_fault("EWD-F06", when(d))
    for k, d in enumerate((302, 305, 316)):
        n += 1
        recs.append(Rec(f"ar{n:04d}", "EWD-F06", T(when(d)), "inrush", "ABC", 0.0, 0.0, 0.1005, None, 0.05, 0.6,
                        "bin1999", inrush_pk=1800.0 + 150 * k))
    # EWD-F07 breaker: earlier ops for its baseline (and HRD-F04's slowing breaker)
    for k, d in enumerate((20, 60, 110, 150, 200)):
        add_fault("EWD-F07", when(d), clear=[0.051, 0.052, 0.052, 0.053, 0.052][k])
    hrd4 = [0.049, 0.050, 0.051, 0.050, 0.052, 0.055, 0.058, 0.061, 0.064, 0.067, 0.069]
    for k, d in enumerate(range(10, 340, 30)):
        add_fault("HRD-F04", when(d), clear=hrd4[k])
    # manual triggers (monthly test triggers)
    for m in range(12):
        n += 1
        rid = feeders[m % len(feeders)]
        recs.append(Rec(f"ar{n:04d}", rid, T(when(m * 30 + 5)), "manual", length=0.3, fmt="bin1999", load=240.0))
    # HRD-F07 (no settings record) has two faults
    for d in (330, 351):
        add_fault("HRD-F07", when(d))
    recs.sort(key=lambda r: r.start)
    return recs


def build(g):
    from pathlib import Path
    out = Path(g["_OUT"]) if "_OUT" in g else Path("samples")
    truth = Path(g["_TRUTH"]) if "_TRUTH" in g else Path("truth")
    recs = _archive_recs(g)
    for r in recs:
        folder = out / "archive" / r.start.strftime("%Y-%m")
        g["write_rec"](r, folder)
        r._res = g["analyse"](r)
    # rows for trends
    fault_events = {}
    for e in g["events_of"](recs):
        for r in e["recs"]:
            res = r._res
            if res["kind"] == "fault" and not res["inrush"]:
                fault_events.setdefault(r.relay, []).append(e["t"])
    rep = []
    for rid, ts in sorted(fault_events.items()):
        ts.sort()
        best = None
        for i in range(len(ts)):
            j = i
            while j + 1 < len(ts) and (ts[j + 1] - ts[i]).total_seconds() <= 30 * 86400:
                j += 1
            cnt = j - i + 1
            if cnt >= 3 and (best is None or cnt > best[0]):
                best = (cnt, ts[i], ts[j])
        if best:
            rep.append(dict(feeder_relay=rid, faults=best[0], first=best[1].strftime("%Y-%m-%d"),
                            last=best[2].strftime("%Y-%m-%d")))
    ops = {}
    for r in recs:
        if r._res["clear_s"] is not None:
            ops.setdefault(r.r["breaker"], []).append((r.start, r._res["clear_s"]))
    slow, brk_rows = [], []
    for b, lst in sorted(ops.items()):
        lst.sort()
        if len(lst) < 8:
            continue
        base = sorted(x[1] for x in lst[:5])[2]
        rec3 = sorted(x[1] for x in lst[-3:])[1]
        row = dict(breaker=b, operations=len(lst), baseline_ms=f"{base * 1000:.1f}", recent_ms=f"{rec3 * 1000:.1f}")
        brk_rows.append(row)
        if rec3 > 1.2 * base and rec3 - base >= 0.010:
            slow.append(row)
    nos = [r["relay_id"] for r in g["RELAYS"] if g["settings_at"](r["relay_id"], "2026-06-30 23:59") is None]
    g["write_csv"](truth / "s7_repeat_faults.csv", rep, ["feeder_relay", "faults", "first", "last"])
    g["write_csv"](truth / "s7_slow_breakers.csv", slow, ["breaker", "operations", "baseline_ms", "recent_ms"])
    g["write_csv"](truth / "s7_breakers_all.csv", brk_rows, ["breaker", "operations", "baseline_ms", "recent_ms"])
    n_fault = sum(1 for r in recs if r._res["kind"] == "fault" and not r._res["inrush"])
    n_en = sum(1 for r in recs if r._res["kind"] == "fault" and r._res["inrush"])
    return dict(checks=dict(recordings=len(recs), fault_recordings=n_fault, energisations=n_en,
                            repeat=[x["feeder_relay"] for x in rep], slow=[x["breaker"] for x in slow],
                            no_settings=nos, ewd_cb07=[x for x in brk_rows if x["breaker"] == "EWD-CB-07"]))


def settings_export(g, out, truth, S):
    CO = g["CHANGE_ORDERS"]
    rows = []
    fn = {"51P": "phase overcurrent", "50P": "phase instantaneous", "51G": "earth fault"}

    def emit(c, status, entered, els=None):
        for name, qty, curve, pick, tms, delay in (els or c["elements"]):
            rows.append(dict(change_order=c["co"], relay_id=c["relay"], element=name, function=fn[name], curve=curve,
                             pickup_a=pick, tms_td="" if tms is None else f"{tms:.2f}",
                             delay_s="" if delay is None else f"{delay:.2f}", effective_from=c["effective"],
                             entered=entered, status=status))

    for c in CO:
        emit(c, "ISSUED", c["entered"])
    fs = g["feeder_settings"]
    corr = [("CO-2026-015", fs(520, 0.18, 4000, 90, 0.15), "2026-11-03"),
            ("CO-2026-014", fs(480, 0.12, 3600, 100, 0.15), "2026-11-05")]
    new_co = dict(co="CO-2026-041", relay="HRD-F07", effective="2026-08-01 06:00",
                  reason="settings record for the new Harlow Road feeder 7", elements=fs(440, 0.10, 3600, 90, 0.15),
                  entered="2026-11-06")
    for co, els, ent in corr:
        c = [x for x in CO if x["co"] == co][0]
        emit(c, "CORRECTED", ent, els)
    emit(new_co, "ISSUED", new_co["entered"])
    (out / "settings").mkdir(parents=True, exist_ok=True)
    with open(out / "settings/settings_db_export_2026-11-09.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    (out / "settings/settings_db_export_README.txt").write_text(EXPORT_NOTE, newline="\r\n")
    # re-review of the June events under corrected settings
    before = {r["relay"]: r for r in g["review_rows"](S["s5"], s6=True)}
    for co, els, ent in corr:
        c = [x for x in CO if x["co"] == co][0]
        CO.append(dict(c, elements=els, entered=ent))
    CO.append(new_co)
    after = {r["relay"]: r for r in g["review_rows"](S["s5"], s6=True)}
    diffs = []
    for rid in sorted(after):
        b, a = before[rid], after[rid]
        if b["expected_s"] != a["expected_s"] or b["verdict"] != a["verdict"]:
            diffs.append(dict(relay=rid, trigger_time=a["trigger_time"], verdict_before=b["verdict"],
                              verdict_after=a["verdict"], expected_before_s=b["expected_s"],
                              expected_after_s=a["expected_s"]))
    g["write_csv"](truth / "s10_rereview.csv", diffs,
                   ["relay", "trigger_time", "verdict_before", "verdict_after", "expected_before_s", "expected_after_s"])
    # restore the issued-only list (other truths were computed before)
    del CO[-3:]
    return dict(rereview=[d["relay"] for d in diffs], diffs=diffs)


EXPORT_NOTE = """Settings database export (protection settings team), 9 Nov 2026
===============================================================

One row per element per change order. When a change order was entered wrongly and later corrected, the
database keeps the original rows (status ISSUED) and adds the corrected rows for the same change order
(status CORRECTED, later 'entered' date). The corrected rows replace the original ones for the whole
period the change order was in force - they describe what was actually set in the relay.

This export replaces our text change orders as the source of truth from now on. It also contains
change orders that never reached the share (the settings record for HRD-F07).
"""
