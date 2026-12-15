#!/usr/bin/env python3
"""doorflow asset generator (seeded, stdlib only). Run from the assets folder: python3 -I gen/make_all.py
Writes Joris's venue/ folder (layout YAML v1/v2, his MODEL.md rules, arrival counts, door survey, closing
occupancy, step-free scenario, the architect's DXF, last show's counter export, two ticket schedules, the fire
officer's questions) and truth/ from a reference implementation of MODEL.md."""
import heapq, json, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "venue")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 1910


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


ROOMS = [("street", 0, "outside"), ("hallway", 48, "the narrow entrance hallway, 2.4 x 20 m"), ("foyer", 160, ""),
         ("hall_a", 620, "Grote zaal"), ("hall_b", 280, "Kleine zaal"), ("cafe", 140, ""), ("mezzanine", 210, "first floor"),
         ("projection_room", 22, "")]
DOORS = [  # id, a, b, width, walk_m, flags
    ("D1", "street", "hallway", 1.8, 20, {"entrance": True, "steps": True}),
    ("D2", "hallway", "foyer", 1.0, 8, {"ticket_check": True}),
    ("D3", "foyer", "hall_a", 2.4, 15, {}),
    ("D4", "foyer", "cafe", 1.6, 10, {}),
    ("D5", "hall_a", "hall_b", 1.8, 18, {}),
    ("D6", "cafe", "hall_b", 1.2, 12, {}),
    ("S1", "foyer", "mezzanine", 1.4, 14, {"stairs": True}),
    ("L1", "foyer", "mezzanine", 0.0, 6, {"lift": True}),
    ("E2", "street", "foyer", 1.2, 6, {"entrance": True, "step_free_only": True})]
V2_DOORS = [("X1", "hall_b", "garden", 1.6, 10, {"exit": True}), ("G1", "garden", "street", 2.0, 25, {"exit": True})]
WALK = 1.2
FLOW = 1.3
LIFT_CAP, LIFT_CYCLE, LIFT_RIDE = 8, 90, 30


def layout_yaml(doors, rooms, version, note):
    out = ["# %s" % note, "venue: gallery (Rotterdam), ground floor + mezzanine", "version: %d" % version, "rooms:"]
    for r, a, c in rooms:
        out.append("  - id: %s" % r + ("\n    outside: true" if a == 0 and r in ("street", "garden") else "\n    area_m2: %g" % a) +
                   ("\n    note: \"%s\"" % c if c else ""))
    out.append("doors:")
    for d, a, b, wd, wm, fl in doors:
        s = "  - id: %s\n    between: [%s, %s]\n" % (d, a, b)
        if fl.get("lift"):
            s += "    lift: {capacity: %d, cycle_s: %d, ride_s: %d}\n" % (LIFT_CAP, LIFT_CYCLE, LIFT_RIDE)
        else:
            s += "    width_m: %g\n" % wd
        s += "    walk_m: %g\n" % wm
        for k, v in fl.items():
            if k != "lift":
                s += "    %s: %s\n" % (k, "true" if v else "false")
        out.append(s.rstrip("\n"))
    return "\n".join(out) + "\n"


def graph(doors, step_free=False, widths=None):
    g = {}
    for d, a, b, wd, wm, fl in doors:
        if step_free and (fl.get("stairs") or fl.get("steps")):
            continue
        if not step_free and (fl.get("lift") or fl.get("step_free_only")):
            continue
        g.setdefault(a, []).append((b, d, wm)); g.setdefault(b, []).append((a, d, wm))
    return g


def route(g, src, dst):
    pq = [(0, [], src)]
    seen = set()
    while pq:
        c, path, n = heapq.heappop(pq)
        if n == dst:
            return path
        if n in seen:
            continue
        seen.add(n)
        for m, d, wm in sorted(g.get(n, []), key=lambda x: x[1]):
            if m not in seen:
                heapq.heappush(pq, (c + wm, path + [(d, m)], m))
    return None


def simulate(doors, people, widths=None, capacity=True, horizon=4 * 3600):
    """people: list of (pid, start_s, start_room, dest, step_free). Returns per-person records + door/room series."""
    D = {d[0]: d for d in doors}
    wid = {d[0]: (widths or {}).get(d[0], d[3]) for d in doors}
    gs, ga = graph(doors), graph(doors, step_free=True)
    queue = {d: [] for d in D}
    walking = []  # (t_end, seq, pid)
    st = {}
    seq = 0
    pend = sorted(people, key=lambda p: (p[1], p[0]))
    pi = 0
    out_series = {"queue": {d: {} for d in D}, "room": {}}
    maxq = {d: (0, None) for d in D}
    t = 0
    done = 0
    for pid, s0, room, dest, sf in people:
        st[pid] = {"route": route(ga if sf else gs, room, dest), "i": 0, "room": room, "wait": 0, "arr": None, "start": s0, "q_since": None}
    last_t = 0
    while t < horizon and done < len(people):
        # 1. arrivals / starters join their first door queue
        while pi < len(pend) and pend[pi][1] == t:
            pid = pend[pi][0]
            r = st[pid]["route"]
            if not r:
                st[pid]["arr"] = t; done += 1
            else:
                queue[r[0][0]].append(pid); st[pid]["q_since"] = t
            pi += 1
        # 2. walkers ending now
        ends = []
        while walking and walking[0][0] == t:
            ends.append(heapq.heappop(walking))
        for _, _, pid in sorted(ends, key=lambda x: (x[1], x[2])):
            p = st[pid]
            if p["i"] >= len(p["route"]):
                p["arr"] = t; done += 1
            else:
                queue[p["route"][p["i"]][0]].append(pid); p["q_since"] = t
        # 3. doors pass people
        for d in sorted(D):
            fl = D[d][5]
            q = queue[d]
            if not q:
                continue
            if fl.get("lift"):
                n = LIFT_CAP if t % LIFT_CYCLE == 0 else 0
                walk = LIFT_RIDE
            else:
                r = FLOW * wid[d]
                n = (math.floor(r * (t + 1) + 1e-9) - math.floor(r * t + 1e-9)) if capacity else len(q)
                walk = math.ceil(D[d][4] / WALK)
            for pid in q[:n]:
                p = st[pid]
                p["wait"] += t - p["q_since"]
                p["room"] = p["route"][p["i"]][1]
                p["i"] += 1
                seq += 1
                heapq.heappush(walking, (t + walk, seq, pid))
            queue[d] = q[n:]
        for d in D:
            if len(queue[d]) > maxq[d][0]:
                maxq[d] = (len(queue[d]), t)
            if t % 60 == 59:
                out_series["queue"][d][t // 60] = len(queue[d])
        if t % 60 == 59:
            occ = {}
            for pid, p in st.items():
                if p["start"] <= t and p["arr"] is None or (p["arr"] is not None and p["arr"] > t and p["start"] <= t):
                    occ[p["room"]] = occ.get(p["room"], 0) + 1
                elif p["arr"] is not None and p["arr"] <= t:
                    occ[p["room"]] = occ.get(p["room"], 0) + 1
            out_series["room"][t // 60] = occ
        last_t = t
        t += 1
    return st, out_series, maxq


def expand_minutes(rows, t0_min):
    """rows: list of (minute_index_from_t0, count, extra) -> arrivals spread evenly within each minute"""
    out = []
    for m, n in rows:
        for k in range(n):
            out.append(m * 60 + (k * 60) // n)
    return out


def assign(n, cycle):
    seq = [d for d, c in cycle for _ in range(c)]
    return [seq[k % len(seq)] for k in range(n)]


def stats(st, pids):
    ws = sorted(st[p]["wait"] for p in pids)
    n = len(ws)
    return {"mean_wait_s": round(sum(ws) / n, 3), "max_wait_s": ws[-1], "p95_wait_s": ws[min(n - 1, math.ceil(0.95 * n) - 1)]}


def main():
    rng = random.Random(SEED)
    truth = {}
    w(os.path.join(S, "MODEL.md"), """\
# How I want the flow worked out (Joris, so the numbers are checkable)

- Time runs in whole seconds from the start time of the run (t = 0).
- Routes: shortest by the doors' walk_m (sum along the route), ties by door id. Normal visitors never use the lift or a
  step_free_only door; step-free visitors never use stairs or a door with steps.
- Every door passes people first come, first served. A door of width w (metres) has a flow of 1.3 x w people per
  second; in second t it lets through at most floor(1.3 w (t+1)) - floor(1.3 w t) people. Unused capacity is lost.
- After passing a door a person walks ceil(walk_m / 1.2) seconds, then queues at the next door or has arrived.
- Lift: takes up to 8 waiting people when t is a multiple of 90 s and arrives 30 s later.
- Within a second: first the people who arrive at the building, then the ones who finish walking (in the order they
  started walking), then every door in id order passes its people.
- A person is in the room they last entered (queuing at that room's door counts as in that room).
- Arrival counts per minute are spread evenly over the minute: person k of n arrives k*60/n seconds in (rounded down).
- Destinations go round in the order given (e.g. 12 to hall_a, 5 to cafe, 3 to mezzanine, then again).
- The hallway holds at most 2 people per m2 waiting; when more people queue at D2 than that, the queue is out on the street.
""")
    rooms1 = ROOMS
    w(os.path.join(S, "gallery.yaml"), layout_yaml(DOORS, rooms1, 1, "gallery layout as I measured it (Joris, Oct 2025); walk_m = walking distance to the next room"))
    # s1 truth: reachability + capacities
    reach = set(["street"])
    g = graph(DOORS)
    g2 = graph(DOORS, step_free=True)
    stack = ["street"]
    while stack:
        n = stack.pop()
        for m, d, wm in g.get(n, []) + g2.get(n, []):
            if m not in reach:
                reach.add(m); stack.append(m)
    truth["s1"] = {"unreachable": sorted(r for r, *_ in ROOMS if r not in reach),
                   "capacity_per_min": {d: round(FLOW * wd * 60, 2) for d, a, b, wd, wm, fl in DOORS if not fl.get("lift")},
                   "total_area_m2": sum(a for r, a, c in ROOMS if r != "street")}
    # s2: 150 people 19:00-19:05 to hall_a, no capacity limit
    g150 = [(m, 30) for m in range(5)]
    w(os.path.join(S, "arrivals", "group_150.csv"), "minute,people\n" + "".join("19:%02d,%d\n" % (m, n) for m, n in g150))
    times = expand_minutes(g150, 0)
    people = [(k, t, "street", "hall_a", False) for k, t in enumerate(times)]
    st, ser, mq = simulate(DOORS, people, capacity=False)
    truth["s2"] = {"hall_a_by_minute": {str(m): ser["room"].get(m, {}).get("hall_a", 0) for m in range(5)},
                   "last_arrival_hall_a": max(p["arr"] for p in st.values()), "walk_s": 17 + 7 + 13}
    # s3: opening night arrivals + door survey + scenario
    curve = []
    for m in range(-30, 90):
        base = 1 + 94 * math.exp(-((m - 6) / 7.0) ** 2) + 6 * math.exp(-((m - 45) / 12) ** 2)
        curve.append((m, max(0, int(round(base + rng.gauss(0, 2.5))))))
    tot = sum(n for m, n in curve)
    w(os.path.join(S, "arrivals", "opening_2025-11-14_street_counter.csv"),
      "# people counter above the street door (Xovis export, per minute, 'in' only)\nminute,people\n" +
      "".join("%s,%d\n" % ("%02d:%02d" % divmod(19 * 60 + m, 60), n) for m, n in curve))
    w(os.path.join(S, "door_survey_2025-11.csv"), "door,clear_width_m,measured_by,note\nD1,1.80,JdB,\nD2,0.90,JdB,ticket desk narrows it to 0.90 (layout says 1.0)\n"
      "D3,2.40,JdB,\nD4,1.60,JdB,\nD5,1.75,JdB,one leaf blocked by a plinth\nD6,1.20,JdB,\nS1,1.40,JdB,stair width between handrails\nE2,1.20,JdB,\n")
    widths = {"D1": 1.8, "D2": 0.9, "D3": 2.4, "D4": 1.6, "D5": 1.75, "D6": 1.2, "S1": 1.4, "E2": 1.2}
    w(os.path.join(S, "scenarios", "opening.yaml"), """\
# opening night 14 Nov 2025: arrivals from the street counter, destinations round robin
start: "18:30"
arrivals: ../arrivals/opening_2025-11-14_street_counter.csv
destinations: [[hall_a, 12], [cafe, 5], [mezzanine, 3]]
step_free_every: 0
""")
    times = expand_minutes([(m + 30, n) for m, n in curve], 0)
    dests = assign(len(times), [("hall_a", 12), ("cafe", 5), ("mezzanine", 3)])
    people = [(k, t, "street", dests[k], False) for k, t in enumerate(times)]
    st, ser, mq = simulate(DOORS, people, widths=widths)
    s3 = stats(st, list(st))
    s3.update({"people": len(people), "max_queue_D2": mq["D2"][0], "max_queue_D2_at": "%02d:%02d" % divmod(18 * 60 + 30 + mq["D2"][1] // 60, 60),
               "queue_D2_1910": ser["queue"]["D2"].get(40 - 1 + 1, 0)})
    # spill: queue at D2 > 96
    sp = first_spill(DOORS, people, widths)
    s3["spill"] = "none" if sp is None else "%02d:%02d:%02d" % (18 + (30 * 60 + sp) // 3600, ((30 * 60 + sp) % 3600) // 60, sp % 60)
    truth["s3"] = s3
    st_nos, _, mq_nos = simulate(DOORS, people)  # layout width 1.0 (no survey)
    truth["s3"]["max_queue_D2_layout_width"] = mq_nos["D2"][0]
    truth["s3"]["mean_wait_layout_width"] = stats(st_nos, list(st_nos))["mean_wait_s"]
    # s4 closing: v2 layout with exit doors
    rooms2 = ROOMS + [("garden", 0, "terrace, outside")]
    w(os.path.join(S, "gallery_v2.yaml"), layout_yaml(DOORS + V2_DOORS, rooms2, 2, "v2: side door from the small hall to the garden opened as an exit, garden gate to the street"))
    w(os.path.join(S, "scenarios", "closing_occupancy.csv"), "room,people\nhall_a,380\nhall_b,120\ncafe,160\nmezzanine,90\nfoyer,40\n")
    occ = [("hall_a", 380), ("hall_b", 120), ("cafe", 160), ("mezzanine", 90), ("foyer", 40)]
    truth["s4"] = {}
    for name, doors in (("v1", DOORS), ("v2", DOORS + V2_DOORS)):
        people = []
        k = 0
        for room, n in occ:
            for _ in range(n):
                people.append((k, 0, room, "street", False)); k += 1
        st, ser, mq = simulate(doors, people, widths=widths)
        used = {}
        for p in st.values():
            last = p["route"][-1][0] if p["route"] else None
            used[last] = used.get(last, 0) + 1
        g = graph(doors)
        truth["s4"][name] = {"clear_s": max(p["arr"] for p in st.values()), "via_exit": used,
                             "route_hall_b": [d for d, _ in route(g, "hall_b", "street")],
                             "route_hall_a": [d for d, _ in route(g, "hall_a", "street")],
                             "route_cafe": [d for d, _ in route(g, "cafe", "street")]}
    # s5 step-free
    w(os.path.join(S, "scenarios", "opening_step_free.yaml"), """\
# same opening night, every 40th visitor comes step-free (wheelchair, pram): side entrance E2, lift for the mezzanine
start: "18:30"
arrivals: ../arrivals/opening_2025-11-14_street_counter.csv
destinations: [[hall_a, 12], [cafe, 5], [mezzanine, 3]]
step_free_every: 37      # visitors number 37, 74, 111, ... (counting from 1)
""")
    people = [(k, t, "street", dests[k], (k + 1) % 37 == 0) for k, t in enumerate(times)]
    st, ser, mq = simulate(DOORS, people, widths=widths)
    sf = [p for p in st if (p + 1) % 37 == 0]
    sf_mez = [p for p in sf if dests[p] == "mezzanine"]
    truth["s5"] = {"step_free": len(sf), "step_free_mezzanine": len(sf_mez),
                   "stairs_or_steps_used": sum(1 for p in sf for d, _ in st[p]["route"] if d in ("S1", "D1")),
                   "first_mezzanine_step_free_pid": sf_mez[0] + 1,
                   "first_mezzanine_step_free_arrival": "%02d:%02d:%02d" % (18 + (30 * 60 + st[sf_mez[0]]["arr"]) // 3600, ((30 * 60 + st[sf_mez[0]]["arr"]) % 3600) // 60, (30 * 60 + st[sf_mez[0]]["arr"]) % 60),
                   "first_mezzanine_step_free_route": [d for d, _ in st[sf_mez[0]]["route"]],
                   "step_free_mean_wait_s": stats(st, sf)["mean_wait_s"]}
    # s6 DXF
    polys = {"hallway": [(0, 0), (20000, 0), (20000, 2400), (0, 2400)],
             "foyer": [(20000, -4000), (32000, -4000), (32000, 9500), (21500, 9500), (21500, 6000), (20000, 6000)],
             "hall_a": [(32000, -9000), (56000, -9000), (56000, 17000), (32000, 17000)],
             "hall_b": [(56000, -2000), (73000, -2000), (73000, 14500), (56000, 14500)],
             "cafe": [(20000, 9500), (32000, 9500), (32000, 21200), (20000, 21200)],
             "mezzanine": [(20000, -4000), (40000, -4000), (40000, 6500), (20000, 6500)],
             "projection_room": [(0, 2400), (5000, 2400), (5000, 6800), (0, 6800)]}
    cols = [[(40000 + i * 8000 - 300, 4000 - 300), (40000 + i * 8000 + 300, 4000 - 300), (40000 + i * 8000 + 300, 4000 + 300), (40000 + i * 8000 - 300, 4000 + 300)] for i in range(2)]
    def area(p):
        return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2 / 1e6
    dxf = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1015", "9", "$INSUNITS", "70", "4", "0", "ENDSEC",
           "0", "SECTION", "2", "ENTITIES"]
    h = 0x100
    def lw(layer, pts):
        nonlocal h
        h += 1
        e = ["0", "LWPOLYLINE", "5", "%X" % h, "100", "AcDbEntity", "8", layer, "100", "AcDbPolyline", "90", str(len(pts)), "70", "1"]
        for x, y in pts:
            e += ["10", "%.1f" % x, "20", "%.1f" % y]
        return e
    for r, p in polys.items():
        layer = "A-AREA-MEZZ" if r == "mezzanine" else "A-AREA"
        dxf += lw(layer, p)
        cx, cy = sum(x for x, _ in p) / len(p), sum(y for _, y in p) / len(p)
        h += 1
        dxf += ["0", "TEXT", "5", "%X" % h, "100", "AcDbEntity", "8", layer + "-IDEN", "100", "AcDbText", "10", "%.1f" % cx, "20", "%.1f" % cy, "40", "500.0", "1", r]
    for c in cols:
        dxf += lw("S-COLS", c)
    dxf += lw("A-WALL", [(0, 0), (73000, 0)])
    dxf += ["0", "ENDSEC", "0", "EOF"]
    w(os.path.join(S, "plans", "gallery_plan_2025.dxf"), "\n".join(dxf) + "\n")
    truth["s6"] = {r: round(area(p) - (sum(area(c) for c in cols) if r == "hall_a" else 0), 3) for r, p in polys.items()}
    truth["s6"]["hall_a_gross"] = round(area(polys["hall_a"]), 3)
    # s7 counter export from the last show: two ticket lanes saturated
    true_a, true_b = 1.12, -2.6
    rows = ["minute,door,width_m,passed,backlog"]
    X, Y = [], []
    for m in range(40):
        for d, wd in (("D2", 0.9), ("E2", 1.2)):
            sat = 5 <= m < 31
            exp = 60 * true_a * wd + true_b if sat else rng.uniform(8, 30)
            c = int(round(exp + (rng.gauss(0, 2.2) if sat else 0)))
            back = rng.randrange(6, 60) if sat else 0
            rows.append("%s,%s,%.2f,%d,%d" % ("%02d:%02d" % divmod(18 * 60 + 50 + m, 60), d, wd, c, back))
            if back > 0:
                X.append(60 * wd); Y.append(c)
    w(os.path.join(S, "calibration", "opening_2025-09-12_ticket_lanes.csv"), "\n".join(rows) + "\n")
    n = len(X); mx = sum(X) / n; my = sum(Y) / n
    a = sum((x - mx) * (y - my) for x, y in zip(X, Y)) / sum((x - mx) ** 2 for x in X)
    b = my - a * mx
    res = [y - (a * x + b) for x, y in zip(X, Y)]
    truth["s7"] = {"rate_per_m_s": round(a, 5), "intercept_per_min": round(b, 4), "n": n,
                   "rmse": round(math.sqrt(sum(r * r for r in res) / n), 4), "max_abs_residual": round(max(abs(r) for r in res), 4)}
    # s8 schedules
    allat = [(m, c) for m, c in [(-5, 60), (-4, 110), (-3, 150), (-2, 170), (-1, 170), (0, 160), (1, 130), (2, 100), (3, 70), (4, 40), (5, 25), (6, 15)]]
    stag = []
    for slot in range(6):
        for j in range(10):
            stag.append((slot * 20 - 5 + j, 20))
    w(os.path.join(S, "scenarios", "tickets_all_1900.csv"), "minute,people\n" + "".join("%s,%d\n" % ("%02d:%02d" % divmod(19 * 60 + m, 60), c) for m, c in allat))
    w(os.path.join(S, "scenarios", "tickets_staggered_20min.csv"), "minute,people\n" + "".join("%s,%d\n" % ("%02d:%02d" % divmod(19 * 60 + m, 60), c) for m, c in stag))
    truth["s8"] = {}
    for name, sch in (("all_1900", allat), ("staggered", stag)):
        t0 = min(m for m, _ in sch)
        times = expand_minutes([(m - t0, c) for m, c in sch], 0)
        dd = assign(len(times), [("hall_a", 12), ("cafe", 5), ("mezzanine", 3)])
        people = [(k, t, "street", dd[k], False) for k, t in enumerate(times)]
        st, ser, mq = simulate(DOORS, people, widths=widths)
        # spill: first second the D2 queue > 96 -> recompute with per-second tracking
        spill = first_spill(DOORS, people, widths)
        r = stats(st, list(st))
        r.update({"people": len(people), "max_queue_D2": mq["D2"][0],
                  "spill": "none" if spill is None else "%02d:%02d:%02d" % (19 + (t0 * 60 + spill) // 3600 if t0 >= 0 else 18 + (3600 + t0 * 60 + spill) // 3600,
                                                                          ((3600 + t0 * 60 + spill) % 3600) // 60, (t0 * 60 + spill) % 60)})
        truth["s8"][name] = r
    w(os.path.join(S, "brief", "fire_officer_questions.txt"), """\
Vragen brandweer (adviseur preventie) voor de opening van 6 maart 2026, per mail 2 dec 2025:
1. Hoe lang staat de rij bij de kaartcontrole maximaal, en komt die op straat?
2. Hoe lang duurt het voordat iedereen bij sluiting buiten is, met en zonder de tuindeur?
3. Hoe gaan rolstoelgebruikers naar de mezzanine?
4. Welke aannames zitten in de berekening (deurbreedtes, doorstroming per meter)?
Graag tekeningen erbij.
""")
    os.makedirs(T, exist_ok=True)
    json.dump(truth, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)
    json.dump(truth, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    w(os.path.join(CI, "gallery_bad_door.yaml"), layout_yaml(DOORS + [("D9", "cafe", "kitchen", 0.9, 5, {})], ROOMS, 1, "a door to a room that is not listed"))


def first_spill(doors, people, widths):
    """first second (from t = 0) at which more than 2 x 48 people queue at D2, or None"""
    return simulate_track(doors, people, widths)[0]


def simulate_track(doors, people, widths):
    # same as simulate, but returns the first second the D2 queue exceeds the hallway holding capacity
    D = {d[0]: d for d in doors}
    wid = {d[0]: (widths or {}).get(d[0], d[3]) for d in doors}
    gs, ga = graph(doors), graph(doors, step_free=True)
    queue = {d: [] for d in D}
    walking, st, seq = [], {}, 0
    pend = sorted(people, key=lambda p: (p[1], p[0]))
    pi, done, t = 0, 0, 0
    for pid, s0, room, dest, sf in people:
        st[pid] = {"route": route(ga if sf else gs, room, dest), "i": 0}
    while t < 4 * 3600 and done < len(people):
        while pi < len(pend) and pend[pi][1] == t:
            queue[st[pend[pi][0]]["route"][0][0]].append(pend[pi][0]); pi += 1
        ends = []
        while walking and walking[0][0] == t:
            ends.append(heapq.heappop(walking))
        for _, _, pid in sorted(ends, key=lambda x: (x[1], x[2])):
            p = st[pid]
            if p["i"] >= len(p["route"]):
                done += 1
            else:
                queue[p["route"][p["i"]][0]].append(pid)
        for d in sorted(D):
            q = queue[d]
            if not q:
                continue
            if D[d][5].get("lift"):
                n, walk = (LIFT_CAP if t % LIFT_CYCLE == 0 else 0), LIFT_RIDE
            else:
                r = FLOW * wid[d]
                n, walk = math.floor(r * (t + 1) + 1e-9) - math.floor(r * t + 1e-9), math.ceil(D[d][4] / WALK)
            for pid in q[:n]:
                st[pid]["i"] += 1; seq += 1
                heapq.heappush(walking, (t + walk, seq, pid))
            queue[d] = q[n:]
        if len(queue["D2"]) > 96:
            return t, None, None
        t += 1
    return None, None, None


if __name__ == "__main__":
    main()
