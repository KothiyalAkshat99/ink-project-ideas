"""Seeded depot simulation for the yardplan card (stdlib only). Hand-written 2026-12-12.

Simulates Depo Brezova (fictional) from 2025-12-01 to 2027-08-01: trains per planning/timetable.txt, trucks at the
gate, a supervisor who stacks roughly first-free with some randomness, digs (reshuffles) recorded as MOVE rows, the
second siding's block S from 2027-04-06, reefer racks from 2027-06-01 and the summer reefer surge. Writes Ivana's
folder (samples/), check-time inputs (check_inputs/).

    python3 -I gen/make_samples.py --out .            # everything committed
    python3 -I gen/make_samples.py --out . --year     # also samples/exports/history/gate_rail_2026.csv (not committed)
"""
import argparse
import heapq
import json
import math
import os
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yardlib as Y  # noqa: E402

SEED = 16046
OWNERS = ["KTLU", "OVSU", "HMRU", "PLKU", "DVNU", "TGRU", "ZEFU", "LUMU", "RXAU", "NBTU", "WAHU", "QYMU"]
DRIVERS = {"A": "RS1/pk", "B": "RS2/jv", "C": "RS3/mh", "D": "RS3/mh", "E": "ECH/tb", "S": "RS4/dk"}

BASE_LAYOUT = {
    "depot": "Depo Brezova",
    "note": "ground slots and tier limits per row as painted in 2024; row 1 is the aisle row",
    "weight_step_kg": 8000,
    "blocks": [
        {"id": "A", "bays": 16, "rows": 3, "max_tier": [4, 4, 3], "lengths": [40, 45], "use": "full"},
        {"id": "B", "bays": 16, "rows": 3, "max_tier": [4, 4, 3], "lengths": [40, 45], "use": "full"},
        {"id": "C", "bays": 14, "rows": 3, "max_tier": [4, 4, 3], "lengths": [20], "use": "full"},
        {"id": "D", "bays": 6, "rows": 2, "max_tier": [3, 3], "lengths": [20, 40, 45], "use": "dg"},
        {"id": "E", "bays": 15, "rows": 4, "max_tier": [6, 6, 5, 5], "lengths": [20, 40, 45], "use": "empty"},
    ],
}
S_BLOCK = {"id": "S", "bays": 16, "rows": 2, "max_tier": [3, 3], "lengths": [20, 40, 45], "use": "rail"}
POWER = {
    "valid_from": "2027-06-01",
    "note": "reefer racks installed May 2027, one socket per tier, tiers counted from the ground",
    "racks": [
        {"block": "A", "bays": [1, 6], "rows": [1, 2], "sockets_per_stack": 3},
        {"block": "C", "bays": [1, 4], "rows": [1, 2], "sockets_per_stack": 3},
    ],
}
TIMETABLE = """# Depo Brezova rail timetable (shuttles on siding 1; siding 2 from 6 Apr 2027)
# train  dir  days(1=Mon)  time   from/to      valid_from  valid_to
46510    IN   1-5          05:40  Hamburg      2025-01-01  -
46512    OUT  1-5          10:15  Hamburg      2025-01-01  -
46531    IN   1,3,5        17:20  Bremerhaven  2025-01-01  -
46533    OUT  1,3,5        21:50  Bremerhaven  2025-01-01  -
46551    IN   2,4          13:05  Koper        2025-01-01  -
46553    OUT  2,4          19:40  Koper        2025-01-01  -
46571    IN   2,4,6        06:50  Rotterdam    2027-04-06  -
46573    OUT  2,4,6        14:30  Rotterdam    2027-04-06  -
"""

SIM_START = datetime(2025, 12, 1)
SIM_END = datetime(2027, 8, 1)
S_OPEN = datetime(2027, 4, 6)
POWER_ON = datetime(2027, 6, 1)


def gate_open(dt):
    wd = dt.isoweekday()
    if wd <= 5:
        return 6 <= dt.hour < 22
    if wd == 6:
        return 6 <= dt.hour < 14
    return False


def next_gate(dt, rnd):
    while not gate_open(dt):
        dt = (dt + timedelta(hours=1)).replace(minute=0, second=0)
    return dt + timedelta(minutes=rnd.uniform(0, 150))


class Sim:
    def __init__(self, rnd):
        self.rnd = rnd
        self.serial = {o: rnd.randint(100000, 300000) for o in OWNERS}
        base = Y.Layout(BASE_LAYOUT)
        self.y = Y.Yard(base)
        self.tt = None
        self.visits = {}
        self.events = []  # dicts in true time order (strictly increasing ts)
        self.clock = 0
        self.snap = {}
        self.forced = []
        self.pending = []

    # ---------------------------------------------------------- containers
    def new_id(self):
        o = self.rnd.choice(OWNERS)
        self.serial[o] += self.rnd.randint(1, 97)
        p = f"{o}{self.serial[o] % 1000000:06d}"
        return p + str(Y.iso6346_check(p))

    def make_box(self, status, t, reefer_share):
        r = self.rnd
        imdg = ""
        set_temp = ""
        if status == "E":
            iso = r.choices(["22G1", "42G1", "45G1", "L5G1", "22R1", "45R1"], [33, 18, 36, 5, 3, 5])[0]
            tare = {"22G1": 2200, "42G1": 3750, "45G1": 3900, "L5G1": 4800, "22R1": 3000, "45R1": 4600}[iso]
            gross = tare + r.randint(0, 15) * 10
        else:
            u = r.random()
            if u < 0.03:
                iso = r.choices(["22T6", "22G1", "45G1"], [60, 20, 20])[0]
                imdg = r.choices(["3", "8", "2.1", "6.1", "9"], [50, 20, 10, 10, 10])[0]
                tare = {"22T6": 3600, "22G1": 2200, "45G1": 3900}[iso]
                gross = tare + r.randint(1200, 2400) * 10
            elif u < 0.03 + reefer_share:
                iso = r.choices(["22R1", "45R1"], [40, 60])[0]
                set_temp = r.choice(["-18,0", "-20,0", "-25,0", "+2,0", "+4,0", "+13,0", "-1,5"])
                tare = 3000 if iso == "22R1" else 4600
                gross = tare + r.randint(800, 2400) * 10
            else:
                iso = r.choices(["22G1", "42G1", "45G1", "L5G1"], [35, 18, 40, 7])[0]
                tare = {"22G1": 2200, "42G1": 3750, "45G1": 3900, "L5G1": 4800}[iso]
                cargo = r.randint(500, 2400 if iso == "22G1" else 2650) * 10
                gross = tare + cargo
        return Y.Box(self.new_id(), iso, status, gross, imdg, set_temp, t, "", "")

    # ---------------------------------------------------------- placement
    def legal_stacks(self, b, t, ignore=()):
        out = []
        for key in (self.y.L.stacks if ignore else Y.stacks_for(self.y.L, b)):
            v = Y.violations(self.y, b, key, None, t, self.dep_of)
            v = [c for c in v if c not in ignore]
            if not v:
                out.append(key)
        return out

    def dep_of(self, b):
        tr = b.train_ref()
        return self.tt.departure(tr[0], tr[1]) if tr else None

    def pick(self, b, t, exclude=None):
        r = self.rnd
        cands = [k for k in self.legal_stacks(b, t) if k != exclude]
        if b.laden_reefer and self.y.L.sockets and r.random() < 0.10:
            # the supervisor parks a reefer away from the racks now and then
            alt = [k for k in self.legal_stacks(b, t, ignore=("R8",)) if k != exclude and k not in cands
                   and self.y.L.sockets.get(k, 0) == 0]
            if alt:
                cands = alt
        if not cands:
            if b.laden_reefer and self.y.L.sockets:
                cands = [k for k in self.legal_stacks(b, t, ignore=("R8",)) if k != exclude
                         and self.y.L.sockets.get(k, 0) == 0]
            if not cands:
                raise RuntimeError(f"no slot for {b.id} {b.iso} {b.status} at {Y.i2ts(t)}")
        if "S" in self.y.L.by_id and b.train_ref():
            s_c = [k for k in cands if k[0] == "S"]
            if s_c and r.random() < 0.7:
                return s_c[0] if r.random() < 0.6 else r.choice(s_c)
        cands_nos = [k for k in cands if k[0] != "S"] or cands
        if r.random() < 0.15:
            return r.choice(cands_nos)
        head = cands_nos[:4]
        return r.choices(head, [55, 20, 15, 10][:len(head)])[0]

    # ---------------------------------------------------------- events
    def emit(self, t, **kw):
        self.clock = max(t, self.clock + 1)
        kw["_t"] = self.clock
        self.events.append(kw)
        return self.clock

    def row(self, ev, b, t, from_slot="", to_slot="", carrier="", ref=None, user=""):
        return self.emit(t, event=ev, container=b.id, iso=b.iso, status=b.status, gross_kg=str(b.gross), imdg=b.imdg,
                         set_temp=b.set_temp, from_slot=from_slot, to_slot=to_slot, carrier=carrier,
                         ref=b.ref if ref is None else ref, user=user)

    def plate(self):
        r = self.rnd
        return f"{r.choice('123456789')}{r.choice('MTBAZHJKLPS')}{r.choice('0123456789')} {r.randint(1000, 9999)}"

    def arrive(self, t, cid):
        b = self.visits[cid]["box"]
        self.y.box[cid] = b
        key = self.forced_key(b, t) or self.pick(b, t)
        tier = len(self.y.stacks[key]) + 1
        self.y.put(cid, key)
        v = self.visits[cid]
        carrier = v["in_carrier"]
        user = DRIVERS[key[0]]
        self.row("RAIL_IN" if b.arrived_by == "RAIL" else "GATE_IN", b, t, to_slot=Y.slot_str(key, tier),
                 carrier=carrier, user=user)
        if v.get("misread"):
            bad = v["misread"]
            self.events[-1]["container"] = bad
            self.pending.append((t + 420, dict(event="CORRECT", container=cid, iso=b.iso, status=b.status,
                                                gross_kg=str(b.gross), imdg=b.imdg, set_temp=b.set_temp, from_slot="",
                                                to_slot=Y.slot_str(key, tier), carrier="", ref=f"was {bad}",
                                                user="GATE/ocr")))

    def depart(self, t, cid):
        y = self.y
        if cid not in y.where:
            return
        b = y.box[cid]
        key = y.where[cid]
        while y.top(key) != cid:
            c2 = y.top(key)
            b2 = y.box[c2]
            dest = self.pick(b2, t, exclude=key)
            ft = len(y.stacks[key])
            y.take(c2)
            tt = len(y.stacks[dest]) + 1
            y.put(c2, dest)
            self.row("MOVE", b2, t - 60, from_slot=Y.slot_str(key, ft), to_slot=Y.slot_str(dest, tt),
                     carrier="", ref="DIG", user=DRIVERS[key[0]])
        tier = len(y.stacks[key])
        y.take(cid)
        v = self.visits[cid]
        self.row("RAIL_OUT" if v["out_mode"] == "RAIL" else "GATE_OUT", b, t, from_slot=Y.slot_str(key, tier),
                 carrier=v["out_carrier"], user=DRIVERS[key[0]])

    # ---------------------------------------------------------- planted January quirks
    def forced_key(self, b, t):
        for f in self.forced:
            if f["done"] or t < f["after"] or not f["want"](b):
                continue
            for key in self.y.L.stacks:
                v = Y.violations(self.y, b, key, None, t, self.dep_of)
                if sorted(v) == f["rules"] and f["where"](key, self.y):
                    f["done"] = True
                    f["box"] = b.id
                    return key
        return None


def build(out, year):
    rnd = random.Random(SEED)
    sim = Sim(rnd)
    os.makedirs(os.path.join(out, "samples", "planning"), exist_ok=True)
    tt_path = os.path.join(out, "samples", "planning", "timetable.txt")
    open(tt_path, "w").write(TIMETABLE)
    sim.tt = tt = Y.Timetable(tt_path)

    def reefer_share(dt):
        if dt >= datetime(2027, 6, 15):
            return 0.16
        if dt >= datetime(2027, 6, 1):
            return 0.09
        return 0.04

    plan = []  # (t, seq, kind, cid)
    seq = 0

    def add(t, kind, cid):
        nonlocal seq
        seq += 1
        heapq.heappush(plan, (t, seq, kind, cid))

    # inbound trains
    for train, ds, t0 in tt.instances(SIM_START, SIM_END, "IN"):
        n = rnd.randint(34, 46)
        t = t0 + 20 * 60
        for i in range(n):
            t += rnd.randint(110, 190)
            status = "F" if rnd.random() < 0.72 else "E"
            b = sim.make_box(status, t, reefer_share(Y.i2dt(t)))
            b.arrived_by = "RAIL"
            dwell = rnd.lognormvariate(math.log(46 if status == "F" else 70), 0.75) * 3600
            out_dt = next_gate(Y.i2dt(t + max(3 * 3600, int(dwell))), rnd)
            b.ref = "" if status == "F" else f"REL {rnd.randint(40000, 49999)}"
            sim.visits[b.id] = dict(box=b, in_carrier=f"{train}/{i // 2 + 1:02d}", out_mode="TRUCK",
                                    out_carrier=sim.plate())
            add(t, "ARR", b.id)
            add(Y.dt2i(out_dt), "DEP", b.id)
    # outbound trains: exports booked by truck, empties chosen later
    out_trains = tt.instances(SIM_START, SIM_END + timedelta(days=12), "OUT")
    rail_load = {(tr, ds): [] for tr, ds, _ in out_trains}
    for train, ds, dep in out_trains:
        n = rnd.randint(20, 30)
        for i in range(n):
            for _ in range(60):
                ta = Y.i2dt(dep - int(rnd.uniform(6, 80) * 3600))
                if gate_open(ta):
                    break
            ta_i = Y.dt2i(ta)
            if ta < SIM_START or ta >= SIM_END:
                continue
            b = sim.make_box("F", ta_i, reefer_share(ta))
            b.arrived_by = "TRUCK"
            b.ref = f"TR {train} {ds}"
            sim.visits[b.id] = dict(box=b, in_carrier=sim.plate(), out_mode="RAIL", out_carrier="")
            add(ta_i, "ARR", b.id)
            rail_load[(train, ds)].append(b.id)
    # empty returns at the gate
    d = SIM_START
    while d < SIM_END:
        wd = d.isoweekday()
        n = rnd.randint(19, 29) if wd <= 5 else (rnd.randint(7, 13) if wd == 6 else 0)
        hours = 16 if wd <= 5 else 8
        for _ in range(n):
            t = Y.dt2i(d.replace(hour=6)) + int(rnd.uniform(0, hours * 3600))
            b = sim.make_box("E", t, 0)
            b.arrived_by = "TRUCK"
            b.ref = f"RET {rnd.randint(50000, 59999)}"
            v = dict(box=b, in_carrier=sim.plate(), out_mode="TRUCK", out_carrier=sim.plate())
            sim.visits[b.id] = v
            add(t, "ARR", b.id)
            if rnd.random() < 0.5:
                due = t + int(rnd.lognormvariate(math.log(60), 0.6) * 3600)
                tr = next(((tr, ds, dep) for tr, ds, dep in out_trains if dep - 165 * 60 >= due), None)
                if tr:
                    v["out_mode"] = "RAIL"
                    rail_load[(tr[0], tr[1])].append(b.id)
                    continue
            dwell = rnd.lognormvariate(math.log(80), 0.7) * 3600
            add(Y.dt2i(next_gate(Y.i2dt(t + max(4 * 3600, int(dwell))), rnd)), "DEP", b.id)
        d += timedelta(days=1)
    # rail loading: list order = wagon order
    for train, ds, dep in out_trains:
        ids = rail_load[(train, ds)]
        rnd.shuffle(ids)
        for i, cid in enumerate(ids):
            t = dep - 165 * 60 + int(i * 135 * 60 / max(1, len(ids) - 1))
            sim.visits[cid]["out_carrier"] = f"{train}/{i // 2 + 1:02d}"
            sim.visits[cid]["train"] = (train, ds, i)
            add(t, "DEP", cid)

    # planted January 2027 cases (recorded as they happened; make_truth.py finds them by rebuilding)
    j = lambda day, h=6: Y.dt2i(datetime(2027, 1, day, h))
    sim.forced = [
        dict(after=j(8), rules=["R3", "R4"], done=False,
             want=lambda b: b.status == "F" and b.length != 20 and not b.imdg and b.gross > 16000,
             where=lambda k, y: k[0] == "E" and len(y.stacks[k]) >= 1),
        dict(after=j(12), rules=["R2"], done=False,
             want=lambda b: b.status == "F" and b.length == 40 and not b.imdg and b.gross < 14000 and not b.set_temp,
             where=lambda k, y: k[0] == "A" and k[2] == 1),
        dict(after=j(19), rules=["R4"], done=False,
             want=lambda b: b.status == "F" and b.length == 20 and not b.imdg and b.gross > 24000,
             where=lambda k, y: k[0] == "C"),
        dict(after=j(26), rules=["R4"], done=False,
             want=lambda b: b.status == "F" and b.length == 20 and not b.imdg and b.gross > 24000,
             where=lambda k, y: k[0] == "C"),
        dict(after=j(21), rules=["R5"], done=False,
             want=lambda b: b.imdg == "3",
             where=lambda k, y: k[0] == "D"),
    ]
    # OCR misreads at the gate in January: two corrected, one never corrected
    jan = [cid for cid, v in sim.visits.items() if j(1, 0) <= v["box"].arrived < j(31, 0)]
    exp_trucks = [cid for cid in jan if sim.visits[cid]["box"].arrived_by == "TRUCK" and sim.visits[cid]["box"].status == "F"]
    empties = [cid for cid in jan if sim.visits[cid]["box"].arrived_by == "TRUCK" and sim.visits[cid]["box"].status == "E"
               and sim.visits[cid]["out_mode"] == "TRUCK"]
    exp_trucks.sort(key=lambda c: sim.visits[c]["box"].arrived)
    empties.sort(key=lambda c: sim.visits[c]["box"].arrived)

    def misread(cid):
        for pos in (6, 8, 5, 9):
            for dig in "0123456789":
                bad = cid[:pos] + dig + cid[pos + 1:]
                if bad != cid and not Y.iso6346_ok(bad):
                    return bad
        raise RuntimeError

    for cid in (exp_trucks[40], exp_trucks[200]):
        sim.visits[cid]["misread"] = misread(cid)
    # never corrected: the box keeps the misread number in every later row
    keep_cid = empties[150]
    bad = misread(keep_cid)
    v = sim.visits.pop(keep_cid)
    v["box"].id = bad
    sim.visits[bad] = v
    for i, item in enumerate(plan):
        if item[3] == keep_cid:
            plan[i] = (item[0], item[1], item[2], bad)
    heapq.heapify(plan)

    # run
    snap_times = {Y.dt2i(datetime(2026, 1, 1)): "2026-01-01", Y.dt2i(datetime(2027, 1, 1)): "2027-01-01"}
    for d_, h_ in [((2027, 3, 31), 22), ((2027, 4, 30), 22), ((2027, 5, 31), 22), ((2027, 6, 30), 22)]:
        snap_times[Y.dt2i(datetime(*d_, h_))] = f"{d_[0]}-{d_[1]:02d}-{d_[2]:02d}_{h_}00"
    snaps_pending = sorted(snap_times)
    end_i = Y.dt2i(SIM_END)
    while plan:
        t, _, kind, cid = heapq.heappop(plan)
        if t >= end_i:
            break
        while snaps_pending and t >= snaps_pending[0]:
            ts = snaps_pending.pop(0)
            sim.snap[snap_times[ts]] = Y.stock_text(sim.y)
        if t >= Y.dt2i(S_OPEN) and "S" not in sim.y.L.by_id:
            lay = dict(BASE_LAYOUT)
            lay["blocks"] = BASE_LAYOUT["blocks"] + [S_BLOCK]
            sim.y.set_layout(Y.Layout(lay))
        if t >= Y.dt2i(POWER_ON) and not sim.y.L.sockets:
            lay = dict(BASE_LAYOUT)
            lay["blocks"] = BASE_LAYOUT["blocks"] + [S_BLOCK]
            sim.y.set_layout(Y.Layout(lay, POWER))
        while sim.pending and sim.pending[0][0] <= t:
            tc, row = sim.pending.pop(0)
            sim.emit(tc, **row)
        if kind == "ARR":
            sim.arrive(t, cid)
        else:
            sim.depart(t, cid)
    for f in sim.forced:
        if not f["done"]:
            raise RuntimeError(f"forced case not placed: {f['rules']}")
    return sim, rail_load, out_trains


def entry_time(e):
    """When the row reached the export: truck and machine rows at once, rail rows when the rail clerk keys the whole
    train at the end of the shift (06:00, 14:00, 22:00)."""
    t = e["_t"]
    if e["event"] not in ("RAIL_IN", "RAIL_OUT"):
        return t
    dt = Y.i2dt(t)
    for h in (6, 14, 22):
        if dt.hour < h:
            return Y.dt2i(dt.replace(hour=h, minute=0, second=0)) + 120
    return Y.dt2i((dt + timedelta(days=1)).replace(hour=6, minute=0, second=0)) + 120


def write_export(path, events, quirks=None):
    rows = sorted(events, key=lambda e: (entry_time(e), e["_t"]))
    lines = [";".join(Y.EXPORT_HEAD)]
    for e in rows:
        lines.append(";".join([Y.i2ts(e["_t"])] + [e[h] for h in Y.EXPORT_HEAD[1:]]))
    if quirks:
        lines = quirks(lines)
    data = "\ufeff" + "\r\n".join(lines) + "\r\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="").write(data)


def month_events(sim, y, m):
    a = Y.dt2i(datetime(y, m, 1))
    b = Y.dt2i(datetime(y + (m == 12), m % 12 + 1, 1))
    return [e for e in sim.events if a <= e["_t"] < b]


def write_text(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding=enc, newline="").write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--year", action="store_true")
    a = ap.parse_args()
    out = a.out
    S = lambda *p: os.path.join(out, "samples", *p)
    sim, rail_load, out_trains = build(out, a.year)
    rnd = random.Random(SEED + 1)

    write_text(S("yard", "layout.json"), json.dumps(BASE_LAYOUT, indent=2) + "\n")
    lay4 = dict(BASE_LAYOUT)
    lay4["note"] = "block S along siding 2 opened 6 Apr 2027 (reach stacker RS4)"
    lay4["blocks"] = BASE_LAYOUT["blocks"] + [S_BLOCK]
    write_text(S("yard", "layout_2027-04.json"), json.dumps(lay4, indent=2) + "\n")
    write_text(S("yard", "power_2027-06.json"), json.dumps(POWER, indent=2) + "\n")
    write_text(S("yard", "stocktake_2027-01-01.csv"), sim.snap["2027-01-01"].replace("\n", "\r\n"))
    write_text(S("yard", "stocktake_2026-01-01.csv"), sim.snap["2026-01-01"].replace("\n", "\r\n"))
    for k in ("2027-03-31_2200", "2027-04-30_2200", "2027-05-31_2200", "2027-06-30_2200"):
        write_text(S("state", f"yard_{k}.csv"), sim.snap[k])

    # January quirks: three rows resent by the gate system, one double exit keyed by the clerk
    jan = month_events(sim, 2027, 1)
    rail_out_jan = [e for e in jan if e["event"] == "RAIL_OUT" and Y.i2dt(e["_t"]).day < 20]
    dbl = rail_out_jan[57]
    extra = dict(dbl)
    extra.update(event="GATE_OUT", carrier="5M2 7781", user="RS2/jv", _t=dbl["_t"] + 2 * 86400 + 1234)
    jan.append(extra)
    jan.sort(key=lambda e: e["_t"])

    def jan_quirks(lines):
        gi = [i for i, ln in enumerate(lines) if ";GATE_IN;" in ln]
        for i in sorted([gi[90], gi[700], gi[1500]], reverse=True):
            lines.insert(i + 3, lines[i])
        return lines

    write_export(S("exports", "gate_rail_2027-01.csv"), jan, jan_quirks)
    for m in range(2, 8):
        write_export(S("exports", f"gate_rail_2027-{m:02d}.csv"), month_events(sim, 2027, m))
    if a.year:
        y26 = [e for e in sim.events if Y.dt2i(datetime(2026, 1, 1)) <= e["_t"] < Y.dt2i(datetime(2027, 1, 1))]
        write_export(S("exports", "history", "gate_rail_2026.csv"), y26)

    # dwell table from 2026 (what Ivana pulled out of last year's export)
    arr = {}
    dw = {}
    for e in sim.events:
        if not (Y.dt2i(datetime(2026, 1, 1)) <= e["_t"] < Y.dt2i(datetime(2027, 1, 1))):
            continue
        if e["event"] in ("GATE_IN", "RAIL_IN"):
            arr[e["container"]] = (e["_t"], e["status"], "RAIL" if e["event"] == "RAIL_IN" else "TRUCK")
        elif e["event"] in ("GATE_OUT", "RAIL_OUT") and e["container"] in arr:
            t0, st, by = arr.pop(e["container"])
            b = Y.Box("X", "22G1", st, 0, arrived_by=by)
            dw.setdefault(Y.category(b), []).append((e["_t"] - t0) / 3600)
    lines = ["category;n;median_h;p25_h;p75_h"]
    for c in ("IMPORT_FULL", "EXPORT_FULL", "EMPTY_RAIL_IN", "EMPTY_TRUCK_IN"):
        v = sorted(dw[c])
        q = lambda p: v[min(len(v) - 1, int(p * len(v)))]
        lines.append(f"{c};{len(v)};{q(0.5):.1f};{q(0.25):.1f};{q(0.75):.1f}")
    write_text(S("planning", "dwell_2026.csv"), "\n".join(lines) + "\n")

    # morning job list 3 Feb 2027 06:00-14:00 (what the supervisor prints: trucks booked + train 46512 loading)
    a3 = Y.dt2i(datetime(2027, 2, 3, 6))
    b3 = Y.dt2i(datetime(2027, 2, 3, 14))
    jl = ["seq;planned;container;via;note"]
    n = 0
    for e in sim.events:
        if a3 <= e["_t"] < b3 and e["event"] in ("GATE_OUT", "RAIL_OUT"):
            n += 1
            via = "truck " + e["carrier"] if e["event"] == "GATE_OUT" else "train " + e["carrier"].split("/")[0]
            jl.append(f"{n};{Y.i2ts(e['_t'])[11:16]};{e['container']};{via};")
    write_text(S("planning", "joblist_2027-02-03_morning.csv"), "\n".join(jl) + "\n")

    # pre-advices (haulier booking portal, cp1250) and wagon lists
    def preadvice(path, t_a, t_b, seed_plants):
        rows = []
        outs = [e for e in sim.events if t_a <= e["_t"] < t_b and e["event"] == "GATE_OUT"]
        hauliers = ["Doprava Kovář s.r.o.", "TRANS-ŠTĚPÁN", "Autodoprava Říha", "Kontejnery Hanák a.s.",
                    "Doprava Žák", "BOHEMIA KONT s.r.o."]
        for e in outs:
            if rnd.random() > 0.85:
                continue
            t = e["_t"]
            if rnd.random() < 0.1:
                t += rnd.choice([-1, 1]) * rnd.randint(3600, 3 * 3600)  # truck came outside its slot
            st = Y.i2dt(t).replace(minute=0, second=0)
            created = e["_t"] - int(rnd.uniform(2, 50) * 3600)
            v = sim.visits.get(e["container"])
            if v and rnd.random() < 0.6:
                # booked before the box reached the depot (release came while it was on the train)
                created = min(created, v["box"].arrived - int(rnd.uniform(1, 20) * 3600))
            rows.append([created, st, e["container"], rnd.choice(hauliers), e["carrier"], "POTVRZENO"])
        rows.sort(key=lambda r: r[0])
        plants = []
        if seed_plants:
            # a rebooking: first slot a day later, then moved forward to the real one
            r0 = rows[len(rows) // 3]
            early = [r0[0] - 7200, r0[1] + timedelta(days=1), r0[2], r0[3], r0[4], "POTVRZENO"]
            r0[5] = "ZMĚNĚNO"
            rows.insert(len(rows) // 3 - 5, early)
            # a cancelled booking for a box that stayed
            here = sim_where_at(sim, t_b)
            stay = sorted(c for c in here if c in sim.visits and sim.visits[c]["box"].status == "F")
            rows.append([t_a + 30000, Y.i2dt(t_a + 4 * 86400).replace(hour=9, minute=0, second=0), stay[3],
                         hauliers[2], "5M8 2210", "ZRUŠENO"])
            # a typo in a container number
            r1 = rows[len(rows) // 2]
            typo = r1[2][:7] + str((int(r1[2][7]) + 3) % 10) + r1[2][8:]
            if Y.iso6346_ok(typo):
                typo = r1[2][:7] + str((int(r1[2][7]) + 4) % 10) + r1[2][8:]
            rows.append([r1[0] + 600, r1[1], typo, r1[3], r1[4], "POTVRZENO"])
            # a box that is not at this depot
            ghost = sim.new_id()
            rows.append([t_a + 50000, Y.i2dt(t_a + 2 * 86400).replace(hour=11, minute=0, second=0), ghost,
                         hauliers[0], "6M1 0042", "POTVRZENO"])
            plants = dict(rebooked=r0[2], cancelled=stay[3], typo=typo, ghost=ghost)
            rows.sort(key=lambda r: r[0])
        out_l = ["Datum slotu;Od;Do;Kontejner;Dopravce;SPZ;Stav;Vytvořeno"]
        for created, st, cid, h, plate, stav in rows:
            en = st + timedelta(hours=1)
            c = Y.i2dt(created)
            cid_s = cid if rnd.random() > 0.2 else f"{cid[:4]} {cid[4:10]} {cid[10]}"
            out_l.append(f"{st:%d.%m.%Y};{st:%H:%M};{en:%H:%M};{cid_s};{h};{plate};{stav};{c:%d.%m.%Y %H:%M}")
        write_text(path, "\r\n".join(out_l) + "\r\n", enc="cp1250")
        return plants

    def wagonlists(t_a, t_b, folder, typo_train=None):
        made = []
        for train, ds, dep in out_trains:
            if not (t_a <= dep < t_b):
                continue
            load = [e for e in sim.events if e["event"] == "RAIL_OUT" and e["carrier"].startswith(train + "/")
                    and abs(e["_t"] - dep) < 4 * 3600]
            load.sort(key=lambda e: e["_t"])
            created = Y.i2dt(dep - int(rnd.uniform(26, 34) * 3600))
            d = datetime.strptime(ds, "%Y-%m-%d")
            dest = {"46512": "DEHAM", "46533": "DEBRV", "46553": "SIKOP", "46573": "NLRTM"}[train]
            lines = [f"ZUGNR {train}  DATUM {d:%d.%m.%Y}  ABF CZBRZ  ZIEL {dest}",
                     f"ERSTELLT {created:%d.%m.%Y %H:%M}  LADELISTE (Reihenfolge = Ladefolge)",
                     "POS WAGEN-NR         TYP     LADUNG-1     LADUNG-2"]
            i = 0
            pos = 1
            while i < len(load):
                take = 2 if i + 1 < len(load) else 1
                d11 = "3154" + f"{rnd.randint(4550000, 4559999)}"
                d12 = d11 + str(Y.uic_check(d11))
                if typo_train == (train, ds) and pos == 7:
                    d12 = d11 + str((Y.uic_check(d11) + 5) % 10)
                c1 = load[i]["container"]
                c2 = load[i + 1]["container"] if take == 2 else ""
                lines.append(f"{pos:02d}  {Y.uic_fmt(d12):<16}  {'Sgns':<6}  {c1:<11}  {c2:<11}".rstrip())
                i += take
                pos += 1
            p = os.path.join(folder, f"wagonlist_{train}_{ds}.txt")
            write_text(p, "\n".join(lines) + "\n", enc="ascii")
            made.append(p)
        return made

    w2a, w2b = Y.dt2i(datetime(2027, 2, 8)), Y.dt2i(datetime(2027, 2, 15))
    plants = preadvice(S("preadvice", "haulier_slots_2027-02-08_14.csv"), w2a, w2b, True)
    wagonlists(w2a, w2b, S("rail"), typo_train=("46533", "2027-02-10"))
    n20a, n20b = Y.dt2i(datetime(2027, 5, 20)), Y.dt2i(datetime(2027, 5, 21))
    preadvice(S("preadvice", "haulier_slots_2027-05-20.csv"), n20a, n20b, False)
    wagonlists(n20a, n20b, S("rail"))

    write_static(out)
    write_check_inputs(out)


def sim_where_at(sim, t):
    present = set()
    for e in sim.events:
        if e["_t"] >= t:
            break
        if e["event"] in ("GATE_IN", "RAIL_IN"):
            present.add(e["container"])
        elif e["event"] in ("GATE_OUT", "RAIL_OUT"):
            present.discard(e["container"])
        elif e["event"] == "CORRECT":
            present.discard(e["ref"][4:])
            present.add(e["container"])
    return present


def write_static(out):
    """Ivana's hand-written notes and files (kept in gen/static/ and copied verbatim)."""
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
    for root, _, files in os.walk(src):
        for f in files:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, src)
            dst = os.path.join(out, "samples", rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(open(p, "rb").read())


def write_check_inputs(out):
    import make_check_inputs
    make_check_inputs.write(out)


if __name__ == "__main__":
    main()
