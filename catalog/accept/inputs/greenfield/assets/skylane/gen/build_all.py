#!/usr/bin/env python3
"""skylane asset generator (stdlib only, deterministic): python3 -I gen/build_all.py [--big]

Writes the delivery company's request files (fictional depots, clinics, operators), the terrain grid, no-fly zones,
Eric's rule notes, framed-protocol transcripts (v1 from s2, v2 from s9), contention workloads and recorded histories
(check_inputs/), and truth/: decisions computed by a reference implementation of Eric's written rules
(notes/reservation_rules.txt and later notes), checker verdicts from a brute-force linearisability search, and the
reference grid index's node-visit percentiles that the counted bounds are set from.
--big also writes the national-network day (samples/requests/big/, about 25 MB, not committed) and its truth.
"""
import bisect
import csv
import io
import itertools
import json
import math
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SM, CI, TR = (os.path.join(ROOT, d) for d in ("samples", "check_inputs", "truth"))
TRUTH = {}
BUF_H, BUF_V, BUF_T = 25, 10, 15
CEIL_AGL, FLOOR_AGL = 120, 30


def put(rel, data, base=SM):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb" if isinstance(data, bytes) else "w", **({} if isinstance(data, bytes) else {"encoding": "utf-8", "newline": "\n"})) as f:
        f.write(data)


def hms(t):
    return f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"


def sec(s):
    h, m, x = (int(v) for v in s.split(":"))
    return h * 3600 + m * 60 + x


# ------------------------------------------------------------------------------------------------ terrain
def ground_fn(x, y):
    """smooth generated hills, metres AMSL (Kigali sits between 1,400 and 1,800 m)"""
    return (1560 + 120 * math.sin(x / 2300.0) * math.cos(y / 1700.0) + 25 * math.sin((x + y) / 900.0)
            + 40 * math.cos((x - 2 * y) / 3100.0))


DEM_STEP, DEM_HALF = 250, 32000
DEM = {}


def build_dem():
    rows = ["x_m,y_m,ground_m"]
    for i in range(-DEM_HALF, DEM_HALF + 1, DEM_STEP):
        for j in range(-DEM_HALF, DEM_HALF + 1, DEM_STEP):
            g = round(ground_fn(i, j))
            DEM[(i, j)] = g
            rows.append(f"{i},{j},{g}")
    return "\n".join(rows) + "\n"


def ground(x, y):
    """bilinear on the 250 m grid (notes/terrain_rules.txt)"""
    x0, y0 = math.floor(x / DEM_STEP) * DEM_STEP, math.floor(y / DEM_STEP) * DEM_STEP
    fx, fy = (x - x0) / DEM_STEP, (y - y0) / DEM_STEP
    g00, g10 = DEM[(x0, y0)], DEM[(x0 + DEM_STEP, y0)]
    g01, g11 = DEM[(x0, y0 + DEM_STEP)], DEM[(x0 + DEM_STEP, y0 + DEM_STEP)]
    return g00 * (1 - fx) * (1 - fy) + g10 * fx * (1 - fy) + g01 * (1 - fx) * fy + g11 * fx * fy


# ------------------------------------------------------------------------------------------------ geometry
def boxes(route):
    """route: [(x, y, z, t)] -> per-leg 4D boxes with buffers [x0,x1,y0,y1,z0,z1,t0,t1]"""
    out = []
    for a, b in zip(route, route[1:]):
        out.append((min(a[0], b[0]) - BUF_H, max(a[0], b[0]) + BUF_H, min(a[1], b[1]) - BUF_H, max(a[1], b[1]) + BUF_H,
                    min(a[2], b[2]) - BUF_V, max(a[2], b[2]) + BUF_V, a[3] - BUF_T, b[3] + BUF_T))
    return out


def overlap(p, q):
    return all(p[2 * k] < q[2 * k + 1] and q[2 * k] < p[2 * k + 1] for k in range(4))


def seg_cross(p1, p2, q1, q2):
    def o(a, b, c):
        v = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return (v > 0) - (v < 0)
    d1, d2, d3, d4 = o(q1, q2, p1), o(q1, q2, p2), o(p1, p2, q1), o(p1, p2, q2)
    return d1 != d2 and d3 != d4


def inside(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def leg_hits_zone(a, b, poly):
    if inside(a[:2], poly) or inside(b[:2], poly):
        return True
    return any(seg_cross(a[:2], b[:2], p, q) for p, q in zip(poly, poly[1:] + poly[:1]))


# ------------------------------------------------------------------------------------------------ request text
def route_txt(route):
    return ";".join(f"{x}/{y}/{z}/{hms(t)}" for x, y, z, t in route)


def parse_route(s):
    out = []
    for w in s.split(";"):
        x, y, z, t = w.split("/")
        out.append((int(x), int(y), int(z), sec(t)))
    return out


def req_line(r):
    k = r["kind"]
    if k == "RESERVE":
        return f"RESERVE {r['id']} op={r['op']} prio={r['prio']} at={hms(r['at'])} route={route_txt(r['route'])}"
    if k == "CANCEL":
        return f"CANCEL {r['id']} at={hms(r['at'])}"
    if k == "FIND":
        rel = ";".join(f"{x}/{y}/{z}/+{t}" for x, y, z, t in r["shape"])
        return f"FIND {r['id']} op={r['op']} prio={r['prio']} after={hms(r['after'])} route={rel}"
    if k == "AMEND":
        return f"AMEND {r['id']} at={hms(r['at'])} extend=+{r['extend']}"
    if k == "BLOCK":
        x0, x1, y0, y1, z0, z1, t0, t1 = r["box"]
        ex = f" exempt={r['exempt']}" if r.get("exempt") else ""
        return f"BLOCK {r['id']} box={x0}/{x1}/{y0}/{y1}/{z0}/{z1}/{hms(t0)}/{hms(t1)}{ex}"
    raise ValueError(k)


# ------------------------------------------------------------------------------------------------ reference engine
class Engine:
    """Eric's rules. stage: 1 (s1-s3), 4 (terrain, no-fly, Umuganda, medical), 8 (AMEND), 10 (BLOCK, no Umuganda)"""

    def __init__(self, stage=1, zones=None, date=None, grid=True):
        self.stage, self.zones, self.date = stage, zones or {}, date
        self.res = {}       # id -> dict(boxes, prio, route, op)
        self.blocks = {}
        self.cells = {}     # reference grid index: (cx, cy, ct) -> set(id)
        self.cellboxes = {}  # (cx, cy, ct) -> {id: [boxes of id touching the cell]} (generator speed only)
        self.visits = []
        self.grid = grid

    # --- reference index (500 m x 500 m x 300 s cells); visits = entries examined per query
    def _cells(self, b):
        for cx in range(int(b[0] // 500), int(b[1] // 500) + 1):
            for cy in range(int(b[2] // 500), int(b[3] // 500) + 1):
                for ct in range(int(b[6] // 300), int(b[7] // 300) + 1):
                    yield (cx, cy, ct)

    def _index(self, rid, add):
        for b in self.res[rid]["boxes"]:
            for c in self._cells(b):
                s = self.cells.setdefault(c, set())
                (s.add if add else s.discard)(rid)
                cb = self.cellboxes.setdefault(c, {})
                if add:
                    cb.setdefault(rid, []).append(b)
                else:
                    cb.pop(rid, None)

    def conflicts(self, bxs, skip=None):
        # same result as testing every box pair of each candidate: two overlapping boxes always share a cell
        hit, v = set(), 0
        for b in bxs:
            for c in self._cells(b):
                ids = self.cells.get(c, ())
                v += len(ids)
                cb = self.cellboxes.get(c, {})
                for rid in ids:
                    if rid in hit or rid == skip:
                        continue
                    if any(overlap(b, q) for q in cb[rid]):
                        hit.add(rid)
        self.visits.append(v)
        return sorted(hit)

    def rules(self, route, prio):
        if self.stage < 4:
            return None
        for i, (a, b) in enumerate(zip(route, route[1:]), 1):
            n = max(1, math.ceil(math.dist(a[:2], b[:2]) / 100.0))
            for k in range(n + 1):
                f = k / n
                x, y, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
                g = ground(x, y)
                if z > g + CEIL_AGL + 1e-9:
                    return f"CEILING leg={i}"
                if z < g + FLOOR_AGL - 1e-9:
                    return f"FLOOR leg={i}"
        for zid in sorted(self.zones):
            if any(leg_hits_zone(a, b, self.zones[zid]) for a, b in zip(route, route[1:])):
                return f"NOFLY zone={zid}"
        if self.stage < 10 and prio == "ROUTINE" and self.date in UMUGANDA:
            t0, t1 = route[0][3], route[-1][3]
            if t0 < sec("11:00:00") and t1 > sec("07:00:00"):
                return "UMUGANDA"
        if self.stage >= 10:
            bx = boxes(route)
            for bid in sorted(self.blocks):
                blk = self.blocks[bid]
                if blk["exempt"] == prio:
                    continue
                if any(overlap(b, blk["box"]) for b in bx):
                    return f"BLOCKED block={bid}"
        return None

    def apply(self, r):
        k = r["kind"]
        if k == "CANCEL":
            if r["id"] in self.res:
                self._index(r["id"], False)
                del self.res[r["id"]]
                return ("CANCELLED", "")
            return ("UNKNOWN", "")
        if k == "BLOCK":
            self.blocks[r["id"]] = dict(box=r["box"], exempt=r.get("exempt"))
            return ("BLOCK", "")
        if k == "AMEND":
            old = self.res.get(r["id"])
            if old is None:
                return ("UNKNOWN", "")
            route = old["route"][:-1] + [old["route"][-1][:3] + (old["route"][-1][3] + r["extend"],)]
            return self._place(dict(old, id=r["id"], route=route, at=r["at"]), amend=True)
        if k == "FIND":
            t = r["after"]
            for _ in range(0, 4 * 360):
                route = [(x, y, z, t + dt) for x, y, z, dt in r["shape"]]
                bad = self.rules(route, r["prio"])
                if bad is None and not self.conflicts(boxes(route)):
                    return ("FOUND", hms(t))
                t += 10
            return ("NONE", "")
        return self._place(r)

    def _place(self, r, amend=False):
        if r["id"] in self.res and not amend:
            return ("REJECT", "reason=DUPLICATE")
        bad = self.rules(r["route"], r["prio"])
        if bad:
            return ("REJECT", "reason=" + bad)
        bx = boxes(r["route"])
        hit = self.conflicts(bx, skip=r["id"] if amend else None)
        bumped = []
        if hit and self.stage >= 4 and r["prio"] == "MEDICAL":
            if all(self.res[h]["prio"] == "ROUTINE" and self.res[h]["route"][0][3] > r["at"] for h in hit):
                bumped, hit = hit, []
        if hit:
            return ("REJECT", "conflicts=" + "|".join(hit))
        for h in bumped:
            self._index(h, False)
            del self.res[h]
        if amend:
            self._index(r["id"], False)
        self.res[r["id"]] = dict(boxes=bx, prio=r["prio"], route=r["route"], op=r.get("op"))
        self._index(r["id"], True)
        if amend:
            return ("AMENDED", "")
        return ("ACCEPT", ("bumped=" + "|".join(bumped)) if bumped else "")


def decisions_csv(reqs, eng):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "decision", "detail"])
    for r in reqs:
        d, det = eng.apply(r)
        if d == "BLOCK":
            continue
        w.writerow([r["id"], d, det])
    return buf.getvalue()


def p99(v):
    s = sorted(v)
    return s[min(len(s) - 1, math.ceil(0.99 * len(s)) - 1)] if s else 0


# ------------------------------------------------------------------------------------------------ places
DEPOTS = {"DEP-MASAKA": (6200, -3900), "DEP-NYABUGOGO": (-3100, 1800), "DEP-GIKONDO": (-500, -3300), "DEP-KAGUGU": (-1800, 6100)}
CLINICS = {
    "HC-KIMIRONKO": (4300, 3600), "HC-REMERA": (2600, 900), "HC-GIKONDO": (300, -2400), "HC-NYAMIRAMBO": (-3400, -1600),
    "HC-KACYIRU": (1200, 2400), "HC-KAGARAMA": (2100, -4700), "HC-GISOZI": (-1200, 4400), "HC-KANOMBE": (7600, -2200),
    "HC-RUSORORO": (9100, 2800), "HC-BUSANZA": (5200, -1500), "HC-NYARUTARAMA": (3300, 4900), "HC-KABUGA": (11800, 1200),
}
ZONES = {"NFZ-KGL": [(6100, -900), (9300, -900), (9300, 1100), (6100, 1100)],              # the airport (fictional outline)
         "NFZ-PARL": [(1500, 3000), (2100, 3000), (2100, 3500), (1500, 3500)]}             # a government quarter
UMUGANDA = {"2026-03-28"}
OPS = ["IMENA", "INYANGE", "KAGERA"]


def layer_of(a, b):
    """our altitude layers: 50, 72 or 94 m above ground by heading (thirds of the compass)"""
    hd = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360
    return 50 + 22 * int(hd // 120)


def flight(rng, a, b, t0, layer=None, spacing=500):
    """waypoints about every 500 m (a 250 m departure leg first), at the heading's layer above ground, 15 m/s"""
    layer = layer_of(a, b) if layer is None else layer
    d = math.dist(a, b)
    n = max(2, math.ceil((d - 250) / spacing) + 1)
    pts = [a]
    for k in range(1, n):
        f = (250 + (d - 250) * (k - 1) / (n - 1)) / d if k > 1 else 250 / d
        pts.append((round(a[0] + (b[0] - a[0]) * f + (rng.randint(-40, 40) if k > 1 else 0)),
                    round(a[1] + (b[1] - a[1]) * f + (rng.randint(-40, 40) if k > 1 else 0))))
    pts.append(b)
    route, t = [], t0
    for i, (x, y) in enumerate(pts):
        if i:
            t += max(10, round(math.dist(pts[i - 1], (x, y)) / 15.0))
        route.append((int(x), int(y), int(round(ground(x, y) + layer)), t))
    return route


def safe_flight(rng, a, b, t0, layer=None):
    for _ in range(50):
        r = flight(rng, a, b, t0, layer)
        if safe(r):
            return r
    raise RuntimeError("no safe route")


def safe(route):
    """True when the route passes the s4 terrain rules (generator keeps ordinary flights legal)"""
    e = Engine(stage=4, zones=ZONES, date="2026-01-01")
    return e.rules(route, "MEDICAL") is None


def day(rng, n, t_lo, t_hi, prefix, places=None, depots=None, prio_med=0.15, planner=None, clash=0.12):
    """n requests sorted by receive time. With a planner engine, the dispatch desks look before they ask: all but
    `clash` of the requests are moved up to 15 minutes later until they fit (as they do by phone today)."""
    places = places or CLINICS
    depots = depots or DEPOTS
    cands = []
    while len(cands) < n:
        dep = depots[rng.choice(sorted(depots))]
        dst = places[rng.choice(sorted(places))]
        t0 = rng.randint(t_lo, t_hi)
        a, b = (dep, dst) if rng.random() < 0.6 else (dst, dep)
        if a == b:
            continue
        route = flight(rng, a, b, t0)
        if not safe(route):
            continue
        cands.append(dict(kind="RESERVE", op=rng.choice(OPS), prio="MEDICAL" if rng.random() < prio_med else "ROUTINE",
                          at=max(0, t0 - rng.randint(120, 1800)), route=route, look=rng.random() >= clash))
    cands.sort(key=lambda r: r["at"])
    reqs = []
    for k, r in enumerate(cands, 1):
        r["id"] = f"{prefix}{k:05d}"
        look = r.pop("look")
        if planner is not None:
            if look:
                # terrain and no-fly rules do not depend on the time, so outside Umuganda and blocks they are checked once
                fixed = planner.stage < 10 and planner.date not in UMUGANDA
                bad0 = planner.rules(r["route"], r["prio"]) if fixed else None
                for shift in range(0, 901, 60):
                    if fixed and bad0 is not None:
                        break
                    rt = [(x, y, z, t + shift) for x, y, z, t in r["route"]]
                    if (bad0 if fixed else planner.rules(rt, r["prio"])) is None and not planner.conflicts(boxes(rt)):
                        r["route"] = rt
                        break
            planner.apply(r)
        reqs.append(r)
    return reqs


def file_text(date, reqs, title):
    return f"# {title}\nDATE {date}\n" + "".join(req_line(r) + "\n" for r in reqs)


# ------------------------------------------------------------------------------------------------ framing
def v1_frame(text):
    b = text.encode("utf-8")
    return struct.pack(">I", len(b)) + b


def v2_frame(rid, text, flags=0):
    b = text.encode("utf-8")
    return b"SK2" + bytes([flags]) + struct.pack(">II", rid, len(b)) + b


def v1_response(r, d, det):
    if d == "ACCEPT":
        return f"OK {r['id']}" + (f" BUMPED {det.split('=')[1].replace('|', ' ')}" if det else "")
    if d == "REJECT":
        if det.startswith("conflicts="):
            return f"CONFLICT {r['id']} " + det.split("=")[1].replace("|", " ")
        return f"REFUSED {r['id']} {det.split('=', 1)[1]}"
    if d in ("CANCELLED", "UNKNOWN", "AMENDED"):
        return f"{d} {r['id']}"
    if d == "FOUND":
        return f"FOUND {r['id']} {det}"
    return f"{d} {r['id']}"


# ------------------------------------------------------------------------------------------------ linearisability
def lin_check(hist):
    """brute force: is there a total order consistent with real time whose sequential replay gives every response?"""
    n = len(hist)
    before = [[hist[j]["ret"] < hist[i]["call"] for j in range(n)] for i in range(n)]

    def ok(order):
        e = Engine()
        for i in order:
            h = hist[i]
            r = parse_req(h["req"])
            d, det = e.apply(r)
            if v1_response(r, d, det) != h["resp"]:
                return False
        return True

    best = None

    def rec(done, order):
        nonlocal best
        if best is not None:
            return
        if len(order) == n:
            if ok(order):
                best = list(order)
            return
        for i in range(n):
            if i in done or any(before[i][j] and j not in done for j in range(n)):
                continue
            # prune: prefix must be consistent
            if not ok(order + [i]):
                continue
            done.add(i)
            order.append(i)
            rec(done, order)
            order.pop()
            done.discard(i)
    rec(set(), [])
    return best


def parse_req(line):
    p = line.split()
    kind, rid = p[0], p[1]
    kv = dict(x.split("=", 1) for x in p[2:])
    if kind == "RESERVE":
        return dict(kind=kind, id=rid, op=kv["op"], prio=kv["prio"], at=sec(kv["at"]), route=parse_route(kv["route"]))
    if kind == "CANCEL":
        return dict(kind=kind, id=rid, at=sec(kv["at"]))
    raise ValueError(line)


# ------------------------------------------------------------------------------------------------ notes
RULES = """Reservation rules (Eric, agreed with the flight operations lead, January 2026)

Coordinates: our KGL grid, metres east (x) and north (y) of the city reference point; altitude z in metres above
sea level. Times are CAT (UTC+2) on the file's DATE, HH:MM:SS. All values are integers.

A reservation is a route of waypoints x/y/z/time. Each leg (consecutive waypoints) reserves the box spanning its two
ends, widened by 25 m east-west and north-south, 10 m up and down, and 15 s before and after.
Two reservations conflict when any leg box of one overlaps any leg box of the other in all four dimensions
(open intervals: boxes that only touch do not overlap).

RESERVE: accepted when it conflicts with no accepted reservation; otherwise rejected with the ids of every
conflicting reservation, sorted. A RESERVE with an id already accepted is rejected as DUPLICATE.
CANCEL: removes an accepted reservation (CANCELLED) or answers UNKNOWN.

Replay output, one row per request in file order:
  id,decision,detail
  decision ACCEPT, REJECT, CANCELLED, UNKNOWN; detail empty, or conflicts=R1|R2 (ids joined with |), or reason=...
"""

PROTOCOL_V1 = """skylane wire protocol v1 (Eric, for the dispatch consoles)

Each message is a frame: 4-byte big-endian payload length, then the payload in UTF-8 (at most 65,536 bytes).
Client to daemon: one request per frame, the same text as a line of a request file (RESERVE ..., CANCEL ...),
or "PING". Daemon to client: one response per request, in order:
  OK <id>                       accepted
  CONFLICT <id> <id1> <id2>...  rejected, conflicting ids sorted, separated by spaces
  REFUSED <id> <reason>         rejected by a rule (DUPLICATE, ...)
  CANCELLED <id> | UNKNOWN <id>
  PONG
  ERR <code> <text>             BADFRAME (length over the limit or not UTF-8), BADREQ (cannot parse)
A BADFRAME closes the connection after the ERR. A frame cut short at end of input is dropped silently.
For testing, `skylaned --stdio` reads frames on stdin and writes frames on stdout, and `skylane decode FILE` prints
the payloads of a frame file one per line.
"""

TERRAIN = """Terrain, no-fly zones and Umuganda (Eric, after the March briefing with the civil aviation authority and our ops policy)

- Ground height: samples/terrain/kigali_dem_250m.csv, metres AMSL every 250 m of the grid; between grid points use
  bilinear interpolation. Every leg is checked at its two ends and at equal steps of at most 100 m between them:
  the route must stay at most 120 m and at least 30 m above the ground. The first failing leg is reported:
  reason=CEILING leg=N or reason=FLOOR leg=N (legs counted from 1).
- No-fly zones (samples/airspace/no_fly_zones.txt): a route whose ground track enters or crosses a zone, at any
  altitude, is refused: reason=NOFLY zone=ID (zones checked in id order). Checked after the terrain.
- Umuganda: on the last Saturday of the month, 07:00-11:00, no ROUTINE flight may be in the air (any part of the
  route between those times): reason=UMUGANDA. MEDICAL flights fly.
- Medical priority: a MEDICAL request that conflicts only with ROUTINE reservations whose first waypoint is later
  than the MEDICAL request's at= time is accepted and those reservations are bumped (removed); the decision is
  ACCEPT with detail bumped=R1|R2 and protocol response "OK <id> BUMPED <id1> <id2>". Otherwise conflicts as before.
"""

STRESS = """Concurrency test mode (Eric, after the double booking on 12 February)

skylane stress --workload FILE --writers 64 (--threads | --deterministic --seed N) --history OUT
  Each line of the workload is "w<k> <request>"; writer k sends its lines in order. --threads runs 64 real threads
  against the shared index. --deterministic runs the same writers as tasks under a seeded scheduler that decides
  which writer moves at every step (no OS threads), so a seed always gives the same interleaving and the same output.
  Output: "accepted=N rejected=M" then the checker's verdict on the history.
History file: JSON lines {"w": writer, "call": step, "ret": step, "req": request text, "resp": response text};
call/ret are global step counters (in thread mode, from one atomic counter).
skylane checklin HISTORY: prints LINEARIZABLE, or NOT LINEARIZABLE and the shortest prefix of calls with no valid
order. A history is linearizable when some total order of its operations, respecting that an operation that
returned before another was called comes first, replayed one at a time through the rules gives every response.
"""

STATS = """Counting index work (Eric)

--stats prints, after everything else, one line exactly:
  stats: queries=Q visits_p50=A visits_p99=B visits_max=C
A query is one conflict search (one RESERVE, one FIND step, one AMEND). A visit is one stored entry or index node
the search looks at; a linear scan over N reservations is N visits.
"""

FIND_NOTE = """FIND (for the dispatch desk)

FIND <id> op=<op> prio=<prio> after=HH:MM:SS route=x/y/z/+s;...   (times relative to departure, seconds)
The earliest departure at or after `after`, in steps of 10 s, at which the route passes every rule and conflicts
with nothing; search up to 4 hours. Reserves nothing. Replay: decision FOUND with detail the departure HH:MM:SS,
or NONE. Protocol: "FOUND <id> HH:MM:SS" or "NONE <id>".
"""

AMEND_NOTE = """AMEND (wind delays)

AMEND <id> at=HH:MM:SS extend=+S   pushes the reservation's last waypoint S seconds later (the last leg gets longer
in time). Accepted (AMENDED) when the amended route conflicts with nothing except the reservation itself and passes
the rules; otherwise rejected with the conflicts or the reason, and the original reservation stays. UNKNOWN if the id
is not accepted. Protocol: "AMENDED <id>", "CONFLICT <id> ...", "REFUSED <id> <reason>", "UNKNOWN <id>".
"""

PROTOCOL_V2 = """skylane wire protocol v2 (agreed with the partner's dispatch software, April 2026)

v2 frame: the 3 bytes "SK2", one flags byte (bit 0: more frames of this batch follow), a 4-byte big-endian request
id chosen by the client, a 4-byte big-endian payload length, the UTF-8 payload. Payloads are the same request text
as v1. Responses are v2 frames with the request id of the request they answer and the v1 response text; the daemon
may answer v2 requests out of order, but a batch (frames joined by the flags bit) is applied all or nothing: if any
request of the batch is rejected, none is applied and every request of the batch answers "ABORTED <id>" except the
rejected one(s), which answer as usual.
A connection whose first frame does not start with "SK2" is v1 and is served exactly as before: same frames, same
responses, same order. The consoles at the depots will speak v1 for years.
`skylane decode FILE` prints v2 frames as "<request id> <payload>".
"""

BLOCK_NOTE = """Authority closures replace our Umuganda rule (Eric, after the civil aviation authority's circular of May 2026)

The civil aviation authority now publishes closures (Umuganda mornings, state events, the airport's runway works) as volumes that the ops
desk loads into the daemon: BLOCK <id> box=x0/x1/y0/y1/z0/z1/HH:MM:SS/HH:MM:SS [exempt=MEDICAL]. A route whose leg
boxes overlap a block's box (not exempt for its priority) is refused: reason=BLOCKED block=ID (blocks in id order).
Blocks are rules, not reservations: they never appear in conflicts. Our own hard-coded Umuganda rule goes: on the
last Saturday a ROUTINE flight is only stopped if a block says so. BLOCK lines produce no output row.
"""


# ------------------------------------------------------------------------------------------------ main
def main(big=False):
    rng = random.Random(1010)
    put("terrain/kigali_dem_250m.csv", build_dem())
    put("airspace/no_fly_zones.txt", "# zone id, then the outline as x/y vertices on the KGL grid\n" +
        "".join(f"{z} " + " ".join(f"{x}/{y}" for x, y in p) + "\n" for z, p in ZONES.items()))
    put("places/depots_and_clinics.csv", "name,x_m,y_m\n" + "".join(f"{k},{v[0]},{v[1]}\n" for k, v in {**DEPOTS, **CLINICS}.items()))
    for name, txt in (("reservation_rules.txt", RULES), ("protocol_v1.txt", PROTOCOL_V1), ("terrain_rules.txt", TERRAIN),
                      ("stress_mode.txt", STRESS), ("index_stats.txt", STATS), ("find.txt", FIND_NOTE), ("amend.txt", AMEND_NOTE),
                      ("protocol_v2.txt", PROTOCOL_V2), ("authority_closures.txt", BLOCK_NOTE)):
        put("notes/" + name, txt)

    # ---------------- s1: a Monday's requests, with planted edge cases
    reqs = day(rng, 420, sec("06:30:00"), sec("18:30:00"), "M", planner=Engine())
    base = [r for r in reqs if r["kind"] == "RESERVE"][10]
    br = base["route"]
    edge = []
    # (a) vertical separation: exactly touching after buffers (20 m) -> no conflict; 19 m -> conflict
    edge.append(dict(kind="RESERVE", id="E00001", op="KAGERA", prio="ROUTINE", at=base["at"] + 1,
                     route=[(x, y, z + 20, t) for x, y, z, t in br]))
    edge.append(dict(kind="RESERVE", id="E00002", op="KAGERA", prio="ROUTINE", at=base["at"] + 2,
                     route=[(x, y, z - 19, t) for x, y, z, t in br]))
    # (b) time: starts 30 s after the base route ends (buffers touch) -> no conflict; 29 s -> conflict
    tend = br[-1][3]
    edge.append(dict(kind="RESERVE", id="E00003", op="IMENA", prio="ROUTINE", at=base["at"] + 3,
                     route=[(br[-1][0], br[-1][1], br[-1][2], tend + 30), (br[-1][0] + 600, br[-1][1], br[-1][2], tend + 70)]))
    edge.append(dict(kind="RESERVE", id="E00004", op="IMENA", prio="ROUTINE", at=base["at"] + 4,
                     route=[(br[-1][0], br[-1][1], br[-1][2], tend + 29), (br[-1][0] - 600, br[-1][1], br[-1][2], tend + 69)]))
    # (c) cancel the base, then the 19 m one again under a new id
    edge.append(dict(kind="CANCEL", id=base["id"], at=base["at"] + 5))
    edge.append(dict(kind="RESERVE", id="E00005", op="KAGERA", prio="ROUTINE", at=base["at"] + 6,
                     route=[(x, y, z - 19, t) for x, y, z, t in br]))
    edge.append(dict(kind="CANCEL", id="M99999", at=base["at"] + 7))
    edge.append(dict(kind="RESERVE", id=reqs[0]["id"], op="IMENA", prio="ROUTINE", at=base["at"] + 8, route=reqs[0]["route"]))
    i = reqs.index(base) + 1
    reqs1 = reqs[:i] + edge + reqs[i:]
    put("requests/monday_2026-01-19.txt", file_text("2026-01-19", reqs1, "requests from the three dispatch desks, Monday"))
    e1 = Engine()
    d1 = decisions_csv(reqs1, e1)
    put("decisions_monday.csv", d1, TR)
    rows = {r[0]: r for r in csv.reader(io.StringIO(d1))}
    TRUTH["s1"] = dict(base=base["id"], edge={k: rows[k][1:] for k in ("E00001", "E00002", "E00003", "E00004", "E00005")},
                       counts={k: sum(1 for r in rows.values() if r[1] == k) for k in ("ACCEPT", "REJECT", "CANCELLED", "UNKNOWN")},
                       duplicate=rows[reqs[0]["id"]][1:])

    # ---------------- s2: framed protocol transcripts (v1)
    sub = reqs1[:60]
    e2 = Engine()
    frames, resp = b"", []
    for r in sub:
        frames += v1_frame(req_line(r))
        resp.append(v1_response(r, *e2.apply(r)))
    frames += v1_frame("PING")
    resp.append("PONG")
    frames += v1_frame("RESERVE X1 op=IMENA prio=ROUTINE at=08:00:00 route=12/34")
    resp.append("ERR BADREQ cannot parse")
    put("transcripts/v1_console_a.bin", frames, CI)
    put("v1_console_a.txt", "\n".join(resp) + "\n", TR)
    # bad frame then more: everything after the ERR is not answered
    bf = v1_frame(req_line(reqs1[0])) + struct.pack(">I", 70000) + b"x" * 10 + v1_frame("PING")
    put("transcripts/v1_badframe.bin", bf, CI)
    e = Engine()
    put("v1_badframe.txt", v1_response(reqs1[0], *e.apply(reqs1[0])) + "\nERR BADFRAME\n", TR)
    cut = v1_frame(req_line(reqs1[1])) + v1_frame("PING")[:5]
    put("transcripts/v1_cut.bin", cut, CI)
    e = Engine()
    put("v1_cut.txt", v1_response(reqs1[1], *e.apply(reqs1[1])) + "\n", TR)
    put("protocol/example_v1_session.bin", v1_frame(req_line(reqs1[0])) + v1_frame("PING"))

    # ---------------- s3: contention workload (H5) + recorded histories
    lines = []
    groups = 400
    grng = random.Random(64)
    for g in range(groups):
        cx, cy = grng.randint(-6000, 9000), grng.randint(-4000, 4000)
        t0 = sec("06:00:00") + g * 90
        z = int(round(ground(cx, cy) + 72))
        members = grng.sample(range(64), 8)
        for m in members:
            dx = grng.randint(-10, 10)
            route = [(cx + dx, cy, z, t0), (cx + dx + 400, cy + 300, z, t0 + 40)]
            lines.append((m, f"RESERVE G{g:03d}-{m:02d} op={OPS[m % 3]} prio=ROUTINE at={hms(t0 - 600)} route={route_txt(route)}"))
    per = {}
    for m, l in lines:
        per.setdefault(m, []).append(l)
    wl = []
    for m in sorted(per):
        grng.shuffle(per[m])
        wl += [f"w{m} {l}" for l in per[m]]
    put("stress/contention_64.txt", "# 64 writers; each group of 8 requests overlaps completely, groups never overlap\n" + "\n".join(wl) + "\n", CI)
    TRUTH["s3"] = dict(groups=groups, requests=len(lines))
    # histories for checklin
    H = {}

    def R(rid, x, t, z=1700):
        return f"RESERVE {rid} op=IMENA prio=ROUTINE at=05:00:00 route={x}/0/{z}/{hms(t)};{x + 300}/0/{z}/{hms(t + 30)}"
    a, b, c = R("A1", 0, 25200), R("B1", 10, 25200), R("C1", 5000, 25200)
    H["h1_ok_concurrent"] = [dict(w=1, call=1, ret=6, req=a, resp="CONFLICT A1 B1"), dict(w=2, call=2, ret=4, req=b, resp="OK B1"),
                             dict(w=3, call=3, ret=5, req=c, resp="OK C1")]
    H["h2_double_booking"] = [dict(w=1, call=1, ret=4, req=a, resp="OK A1"), dict(w=2, call=2, ret=5, req=b, resp="OK B1")]
    H["h3_stale_conflict"] = [dict(w=1, call=1, ret=2, req=a, resp="OK A1"), dict(w=1, call=3, ret=4, req="CANCEL A1 at=05:00:00", resp="CANCELLED A1"),
                              dict(w=2, call=5, ret=6, req=b, resp="CONFLICT B1 A1")]
    H["h4_cancel_race_ok"] = [dict(w=1, call=1, ret=2, req=a, resp="OK A1"), dict(w=1, call=3, ret=8, req="CANCEL A1 at=05:00:00", resp="CANCELLED A1"),
                              dict(w=2, call=4, ret=6, req=b, resp="CONFLICT B1 A1"), dict(w=3, call=5, ret=9, req=R("D1", 20, 25200), resp="OK D1")]
    H["h5_lost_cancel"] = [dict(w=1, call=1, ret=2, req=a, resp="OK A1"), dict(w=2, call=3, ret=4, req="CANCEL A1 at=05:00:00", resp="UNKNOWN A1")]
    seq = []
    step = 1
    for k in range(5):
        x = k * 4000
        seq.append(dict(w=k % 3, call=step, ret=step + 3, req=R(f"S{k}", x, 25200), resp=f"OK S{k}"))
        seq.append(dict(w=(k + 1) % 3, call=step + 1, ret=step + 4, req=R(f"T{k}", x + 5, 25200), resp=f"CONFLICT T{k} S{k}"))
        step += 5
    H["h6_many_ok"] = seq
    TRUTH["histories"] = {}
    for k, h in H.items():
        put(f"histories/{k}.jsonl", "".join(json.dumps(x) + "\n" for x in h), CI)
        TRUTH["histories"][k] = "LINEARIZABLE" if lin_check(h) is not None else "NOT LINEARIZABLE"

    # ---------------- s4: last Saturday of March with terrain, zones, Umuganda, medical
    rng4 = random.Random(2803)
    reqs4 = day(rng4, 160, sec("06:00:00"), sec("17:00:00"), "S", planner=Engine(stage=4, zones=ZONES, date="2026-03-28"))
    planted = []

    def lift(route, k, agl):
        x, y, _, t = route[k]
        return route[:k] + [(x, y, int(round(ground(x, y) + agl)), t)] + route[k + 1:]

    def P(n, op, prio, at, route):
        planted.append(dict(kind="RESERVE", id=f"P{n:05d}", op=op, prio=prio, at=sec(at), route=route))
    r = safe_flight(rng4, DEPOTS["DEP-NYABUGOGO"], CLINICS["HC-KACYIRU"], sec("12:00:00"))
    P(1, "IMENA", "ROUTINE", "11:30:00", lift(r, 1, 140))                          # CEILING leg=1
    r = safe_flight(rng4, DEPOTS["DEP-MASAKA"], CLINICS["HC-KABUGA"], sec("12:10:00"))
    terr = Engine(stage=4, zones={}, date="2026-01-01")
    while True:                                                                     # straight over the airport
        rr = flight(rng4, DEPOTS["DEP-MASAKA"], (7600, 2500), sec("12:10:00"))
        if terr.rules(rr, "MEDICAL") is None:
            break
    P(2, "KAGERA", "ROUTINE", "11:40:00", rr)                                       # NOFLY NFZ-KGL
    r = safe_flight(rng4, DEPOTS["DEP-MASAKA"], CLINICS["HC-GIKONDO"], sec("12:20:00"))
    P(3, "INYANGE", "ROUTINE", "11:50:00", lift(r, 2, 22))                          # FLOOR leg=2
    r = safe_flight(rng4, DEPOTS["DEP-NYABUGOGO"], CLINICS["HC-GISOZI"], sec("09:00:00"))
    P(4, "IMENA", "ROUTINE", "06:00:00", r)                                         # UMUGANDA
    P(5, "IMENA", "MEDICAL", "06:01:00", [(x, y, z, t + 600) for x, y, z, t in r])  # medical flies
    r = safe_flight(rng4, DEPOTS["DEP-MASAKA"], CLINICS["HC-BUSANZA"], sec("13:00:00"))
    P(6, "KAGERA", "ROUTINE", "11:00:00", r)
    P(7, "INYANGE", "MEDICAL", "12:30:00", [(x + 5, y, z, t) for x, y, z, t in r])  # bumps P00006 (not started)
    r2 = safe_flight(rng4, DEPOTS["DEP-GIKONDO"], CLINICS["HC-REMERA"], sec("12:40:00"))
    P(8, "KAGERA", "ROUTINE", "12:00:00", r2)
    P(9, "IMENA", "MEDICAL", "12:45:00", [(x + 5, y, z, t) for x, y, z, t in r2])   # P00008 already flying: conflict
    via = [(1200, 2400), (1800, 3250), (3300, 4900)]
    t, rr = sec("14:00:00"), []
    for k, (x, y) in enumerate(via):
        if k:
            t += round(math.dist(via[k - 1], (x, y)) / 15)
        rr.append((x, y, int(round(ground(x, y) + 72)), t))
    P(10, "IMENA", "MEDICAL", "13:30:00", rr)                                      # NOFLY NFZ-PARL
    reqs4 = sorted(reqs4 + planted, key=lambda r: (r["at"], r["id"]))
    put("requests/umuganda_2026-03-28.txt", file_text("2026-03-28", reqs4, "last Saturday of March"))
    e4 = Engine(stage=4, zones=ZONES, date="2026-03-28")
    d4 = decisions_csv(reqs4, e4)
    put("decisions_umuganda.csv", d4, TR)
    rows4 = {r[0]: r[1:] for r in csv.reader(io.StringIO(d4))}
    TRUTH["s4"] = {k: rows4[k] for k in sorted(rows4) if k.startswith("P")}

    # ---------------- s5: a busy day (counted bound) ; s6 FIND ; s8 AMEND
    rng5 = random.Random(55)
    reqs5 = day(rng5, 6000, sec("05:30:00"), sec("20:30:00"), "B", planner=Engine(stage=4, zones=ZONES, date="2026-04-14"))
    put("requests/busy_2026-04-14.txt", file_text("2026-04-14", reqs5, "a Tuesday at full fleet (all depots, 3 operators)"))
    e5 = Engine(stage=4, zones=ZONES, date="2026-04-14")
    d5 = decisions_csv(reqs5, e5)
    put("decisions_busy.csv", d5, TR)
    v5 = e5.visits
    TRUTH["s5"] = dict(queries=len(v5), ref_visits_p50=sorted(v5)[len(v5) // 2], ref_visits_p99=p99(v5), ref_visits_max=max(v5),
                       bound_p99=500, linear_p99_estimate=p99_linear(reqs5),
                       counts=_counts(d5))
    finds = []
    frng = random.Random(66)
    for k in range(12):
        while True:
            a_, b_ = DEPOTS[frng.choice(sorted(DEPOTS))], CLINICS[frng.choice(sorted(CLINICS))]
            try:
                rt = safe_flight(frng, a_, b_, 0)
                break
            except RuntimeError:
                continue
        shape = [(x, y, z, t) for x, y, z, t in rt]
        finds.append(dict(kind="FIND", id=f"F{k + 1:02d}", op="IMENA", prio="MEDICAL" if k % 4 == 0 else "ROUTINE",
                          after=sec("08:00:00") + frng.randint(0, 36) * 600, shape=shape))
    fr = reqs5 + finds
    put("requests/finds_2026-04-14.txt", "# the dispatch desk's questions at the end of the day\n" + "".join(req_line(r) + "\n" for r in finds))
    e6 = Engine(stage=4, zones=ZONES, date="2026-04-14")
    for r in reqs5:
        e6.apply(r)
    TRUTH["s6"] = {r["id"]: list(e6.apply(r)) for r in finds}
    amends = []
    arng = random.Random(88)
    surv = Engine(stage=4, zones=ZONES, date="2026-04-14")
    for r in reqs5:
        surv.apply(r)
    acc = [r for r in reqs5 if r["id"] in surv.res]
    for k, r in enumerate(arng.sample(acc, 20)):
        amends.append(dict(kind="AMEND", id=r["id"], at=r["route"][-1][3] - 60, extend=arng.choice([30, 60, 120, 240, 600])))
    amends.append(dict(kind="AMEND", id="B99999", at=sec("12:00:00"), extend=60))
    put("requests/wind_amends_2026-04-14.txt", "# wind delays reported by the pilots on 14 April\n" + "".join(req_line(r) + "\n" for r in amends))
    e8 = Engine(stage=8, zones=ZONES, date="2026-04-14")
    for r in reqs5:
        e8.apply(r)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "decision", "detail"])
    for r in amends:
        w.writerow([r["id"], *e8.apply(r)])
    put("decisions_amends.csv", buf.getvalue(), TR)
    put("decisions_busy_amends.csv", d5 + buf.getvalue().split("\n", 1)[1], TR)
    TRUTH["s8"] = _counts(buf.getvalue())

    # ---------------- s9: v2 transcripts and more v1 from the old consoles
    e9 = Engine(stage=4, zones=ZONES, date="2026-04-14")
    sub9 = reqs5[:40]
    fr1, rs1 = b"", []
    for r in sub9[:20]:
        fr1 += v1_frame(req_line(r))
        rs1.append(v1_response(r, *e9.apply(r)))
    put("transcripts/v1_depot_console.bin", fr1, CI)
    put("v1_depot_console.txt", "\n".join(rs1) + "\n", TR)
    e9b = Engine(stage=4, zones=ZONES, date="2026-04-14")
    fr2, rs2 = b"", []
    for k, r in enumerate(sub9[:20]):
        fr2 += v2_frame(1000 + k, req_line(r))
        rs2.append(f"{1000 + k} " + v1_response(r, *e9b.apply(r)))
    # batch: three requests, the second conflicts with sub9[0] (already accepted?) -> all-or-nothing
    acc9 = [r for r in sub9[:20] if rows_of(d5).get(r["id"]) == "ACCEPT"]
    tgt = acc9[0]
    vr = random.Random(99)
    batch = [dict(kind="RESERVE", id="V00001", op="KAGERA", prio="ROUTINE", at=sec("05:00:00"),
                  route=safe_flight(vr, DEPOTS["DEP-KAGUGU"], CLINICS["HC-GISOZI"], sec("21:10:00"))),
             dict(kind="RESERVE", id="V00002", op="KAGERA", prio="ROUTINE", at=sec("05:00:00"),
                  route=[(x + 5, y, z, t) for x, y, z, t in tgt["route"]]),
             dict(kind="RESERVE", id="V00003", op="KAGERA", prio="ROUTINE", at=sec("05:00:00"),
                  route=safe_flight(vr, DEPOTS["DEP-GIKONDO"], CLINICS["HC-KAGARAMA"], sec("21:20:00")))]
    trial = Engine(stage=4, zones=ZONES, date="2026-04-14")
    for r in sub9[:20]:
        trial.apply(r)
    res = [trial.apply(r) for r in batch]
    assert res[1][0] == "REJECT" and res[0][0] == "ACCEPT" and res[2][0] == "ACCEPT", res
    for k, r in enumerate(batch):
        fr2 += v2_frame(2000 + k, req_line(r), flags=1 if k < 2 else 0)
    rs2 += [f"2000 ABORTED V00001", f"2001 " + v1_response(batch[1], *res[1]), f"2002 ABORTED V00003"]
    fr2 += v2_frame(3000, req_line(batch[0]))
    rs2.append("3000 " + v1_response(batch[0], "ACCEPT", ""))
    put("transcripts/v2_partner.bin", fr2, CI)
    put("v2_partner.txt", "\n".join(sorted(rs2, key=lambda s: int(s.split()[0]))) + "\n", TR)
    TRUTH["s9"] = dict(batch_rejected=v1_response(batch[1], *res[1]))

    # ---------------- s10: authority blocks replace Umuganda
    blk = [dict(kind="BLOCK", id="CAA-0412", box=(-12000, 14000, -9000, 9000, 0, 9000, sec("07:00:00"), sec("09:30:00")), exempt="MEDICAL"),
           dict(kind="BLOCK", id="CAA-0419", box=(5800, 9600, -1500, 1500, 0, 9000, sec("00:00:00"), sec("23:59:59")))]
    lines10 = [blk[0], blk[1]] + reqs4
    put("airspace/caa_closures_2026-03-28.txt", "# civil aviation authority closures loaded by the ops desk for 28 March (BLOCK lines)\n" +
        "".join(req_line(b) + "\n" for b in blk))
    e10 = Engine(stage=10, zones=ZONES, date="2026-03-28")
    d10 = decisions_csv(lines10, e10)
    put("decisions_umuganda_blocks.csv", d10, TR)
    e10b = Engine(stage=10, zones=ZONES, date="2026-03-28")
    d10b = decisions_csv(reqs4, e10b)
    put("decisions_umuganda_noblocks.csv", d10b, TR)
    r10 = {r[0]: r[1:] for r in csv.reader(io.StringIO(d10))}
    r10b = {r[0]: r[1:] for r in csv.reader(io.StringIO(d10b))}
    TRUTH["s10"] = dict(with_blocks={k: r10[k] for k in ("P00004", "P00005")}, without_blocks={k: r10b[k] for k in ("P00004", "P00005")})

    with open(os.path.join(TR, "skylane.json"), "w") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True)
        f.write("\n")
    places = national_places(random.Random(7777))     # committed fixture for s7, also written without --big
    put("places/national_clinics_2026.csv", "name,x_m,y_m\n" + "".join(f"{k},{v[0]},{v[1]}\n" for k, v in places.items()))
    if big:
        build_big()


def rows_of(text):
    return {r[0]: r[1] for r in csv.reader(io.StringIO(text))}


def _counts(text):
    c = {}
    for r in list(csv.reader(io.StringIO(text)))[1:]:
        c[r[1]] = c.get(r[1], 0) + 1
    return c


def p99_linear(reqs):
    """visits a linear scan would make: the number of accepted reservations at each query (upper estimate)"""
    n, out = 0, []
    for r in reqs:
        out.append(n)
        n += 1
    return p99(out)


# ------------------------------------------------------------------------------------------------ --big (s7)
NATIONAL_DEPOTS = {**DEPOTS, "DEP-MUHANGA": (-28000, -9000), "DEP-RWAMAGANA": (27000, -6000), "DEP-BYUMBA": (4000, 29000),
                   "DEP-NYAMATA": (3000, -27000)}


def national_places(rng):
    pl = dict(CLINICS)
    for k in range(60):
        pl[f"HC-R{k + 1:02d}"] = (rng.randint(-30000, 30000), rng.randint(-30000, 30000))
    return pl


def _depot_day(i):
    if not DEM:                 # worker processes do not inherit main()'s terrain grid
        build_dem()
    places = national_places(random.Random(7777))
    d_name, d = sorted(NATIONAL_DEPOTS.items())[i]
    near = {k: v for k, v in places.items() if math.dist(v, d) < 22000}
    out = day(random.Random(777700 + i), 4000, sec("05:30:00"), sec("20:30:00"), f"N{i}", places=near, depots={d_name: d},
              planner=Engine(stage=4, zones=ZONES, date="2026-06-02"))
    print(f"depot {d_name}: {len(out)} requests", flush=True)
    return out


def build_big():
    import multiprocessing
    rng = random.Random(7777)
    places = national_places(rng)
    put("places/national_clinics_2026.csv", "name,x_m,y_m\n" + "".join(f"{k},{v[0]},{v[1]}\n" for k, v in places.items()))
    reqs = []
    with multiprocessing.Pool(min(len(NATIONAL_DEPOTS), os.cpu_count() or 1)) as pool:
        for part in pool.map(_depot_day, range(len(NATIONAL_DEPOTS))):
            reqs += part
    reqs.sort(key=lambda r: (r["at"], r["id"]))
    put("requests/big/national_2026-06-02.txt", file_text("2026-06-02", reqs, "national network, all depots"))
    print("national requests written", flush=True)
    e = Engine(stage=4, zones=ZONES, date="2026-06-02")
    d = decisions_csv(reqs, e)
    print("national decisions done", flush=True)
    rows = rows_of(d)
    spot = sorted(rng.sample(sorted(rows)[1:], 12))
    big = dict(requests=len(reqs), counts=_counts(d), ref_visits_p99=p99(e.visits), ref_visits_max=max(e.visits),
               bound_p99=800, spot={k: rows[k] for k in spot})
    put("national_counts.json", json.dumps(big, indent=1, sort_keys=True) + "\n", TR)


if __name__ == "__main__":
    main(big="--big" in sys.argv)
