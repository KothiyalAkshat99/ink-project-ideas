"""Check-time inputs for yardplan (never staged in Ivana's folder). Hand-written 2026-12-12; called by make_samples.py.

check_inputs/mini/        small test yards where the right answer is known (s2 digs, s8 night moves, s9 reefer wait)
check_inputs/policy_typo.json   a policy file with a misspelt key (s6)
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yardlib as Y  # noqa: E402


def num(rnd, owner="QYMU"):
    p = f"{owner}{rnd.randint(0, 999999):06d}"
    return p + str(Y.iso6346_check(p))


def export_text(rows):
    lines = [";".join(Y.EXPORT_HEAD)] + [";".join(r) for r in rows]
    return "﻿" + "\r\n".join(lines) + "\r\n"


def w(out, rel, text, enc="utf-8"):
    p = os.path.join(out, "check_inputs", rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding=enc, newline="").write(text)
    return p


MINI_LAYOUT = {"depot": "test yard (one bay)", "weight_step_kg": 8000, "blocks": [
    {"id": "A", "bays": 1, "rows": 5, "max_tier": [3, 3, 3, 3, 3], "lengths": [40, 45], "use": "full"},
    {"id": "E", "bays": 1, "rows": 2, "max_tier": [4, 4], "lengths": [20, 40, 45], "use": "empty"}]}


def mini_digs(tt, order, trains, rnd):
    """12 export boxes on 4 trains; each train loads last-arrived first."""
    boxes = []
    t0 = Y.ts2i("2027-03-05 06:30:00")
    for i, k in enumerate(order):
        tr, ds = trains[k]
        boxes.append((t0 + i * 1500, num(rnd), tr, ds, str(20000 + rnd.randint(0, 300) * 10)))
    rows = []
    for t, cid, tr, ds, g in boxes:
        rows.append([Y.i2ts(t), "GATE_IN", cid, "45G1", "F", g, "", "", "", "", "5M3 4471", f"TR {tr} {ds}", "RS1/pk"])
    for tr, ds in trains:
        dep = tt.departure(tr, ds)
        mine = [b for b in boxes if b[2] == tr and b[3] == ds][::-1]
        for j, (_, cid, _, _, g) in enumerate(mine):
            rows.append([Y.i2ts(dep - 150 * 60 + j * 600), "RAIL_OUT", cid, "45G1", "F", g, "", "", "", "",
                         f"{tr}/{j // 2 + 1:02d}", f"TR {tr} {ds}", "RS1/pk"])
    rows.sort(key=lambda r: r[0])
    return rows


def as_events(rows):
    evs = []
    for n, r in enumerate(rows):
        d = dict(zip(Y.EXPORT_HEAD, r))
        d["_t"] = Y.ts2i(d["ts"])
        d["_n"] = n
        evs.append(d)
    return Y.sort_events(evs)


def run_mini(rows, tt, dwell, kind, layout):
    y = Y.Yard(layout)
    est = Y.Estimator(tt, dwell)
    k, _ = Y.plan_replay(y, as_events(rows), 0, 10 ** 12, Y.Planner(kind, est), est)
    return k


def write(out):
    s = os.path.join(out, "samples")
    tt = Y.Timetable(os.path.join(s, "planning", "timetable.txt"))
    dwell = Y.load_dwell(os.path.join(s, "planning", "dwell_2026.csv"))
    layout = Y.Layout(MINI_LAYOUT)
    w(out, "mini/layout_mini.json", json.dumps(MINI_LAYOUT, indent=2) + "\n")
    w(out, "mini/empty_yard.csv", ";".join(Y.STOCK_HEAD) + "\n")
    trains = [("46512", "2027-03-08"), ("46533", "2027-03-08"), ("46553", "2027-03-09"), ("46512", "2027-03-09")]
    best = None
    for seed in range(300):
        rnd = random.Random(1600 + seed)
        order = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3]
        rnd.shuffle(order)
        rows = mini_digs(tt, order, trains, random.Random(77))
        ff = run_mini(rows, tt, dwell, "first_free", layout)
        aw = run_mini(rows, tt, dwell, "aware", layout)
        if aw["digs"] == 0 and (best is None or ff["digs"] > best[0]):
            best = (ff["digs"], rows)
    w(out, "mini/exports_mini.csv", export_text(best[1]))

    # s8: night re-marshalling on the test yard: tomorrow's two truck pickups buried under 3 boxes
    rnd = random.Random(808)
    imp = [num(rnd) for _ in range(5)]
    st = [";".join(Y.STOCK_HEAD)]
    arrived = "2027-03-10 07:12:00"
    for slot, cid in [("A-01-1-1", imp[0]), ("A-01-1-2", imp[2]), ("A-01-1-3", imp[3]), ("A-01-2-1", imp[1]),
                      ("A-01-2-2", imp[4])]:
        st.append(";".join([slot, cid, "45G1", "F", "21500", "", "", arrived, "RAIL", ""]))
    w(out, "mini/night_yard_2027-03-11_2200.csv", "\n".join(st) + "\n")
    pa = ["Datum slotu;Od;Do;Kontejner;Dopravce;SPZ;Stav;Vytvořeno",
          f"12.03.2027;08:00;09:00;{imp[0]};Doprava Kovář s.r.o.;5M3 4471;POTVRZENO;11.03.2027 15:10",
          f"12.03.2027;09:00;10:00;{imp[1]};Autodoprava Říha;7B2 1180;POTVRZENO;11.03.2027 16:42"]
    w(out, "mini/preadvice_2027-03-12.csv", "\r\n".join(pa) + "\r\n", enc="cp1250")

    # s9: 8 running reefers into a rack of 6 ground sockets (no stacking on a rack); two must wait, then take the first sockets that free
    lay9 = {"depot": "test yard (rack)", "weight_step_kg": 8000, "blocks": [
        {"id": "A", "bays": 3, "rows": 2, "max_tier": [3, 3], "lengths": [40, 45], "use": "full"},
        {"id": "B", "bays": 1, "rows": 2, "max_tier": [3, 3], "lengths": [40, 45], "use": "full"},
        {"id": "E", "bays": 1, "rows": 2, "max_tier": [4, 4], "lengths": [20, 40, 45], "use": "empty"}]}
    pw9 = {"valid_from": "2027-06-01",
           "racks": [{"block": "A", "bays": [1, 3], "rows": [1, 2], "sockets_per_stack": 1}]}
    w(out, "mini/layout_rack.json", json.dumps(lay9, indent=2) + "\n")
    w(out, "mini/power_rack.json", json.dumps(pw9, indent=2) + "\n")
    rnd = random.Random(909)
    rf = [num(rnd, "HMRU") for _ in range(8)]
    rows = []
    t = Y.ts2i("2027-07-06 13:30:00")
    for i, cid in enumerate(rf):
        rows.append([Y.i2ts(t + i * 180), "RAIL_IN", cid, "45R1", "F", str(24000 + i * 100), "", "-18,0", "", "",
                     f"46551/{i // 2 + 1:02d}", "", "RS1/pk"])
    outs = [(1, "2027-07-07 07:10:00"), (4, "2027-07-07 09:40:00")] + \
           [(i, f"2027-07-08 {7 + n:02d}:15:00") for n, i in enumerate((0, 2, 3, 5, 6, 7))]
    for i, ts in outs:
        rows.append([ts, "GATE_OUT", rf[i], "45R1", "F", str(24000 + i * 100), "", "-18,0", "", "", "5M3 4471", "",
                     "RS1/pk"])
    rows.sort(key=lambda r: r[0])
    w(out, "mini/exports_reefer.csv", export_text(rows))

    pol = {"name": "Brezova 2027 (copy)", "layout": "../yard/layout_2027-04.json", "wieght_step_kg": 8000,
           "max_tier": {}, "empties_apart": True, "dg_one_class_per_stack": True,
           "rail_block": {"block": "S", "max_hours_to_train": 48}, "planner": "pickup-aware"}
    w(out, "policy_typo.json", json.dumps(pol, indent=2) + "\n")
    w(out, "whatif_bad_block.json", json.dumps({"name": "close F for the crane survey", "close": {"block": "F", "bays": [1, 4]},
                                                "from": "2027-02-09 06:00", "to": "2027-02-09 18:00"}) + "\n")
