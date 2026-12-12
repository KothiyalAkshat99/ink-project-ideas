#!/usr/bin/env python3
"""Independent reference reconciler for breakdesk (QA side only). Reads the written samples, recomputes every
session's breaks from the files alone and asserts they equal truth/breakdesk.json.   python3 -I gen/reference.py
Rules are the persona's (notes/break_types.txt, notes/probable_match.txt, config/tolerances.properties,
venues/*.txt, calendar/)."""
import csv, json, sys
from datetime import datetime, timedelta, date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "samples"
SOH = "\x01"
ET = timedelta(hours=4)


def parse_log(path):
    fills, bad, seen = {}, [], set()
    corrections, busts = [], []
    for n, line in enumerate(path.read_text().split("\n"), 1):
        if not line:
            continue
        if ": 8=" not in line:
            bad.append(n)
            continue
        msg = line.split(": ", 1)[1]
        cut = msg.rfind(SOH + "10=") + 1
        head_body = msg[:cut]
        try:
            ok = int(msg[cut + 3:cut + 6]) == sum(head_body.encode()) % 256
        except ValueError:
            ok = False
        parts = [p.split("=", 1) for p in msg.split(SOH) if p]
        tags = {k: v for k, v in parts}
        blen_start = msg.index(SOH, msg.index("9=")) + 1
        ok = ok and int(tags["9"]) == len(msg[blen_start:cut].encode())
        if not ok:
            bad.append(n)
            continue
        if tags["35"] != "8" or tags["150"] not in ("F", "G", "H"):
            continue
        key = (tags["75"], tags["17"])
        if key in seen:
            continue        # PossDup / PossResend copy of something already seen
        seen.add(key)
        rec = {"exec_id": tags["17"], "order_id": tags["37"], "qty": int(float(tags["32"])), "px": float(tags["31"]),
               "side": {"1": "B", "2": "S", "5": "S", "6": "S"}[tags["54"]], "sym": tags["55"], "trade": tags["75"],
               "t": datetime.strptime(tags["60"][:21], "%Y%m%d-%H:%M:%S.%f") if len(tags["60"]) > 21 else
               datetime.strptime(tags["60"], "%Y%m%d-%H:%M:%S.%f"), "opt": tags.get("167") == "OPT"}
        if rec["opt"]:
            e = tags["541"]
            rec["sym"] = f"{tags['55']:<6}{e[2:]}{'C' if tags['201'] == '1' else 'P'}{int(round(float(tags['202']) * 1000)):08d}"
        if tags["150"] == "F":
            fills[key] = rec
        elif tags["150"] == "G":
            corrections.append((tags["75"], tags["19"], rec))
        else:
            busts.append((tags["75"], tags["19"]))
    for td, ref, rec in corrections:
        fills[(td, ref)].update(qty=rec["qty"], px=rec["px"])
    busted = set()
    for td, ref in busts:
        busted.add(fills.pop((td, ref))["exec_id"])
    return fills, bad, busted


def oms_rows(paths, trade_date=None):
    rows = []
    for p in paths:
        with open(p, newline="") as fh:
            for r in csv.DictReader(fh):
                if trade_date is None or r["TradeDate"] == trade_date:
                    rows.append(r)
    return rows


def score(v, o):
    dt = abs((v["t"] - (datetime.strptime(o["ExecTimeET"], "%Y-%m-%d %H:%M:%S.%f") + ET)).total_seconds())
    return round(0.4 * (v["qty"] == int(o["Qty"])) + 0.3 * max(0, 1 - abs(v["px"] - float(o["Price"])) / 0.05)
                 + 0.3 * max(0, 1 - dt / 120), 4), dt


def reconcile(day, venues, oms_paths, tol=0.0, window=None, probable=False, trade_date=None):
    vf, bad, busted = {}, [], set()
    for v in venues:
        f, b, bu = parse_log(S / f"dropcopy/{day}/{v}.messages.log")
        for k, rec in f.items():
            rec["venue"] = v
            vf[(v,) + k] = rec
        bad += b
        busted |= bu
    rows = oms_rows(oms_paths, trade_date)
    rows = [r for r in rows if r["Venue"] in venues]
    out, matched_v, matched_o = [], set(), set()
    # 1. exec-id key (LIT1/ATS2), order-id + nearest time (OPT3)
    for i, r in enumerate(rows):
        td = r["TradeDate"].replace("-", "")
        if r["VenueExecID"]:
            k = (r["Venue"], td, r["VenueExecID"])
            if r["VenueExecID"] in busted:
                out.append(("BUSTED_ON_VENUE", r["VenueExecID"], r["FillID"]))
                matched_o.add(i)
                continue
            if k in vf:
                matched_v.add(k)
                matched_o.add(i)
                v = vf[k]
                if v["qty"] != int(r["Qty"]):
                    out.append(("QTY", v["exec_id"], r["FillID"]))
                elif abs(v["px"] - float(r["Price"])) > tol + 1e-9:
                    out.append(("PRICE", v["exec_id"], r["FillID"]))
                elif v["side"] != ("B" if r["Side"] == "BUY" else "S"):
                    out.append(("SIDE", v["exec_id"], r["FillID"]))
        elif r["Venue"] == "OPT3" and r["VenueOrderID"]:
            t_o = datetime.strptime(r["ExecTimeET"], "%Y-%m-%d %H:%M:%S.%f") + ET
            cands = [(abs((v["t"] - t_o).total_seconds()), k) for k, v in vf.items()
                     if k not in matched_v and v["order_id"] == r["VenueOrderID"]]
            cands = [c for c in cands if c[0] <= 3]
            if cands:
                k = min(cands)[1]
                matched_v.add(k)
                matched_o.add(i)
                v = vf[k]
                if v["qty"] != int(r["Qty"]):
                    out.append(("QTY", v["exec_id"], r["FillID"]))
                elif abs(v["px"] - float(r["Price"])) > tol + 1e-9:
                    out.append(("PRICE", v["exec_id"], r["FillID"]))
    # 2. hand tickets in the window
    if window is not None:
        for i, r in enumerate(rows):
            if i in matched_o or r["VenueExecID"] or r["Venue"] == "OPT3":
                continue
            for k, v in vf.items():
                if k in matched_v or v["sym"] != r["Symbol"] or v["side"] != ("B" if r["Side"] == "BUY" else "S"):
                    continue
                sc, dt = score(v, r)
                if v["qty"] == int(r["Qty"]) and abs(v["px"] - float(r["Price"])) <= tol + 1e-9 and dt <= window:
                    matched_v.add(k)
                    matched_o.add(i)
                    break
    prob = []
    if probable:
        pairs = []
        for i, r in enumerate(rows):
            if i in matched_o:
                continue
            for k, v in vf.items():
                if k in matched_v or v["sym"] != r["Symbol"] or v["side"] != ("B" if r["Side"] == "BUY" else "S"):
                    continue
                sc, _ = score(v, r)
                if sc >= 0.8:
                    pairs.append((-sc, k, i))
        for sc, k, i in sorted(pairs):
            if k in matched_v or i in matched_o:
                continue
            matched_v.add(k)
            matched_o.add(i)
            prob.append((vf[k]["exec_id"], rows[i]["FillID"], -sc))
    for k, v in vf.items():
        if k not in matched_v:
            out.append(("MISSING_IN_OMS", v["exec_id"], ""))
    for i, r in enumerate(rows):
        if i not in matched_o:
            out.append(("MISSING_ON_VENUE", r["VenueExecID"], r["FillID"]))
    return sorted(out), bad, sorted(prob)


def main():
    t = json.loads((ROOT / "truth/breakdesk.json").read_text())
    O = lambda *d: [S / f"oms/FILLS_{x}.csv" for x in d]   # noqa: E731
    fails = []

    def eq(name, got, want):
        if sorted(got) != sorted(want):
            fails.append(f"{name}: got {sorted(got)} want {sorted(want)}")

    def xs(br):
        return [b[1] or b[2] for b in br]

    br, bad, _ = reconcile("2025-03-10", ["LIT1"], O("20250310"))
    eq("s1", xs(br), t["s1"]["break_exec_ids"])
    eq("s1 bad", bad, [t["s1"]["garbled_line"]])
    br, _, _ = reconcile("2025-03-11", ["LIT1"], O("20250311"))
    eq("s2", xs(br), t["s2"]["break_exec_ids"])
    br, _, _ = reconcile("2025-03-12", ["LIT1"], O("20250312"))
    eq("s3", xs(br), t["s3"]["break_exec_ids"])
    br, _, prob = reconcile("2025-03-13", ["LIT1"], O("20250313"), tol=0.0001, window=3, probable=True)
    eq("s4", [b[1] or b[2] for b in br], t["s4"]["break_ids"])
    eq("s4 prob", [p[0] for p in prob], [p["exec_id"] for p in t["s4"]["probable"]])
    br, _, _ = reconcile("2025-03-13", ["LIT1"], O("20250313"), tol=0.0001, window=3, probable=False)
    eq("s8", set(x for b in br for x in b[1:] if x), set(t["s4"]["break_exec_ids"]) | set(t["s8"]["rerun_0313_must_show"])
       | {b["fill_id"] for b in t["s4"]["breaks"] if "fill_id" in b})
    br, _, _ = reconcile("2025-03-14", ["LIT1"], O("20250314"), tol=0.0001, window=3)
    eq("s5", xs(br), t["s5"]["break_exec_ids"])
    for day in ("2025-03-17", "2025-03-18"):
        br, _, _ = reconcile(day, ["LIT1", "ATS2"], O(day.replace("-", "")), tol=0.0001, window=3)
        eq("s6 " + day, xs(br), t["s6"]["days"][day]["break_exec_ids"])
    br, _, _ = reconcile("2025-03-19", ["LIT1", "OPT3"], O("20250319"), tol=0.0001, window=3)
    got = [b[1] if b[1] else b[2] for b in br]
    want = [b["exec_id"] if b["type"] != "MISSING_ON_VENUE" or not b["exec_id"].startswith("O3") else b["fill_id"]
            for b in t["s7"]["breaks"]]
    eq("s7", got, want)
    br, _, _ = reconcile("2025-04-17", ["LIT1"], O("20250417", "20250421"), tol=0.0001, window=3, trade_date="2025-04-17")
    eq("s9 0417", xs(br), t["s9"]["d0417_break_exec_ids"])
    br, _, _ = reconcile("2025-04-21", ["LIT1"], O("20250421"), tol=0.0001, window=3, trade_date="2025-04-21")
    eq("s9 0421", xs(br), t["s9"]["d0421_break_exec_ids"])
    # the naive way (book-date files only) must show the late prints, so the s9 trap is real
    br, _, _ = reconcile("2025-04-17", ["LIT1"], O("20250417"), tol=0.0001, window=3)
    assert set(t["s9"]["late_exec_ids"]) <= set(xs(br)), "s9 trap missing"
    if fails:
        print("\n".join(fails))
        sys.exit(1)
    print("reference reconciler agrees with truth on s1-s9")


if __name__ == "__main__":
    main()
