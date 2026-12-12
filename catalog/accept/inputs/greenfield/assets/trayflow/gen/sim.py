"""QA reference planner for trayflow (the rules stated in ideas/trayflow.md, "The planning rules").

Deterministic event simulation of a sterile services unit: sort -> wash -> inspect & pack -> sterilise -> cool ->
store -> van. Used only by trayflow_gen.py to write truth/; never staged. Python stdlib only.
"""
from __future__ import annotations

import datetime as _dt

BASE = _dt.datetime(2026, 3, 1)
INF = 10 ** 9


def tmin(s: str) -> int:
    """'2026-03-11 06:40' -> minutes since BASE."""
    d = _dt.datetime.strptime(s.strip(), "%Y-%m-%d %H:%M")
    return int((d - BASE).total_seconds() // 60)


def fmt(m: int) -> str:
    return (BASE + _dt.timedelta(minutes=m)).strftime("%Y-%m-%d %H:%M")


def day_min(date: str, hhmm: str) -> int:
    return tmin(f"{date} {hhmm}")


def cool_minutes(mass, mass_rules, default):
    if not mass_rules or mass is None:
        return default
    if mass >= 8.0:
        return 60
    if mass >= 5.0:
        return 45
    return 30


class Demand:
    __slots__ = ("case_ref", "site", "tray", "start", "end", "needed", "req_van", "k", "set", "van", "arrival",
                 "status")

    def __init__(self, case_ref, site, tray, start, end, needed, req_van, k):
        self.case_ref, self.site, self.tray, self.start, self.end = case_ref, site, tray, start, end
        self.needed, self.req_van, self.k = needed, req_van, k
        self.set = None
        self.van = None
        self.arrival = None
        self.status = "shortfall"


def required_van(site, needed):
    best = None
    for d in site["vans"]:
        if d + site["travel"] <= needed:
            best = d if best is None or d > best else best
    return best


def build_demands(cases, sites, types):
    """cases: list of dict(case_ref, site, start, end, trays:[(tray, qty)])."""
    out = []
    for c in cases:
        s = sites[c["site"]]
        needed = c["start"] - s["setup"]
        rv = required_van(s, needed)
        if rv is None:
            raise ValueError(f"no van for {c['case_ref']}")
        for tray, qty in c["trays"]:
            if tray not in types:
                continue
            for k in range(qty):
                out.append(Demand(c["case_ref"], c["site"], tray, c["start"], c.get("end"), needed, rv, k))
    out.sort(key=lambda d: (d.req_van, d.start, d.case_ref, d.tray, d.k))
    return out


class SetRec:
    __slots__ = ("id", "tray", "stage", "q_time", "prio", "claim", "row", "extra_inspect", "fixed_claim")

    def __init__(self, sid, tray):
        self.id, self.tray = sid, tray
        self.stage = None
        self.q_time = 0
        self.prio = INF
        self.claim = None
        self.row = None
        self.extra_inspect = 0
        self.fixed_claim = None


def simulate(cfg):
    """cfg keys:
    t0, types{code:{wu,su,pack,group,mass}}, sites{code:{setup,travel,vans[],collections[]}}, demands (Demand list),
    washers/steris: [(id, cap, cycle, ext_cycle|None)], sort, cool, mass_rules(bool),
    packers: [(code, start, end, frozenset(groups))], shelf: [set ids], sets{set id: tray},
    arrivals: [(time, set id, extra_inspect, fixed_case_ref|None)], inproc: status rows (dict), down{mid:(a,b)},
    van_delay{(site, dep): new_dep}
    """
    T0 = cfg["t0"]
    types = cfg["types"]
    sites = cfg["sites"]
    demands = cfg["demands"]
    mass_rules = cfg.get("mass_rules", False)
    sort_min, cool_def = cfg["sort"], cfg["cool"]
    down = cfg.get("down", {})
    delay = cfg.get("van_delay", {})
    by_type = {}
    for d in demands:
        by_type.setdefault(d.tray, []).append(d)

    def actual(site, dep):
        return delay.get((site, dep), dep)

    sets = {}

    def rec(sid):
        if sid not in sets:
            sets[sid] = SetRec(sid, cfg["sets"][sid])
        return sets[sid]

    def claim(s, now, fixed=None):
        if fixed is not None:
            for d in by_type.get(s.tray, []):
                if d.set is None and d.case_ref == fixed:
                    d.set = s.id
                    s.claim, s.prio = d, d.req_van
                    return
            s.claim, s.prio = None, INF
            return
        for d in by_type.get(s.tray, []):
            if d.set is None and d.req_van >= now:
                d.set = s.id
                s.claim, s.prio = d, d.req_van
                return
        s.claim, s.prio = None, INF

    plan_rows, pack_rows, load_rows = [], [], []
    wash_q, pack_q, steri_q = [], [], []
    events = []  # (time, kind, payload)
    washers = [dict(id=w[0], cap=w[1], cycle=w[2], ext=w[3], busy=T0, load=[]) for w in cfg["washers"]]
    steris = [dict(id=w[0], cap=w[1], cycle=w[2], ext=w[3], busy=T0, load=[]) for w in cfg["steris"]]
    packers = sorted(cfg["packers"], key=lambda p: (p[0], p[1]))
    pbusy = {}
    returns_pending = []  # (time, sid)

    def new_row(s, arrived):
        s.row = dict(set=s.id, tray=s.tray, arrived=arrived, case=s.claim.case_ref if s.claim else "",
                     wash_m="", wash_t=None, packer="", pack_t=None, steri_m="", steri_t=None, ready=None)
        plan_rows.append(s.row)

    def deliver(s, ready):
        d = s.claim
        if d is None:
            return
        site = sites[d.site]
        vans = sorted(site["vans"])
        dep = None
        if ready <= actual(d.site, d.req_van):
            dep = d.req_van
        else:
            for v in vans:
                if actual(d.site, v) >= ready and v > d.req_van:
                    dep = v
                    break
        if dep is None:
            d.status, d.van = "missed", None
            return
        d.van = dep
        d.arrival = actual(d.site, dep) + site["travel"]
        d.status = "ok" if d.arrival <= d.needed else ("late" if d.arrival <= d.start else "missed")
        if site.get("collections") and d.end is not None:
            back = max(d.end, d.arrival)
            for c in sorted(site["collections"]):
                if c >= back:
                    returns_pending.append((c + site["travel"], s.id))
                    break

    # ---- initial state
    for sid in sorted(cfg.get("shelf", [])):
        s = rec(sid)
        s.stage = "store"
        claim(s, T0)
        if s.claim:
            deliver(s, T0)

    # in-process rows from a status export: claim in (returned_at, set) order
    inproc = sorted(cfg.get("inproc", []), key=lambda r: (r["returned_at"], r["set"]))
    wl, sl = {}, {}
    for r in inproc:
        s = rec(r["set"])
        claim(s, r["returned_at"])
        new_row(s, r["returned_at"])
        st, since = r["stage"], r["since"]
        if st == "sorting":
            events.append((since + sort_min, "sorted", s.id))
        elif st == "wash_queue":
            s.stage, s.q_time = "wash_q", since
            wash_q.append(s)
        elif st == "washing":
            wl.setdefault((r["where"], since), []).append(s)
            s.row["wash_m"], s.row["wash_t"] = r["where"], since
        elif st == "pack_queue":
            s.stage, s.q_time = "pack_q", since
            pack_q.append(s)
        elif st == "packing":
            s.row["packer"], s.row["pack_t"] = r["where"], since
            end = since + types[s.tray]["pack"]
            pbusy[r["where"]] = max(pbusy.get(r["where"], 0), end)
            events.append((end, "packed", s.id))
        elif st == "steri_queue":
            s.stage, s.q_time = "steri_q", since
            steri_q.append(s)
        elif st == "sterilising":
            sl.setdefault((r["where"], since), []).append(s)
            s.row["steri_m"], s.row["steri_t"] = r["where"], since
        elif st == "cooling":
            ready = since + cool_minutes(types[s.tray]["mass"], mass_rules, cool_def)
            events.append((ready, "ready", s.id))
        else:
            raise ValueError(st)
    for (mid, since), members in sorted(wl.items()):
        m = next(w for w in washers if w["id"] == mid)
        end = since + m["cycle"]
        m["busy"] = max(m["busy"], end)
        for s in members:
            events.append((end, "washed", s.id))
    for (mid, since), members in sorted(sl.items()):
        m = next(w for w in steris if w["id"] == mid)
        heavy = mass_rules and any((types[s.tray]["mass"] or 0) >= 10.0 for s in members)
        end = since + (m["ext"] if heavy and m["ext"] else m["cycle"])
        m["busy"] = max(m["busy"], end)
        for s in members:
            events.append((end, "sterilised", s.id))

    for (t, sid, extra, fixed) in cfg.get("arrivals", []):
        events.append((t, "arrive", (sid, extra, fixed)))

    def key(s):
        return (s.prio, s.q_time, s.id)

    def can_start(mid, t, end):
        if mid not in down:
            return True
        a, b = down[mid]
        return end <= a or t >= b

    t = T0
    guard = 0
    while True:
        guard += 1
        if guard > 2_000_000:
            raise RuntimeError("runaway")
        # move pending use-returns into events
        while returns_pending:
            rt, sid = returns_pending.pop()
            events.append((rt, "arrive", (sid, 0, None)))
        cand = [e[0] for e in events if e[0] >= t]
        busy_times = [w["busy"] for w in washers + steris if w["busy"] > t]
        busy_times += [b for b in pbusy.values() if b > t]
        busy_times += [p[1] for p in packers if p[1] > t]
        busy_times += [b for (a, b) in down.values() if b > t]
        queued = wash_q or pack_q or steri_q
        nxt = min(cand) if cand else None
        if queued and busy_times:
            nb = min(busy_times)
            nxt = nb if nxt is None else min(nxt, nb)
        if nxt is None:
            if queued:
                break  # stuck (no capacity left in the horizon)
            break
        t = nxt
        # completions at t (ordered for determinism)
        now = sorted([e for e in events if e[0] == t], key=lambda e: (e[1] != "arrive", str(e[2])))
        events = [e for e in events if e[0] != t]
        arr = [e for e in now if e[1] == "arrive"]
        arr.sort(key=lambda e: e[2][0])
        for _, _, (sid, extra, fixed) in arr:
            s = rec(sid)
            claim(s, t, fixed)
            new_row(s, t)
            events.append((t + sort_min + extra, "sorted", sid))
        for _, kind, sid in [e for e in now if e[1] != "arrive"]:
            s = sets[sid]
            if kind == "sorted":
                s.stage, s.q_time = "wash_q", t
                wash_q.append(s)
            elif kind == "washed":
                s.stage, s.q_time = "pack_q", t
                pack_q.append(s)
            elif kind == "packed":
                s.stage, s.q_time = "steri_q", t
                steri_q.append(s)
            elif kind == "sterilised":
                ready = t + cool_minutes(types[s.tray]["mass"], mass_rules, cool_def)
                events.append((ready, "ready", sid))
            elif kind == "ready":
                s.stage = "store"
                s.row["ready"] = t
                deliver(s, t)
        # dispatch: washers, packers, sterilisers
        for m in washers:
            if m["busy"] > t or not wash_q:
                continue
            load, used = [], 0
            for s in sorted(wash_q, key=key):
                u = types[s.tray]["wu"]
                if used + u <= m["cap"]:
                    load.append(s)
                    used += u
            if not load or not can_start(m["id"], t, t + m["cycle"]):
                continue
            m["busy"] = t + m["cycle"]
            for s in load:
                wash_q.remove(s)
                s.stage = "washing"
                s.row["wash_m"], s.row["wash_t"] = m["id"], t
                events.append((t + m["cycle"], "washed", s.id))
                load_rows.append((m["id"], t, s.id))
        for s in sorted(pack_q, key=key):
            ty = types[s.tray]
            for code, a, b, groups in packers:
                if a <= t and t + ty["pack"] <= b and ty["group"] in groups and pbusy.get(code, 0) <= t:
                    pbusy[code] = t + ty["pack"]
                    pack_q.remove(s)
                    s.stage = "packing"
                    s.row["packer"], s.row["pack_t"] = code, t
                    pack_rows.append((s.id, code, t))
                    events.append((t + ty["pack"], "packed", s.id))
                    break
        for m in steris:
            if m["busy"] > t or not steri_q:
                continue
            load, used = [], 0
            for s in sorted(steri_q, key=key):
                ty = types[s.tray]
                heavy = mass_rules and (ty["mass"] or 0) >= 10.0
                if heavy and not m["ext"]:
                    continue
                if used + ty["su"] <= m["cap"]:
                    load.append(s)
                    used += ty["su"]
            if not load:
                continue
            heavy = mass_rules and any((types[s.tray]["mass"] or 0) >= 10.0 for s in load)
            cyc = m["ext"] if heavy and m["ext"] else m["cycle"]
            if not can_start(m["id"], t, t + cyc):
                continue
            m["busy"] = t + cyc
            for s in load:
                steri_q.remove(s)
                s.stage = "sterilising"
                s.row["steri_m"], s.row["steri_t"] = m["id"], t
                events.append((t + cyc, "sterilised", s.id))
                load_rows.append((m["id"], t, s.id))
        if not events and not returns_pending and not (wash_q or pack_q or steri_q):
            break
    return dict(plan=plan_rows, packing=pack_rows, loads=load_rows, demands=demands, stuck=wash_q + pack_q + steri_q)
