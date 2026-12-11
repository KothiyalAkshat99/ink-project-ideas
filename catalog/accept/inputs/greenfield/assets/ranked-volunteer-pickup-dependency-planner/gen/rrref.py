"""Reference evaluator and exhaustive planner for rescueroute truth. Follows samples/planning/ROUTING_NOTES.md."""
import itertools

SERVICE_PICKUP = 10
SERVICE_DROP = 15
DOCK_UNLOAD = 20


def hm(m):
    return f"{m // 60:02d}:{m % 60:02d}"


def mins(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


class Day:
    def __init__(self, offers, recipients, drivers, vans, travel, dock=None):
        self.offers = offers            # id -> dict(store, ready, crates, chilled, to)
        self.recipients = recipients    # name -> list of (open, close)
        self.drivers = drivers          # name -> dict(van, base, start, end)
        self.vans = vans                # van -> (ambient, chilled)
        self.travel = travel            # (a, b) -> minutes
        self.dock = dock                # None or dict(place, lanes)


def evaluate(day, routes, status=None, dock_order=None):
    """routes: driver -> list of (kind, offer) with kind 'P' or 'D'. Returns rows and violations.
    status: offer -> 'nothing' (store had nothing: the pickup stop still costs service time, load 0, its drop is skipped)."""
    status = status or {}
    rows, viol = [], []
    drive_total = 0
    events = []           # for docks: (arrival, driver, idx)
    for drv in sorted(routes):
        if not routes[drv]:
            continue              # a driver with no stops does not go out
        d = day.drivers[drv]
        amb_cap, chl_cap = day.vans[d["van"]]
        t, here = d["start"], d["base"]
        amb = chl = 0
        seq = 0
        for kind, oid in routes[drv]:
            o = day.offers[oid]
            if kind == "D" and status.get(oid) == "nothing":
                continue
            place = o["store"] if kind == "P" else o["to"]
            drive = day.travel[(here, place)]
            drive_total += drive
            arrive = t + drive
            if kind == "P":
                start = max(arrive, o["ready"])
                depart = start + SERVICE_PICKUP
                n = 0 if status.get(oid) == "nothing" else o.get("take", o["crates"])
                if o["chilled"]:
                    chl += n
                else:
                    amb += n
            else:
                wins = sorted(day.recipients[o["to"]])
                fit = [w for w in wins if max(arrive, w[0]) + SERVICE_DROP <= w[1]]
                if fit:
                    start = max(arrive, fit[0][0])       # the first window it can still make; wait for it to open
                else:
                    start = arrive
                    viol.append((drv, seq + 1, "late_drop", oid))
                depart = start + SERVICE_DROP
                n = 0 if status.get(oid) == "nothing" else o.get("take", o["crates"])
                if o["chilled"]:
                    chl -= n
                else:
                    amb -= n
            seq += 1
            if amb > amb_cap:
                viol.append((drv, seq, "over_capacity", oid))
            if chl > chl_cap:
                viol.append((drv, seq, "chilled_capacity", oid))
            rows.append([drv, seq, place, kind, oid, hm(arrive), hm(start), hm(depart), amb, chl])
            t, here = depart, place
        back = t + day.travel[(here, d["base"])]
        drive_total += day.travel[(here, d["base"])]
        if back > d["end"]:
            viol.append((drv, seq + 1, "after_shift", ""))
        rows.append([drv, seq + 1, d["base"], "E", "", hm(back), hm(back), hm(back), amb, chl])
    return rows, viol, drive_total


def drop_finish_total(rows):
    return sum(mins(r[7]) for r in rows if r[3] == "D")


def interleavings(oids):
    """all sequences of P/D stops where each offer's P comes before its D"""
    n = len(oids)
    out = []

    def rec(seq, picked, dropped):
        if len(seq) == 2 * n:
            out.append(list(seq))
            return
        for o in oids:
            if o not in picked:
                rec(seq + [("P", o)], picked | {o}, dropped)
            elif o not in dropped:
                rec(seq + [("D", o)], picked, dropped | {o})
    rec([], frozenset(), frozenset())
    return out


def best_plan(day, offers, objective="drive", fixed=None):
    """exhaustive: every assignment of offers to drivers and every precedence-feasible order; returns
    (value, routes) of the best violation-free plan, ties broken by the lexicographically smallest route text."""
    drivers = sorted(day.drivers)
    best = None
    per_driver_cache = {}

    def options(drv, subset):
        key = (drv, subset)
        if key not in per_driver_cache:
            per_driver_cache[key] = best_route(day, drv, list(subset), objective)
        return per_driver_cache[key]

    for assign in itertools.product(range(len(drivers)), repeat=len(offers)):
        subsets = [tuple(sorted(o for o, a in zip(offers, assign) if a == k)) for k in range(len(drivers))]
        total, routes, ok = 0, {}, True
        for drv, sub in zip(drivers, subsets):
            opt = options(drv, sub)
            if not opt:
                ok = False
                break
            total += opt[0][0]
            routes[drv] = opt[0][1]
        if ok:
            key = (total, str(sorted(routes.items())))
            if best is None or key < best[0]:
                best = (key, routes)
    if best is None:
        return None
    return best[0][0], best[1]


def best_route(day, drv, oids, objective):
    """depth-first search over precedence-feasible orders with pruning (time only grows, loads must stay legal);
    returns [(value, seq)] for the best violation-free route (ties: smallest route text) or []"""
    d = day.drivers[drv]
    amb_cap, chl_cap = day.vans[d["van"]]
    best = [None]

    def rec(seq, t, here, amb, chl, drive, dropsum, picked, dropped):
        val_partial = drive if objective == "drive" else dropsum
        if best[0] is not None and val_partial > best[0][0]:
            return
        if t > d["end"]:
            return
        if len(dropped) == len(oids):
            back = t + day.travel[(here, d["base"])]
            if back > d["end"]:
                return
            val = drive + day.travel[(here, d["base"])] if objective == "drive" else dropsum
            if best[0] is None or (val, str(seq)) < (best[0][0], str(best[0][1])):
                best[0] = (val, list(seq))
            return
        for o in oids:
            od = day.offers[o]
            n = od.get("take", od["crates"])
            if o not in picked:
                place = od["store"]
                dr = day.travel[(here, place)]
                start = max(t + dr, od["ready"])
                na, nc = (amb, chl + n) if od["chilled"] else (amb + n, chl)
                if na > amb_cap or nc > chl_cap:
                    continue
                rec(seq + [("P", o)], start + SERVICE_PICKUP, place, na, nc, drive + dr, dropsum, picked | {o}, dropped)
            elif o not in dropped:
                place = od["to"]
                dr = day.travel[(here, place)]
                arrive = t + dr
                fit = [w for w in sorted(day.recipients[place]) if max(arrive, w[0]) + SERVICE_DROP <= w[1]]
                if not fit:
                    continue
                start = max(arrive, fit[0][0])
                na, nc = (amb, chl - n) if od["chilled"] else (amb - n, chl)
                rec(seq + [("D", o)], start + SERVICE_DROP, place, na, nc, drive + dr, dropsum + start + SERVICE_DROP,
                    picked, dropped | {o})

    rec([], d["start"], d["base"], 0, 0, 0, 0, frozenset(), frozenset())
    if best[0] is None:
        return []
    rows, viol, drive = evaluate(day, {drv: best[0][1]})
    assert not viol, (drv, best[0], viol)
    return [best[0]]


def cheapest_insertion(day, routes, offers):
    """insert offers one at a time (in the order given) at the cheapest feasible (P, D) positions over all drivers;
    ties: driver name, then earliest P position, then earliest D position. Returns routes and unplaced offers."""
    routes = {k: list(v) for k, v in routes.items()}
    unplaced = []
    for oid in offers:
        base_cost = {drv: evaluate(day, {drv: routes[drv]})[2] for drv in routes}
        best = None
        for drv in sorted(routes):
            r = routes[drv]
            for i in range(len(r) + 1):
                for j in range(i + 1, len(r) + 2):
                    cand = r[:i] + [("P", oid)] + r[i:]
                    cand = cand[:j] + [("D", oid)] + cand[j:]
                    rows, viol, drive = evaluate(day, {drv: cand})
                    if viol:
                        continue
                    key = (drive - base_cost[drv], drv, i, j)
                    if best is None or key < best[0]:
                        best = (key, drv, cand)
        if best is None:
            unplaced.append(oid)
        else:
            routes[best[1]] = best[2]
    return routes, unplaced
