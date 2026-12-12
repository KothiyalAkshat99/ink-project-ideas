"""QA reference model for harvestsim (stdlib only, deterministic).

This is the rule set the idea file states, written once so the hidden checks have a unique answer. It is never staged.
Times are minutes from the scenario start; quantities are bushels. Only deterministic scenarios are used for exact
truth; stochastic ones only feed relative checks.

Rules (the same words as the idea file):
- A combine cuts at harvest_bu_per_min = acres_per_h * yield_bu_ac / 60 until its tank is full or the field is done.
- No carts (s1): a combine with a full tank (or with grain left when the field is done) stops and unloads into a truck
  parked at the field: trucks with room, partly loaded first, then by id; amount = min(tank, room); time = amount /
  unload_bu_per_min; the combine does not cut while unloading. Waiting for a truck is idle time. After a partial unload
  it goes back to cutting if the field has grain. One unload into a truck at a time; waiting combines are served first
  come, first served (ties by id).
- A truck leaves for the elevator when full, or when the field is done and no combine (or cart) still holds grain.
  At the elevator: FIFO over pits, service_min each, then it drives back unless the field has nothing left to haul.
- Carts (s2): combines unload only into carts. A combine calls a cart when its tank reaches call_at_pct (default 100)
  and keeps cutting until full; full and no cart alongside = idle. An idle cart at the staging point serves the oldest
  call (ties by combine id); it drives travel_min out, then unloads on the go (the combine keeps cutting while the field
  has grain; transfer at the combine's unload rate) until the tank is empty or the cart is full, drives travel_min
  back, empties into trucks (partly loaded first) at its own unload rate, then takes the next call.
- Geometry (s5): when a field has length_ft, cart travel out = x / empty_ft_per_min and back = x / loaded_ft_per_min,
  where x is staging_offset_ft (trucks parked away from the field edge) plus the combine's distance from the staging end at the moment the cart leaves / the unload ends. A combine
  moves along serpentine passes: distance cut = bushels it has cut / (harvest_bu_per_min / ground_ft_per_min);
  p = distance mod 2L, x = p if p <= L else 2L - p.
- Hired trucks (s6): available from start_min (they arrive empty at the field then) until end_min; after end_min they
  take no new grain; a part load leaves at end_min.
"""
from __future__ import annotations

import heapq
import itertools


class Env:
    def __init__(self):
        self.now = 0.0
        self.q = []
        self.seq = itertools.count()

    def at(self, t, fn):
        heapq.heappush(self.q, (round(t, 9), next(self.seq), fn))

    def run(self):
        while self.q:
            t, _, fn = heapq.heappop(self.q)
            self.now = t
            fn()


EPS = 1e-9


def draw(x, rng):
    """A number, or {"tri": [min, mode, max]} drawn from a triangular distribution."""
    if isinstance(x, dict):
        a, m, b = x["tri"]
        return rng.triangular(a, b, m) if rng else (a + m + b) / 3.0
    return x


class Ent(dict):
    """Entity whose 'state' changes are recorded as (time, id, state)."""
    def __init__(self, sim, **kw):
        super().__init__(**kw)
        self._sim = sim

    def __setitem__(self, k, v):
        if k == "state" and self.get("state") != v:
            self._sim.states.append((self._sim.env.now, self["id"], v))
        super().__setitem__(k, v)


class Sim:
    def __init__(self, sc, rng=None):
        self.env = Env()
        self.rng = rng
        self.states = []
        self.sc = sc
        f = sc["field"]
        self.field_id = f["id"]
        self.remaining = f["acres"] * f["yield_bu_ac"]
        self.yield_ = f["yield_bu_ac"]
        self.L = f.get("length_ft")
        self.offset = f.get("staging_offset_ft", 0.0)
        el = sc["elevator"]
        self.service = el["service_min"]
        self.pits_free = el.get("pits", 1)
        self.el_queue = []
        self.delivered = 0.0
        self.finish = 0.0
        self.log = []
        self.combines = []
        for c in sc["combines"]:
            rate = c["acres_per_h"] * self.yield_ / 60.0
            self.combines.append(Ent(self, id=c["id"], rate=rate, cap=c["tank_bu"], unload=c["unload_bu_per_min"],
                                      call=c.get("call_at_pct", 100) / 100.0 * c["tank_bu"], tank=0.0,
                                      cut=0.0, state="cut", idle=0.0, idle_since=None, called=False,
                                      cut_since=0.0, ground=c.get("ground_mph", 4.0) * 88.0, done=False,
                                      reserved=0.0, unloads=0))
        self.carts = []
        for k in sc.get("carts", []):
            self.carts.append(Ent(self, id=k["id"], cap=k["capacity_bu"], travel=k.get("travel_min", 0.0),
                                   unload=k["unload_bu_per_min"], load=0.0, state="idle",
                                   empty_fpm=k.get("empty_mph", 12.0) * 88.0, loaded_fpm=k.get("loaded_mph", 8.0) * 88.0,
                                   trips=0))
        self.trucks = []
        for t in sc["trucks"]:
            self.trucks.append(Ent(self, id=t["id"], cap=t["capacity_bu"], to=t["to_elevator_min"],
                                    back=t.get("from_elevator_min", t["to_elevator_min"]), load=0.0,
                                    state="field" if t.get("start_min", 0) <= 0 else "off",
                                    start=t.get("start_min", 0.0), end=t.get("end_min"), loads=0, wait=0.0,
                                    busy=False, qsince=None))
        self.calls = []        # combines waiting for a cart / truck (FIFO)
        self.truck_busy = False

    # ---------- helpers
    def L_(self, *a):
        self.log.append((round(self.env.now, 4),) + a)

    def field_has_grain(self):
        return self.remaining > EPS

    def grain_in_system(self):
        return (self.field_has_grain() or any(c["tank"] > EPS or c["reserved"] > EPS for c in self.combines)
                or any(k["load"] > EPS for k in self.carts))

    def trucks_here(self):
        now = self.env.now
        return [t for t in self.trucks if t["state"] == "field" and not t["busy"] and t["cap"] - t["load"] > EPS
                and (t["end"] is None or now < t["end"] - EPS)]

    def pick_truck(self):
        ts = self.trucks_here()
        if not ts:
            return None
        ts.sort(key=lambda t: (-t["load"], t["id"]))
        return ts[0]

    # ---------- combine cutting
    def start_cut(self, c):
        now = self.env.now
        if c["tank"] >= c["cap"] - EPS or not self.field_has_grain():
            self.combine_full(c)
            return
        amount = min(c["cap"] - c["tank"], self.remaining)
        if self.carts and not c["called"] and c["tank"] + EPS < c["call"]:
            amount = min(amount, c["call"] - c["tank"])
        self.remaining -= amount
        c["state"] = "cut"
        c["cut_since"] = now
        c["reserved"] = amount
        dt = amount / c["rate"]
        token = object()
        c["token"] = token

        def fin():
            if c.get("token") is not token:
                return
            c["tank"] += amount
            c["cut"] += amount
            c["reserved"] = 0.0
            if self.carts and not c["called"] and c["tank"] >= c["call"] - EPS:
                self.call_cart(c)
            if c["tank"] >= c["cap"] - EPS or not self.field_has_grain():
                self.combine_full(c)
            else:
                self.start_cut(c)
        self.env.at(now + dt, fin)

    def cut_so_far(self, c):
        if c["state"] == "cut" and c["reserved"] > 0:
            return c["cut"] + min(c["reserved"], (self.env.now - c["cut_since"]) * c["rate"])
        return c["cut"]

    def position(self, c):
        if not self.L:
            return 0.0
        bu_per_ft = c["rate"] / c["ground"]
        d = self.cut_so_far(c) / bu_per_ft
        p = d % (2 * self.L)
        return p if p <= self.L else 2 * self.L - p

    def combine_full(self, c):
        if c["tank"] <= EPS and not self.field_has_grain():
            c["state"] = "done"
            c["done"] = True
            self.L_("combine_done", c["id"])
            self.check_field_done()
            return
        c["state"] = "wait"
        c["idle_since"] = self.env.now
        if self.carts:
            if not c["called"]:
                self.call_cart(c)
            return
        if c not in self.calls:
            self.calls.append(c)
        self.serve_trucks()

    # ---------- s1: unloading straight into trucks
    def serve_trucks(self):
        if self.truck_busy or not self.calls:
            return
        t = self.pick_truck()
        if t is None:
            return
        c = self.calls.pop(0)
        now = self.env.now
        c["idle"] += now - c["idle_since"]
        amount = min(c["tank"], t["cap"] - t["load"])
        self.truck_busy = True
        t["busy"] = True
        c["state"] = "unload"
        self.L_("unload_truck", c["id"], t["id"], amount)

        def fin():
            c["tank"] -= amount
            t["load"] += amount
            t["busy"] = False
            self.truck_busy = False
            c["unloads"] += 1
            if t["cap"] - t["load"] <= EPS:
                self.truck_leave(t)
            if c["tank"] > EPS and not self.field_has_grain():
                c["state"] = "wait"
                c["idle_since"] = self.env.now
                self.calls.append(c)
            elif c["tank"] <= EPS and not self.field_has_grain():
                self.combine_full(c)
            else:
                self.start_cut(c)
            self.check_field_done()
            self.serve_trucks()
        self.env.at(now + amount / c["unload"], fin)

    # ---------- s2: carts
    def call_cart(self, c):
        c["called"] = True
        self.calls.append(c)
        self.L_("call", c["id"])
        self.dispatch_carts()

    def dispatch_carts(self):
        for k in sorted(self.carts, key=lambda k: k["id"]):
            if k["state"] == "idle" and self.calls:
                c = self.calls.pop(0)
                self.cart_go(k, c)

    def cart_go(self, k, c):
        now = self.env.now
        k["state"] = "out"
        if self.L:
            tt = (self.offset + self.position(c)) / k["empty_fpm"]
        else:
            tt = draw(k["travel"], self.rng)
        self.L_("cart_out", k["id"], c["id"], round(tt, 4))
        self.env.at(now + tt, lambda: self.cart_arrive(k, c))

    def cart_arrive(self, k, c):
        now = self.env.now
        # bring the combine's tank up to date if it is cutting
        if c["state"] == "cut":
            c["token"] = None
            done = min(c["reserved"], (now - c["cut_since"]) * c["rate"])
            self.remaining += c["reserved"] - done
            c["tank"] += done
            c["cut"] += done
            c["reserved"] = 0.0
        elif c["state"] == "wait":
            c["idle"] += now - c["idle_since"]
        c["state"] = "unload"
        k["state"] = "unload"
        self.unload_on_go(k, c)

    def unload_on_go(self, k, c):
        now = self.env.now
        room = k["cap"] - k["load"]
        u, h = c["unload"], c["rate"]
        cutting = self.field_has_grain()
        if room <= EPS or c["tank"] <= EPS:
            self.end_unload(k, c)
            return
        if cutting:
            net = u - h
            t_empty = c["tank"] / net if net > EPS else float("inf")
            t_field = self.remaining / h
            t_room = room / u
            dt = min(t_empty, t_field, t_room)
            cut = h * dt
            moved = u * dt
            self.remaining -= cut
            c["cut"] += cut
            c["tank"] += cut - moved
            k["load"] += moved
        else:
            dt = min(c["tank"], room) / u
            moved = u * dt
            c["tank"] -= moved
            k["load"] += moved
        if abs(c["tank"]) < 1e-7:
            c["tank"] = 0.0

        def nxt():
            if k["cap"] - k["load"] <= 1e-7 or c["tank"] <= 1e-7:
                self.end_unload(k, c)
            else:
                self.unload_on_go(k, c)
        self.env.at(now + dt, nxt)

    def end_unload(self, k, c):
        now = self.env.now
        c["called"] = False
        c["unloads"] += 1
        self.L_("unloaded", k["id"], c["id"], round(k["load"], 4))
        if self.L:
            tt = (self.offset + self.position(c)) / k["loaded_fpm"]
        else:
            tt = draw(k["travel"], self.rng)
        k["state"] = "back"
        # combine resumes
        if c["tank"] > EPS and not self.field_has_grain():
            c["state"] = "wait"
            c["idle_since"] = now
            self.call_cart(c)
        elif c["tank"] <= EPS and not self.field_has_grain():
            self.combine_full(c)
        else:
            if c["tank"] >= c["call"] - EPS:
                c["state"] = "cut"
                self.call_cart(c)
                if c["tank"] >= c["cap"] - EPS:
                    self.combine_full(c)
                else:
                    self.start_cut(c)
            else:
                self.start_cut(c)
        self.env.at(now + tt, lambda: self.cart_at_staging(k))

    def cart_at_staging(self, k):
        k["state"] = "dump"
        k["trips"] += 1
        self.cart_dump(k)

    def cart_dump(self, k):
        if k["load"] <= EPS:
            k["load"] = 0.0
            k["state"] = "idle"
            self.dispatch_carts()
            self.check_field_done()
            return
        t = self.pick_truck()
        if t is None:
            k["state"] = "dumpwait"
            return
        amount = min(k["load"], t["cap"] - t["load"])
        t["busy"] = True

        def fin():
            k["load"] -= amount
            t["load"] += amount
            t["busy"] = False
            if t["cap"] - t["load"] <= 1e-7:
                self.truck_leave(t)
            self.cart_dump(k)
        self.env.at(self.env.now + amount / k["unload"], fin)

    def wake_waiting_carts(self):
        for k in sorted(self.carts, key=lambda k: k["id"]):
            if k["state"] == "dumpwait":
                k["state"] = "dump"
                self.cart_dump(k)

    # ---------- trucks
    def truck_leave(self, t):
        now = self.env.now
        t["state"] = "road"
        t["loads"] += 1
        self.L_("truck_leave", t["id"], round(t["load"], 4))
        self.env.at(now + draw(t["to"], self.rng), lambda: self.truck_at_elevator(t))

    def truck_at_elevator(self, t):
        t["qsince"] = self.env.now
        self.el_queue.append(t)
        self.serve_elevator()

    def serve_elevator(self):
        while self.pits_free > 0 and self.el_queue:
            t = self.el_queue.pop(0)
            self.pits_free -= 1
            t["wait"] += self.env.now - t["qsince"]

            def fin(t=t):
                self.pits_free += 1
                self.delivered += t["load"]
                t["load"] = 0.0
                self.finish = max(self.finish, self.env.now)
                self.L_("dumped", t["id"])
                back = draw(t["back"], self.rng)
                if self.grain_in_system() and (t["end"] is None or self.env.now + back < t["end"] - EPS):
                    self.env.at(self.env.now + back, lambda: self.truck_back(t))
                else:
                    t["state"] = "home"
                self.serve_elevator()
            self.env.at(self.env.now + draw(self.service, self.rng), fin)

    def truck_back(self, t):
        t["state"] = "field"
        self.L_("truck_back", t["id"])
        if self.carts:
            self.wake_waiting_carts()
        else:
            self.serve_trucks()
        self.check_field_done()

    def truck_shift_start(self, t):
        t["state"] = "field"
        self.L_("truck_start", t["id"])
        if self.carts:
            self.wake_waiting_carts()
        else:
            self.serve_trucks()

    def truck_shift_end(self, t):
        if t["state"] == "field" and not t["busy"]:
            if t["load"] > EPS:
                self.truck_leave(t)
            else:
                t["state"] = "home"

    def check_field_done(self):
        if self.grain_in_system():
            return
        for t in self.trucks:
            if t["state"] == "field" and not t["busy"] and t["load"] > EPS:
                self.truck_leave(t)

    def run(self):
        for t in self.trucks:
            if t["state"] == "off":
                self.env.at(t["start"], lambda t=t: self.truck_shift_start(t))
            if t["end"] is not None:
                self.env.at(t["end"], lambda t=t: self.truck_shift_end(t))
        for c in self.combines:
            self.env.at(0.0, lambda c=c: self.start_cut(c))
        self.env.run()
        kpi = [("ALL", "delivered_bu", round(self.delivered, 1)), ("ALL", "finish_min", round(self.finish, 1))]
        for c in self.combines:
            kpi.append((c["id"], "idle_min", round(c["idle"], 1)))
        for k in self.carts:
            kpi.append((k["id"], "trips", k["trips"]))
        for t in self.trucks:
            kpi.append((t["id"], "loads", t["loads"]))
            kpi.append((t["id"], "elevator_wait_min", round(t["wait"], 1)))
        return kpi


def simulate(sc, rng=None):
    return Sim(sc, rng).run()


# ---------------------------------------------------------------- planner (s4, s7, s8)
def plan_day(fields, farms, roads, crews, state, hours, start_min=0.0, move_mph=25.0, setup_h=1.0, free_at=None):
    """Greedy day plan. state: {'remaining': {field: acres}, 'at': {crew: farm}, 'taken': {farm: crew}}.
    Returns rows (crew, seq, farm, field, acres, start_min, end_min) and mutates state.
    Rule: crews become free in time order (ties by crew id). A crew first finishes the field it is on, then the farm's
    other ready fields in field id order; then it moves to the ready, untaken farm with the lowest priority number, then
    the earliest ready date, then the fewest road miles, then the farm id. Move = miles / 25 mph + 1 h setup and must
    fit in the day's remaining hours (else the crew stops for the day). Capacity = combines * acres_per_h."""
    rows = []
    day_end = start_min + hours * 60.0
    free = [((free_at or {}).get(c["id"], start_min), c["id"]) for c in crews]
    crew_by = {c["id"]: c for c in crews}
    seq = {c["id"]: 0 for c in crews}
    field_by = {f["field"]: f for f in fields}

    def ready_fields(farm, day):
        return [f for f in fields if f["farm"] == farm and f["ready"] <= day and state["remaining"][f["field"]] > 0.05]

    while free:
        free.sort()
        t, cid = free.pop(0)
        if t >= day_end - 1e-9:
            continue
        c = crew_by[cid]
        rate = c["combines"] * c["acres_per_h"] / 60.0  # acres per minute
        farm = state["at"][cid]
        fl = ready_fields(farm, state["day"]) if state["taken"].get(farm) in (None, cid) else []
        if fl:
            state["taken"][farm] = cid
            cur = state.get("on", {}).get(cid)
            fl.sort(key=lambda f: (0 if f["field"] == cur else 1, f["field"]))
            f = fl[0]
            rem = state["remaining"][f["field"]]
            can = (day_end - t) * rate
            ac = min(rem, can)
            dt = ac / rate
            state["remaining"][f["field"]] = rem - ac
            state.setdefault("on", {})[cid] = f["field"]
            seq[cid] += 1
            rows.append((cid, seq[cid], farm, f["field"], round(ac, 1), round(t, 1), round(t + dt, 1)))
            if state["remaining"][f["field"]] <= 0.05:
                state["remaining"][f["field"]] = 0.0
                state["finished"][f["field"]] = state["day"]
            if not ready_fields(farm, state["day"]):
                state["taken"].pop(farm, None)
            free.append((t + dt, cid))
            continue
        # move
        if state["taken"].get(farm) == cid:
            state["taken"].pop(farm, None)
        cands = []
        for fm in farms:
            fid = fm["farm"]
            if fid == farm or fid in state["taken"]:
                continue
            rf = ready_fields(fid, state["day"])
            if not rf:
                continue
            miles = roads[(farm, fid)]
            cands.append((fm["priority"], min(f["ready"] for f in rf), miles, fid))
        if not cands:
            continue
        cands.sort()
        pr, rd, miles, fid = cands[0]
        mv = (miles / move_mph + setup_h) * 60.0
        if t + mv > day_end - 1e-9:
            state.setdefault("pending_move", {})[cid] = fid
            continue
        state["taken"][fid] = cid
        state["at"][cid] = fid
        state.setdefault("on", {})[cid] = None
        seq[cid] += 1
        rows.append((cid, seq[cid], fid, "MOVE", 0.0, round(t, 1), round(t + mv, 1)))
        free.append((t + mv, cid))
    return rows
