"""Reference ringfarm simulator (stdlib). Imported by gen/build_all.py and replaycheck.py; the rules are exactly the
ones stated in the session asks.

Light: ticks t_k = k * tick for k = 0 .. period/tick - 1. Sun angle in the ring frame phi = (sun_phase_deg + 360 *
t / period) mod 360. A socket at angle theta is lit in a tick when the station is not in eclipse (start <= t < end),
cos(phi - theta) > 0, and no shadow covers it (from <= phi < to, wrapping when from > to, socket listed). Light hours
per day = lit ticks * tick (minutes) * (1440 / period) / 60.

Water: max flow from the tank (capacity = supply) through directed pipes to the sockets, each planted socket drawing at
most its crop's water demand. Sockets are served in priority order (crop priority, 1 first, then socket id): each
gets as much as the pipes allow given what the earlier ones already get (lexicographic maximum). A closed junction
loses every pipe touching it; a halved pipe carries half its capacity.

Score: yield = sum over planted sockets of yield_kg * min(1, light_h / light_need_h) * delivered / demand;
margin = supply - total delivered; score = w_yield * min(1, yield / target_yield_kg) + w_margin * clamp01(margin /
target_margin_lph). A layout passes when score >= pass_score.
"""
import math
from collections import deque
from fractions import Fraction as Fr

import ronlite


def F(x):
    return Fr(str(x)) if isinstance(x, float) else Fr(x)


def orbit_params(orbit):
    o = ronlite.fields(orbit)
    if "period_s" in o:   # schema 2 (seconds)
        per, tick = F(o["period_s"]) / 60, F(o["tick_s"]) / 60
        ecl = ronlite.fields(o["eclipse"])
        es, ee = F(ecl["start_s"]) / 60, F(ecl["end_s"]) / 60
    else:
        per, tick = F(o["period_min"]), F(o["tick_min"])
        ecl = ronlite.fields(o["eclipse"])
        es, ee = F(ecl["start_min"]), F(ecl["end_min"])
    shadows = [ronlite.fields(s) for s in o.get("shadows", [])]
    return per, tick, es, ee, F(o.get("sun_phase_deg", 0)), shadows


def light_hours(level, orbit):
    per, tick, es, ee, phase, shadows = orbit_params(orbit)
    n = per / tick
    assert n.denominator == 1, "period is not a whole number of ticks"
    lit = {}
    socks = [ronlite.fields(s) for s in ronlite.fields(level)["sockets"]]
    shadows = shadows + [ronlite.fields(s) for s in ronlite.fields(level).get("shadows", [])]
    for s in socks:
        cnt = 0
        for k in range(int(n)):
            t = k * tick
            if es <= t < ee:
                continue
            phi = (phase + 360 * t / per) % 360
            if math.cos(math.radians(float(phi) - float(s["angle_deg"]))) <= 1e-12:
                continue
            shaded = False
            for sh in shadows:
                a, b = F(sh["sun_from_deg"]), F(sh["sun_to_deg"])
                inside = (a <= phi < b) if a <= b else (phi >= a or phi < b)
                if inside and s["id"] in sh["sockets"]:
                    shaded = True
            if not shaded:
                cnt += 1
        lit[s["id"]] = cnt * tick * (Fr(1440) / per) / 60
    return lit


def _maxflow_lex(edges, order, source="SRC", sink="SINK"):
    cap, adj = {}, {}
    def add(u, v, c):
        cap[(u, v)] = cap.get((u, v), 0) + c
        cap.setdefault((v, u), 0)
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    for u, v, c in edges:
        add(u, v, c)
    got = {}
    for sock, demand in order:
        add(sock, sink, demand)
        total = Fr(0)
        while True:
            prev = {source: None}
            q = deque([source])
            while q and sink not in prev:
                u = q.popleft()
                for v in sorted(adj.get(u, ())):
                    if v not in prev and cap[(u, v)] > 0:
                        prev[v] = u
                        q.append(v)
            if sink not in prev:
                break
            path, v = [], sink
            while prev[v] is not None:
                path.append((prev[v], v))
                v = prev[v]
            f = min(cap[e] for e in path)
            for (u, v) in path:
                cap[(u, v)] -= f
                cap[(v, u)] += f
            total += f
        got[sock] = total
    return got


def water(level, crops, layout, closed=(), halved=(), supply_factor=1):
    lv = ronlite.fields(level)
    supply = F(lv["supply_lph"]) * F(supply_factor)
    edges = [("SRC", "TANK", supply)]
    for p in lv["pipes"]:
        p = ronlite.fields(p)
        if p["from"] in closed or p["to"] in closed:
            continue
        c = F(p["cap_lph"])
        if p.get("id") in halved:
            c = c / 2
        edges.append((p["from"], p["to"], c))
    planted = sorted(layout.items(), key=lambda kv: (crops[kv[1]]["priority"], kv[0]))
    order = [("S%d" % sid, F(crops[c]["water_lph"])) for sid, c in planted]
    got = _maxflow_lex(edges, order)
    return {sid: got["S%d" % sid] for sid, _ in planted}, supply


def score(level, crops, layout, orbit, **dis):
    lv = ronlite.fields(level)
    g = ronlite.fields(lv["goals"])
    light = light_hours(level, orbit)
    deliv, supply = water(level, crops, layout, **dis)
    y = Fr(0)
    for sid, c in layout.items():
        cr = crops[c]
        y += F(cr["yield_kg"]) * min(Fr(1), light[sid] / F(cr["light_need_h"])) * deliv[sid] / F(cr["water_lph"])
    margin = supply - sum(deliv.values(), Fr(0))
    w = ronlite.fields(g["weights"])
    sc = F(w["yield"]) * min(Fr(1), y / F(g["target_yield_kg"])) + F(w["margin"]) * max(Fr(0), min(Fr(1), margin / F(g["target_margin_lph"])))
    return {"score": sc, "yield_kg": y, "margin_lph": margin, "delivered": deliv, "light": light,
            "pass": sc >= F(g["pass_score"])}


def crops_table(crops_ron):
    out = {}
    for c in ronlite.fields(crops_ron)["crops"]:
        c = ronlite.fields(c)
        out[c["name"]] = c
    return out


def layout_of(layout_ron):
    out = {}
    for p in ronlite.fields(layout_ron)["placements"]:
        p = ronlite.fields(p)
        out[int(p["socket"])] = p["crop"]
    return out


def cost(crops, layout):
    return sum(crops[c]["cost"] for c in layout.values())
