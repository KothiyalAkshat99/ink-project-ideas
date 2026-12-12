"""yardplan QA reference library (stdlib only). Hand-written 2026-12-12 for the yardplan card.

Shared by make_samples.py (the depot simulation that writes Ivana's files) and make_truth.py (truth for the hidden
checks). Everything here follows the persona's own notes in samples/: yard/STACKING_RULES.md, yard/first_free.md,
exports/EXPORT_NOTES.md, planning/night_shift.md, yard/reefer_racks.md. Nothing in here is shipped to the persona.
"""
import json
import math
from datetime import datetime, timedelta

EPOCH = datetime(2025, 1, 1)
TSF = "%Y-%m-%d %H:%M:%S"


def ts2i(s):
    return int((datetime.strptime(s.strip(), TSF) - EPOCH).total_seconds())


def i2ts(i):
    return (EPOCH + timedelta(seconds=i)).strftime(TSF)


def dt2i(dt):
    return int((dt - EPOCH).total_seconds())


def i2dt(i):
    return EPOCH + timedelta(seconds=i)


# ------------------------------------------------------------------ ISO 6346 / UIC
_LV = {}
_v = 10
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    if _v % 11 == 0:
        _v += 1
    _LV[_c] = _v
    _v += 1


def iso6346_check(prefix10):
    s = 0
    for i, ch in enumerate(prefix10):
        v = _LV[ch] if ch.isalpha() else int(ch)
        s += v * (1 << i)
    return (s % 11) % 10


def iso6346_ok(num):
    if len(num) != 11 or not num[:4].isalpha() or not num[4:].isdigit() or num[3] not in "UJZ":
        return False
    return iso6346_check(num[:10]) == int(num[10])


def uic_check(d11):
    s = 0
    for i, ch in enumerate(d11):
        p = int(ch) * (2 if i % 2 == 0 else 1)
        s += p // 10 + p % 10
    return (10 - s % 10) % 10


def uic_fmt(d12):
    return f"{d12[0:2]} {d12[2:4]} {d12[4:8]} {d12[8:11]}-{d12[11]}"


# ------------------------------------------------------------------ containers
LENGTH = {"2": 20, "4": 40, "L": 45}


def length_of(iso):
    return LENGTH[iso[0]]


def lclass(length):
    return 20 if length == 20 else 40


class Box:
    __slots__ = ("id", "iso", "length", "status", "gross", "imdg", "set_temp", "arrived", "arrived_by", "ref")

    def __init__(self, cid, iso, status, gross, imdg="", set_temp="", arrived=0, arrived_by="", ref=""):
        self.id = cid
        self.iso = iso
        self.length = length_of(iso)
        self.status = status
        self.gross = int(gross)
        self.imdg = imdg
        self.set_temp = set_temp
        self.arrived = arrived
        self.arrived_by = arrived_by
        self.ref = ref

    @property
    def laden_reefer(self):
        return self.iso[2] == "R" and self.status == "F" and self.set_temp != ""

    def train_ref(self):
        """('46512', '2027-02-09') for an export booked on a train, else None."""
        if self.ref.startswith("TR "):
            p = self.ref.split()
            return p[1], p[2]
        return None


# ------------------------------------------------------------------ layout + policy
class Layout:
    def __init__(self, d, power=None):
        self.blocks = d["blocks"]
        self.order = [b["id"] for b in self.blocks]
        self.by_id = {b["id"]: b for b in self.blocks}
        self.weight_step = d.get("weight_step_kg", 8000)
        self.stacks = []  # scan order (first_free.md): block order, bay asc, row asc
        for b in self.blocks:
            for bay in range(1, b["bays"] + 1):
                for row in range(1, b["rows"] + 1):
                    self.stacks.append((b["id"], bay, row))
        self.sockets = {}
        if power:
            for r in power["racks"]:
                for bay in range(r["bays"][0], r["bays"][1] + 1):
                    for row in r["rows"]:
                        self.sockets[(r["block"], bay, row)] = r["sockets_per_stack"]

    @classmethod
    def load(cls, path, power_path=None):
        d = json.load(open(path))
        p = json.load(open(power_path)) if power_path else None
        return cls(d, p)

    def max_tier(self, key, policy=None):
        b = self.by_id[key[0]]
        mt = b["max_tier"]
        if policy and key[0] in policy.get("max_tier", {}):
            mt = policy["max_tier"][key[0]]
        return mt[key[2] - 1]

    def capacity(self):
        return sum(self.max_tier(k) for k in self.stacks)


def slot_str(key, tier):
    return f"{key[0]}-{key[1]:02d}-{key[2]}-{tier}"


def parse_slot(s):
    b, bay, row, tier = s.split("-")
    return (b, int(bay), int(row)), int(tier)


class Yard:
    def __init__(self, layout):
        self.L = layout
        self.stacks = {k: [] for k in layout.stacks}
        self.where = {}
        self.box = {}

    def copy(self):
        y = Yard.__new__(Yard)
        y.L = self.L
        y.stacks = {k: list(v) for k, v in self.stacks.items()}
        y.where = dict(self.where)
        y.box = dict(self.box)
        return y

    def set_layout(self, layout):
        for k in layout.stacks:
            self.stacks.setdefault(k, [])
        self.L = layout

    def put(self, cid, key):
        self.stacks[key].append(cid)
        self.where[cid] = key

    def take(self, cid):
        key = self.where.pop(cid)
        self.stacks[key].remove(cid)
        return key

    def top(self, key):
        s = self.stacks[key]
        return s[-1] if s else None

    def count(self):
        return len(self.where)

    def rows(self):
        out = []
        for k in self.L.stacks:
            for t, cid in enumerate(self.stacks.get(k, []), 1):
                out.append((slot_str(k, t), cid))
        return out


def stacks_for(L, b, policy=None):
    """Stacks in scan order whose block could take box b at all (length list, empties/full/dg/rail use)."""
    policy = policy or {}
    out = []
    for blk in L.blocks:
        lengths = policy.get("lengths", {}).get(blk["id"], blk["lengths"])
        use = blk["use"]
        if b.length not in lengths or (use == "empty") != (b.status == "E") or (use == "dg") != (b.imdg != ""):
            continue
        if use == "rail" and not b.train_ref():
            continue
        out.append(blk["id"])
    return [k for k in L.stacks if k[0] in out]


def violations(y, b, key, policy=None, now=None, dep_of=None):
    """Rule codes broken by putting box b on top of stack key (STACKING_RULES.md R1-R5, reefer_racks.md R8,
    siding2 rule R9). policy: dict with optional max_tier/weight_step/empty_mixing etc."""
    policy = policy or {}
    out = []
    blk = y.L.by_id[key[0]]
    st = y.stacks[key]
    topb = y.box[st[-1]] if st else None
    # R1 length
    lengths = policy.get("lengths", {}).get(key[0], blk["lengths"])
    if b.length not in lengths:
        out.append("R1")
    elif topb is not None and (lclass(topb.length) != lclass(b.length) or (topb.length == 45 and b.length != 45)):
        out.append("R1")
    # R2 height
    if len(st) + 1 > y.L.max_tier(key, policy):
        out.append("R2")
    # R3 empties apart
    use = blk["use"]
    if (use == "empty") != (b.status == "E"):
        out.append("R3")
    # R4 weight step
    step = policy.get("weight_step_kg", y.L.weight_step)
    if topb is not None and b.gross - topb.gross > step:
        out.append("R4")
    # R5 dangerous goods
    if (use == "dg") != (b.imdg != ""):
        out.append("R5")
    elif b.imdg and any(y.box[c].imdg != b.imdg for c in st):
        out.append("R5")
    # R8 reefer power (only when a power layout is loaded)
    if y.L.sockets:
        sock = y.L.sockets.get(key, 0)
        if b.laden_reefer:
            if len(st) + 1 > sock:
                out.append("R8")
        elif sock > 0:
            out.append("R8")
    # R9 siding-2 block (rail-side): only fulls leaving by rail within 48 h
    if use == "rail":
        dep = dep_of(b) if (dep_of and b.train_ref()) else None
        if dep is None or now is None or dep - now > 48 * 3600:
            out.append("R9")
    return out


# ------------------------------------------------------------------ files
def read_csv_semi(path):
    raw = open(path, "rb").read().decode("utf-8-sig")
    lines = [ln for ln in raw.replace("\r\n", "\n").split("\n") if ln.strip()]
    head = lines[0].split(";")
    return head, [dict(zip(head, ln.split(";"))) for ln in lines[1:]]


def load_stock(path, layout):
    y = Yard(layout)
    _, rows = read_csv_semi(path)
    rows.sort(key=lambda r: (parse_slot(r["slot"])[0], parse_slot(r["slot"])[1]))
    for r in rows:
        key, tier = parse_slot(r["slot"])
        b = Box(r["container"], r["iso"], r["status"], r["gross_kg"], r["imdg"], r["set_temp"],
                ts2i(r["arrived"]), r["arrived_by"], r["ref"])
        y.box[b.id] = b
        y.put(b.id, key)
    return y


STOCK_HEAD = ["slot", "container", "iso", "status", "gross_kg", "imdg", "set_temp", "arrived", "arrived_by", "ref"]


def stock_text(y):
    out = [";".join(STOCK_HEAD)]
    for slot, cid in y.rows():
        b = y.box[cid]
        out.append(";".join([slot, b.id, b.iso, b.status, str(b.gross), b.imdg, b.set_temp, i2ts(b.arrived),
                             b.arrived_by, b.ref]))
    return "\n".join(out) + "\n"


EXPORT_HEAD = ["ts", "event", "container", "iso", "status", "gross_kg", "imdg", "set_temp", "from_slot", "to_slot",
               "carrier", "ref", "user"]


def load_events(paths):
    evs = []
    n = 0
    for p in paths:
        _, rows = read_csv_semi(p)
        for r in rows:
            r["_t"] = ts2i(r["ts"])
            r["_n"] = n
            n += 1
            evs.append(r)
    return evs


def sort_events(evs):
    return sorted(evs, key=lambda r: (r["_t"], r["_n"]))


# ------------------------------------------------------------------ recorded rebuild (s1 semantics)
class Rebuild:
    def __init__(self, y):
        self.y = y
        self.viol = []          # (ts, container, slot, rule)
        self.dups = []          # (ts, container, event)
        self.corrections = []   # (ts, old, new)
        self.unknown = []       # (ts, container, event)
        self.bad_numbers = []   # (ts, container) seen at IN with a bad check digit
        self.seen = set()
        self.digs = 0
        self.n = 0

    def apply(self, r, policy=None, dep_of=None, stop_at=None):
        y = self.y
        key_full = tuple(r.get(h, "") for h in EXPORT_HEAD)
        if key_full in self.seen:
            self.dups.append((r["ts"], r["container"], r["event"]))
            return
        self.seen.add(key_full)
        self.n += 1
        ev = r["event"]
        cid = r["container"]
        if ev in ("GATE_IN", "RAIL_IN"):
            if not iso6346_ok(cid):
                self.bad_numbers.append((r["ts"], cid))
            b = Box(cid, r["iso"], r["status"], r["gross_kg"], r["imdg"], r["set_temp"], r["_t"],
                    "RAIL" if ev == "RAIL_IN" else "TRUCK", r["ref"])
            y.box[cid] = b
            key, tier = parse_slot(r["to_slot"])
            for code in violations(y, b, key, policy, r["_t"], dep_of):
                self.viol.append((r["ts"], cid, r["to_slot"], code))
            if tier != len(y.stacks[key]) + 1:
                self.viol.append((r["ts"], cid, r["to_slot"], "R6"))
            y.put(cid, key)
        elif ev in ("GATE_OUT", "RAIL_OUT"):
            if cid not in y.where:
                self.unknown.append((r["ts"], cid, ev))
                return
            key = y.where[cid]
            if y.top(key) != cid:
                self.viol.append((r["ts"], cid, r["from_slot"], "R7"))
            y.take(cid)
        elif ev == "MOVE":
            if cid not in y.where:
                self.unknown.append((r["ts"], cid, ev))
                return
            if r["ref"] == "DIG":
                self.digs += 1
            y.take(cid)
            b = y.box[cid]
            key, tier = parse_slot(r["to_slot"])
            for code in violations(y, b, key, policy, r["_t"], dep_of):
                self.viol.append((r["ts"], cid, r["to_slot"], code))
            y.put(cid, key)
        elif ev == "CORRECT":
            old = r["ref"].replace("was ", "").strip()
            if old in y.where:
                key = y.where.pop(old)
                st = y.stacks[key]
                st[st.index(old)] = cid
                y.where[cid] = key
                b = y.box.pop(old)
                b.id = cid
                y.box[cid] = b
                self.corrections.append((r["ts"], old, cid))
            else:
                self.unknown.append((r["ts"], old, ev))


def rebuild(y, events, until=None, policy=None, dep_of=None, rb=None):
    rb = rb or Rebuild(y)
    for r in events:
        if until is not None and r["_t"] >= until:
            break
        rb.apply(r, policy, dep_of)
    return rb


# ------------------------------------------------------------------ timetable / dwell / pre-advice
class Timetable:
    def __init__(self, path):
        self.lines = []
        for ln in open(path, encoding="utf-8"):
            ln = ln.split("#")[0].strip()
            if not ln:
                continue
            p = ln.split()
            train, d, days, hhmm, place, vf, vt = p[0], p[1], p[2], p[3], p[4], p[5], p[6]
            dd = set()
            for part in days.split(","):
                if "-" in part:
                    a, b = part.split("-")
                    dd.update(range(int(a), int(b) + 1))
                else:
                    dd.add(int(part))
            self.lines.append(dict(train=train, dir=d, days=dd, time=hhmm, place=place,
                                   vf=vf, vt=None if vt == "-" else vt))

    def runs_on(self, line, date):
        ds = date.strftime("%Y-%m-%d")
        return date.isoweekday() in line["days"] and ds >= line["vf"] and (line["vt"] is None or ds <= line["vt"])

    def departure(self, train, datestr):
        for line in self.lines:
            if line["train"] == train and line["dir"] == "OUT":
                h, m = line["time"].split(":")
                return ts2i(f"{datestr} {h}:{m}:00")
        return None

    def instances(self, start_date, end_date, direction):
        out = []
        d = start_date
        while d < end_date:
            for line in self.lines:
                if line["dir"] == direction and self.runs_on(line, d):
                    h, m = line["time"].split(":")
                    out.append((line["train"], d.strftime("%Y-%m-%d"), dt2i(d.replace(hour=int(h), minute=int(m)))))
            d += timedelta(days=1)
        return sorted(out, key=lambda x: x[2])


def load_dwell(path):
    _, rows = read_csv_semi(path)
    return {r["category"]: float(r["median_h"]) for r in rows}


def category(b):
    if b.status == "F":
        return "EXPORT_FULL" if b.arrived_by == "TRUCK" else "IMPORT_FULL"
    return "EMPTY_TRUCK_IN" if b.arrived_by == "TRUCK" else "EMPTY_RAIL_IN"


LOAD_BEFORE = 90 * 60  # expected pickup of a train container = departure - 90 min (middle of the loading window)


class Estimator:
    """Expected pickup time per container (the s2 rule, extended in s4 by pre-advices and wagon lists)."""

    def __init__(self, tt, dwell, preadvice=None, wagons=None):
        self.tt = tt
        self.dwell = dwell
        self.pre = preadvice or {}    # cid -> list of (created, slot_start, cancelled)
        self.wag = wagons or {}       # cid -> list of (created, expected_time)

    def dep_of(self, b):
        tr = b.train_ref()
        if tr:
            return self.tt.departure(tr[0], tr[1])
        return None

    def __call__(self, b, now):
        best = None
        for created, t, cancelled in self.pre.get(b.id, []):
            if created <= now:
                best = None if cancelled else t
        if best is not None:
            return best
        for created, t in self.wag.get(b.id, []):
            if created <= now:
                best = t
        if best is not None:
            return best
        d = self.dep_of(b)
        if d is not None:
            return d - LOAD_BEFORE
        return b.arrived + int(self.dwell[category(b)] * 3600)


def load_preadvice(path):
    """Haulier booking portal export (cp1250, ';', dd.mm.yyyy). Later rows for the same container replace earlier."""
    raw = open(path, "rb").read().decode("cp1250")
    lines = [ln for ln in raw.replace("\r\n", "\n").split("\n") if ln.strip()]
    head = lines[0].split(";")
    out = {}
    problems = []
    for n, ln in enumerate(lines[1:], 2):
        r = dict(zip(head, ln.split(";")))
        cid = r["Kontejner"].replace(" ", "").upper()
        d, m, yv = r["Datum slotu"].split(".")
        start = ts2i(f"{yv}-{m}-{d} {r['Od']}:00")
        cd, cm, cy = r["Vytvořeno"].split(" ")[0].split(".")
        created = ts2i(f"{cy}-{cm}-{cd} {r['Vytvořeno'].split(' ')[1]}:00")
        if not iso6346_ok(cid):
            problems.append((n, cid, "check digit"))
            continue
        out.setdefault(cid, []).append((created, start, r["Stav"] == "ZRUŠENO"))
    for v in out.values():
        v.sort()
    return out, problems


def load_wagonlist(path, tt):
    """Rail operator load list (fixed width). Returns (train, date, {cid: (created, expected)}, wagon problems)."""
    lines = open(path, encoding="ascii").read().splitlines()
    head = lines[0]
    train = head[6:11].strip()
    dd = head[19:29]
    d, m, yv = dd.split(".")
    date = f"{yv}-{m}-{d}"
    created = None
    for ln in lines:
        if ln.startswith("ERSTELLT"):
            cd = ln[9:25]
            d2, m2, rest = cd.split(".")
            y2, hm = rest.split(" ")
            created = ts2i(f"{y2}-{m2}-{d2} {hm}:00")
    dep = tt.departure(train, date)
    out = {}
    problems = []
    body = [ln for ln in lines if ln[:2].isdigit() and len(ln) > 40]
    nslots = sum(1 for ln in body for c in (ln[30:41].strip(), ln[43:54].strip()) if c)
    k = 0
    for ln in body:
        wagon = ln[4:20].replace(" ", "").replace("-", "")
        if uic_check(wagon[:11]) != int(wagon[11]):
            problems.append((train, date, ln[4:20].strip(), "wagon check digit"))
        for c in (ln[30:41].strip(), ln[43:54].strip()):
            if not c:
                continue
            # loading order = list order, spread over the loading window dep-165 min .. dep-30 min
            t = dep - 165 * 60 + int(k * (135 * 60) / max(1, nslots - 1))
            k += 1
            out[c] = (created, t)
    return train, date, out, problems


# ------------------------------------------------------------------ planner replay
class Planner:
    """first_free: yard/first_free.md exactly. aware: QA reference heuristic (pickup-time aware)."""

    def __init__(self, kind, est=None, policy=None):
        self.kind = kind
        self.est = est
        self.policy = policy

    def legal(self, y, b, key, now):
        dep_of = self.est.dep_of if self.est else None
        v = violations(y, b, key, self.policy, now, dep_of)
        return not [c for c in v if c not in self.relax]

    relax = ()

    def choose(self, y, b, now, exclude=None, exp=None, relax=()):
        self.relax = relax
        L = y.L
        cand = stacks_for(L, b, self.policy)
        if self.kind == "first_free":
            for key in cand:
                if key != exclude and self.legal(y, b, key, now):
                    return key
            return None
        e = exp[b.id]
        best = None
        bestscore = None
        for key in cand:
            if key == exclude or not self.legal(y, b, key, now):
                continue
            st = y.stacks[key]
            if st:
                m = min(exp[c] for c in st)
                if m >= e:
                    score = (0, m - e)
                else:
                    score = (2, -m)
            else:
                score = (1, 0)
            if bestscore is None or score < bestscore:
                best, bestscore = key, score
        return best


def plan_replay(y, events, t_from, t_to, planner, est=None):
    """Replays events in [t_from, t_to) with the planner choosing every slot (EXPORT_NOTES 'replay' rules).
    Returns KPI dict and the plan rows."""
    exp = {}
    if est:
        for cid, b in y.box.items():
            if cid in y.where:
                exp[cid] = est(b, t_from)
    k = dict(placed=0, departed=0, digs=0, no_slot=0, not_in_yard=0, held_reefer_waits=0)
    plan = []
    held = []  # containers with no slot (reefers waiting for a plug), FIFO
    dug_held = set()
    for r in events:
        t = r["_t"]
        if t < t_from:
            continue
        if t >= t_to:
            break
        ev = r["event"]
        cid = r["container"]
        if ev in ("GATE_IN", "RAIL_IN"):
            b = Box(cid, r["iso"], r["status"], r["gross_kg"], r["imdg"], r["set_temp"], t,
                    "RAIL" if ev == "RAIL_IN" else "TRUCK", r["ref"])
            y.box[cid] = b
            if est:
                exp[cid] = est(b, t)
            key = planner.choose(y, b, t, None, exp)
            if key is None:
                k["no_slot"] += 1
                held.append(cid)
                if b.laden_reefer:
                    k["held_reefer_waits"] += 1
                continue
            y.put(cid, key)
            k["placed"] += 1
            plan.append((t, ev, cid, None, key))
        elif ev in ("GATE_OUT", "RAIL_OUT"):
            if cid in held:
                held.remove(cid)
                k["departed"] += 1
                continue
            if cid not in y.where:
                k["not_in_yard"] += 1
                continue
            key = y.where[cid]
            while y.top(key) != cid:
                t2 = y.top(key)
                b2 = y.box[t2]
                if est:
                    exp[t2] = max(exp.get(t2, t), t)
                dest = planner.choose(y, b2, t, key, exp)
                if dest is None and b2.laden_reefer and y.L.sockets:
                    # no free socket for a dug reefer: it goes to the gate genset queue (reefer_racks.md)
                    y.take(t2)
                    held.append(t2)
                    dug_held.add(t2)
                    k["digs"] += 1
                    k["held_reefer_waits"] += 1
                    plan.append((t, "MOVE_TO_GENSET", t2, key, None))
                    continue
                if dest is None:
                    raise RuntimeError(f"no relocation slot for {t2} {b2.iso} {b2.status} {b2.imdg} {b2.set_temp} from {key} at {i2ts(t)} kind {planner.kind}")
                y.take(t2)
                y.put(t2, dest)
                k["digs"] += 1
                plan.append((t, "MOVE", t2, key, dest))
            y.take(cid)
            k["departed"] += 1
            plan.append((t, ev, cid, key, None))
            # a freed position may take a held container (reefer racks: FIFO)
            if held:
                for h in list(held):
                    hb = y.box[h]
                    dest = planner.choose(y, hb, t, None, exp)
                    if dest is not None:
                        held.remove(h)
                        y.put(h, dest)
                        if h in dug_held:
                            dug_held.discard(h)
                        else:
                            k["placed"] += 1
                        plan.append((t, "PLACE_HELD", h, None, dest))
                    break
        elif ev == "CORRECT":
            old = r["ref"].replace("was ", "").strip()
            if old in y.where:
                key = y.where.pop(old)
                st = y.stacks[key]
                st[st.index(old)] = cid
                y.where[cid] = key
                b = y.box.pop(old)
                b.id = cid
                y.box[cid] = b
                if old in exp:
                    exp[cid] = exp.pop(old)
    k["held_at_end"] = len(held)
    return k, plan


# ------------------------------------------------------------------ job lists / night shift
def job_digs(y, jobs, exclude_jobs=True):
    """Digs to serve jobs (container ids, in order) when every dug box goes to a stack holding none of the
    remaining jobs (planning/night_shift.md definition). Works on a copy. Jobs not in the yard are skipped."""
    y = y.copy()
    digs = 0
    per = []
    pl = Planner("first_free")
    remaining = [j for j in jobs if j in y.where]
    for i, j in enumerate(remaining):
        rest = set(remaining[i + 1:])
        key = y.where[j]
        n = 0
        while y.top(key) != j:
            t2 = y.top(key)
            b2 = y.box[t2]
            dest = None
            for k2 in y.L.stacks:
                if k2 == key or any(c in rest for c in y.stacks[k2]):
                    continue
                if not violations(y, b2, k2):
                    dest = k2
                    break
            if dest is None:
                raise RuntimeError("no free stack for dig")
            y.take(t2)
            y.put(t2, dest)
            n += 1
        y.take(j)
        per.append((j, n))
        digs += n
    return digs, per


def stack_digs(stack, order):
    """Digs a stack needs for jobs served in `order` (dict cid -> index): a box is dug when some job below it is
    served before it (boxes that are not jobs count as served last)."""
    n = 0
    lowest = math.inf
    for c in stack:
        o = order.get(c, math.inf)
        if lowest < o:
            n += 1
        lowest = min(lowest, o)
    return n


def blockers(y, jobs):
    order = {j: i for i, j in enumerate(jobs) if j in y.where}
    return sum(stack_digs(st, order) for st in y.stacks.values() if st)


def night_plan(y, jobs, budget, forbid_blocks=("D",)):
    """QA reference night re-marshalling: greedy moves of top boxes that cut tomorrow's digs most."""
    y = y.copy()
    order = {j: i for i, j in enumerate(jobs) if j in y.where}
    moves = []
    base = blockers(y, jobs)
    cur = base
    per = {k: stack_digs(st, order) for k, st in y.stacks.items()}
    for _ in range(budget):
        best = None
        for k in y.L.stacks:
            st = y.stacks[k]
            if not st or k[0] in forbid_blocks or per[k] == 0:
                continue
            c = st[-1]
            b = y.box[c]
            gain_src = per[k] - stack_digs(st[:-1], order)
            if gain_src <= 0:
                continue
            for k2 in y.L.stacks:
                if k2 == k or k2[0] in forbid_blocks or violations(y, b, k2):
                    continue
                cost = stack_digs(y.stacks[k2] + [c], order) - per[k2]
                net = gain_src - cost
                if best is None or net > best[0]:
                    best = (net, c, k, k2)
        if best is None or best[0] <= 0:
            break
        net, c, k, k2 = best
        y.take(c)
        y.put(c, k2)
        per[k] = stack_digs(y.stacks[k], order)
        per[k2] = stack_digs(y.stacks[k2], order)
        moves.append((c, k, k2))
        cur -= net
    assert cur == blockers(y, jobs)
    return base, cur, moves, y
