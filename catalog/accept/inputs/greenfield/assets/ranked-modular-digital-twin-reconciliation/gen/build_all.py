#!/usr/bin/env python3
"""Build every linetwin fixture (samples/) and truth file (truth/). Stdlib only, deterministic.

python3 -I gen/build_all.py   (from the assets folder)
Seeds: one per logged day, 1014 + day-of-year offset (see DAYS). The true station behaviour lives only here and in
truth/: the press is slower than Jonas's guess, the camera rejects about 4 % of parts.
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random, statistics
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linesim import simulate   # noqa: E402

ROOT = HERE.parent
S, T = ROOT / "samples", ROOT / "truth"

STATIONS = [("ST10", "Magazin"), ("ST20", "Bohren"), ("ST30", "Kamera"), ("ST40", "Presse"), ("ST50", "Puffer"),
            ("ST60", "Ausgabe")]
CAP = {"ST10": 3, "ST20": 3, "ST30": 2, "ST40": 4, "ST50": 3, "ST60": 0}
VARIANTS = [("FC-100-SW", "Frontdeckel schwarz gebohrt", True), ("FC-100-BL", "Frontdeckel blau gebohrt", True),
            ("FC-110-GR", "Frontdeckel grau ungebohrt", False)]
TRUE = {"ST10": ("normal", 6.0, 0.15), "ST20": ("normal", 11.0, 0.40), "ST30": ("lognormal", 7.5, 0.9),
        "ST40": ("lognormal", 16.8, 3.4), "ST50": ("normal", 1.5, 0.08), "ST60": ("normal", 5.0, 0.20)}
GUESS = {"ST10": 6.0, "ST20": 10.0, "ST30": 7.0, "ST40": 14.0, "ST50": 1.5, "ST60": 5.0}
NOK_RATE = 0.04


def w(rel, text, crlf=False, enc="utf-8"):
    p = S / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="\r\n" if crlf else "\n", encoding=enc) as fh:
        fh.write(text)


def r3(x):
    return round(float(x), 3)


def lognorm(rng, mean, sd):
    s2 = math.log(1 + (sd / mean) ** 2)
    return rng.lognormvariate(math.log(mean) - s2 / 2, math.sqrt(s2))


def true_stations():
    out = []
    for sid, _ in STATIONS:
        fam, m, s = TRUE[sid]
        def sample(p, rng, sid=sid, fam=fam, m=m, s=s):
            if sid == "ST20" and not p["drilled"]:
                return None
            v = rng.gauss(m, s) if fam == "normal" else lognorm(rng, m, s)
            return round(max(0.2, v), 3)
        out.append({"id": sid, "cap_after": CAP[sid], "sample": sample})
    return out


def fixed_stations(cyc):
    out = []
    for sid, _ in STATIONS:
        def sample(p, rng, sid=sid):
            if sid == "ST20" and not p["drilled"]:
                return None
            return cyc[sid]
        out.append({"id": sid, "cap_after": CAP[sid], "sample": sample})
    return out


def make_orders(rng, date, n_orders, start_h, end_h, first_no):
    orders, parts = [], []
    t0 = start_h * 3600
    span = (end_h - start_h) * 3600
    rel = sorted(rng.uniform(0, span) for _ in range(n_orders))
    for k in range(n_orders):
        vid, name, drilled = VARIANTS[rng.randrange(3)]
        qty = rng.choice([6, 8, 10, 12, 12, 16, 20])
        no = first_no + k
        release = t0 + round(rel[k] / 60) * 60
        orders.append({"no": no, "part": vid, "name": name, "qty": qty, "release": release, "drilled": drilled})
    pid = 0
    for o in orders:
        for j in range(o["qty"]):
            pid += 1
            parts.append({"pid": "%s-%04d" % (date.strftime("%y%m%d"), pid), "order": o["no"], "variant": o["part"],
                          "drilled": o["drilled"], "release": float(o["release"] - 8 * 3600), "carrier": (pid - 1) % 12 + 1})
    return orders, parts


def mes_csv(date, orders):
    lines = ["AuftragsNr;Teilenummer;Bezeichnung;Menge (Stück);Freigabe;Liefertermin"]
    for o in orders:
        rel = datetime(date.year, date.month, date.day) + timedelta(seconds=o["release"])
        due = rel + timedelta(hours=2)
        lines.append("%d;%s;%s;%d;%s;%s" % (o["no"], o["part"], o["name"], o["qty"], rel.strftime("%d.%m.%Y %H:%M"),
                                            due.strftime("%d.%m.%Y %H:%M")))
    return "\n".join(lines) + "\n"


def run_day(seed, date, n_orders, start_h=8, end_h=11, first_no=40000, stop=None):
    rng = random.Random(seed)
    orders, parts = make_orders(rng, date, n_orders, start_h, end_h, first_no)
    rng2 = random.Random(seed + 7)
    nok = {p["pid"] for p in parts if rng2.random() < NOK_RATE}
    ev = simulate(true_stations(), parts, lambda i, r: round(4.0 + r.uniform(0, 0.4), 3), rng=random.Random(seed + 1),
                  stop=stop)
    return orders, parts, ev, nok


def log_csv(date, ev, nok, *, offset=None, drop=None):
    """offset(station_id, t) -> seconds to add to the PLC clock; drop(station_id, t) -> True to leave the row out."""
    base = datetime(date.year, date.month, date.day, 8, 0, 0)
    rows = ["timestamp;station;event;carrier;part_id;order;result"]
    recs = []
    for k, (t, sid, e, p) in enumerate(ev):
        if drop and drop(sid, t):
            continue
        tt = t + (offset(sid, t) if offset else 0.0)
        res = ""
        if sid == "ST30" and e == "END":
            res = "NOK" if p["pid"] in nok else "OK"
        recs.append((round(tt, 3), k, sid, e, p, res))
    recs.sort(key=lambda r: (r[0], r[1]))  # the logger writes rows as they arrive (by PLC time)
    for tt, k, sid, e, p, res in recs:
        ts = (base + timedelta(seconds=tt)).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        rows.append("%s;%s;%s;%d;%s;%d;%s" % (ts, sid, e, p["carrier"], p["pid"], p["order"], res))
    return "\n".join(rows) + "\n"


def metrics(ev, parts, window=(0.0, 4 * 3600.0)):
    """Per-station and line outputs over the shift window (08:00-12:00 = 0..14400 s)."""
    st = {sid: {"busy": 0.0, "n": 0, "wait": [], "blocked": [], "proc": []} for sid, _ in STATIONS}
    arr, start, end = {}, {}, {}
    out_t = {}
    for t, sid, e, p in ev:
        key = (sid, p["pid"])
        if e == "ARRIVE":
            arr[key] = t
        elif e == "START":
            start[key] = t
            st[sid]["wait"].append(t - arr[key])
        elif e == "END":
            end[key] = t
            s0 = start[key]
            st[sid]["proc"].append(t - s0)
            st[sid]["busy"] += max(0.0, min(t, window[1]) - max(s0, window[0]))
            st[sid]["n"] += 1
        elif e == "LEAVE":
            if key in end:
                st[sid]["blocked"].append(t - end[key])
            if sid == "ST60":
                out_t[p["pid"]] = t
    rel = {p["pid"]: p["release"] for p in parts}
    L = window[1] - window[0]
    res = {"stations": {}, "line": {}}
    for sid, _ in STATIONS:
        d = st[sid]
        res["stations"][sid] = {"processed": d["n"], "utilisation": r3(d["busy"] / L),
                                "mean_wait_s": r3(statistics.mean(d["wait"])) if d["wait"] else 0.0,
                                "mean_blocked_s": r3(statistics.mean(d["blocked"])) if d["blocked"] else 0.0,
                                "mean_proc_s": r3(statistics.mean(d["proc"])) if d["proc"] else 0.0}
    flows = [out_t[k] - rel[k] for k in out_t]
    res["line"] = {"parts_released": len(parts), "parts_out": len(out_t),
                   "parts_out_in_window": sum(1 for v in out_t.values() if v <= window[1]),
                   "makespan_end": r3(max(out_t.values())) if out_t else None,
                   "makespan_end_clock": None, "mean_flow_s": r3(statistics.mean(flows)) if flows else None}
    return res


def clock(date, t):
    return (datetime(date.year, date.month, date.day, 8) + timedelta(seconds=t)).strftime("%H:%M:%S.%f")[:-3]


def fit(sample):
    n = len(sample)
    m = statistics.fmean(sample)
    sd = math.sqrt(sum((x - m) ** 2 for x in sample) / n)
    ll_n = sum(-0.5 * math.log(2 * math.pi * sd * sd) - (x - m) ** 2 / (2 * sd * sd) for x in sample)
    logs = [math.log(x) for x in sample]
    mu = statistics.fmean(logs)
    sg = math.sqrt(sum((y - mu) ** 2 for y in logs) / n)
    ll_l = sum(-y - 0.5 * math.log(2 * math.pi * sg * sg) - (y - mu) ** 2 / (2 * sg * sg) for y in logs)
    return {"n": n, "mean_s": round(m, 3), "sd_s": round(sd, 3),
            "sd_sample_s": round(statistics.stdev(sample), 3),
            "normal_loglik": round(ll_n, 1), "lognormal_loglik": round(ll_l, 1), "lognormal_mu": round(mu, 4),
            "lognormal_sigma": round(sg, 4), "better": "lognormal" if ll_l > ll_n else "normal",
            "loglik_margin": round(abs(ll_l - ll_n), 1)}


def proc_samples(ev, exclude=None):
    start = {}
    out = {sid: [] for sid, _ in STATIONS}
    for t, sid, e, p in ev:
        if e == "START":
            start[(sid, p["pid"])] = t
        elif e == "END":
            s0 = start[(sid, p["pid"])]
            if exclude and exclude(sid, s0, t):
                continue
            out[sid].append(round(t - s0, 3))
    return out


def main():
    truth = {}
    line = {"line": "CP Lab Linie 1 (Lernfabrik, Halle B)", "units": "seconds", "transport_s": 4.0,
            "stations": [{"id": sid, "name": nm, "cycle_s": GUESS[sid], "segment_capacity_after": CAP[sid],
                          "process_variants": (["FC-100-SW", "FC-100-BL"] if sid == "ST20" else "all")}
                         for sid, nm in STATIONS],
            "notes": "cycle times from the module data sheets and a stopwatch, Feb 2026 (J.B.); segment capacity = "
                     "carriers that fit on the conveyor between two modules; ST60 has no limit"}

    # ------------------------------------------------------------ s1: one day, the MES orders
    d1 = datetime(2026, 10, 14)
    orders, parts, ev, nok = run_day(1014, d1, 30)
    w("logs/events_2026-10-14.csv", log_csv(d1, ev, nok))
    w("mes/orders_2026-10-14.csv", mes_csv(d1, orders), crlf=True, enc="cp1252")
    w("logs/README_logger.txt", """OPC UA logger (C#, lab tool) - one CSV per day, written by the gateway PC.
Columns: timestamp (PLC local time, no zone), station, event, carrier (RFID carrier 1-12), part_id, order, result.
Events per station: ARRIVE (carrier at the stopper), START / END (process), LEAVE (stopper released).
ST20 Bohren only drills the FC-100 covers; grey covers pass through (ARRIVE and LEAVE only).
ST30 Kamera writes OK or NOK in result on END. NOK parts still go to ST60 (reject chute).
""")
    m1 = metrics(ev, parts)
    nok_by_order = {}
    for p in parts:
        nok_by_order.setdefault(p["order"], 0)
        if p["pid"] in nok:
            nok_by_order[p["order"]] += 1
    probe = parts[57]
    path = [(clock(d1, t), sid, e) for t, sid, e, p in ev if p is probe]
    skip = [p for p in parts if not p["drilled"]][3]
    truth["s1"] = {"parts": len(parts), "orders": len(orders), "nok": len(nok), "nok_by_order": nok_by_order,
                   "probe_part": probe["pid"], "probe_path": path,
                   "probe_flow_s": r3([t for t, sid, e, p in ev if p is probe and sid == "ST60" and e == "LEAVE"][0] - probe["release"]),
                   "skip_part": skip["pid"],
                   "skip_drill_events": [e for t, sid, e, p in ev if p is skip and sid == "ST20"],
                   "first_order": orders[0]["no"], "first_order_qty": orders[0]["qty"],
                   "first_release_clock": "%02d:%02d" % divmod(orders[0]["release"] // 60, 60),
                   "real_metrics": m1}

    # ------------------------------------------------------------ s2: deterministic run of the same orders
    w("line/cp-lab-line.json", json.dumps(line, indent=2, ensure_ascii=False) + "\n")
    ev2 = simulate(fixed_stations(GUESS), parts, lambda i, r: 4.0)
    m2 = metrics(ev2, parts)
    snaps = {}
    for k in (10, 18, 25):
        at = orders[k]["release"] - 8 * 3600.0 + 100.0
        hhmm = clock(d1, at)[:8]
        started = {p["pid"] for t, sid, e, p in ev2 if sid == "ST10" and e == "START" and t <= at}
        done = {p["pid"] for t, sid, e, p in ev2 if sid == "ST60" and e == "LEAVE" and t <= at}
        released = sum(1 for p in parts if p["release"] <= at)
        snaps[hhmm] = {"released": released, "started": len(started), "out": len(done), "wip_in_line": len(started - done),
                       "waiting_in_magazine": released - len(started)}
    truth["s2"] = {"sim_metrics": m2, "snapshots": snaps,
                   "last_out_clock": clock(d1, m2["line"]["makespan_end"]),
                   "probe_sim_path": [(clock(d1, t), sid, e) for t, sid, e, p in ev2 if p is probe]}

    # ------------------------------------------------------------ s3: real vs model
    res = {}
    for sid, _ in STATIONS:
        a, b = m1["stations"][sid], m2["stations"][sid]
        res[sid] = {"util_real": a["utilisation"], "util_model": b["utilisation"],
                    "util_diff": r3(a["utilisation"] - b["utilisation"]),
                    "proc_real": a["mean_proc_s"], "proc_model": b["mean_proc_s"],
                    "wait_real": a["mean_wait_s"], "wait_model": b["mean_wait_s"]}
    worst = max(res, key=lambda k: abs(res[k]["util_diff"]))
    truth["s3"] = {"residuals": res, "worst_station": worst,
                   "flow_real_s": m1["line"]["mean_flow_s"], "flow_model_s": m2["line"]["mean_flow_s"]}

    # ------------------------------------------------------------ s4: clock offsets
    d4 = datetime(2026, 10, 20)
    o4, p4, ev4, nok4 = run_day(1020, d4, 28, first_no=40120)
    PRESS_OFF, CAM_PPM = 5.3, 40.0
    def off(sid, t):
        if sid == "ST40":
            return PRESS_OFF
        if sid == "ST30":
            return (t + 2 * 3600) * CAM_PPM * 1e-6   # PLC synced at 06:00, drifting since
        return 0.0
    w("logs/s4/events_2026-10-20.csv", log_csv(d4, ev4, nok4, offset=off))
    w("mes/orders_2026-10-20.csv", mes_csv(d4, o4), crlf=True, enc="cp1252")
    w("logs/s4/note_clocks.txt", """Press PLC (ST40): the HMI clock was about 5 s ahead when Kai checked it on 20.10.
Camera (ST30): its PLC syncs only at power-on (06:00) and runs fast, a few tens of ppm.
The other PLCs sync to the gateway every minute. Transport between modules is 4.0-4.4 s on the conveyor.
""")
    # causality violations in the raw file: ARRIVE at i+1 earlier than LEAVE at i (by clock as written)
    raw = {}
    for t, sid, e, p in ev4:
        raw[(sid, e, p["pid"])] = round(t + off(sid, t), 3)
    ids = [s for s, _ in STATIONS]
    viol = 0
    for p in p4:
        for i in range(len(ids) - 1):
            a = raw.get((ids[i], "LEAVE", p["pid"])); b = raw.get((ids[i + 1], "ARRIVE", p["pid"]))
            if a is not None and b is not None and b < a:
                viol += 1
    truth["s4"] = {"press_offset_s": PRESS_OFF, "camera_drift_ppm": CAM_PPM,
                   "camera_offset_at_08_00_s": r3(2 * 3600 * CAM_PPM * 1e-6),
                   "camera_offset_at_12_00_s": r3(6 * 3600 * CAM_PPM * 1e-6),
                   "raw_causality_violations": viol, "transport_nominal_s": [4.0, 4.4],
                   "true_metrics": metrics(ev4, p4)}

    # ------------------------------------------------------------ s5: change only the drilling time
    cyc = dict(GUESS); cyc["ST20"] = 12.5
    ev5 = simulate(fixed_stations(cyc), parts, lambda i, r: 4.0)
    m5 = metrics(ev5, parts)
    changed, same = [], []
    for sid, _ in STATIONS:
        for k in ("processed", "utilisation", "mean_wait_s", "mean_blocked_s", "mean_proc_s"):
            (changed if m5["stations"][sid][k] != m2["stations"][sid][k] else same).append(f"{sid}.{k}")
    for k in ("parts_out", "parts_out_in_window", "mean_flow_s", "makespan_end"):
        (changed if m5["line"][k] != m2["line"][k] else same).append(f"line.{k}")
    truth["s5"] = {"drill_cycle_s": 12.5, "metrics": m5, "changed": changed, "unchanged": same,
                   "changed_stations": sorted({c.split(".")[0] for c in changed if c.startswith("ST")}),
                   "unchanged_stations": sorted({sid for sid, _ in STATIONS} - {c.split(".")[0] for c in changed})}

    # ------------------------------------------------------------ s6: a week of logs, fit the stations
    week = [datetime(2026, 10, 26) + timedelta(days=k) for k in range(5)]
    allsamp = {sid: [] for sid, _ in STATIONS}
    monwed = {sid: [] for sid, _ in STATIONS}
    for k, d in enumerate(week):
        o, p, e, nk = run_day(1026 + k, d, 30, first_no=40300 + 40 * k)
        w("logs/week44/events_%s.csv" % d.strftime("%Y-%m-%d"), log_csv(d, e, nk))
        w("mes/week44/orders_%s.csv" % d.strftime("%Y-%m-%d"), mes_csv(d, o), crlf=True, enc="cp1252")
        smp = proc_samples(e)
        for sid in smp:
            allsamp[sid] += smp[sid]
            if k < 3:
                monwed[sid] += smp[sid]
    truth["s6"] = {"fits": {sid: fit(v) for sid, v in allsamp.items()},
                   "true_params": {sid: list(TRUE[sid]) for sid in TRUE}}

    # ------------------------------------------------------------ s7: the camera logger dropout
    d7 = datetime(2026, 11, 4)
    o7, p7, ev7, nk7 = run_day(1104, d7, 30, first_no=40600)
    g0, g1 = (10 * 3600 + 12 * 60 + 5) - 8 * 3600, (10 * 3600 + 52 * 60 + 41) - 8 * 3600
    def gap(sid, t):
        return sid == "ST30" and g0 <= t < g1
    w("logs/s7/events_2026-11-04.csv", log_csv(d7, ev7, nk7, drop=gap))
    w("mes/orders_2026-11-04.csv", mes_csv(d7, o7), crlf=True, enc="cp1252")
    s_all = proc_samples(ev7)["ST30"]
    # what is still in the file: START and END both present
    s_kept = proc_samples(ev7, exclude=lambda sid, a, b: sid == "ST30" and (g0 <= a < g1 or g0 <= b < g1))["ST30"]
    affected = sorted({p["pid"] for t, sid, e, p in ev7 if gap(sid, t)})
    truth["s7"] = {"gap_from": clock(d7, g0)[:8], "gap_to": clock(d7, g1)[:8], "gap_minutes": round((g1 - g0) / 60, 1),
                   "parts_with_missing_camera_events": len(affected),
                   "camera_fit_kept": fit(s_kept), "camera_fit_true_all": fit(s_all),
                   "week_plus_day_camera_mean_s": round(statistics.fmean(allsamp["ST30"] + s_kept), 3)}

    # ------------------------------------------------------------ s8: fit Mon-Wed, test Thursday's double shift
    d8 = datetime(2026, 11, 12)
    o8, p8, ev8, nk8 = run_day(1112, d8, 70, start_h=6, end_h=13, first_no=40800)
    # the double shift starts at 06:00: shift the clock so 06:00 is the base
    w("logs/s8/events_2026-11-12.csv", log_csv(d8, ev8, nk8, offset=lambda s, t: 0.0))
    w("mes/orders_2026-11-12.csv", mes_csv(d8, o8), crlf=True, enc="cp1252")
    m8 = metrics(ev8, p8, window=(-2 * 3600.0, 6 * 3600.0))
    fitted = {sid: fit(v) for sid, v in monwed.items()}
    preds = []
    for rep in range(30):
        def samp_factory():
            out = []
            for sid, _ in STATIONS:
                f = fitted[sid]
                def sample(p, rng, sid=sid, f=f):
                    if sid == "ST20" and not p["drilled"]:
                        return None
                    if f["better"] == "lognormal":
                        return round(rng.lognormvariate(f["lognormal_mu"], f["lognormal_sigma"]), 3)
                    return round(max(0.2, rng.gauss(f["mean_s"], f["sd_s"])), 3)
                out.append({"id": sid, "cap_after": CAP[sid], "sample": sample})
            return out
        evp = simulate(samp_factory(), p8, lambda i, r: round(4.0 + r.uniform(0, 0.4), 3), rng=random.Random(9000 + rep))
        mp = metrics(evp, p8, window=(-2 * 3600.0, 6 * 3600.0))
        preds.append(mp)
    def avg(f):
        return r3(statistics.fmean(f(m) for m in preds))
    bott_real = max(m8["stations"], key=lambda s: m8["stations"][s]["utilisation"])
    truth["s8"] = {"fitted_mon_wed": fitted, "actual": m8, "bottleneck_actual": bott_real,
                   "predicted_mean_flow_s": avg(lambda m: m["line"]["mean_flow_s"]),
                   "predicted_press_utilisation": avg(lambda m: m["stations"]["ST40"]["utilisation"]),
                   "predicted_mean_flow_s_spread": [r3(min(m["line"]["mean_flow_s"] for m in preds)),
                                                    r3(max(m["line"]["mean_flow_s"] for m in preds))],
                   "parts": len(p8), "window": "06:00-14:00"}
    w("logs/s8/README_thursday.txt", """Thursday 12.11.2026: double shift for the open day (06:00-14:00), 70 orders.
Fit on Monday-Wednesday of week 44 only (logs/week44/events_2026-10-26..28.csv), then predict this day from its MES
export and compare with what the line really did.
""")

    # ------------------------------------------------------------ s9/s10: no new files; facts for the checks
    truth["s9"] = {"rev1_drill_cycle_s": GUESS["ST20"], "rev1_parts_out": m2["line"]["parts_out"],
                   "rev1_mean_flow_s": m2["line"]["mean_flow_s"]}
    truth["s10"] = {"worst_station": worst}
    T.mkdir(parents=True, exist_ok=True)
    (T / "linetwin.json").write_text(json.dumps(truth, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    print("parts s1", len(parts), "s8", len(p8))


if __name__ == "__main__":
    main()
