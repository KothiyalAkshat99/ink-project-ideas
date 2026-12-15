"""Store 112 sales-floor geometry (layouts A and B) and the reference geometry used for truth.

Own work, stdlib only. All plan coordinates are millimetres from the building's south-west inside corner (as in the
DXF); reference results are reported in metres. Every fixture is an axis-aligned rectangle, so the reference can use
exact rectangle arithmetic:
  * walkable area = floor polygon area - area of the union of obstacle rectangles (coordinate compression);
  * routes = shortest taut path in the plane with every obstacle grown by the clearance with SQUARE (mitred) corners
    (Minkowski sum with a square), i.e. a visibility graph over grown-rectangle corners + Dijkstra.
"""
import heapq
import math

FLOOR_A = [(0, 0), (36000, 0), (36000, 5500), (42000, 5500), (42000, 26000), (0, 26000)]
NOTCH = (36000, 0, 42000, 5500)          # cash office + customer toilets (outside the sales floor)

# gondola runs: west edge x, 1250 deep (double-sided), south 9000-15000, north 16800-22800
RUNS_A = [9000, 12250, 15300, 18150, 21200, 24250, 27500, 30250, 33900]
RUN_W = 1250
SEG_S = (9000, 15000)
SEG_N = (16800, 22800)
TILL_X = [14000, 16400, 18800, 21200, 23600, 26000]   # checkout counters 1000 x 4200
TILL_Y = (2500, 6700)


def _r(x0, y0, x1, y1):
    return (int(x0), int(y0), int(x1), int(y1))


def layout(variant):
    """Return dict: floor polygon, obstacles [{name, layer, rect, kind}], demo (switched-off layer) rects, labels."""
    runs = list(RUNS_A)
    if variant == "B":
        runs[6] -= 300           # run 7 moved 300 mm west: aisle 6 1700, aisle 7 1800 (column C-E12 pinch 1400)
    obs = []

    def add(name, layer, rect, kind, block=None):
        obs.append({"name": name, "layer": layer, "rect": _r(*rect), "kind": kind, "block": block})

    for i, x in enumerate(runs, 1):
        add(f"run{i}S", "A-FIXT-GOND", (x, SEG_S[0], x + RUN_W, SEG_S[1]), "run", "GOND_DS_1000")
        add(f"run{i}N", "A-FIXT-GOND", (x, SEG_N[0], x + RUN_W, SEG_N[1]), "run", "GOND_DS_1000")
    # perimeter wall bays (single-sided, 600 deep)
    add("wall_west", "A-FIXT-GOND", (0, 8000, 600, 18000), "wallbay")
    add("wall_east", "A-FIXT-GOND", (41400, 7000, 42000, 24500), "wallbay")
    # chilled multidecks on the back wall
    if variant == "A":
        add("chill_back", "A-FIXT-CHIL", (6000, 24700, 34000, 26000), "chill")
    else:
        add("chill_back", "A-FIXT-CHIL", (6000, 24700, 20000, 26000), "chill")
        add("ambient_back", "A-FIXT-GOND", (20000, 25400, 34000, 26000), "wallbay")
    # frozen island (chest freezers)
    add("frozen_island", "A-FIXT-FRZR", (37000, 9000, 39000, 21000), "freezer")
    # produce tables 1800 x 1200
    for j, y in enumerate((9000, 12000, 15000)):
        add(f"produce_{j * 2 + 1}", "A-FIXT-TABL", (2000, y, 3800, y + 1200), "table")
        add(f"produce_{j * 2 + 2}", "A-FIXT-TABL", (5100, y, 6900, y + 1200), "table")
    # bakery: service counter + bread island in front of it
    add("bakery_counter", "A-FIXT-CNTR", (2400, 20500, 6400, 21500), "counter")
    if variant == "A":
        add("bread_island", "A-FIXT-TABL", (2400, 18100, 6400, 19400), "table")
    else:
        add("bread_island", "A-FIXT-TABL", (2400, 17800, 6400, 19100), "table")
    # structural columns 400 x 400
    cols = {"C-B4": (10500, 4000), "C-F4": (31500, 4000), "C-D17": (21000, 17000), "C-E12": (30050, 12000),
            "C-B24": (10500, 24100), "C-D24": (21000, 24100), "C-F24": (31500, 24100)}
    # C-D17 sits against run 5's west face (aisle 4 north), C-E12 against run 8's west face (aisle 7 south)
    for name, (cx, cy) in cols.items():
        add(name, "S-COLS", (cx - 200, cy - 200, cx + 200, cy + 200), "column", "COL_400")
    # promo units (FSDU)
    add("fsdu_a3", "A-FIXT-FSDU", (runs[2] + RUN_W, 12000, runs[2] + RUN_W + 350, 12600), "fsdu")
    # checkouts
    if variant == "A":
        for k, x in enumerate(TILL_X, 1):
            add(f"till{k}", "A-FIXT-CHKT", (x, TILL_Y[0], x + 1000, TILL_Y[1]), "till", "CHKT_4200")
        add("lane_rail_6", "A-FIXT-CHKT", (28400, TILL_Y[0], 28500, TILL_Y[1]), "rail")
    else:
        for k, x in enumerate(TILL_X[:4], 1):
            add(f"till{k}", "A-FIXT-CHKT", (x, TILL_Y[0], x + 1000, TILL_Y[1]), "till", "CHKT_4200")
        # self-checkout bank: two rows of three units (900 deep x 700 wide), single queue in the middle
        for r, x in enumerate((23600, 27600)):
            for u, y in enumerate((2700, 3900, 5100)):
                add(f"sco{r * 3 + u + 1}", "A-FIXT-SCO", (x, y, x + 900, y + 700), "sco", "SCO_UNIT")
    demo = [{"name": "old_run_front", "rect": _r(5000, 6000, 10000, 7250)},
            {"name": "old_run_a2", "rect": _r(13500, 19000, 15300, 20250)}]
    labels = []
    for k in range(1, 9):
        x0 = runs[k - 1] + RUN_W
        x1 = runs[k]
        labels.append({"text": f"AISLE {k}", "x": (x0 + x1) / 2, "y": 10500, "aisle": k, "x0": x0, "x1": x1})
    return {"variant": variant, "floor": list(FLOOR_A), "obstacles": obs, "demo": demo, "labels": labels,
            "runs": runs}


# ----------------------------------------------------------------------------------------- areas
def poly_area(pts):
    s = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        s += x0 * y1 - x1 * y0
    return abs(s) / 2


def union_area(rects):
    xs = sorted({r[0] for r in rects} | {r[2] for r in rects})
    ys = sorted({r[1] for r in rects} | {r[3] for r in rects})
    total = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(r[0] < cx < r[2] and r[1] < cy < r[3] for r in rects):
                total += (xs[i + 1] - xs[i]) * (ys[j + 1] - ys[j])
    return total


def walkable_area_m2(lay):
    rects = [o["rect"] for o in lay["obstacles"]]
    return (poly_area(lay["floor"]) - union_area(rects)) / 1e6


# ----------------------------------------------------------------------------------------- routing
def grown(rect, c):
    return (rect[0] - c, rect[1] - c, rect[2] + c, rect[3] + c)


def _inside_open(r, x, y, eps=1e-6):
    return r[0] + eps < x < r[2] - eps and r[1] + eps < y < r[3] - eps


def _seg_hits(r, p, q):
    """True if segment p-q passes through the OPEN interior of rect r (touching the boundary is allowed)."""
    x0, y0 = p
    dx, dy = q[0] - x0, q[1] - y0
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x0 - r[0]), (dx, r[2] - x0), (-dy, y0 - r[1]), (dy, r[3] - y0)):
        if pp == 0:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    if t1 - t0 <= 1e-9:
        return False
    tm = (t0 + t1) / 2
    return _inside_open(r, x0 + tm * dx, y0 + tm * dy)


class Router:
    def __init__(self, lay, clearance_mm, extra=()):
        c = clearance_mm
        self.box = (c, c, 42000 - c, 26000 - c)
        self.obs = [grown(o["rect"], c) for o in lay["obstacles"]] + [grown(NOTCH, c)]
        self.obs += [grown(r, c) for r in extra]
        nodes = []
        for r in self.obs:
            for x, y in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])):
                if self._free((x, y)):
                    nodes.append((x, y))
        self.nodes = sorted(set(nodes))
        self.adj = {n: [] for n in self.nodes}
        for i, a in enumerate(self.nodes):
            for b in self.nodes[i + 1:]:
                if self._visible(a, b):
                    d = math.dist(a, b)
                    self.adj[a].append((b, d))
                    self.adj[b].append((a, d))

    def _free(self, p):
        b = self.box
        if not (b[0] - 1e-6 <= p[0] <= b[2] + 1e-6 and b[1] - 1e-6 <= p[1] <= b[3] + 1e-6):
            return False
        return not any(_inside_open(r, *p) for r in self.obs)

    def _visible(self, a, b):
        return not any(_seg_hits(r, a, b) for r in self.obs)

    def path(self, a, b):
        a, b = tuple(a), tuple(b)
        if not self._free(a) or not self._free(b):
            return None, None
        if self._visible(a, b):
            return math.dist(a, b), [a, b]
        dist = {a: 0.0}
        prev = {}
        heap = [(0.0, a)]
        extra_a = [(n, math.dist(a, n)) for n in self.nodes if self._visible(a, n)]
        to_b = {n: math.dist(n, b) for n in self.nodes if self._visible(n, b)}
        done = set()
        while heap:
            d, u = heapq.heappop(heap)
            if u in done:
                continue
            done.add(u)
            if u == b:
                break
            nbrs = extra_a if u == a else list(self.adj.get(u, []))
            if u in to_b:
                nbrs = nbrs + [(b, to_b[u])]
            for v, w in nbrs:
                nd = d + w
                if nd < dist.get(v, float("inf")) - 1e-9:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        if b not in dist:
            return None, None
        pts = [b]
        while pts[-1] != a:
            pts.append(prev[pts[-1]])
        return dist[b], pts[::-1]

    def tour(self, pts):
        total, legs, poly = 0.0, [], [tuple(pts[0])]
        for p, q in zip(pts, pts[1:]):
            d, pl = self.path(p, q)
            if d is None:
                return None, None, None
            total += d
            legs.append(d)
            poly += pl[1:]
        return total, legs, poly


def aisle_widths(lay):
    """Per aisle: clear width at the label and the narrowest clear width over both sections (mm)."""
    out = []
    for lab in lay["labels"]:
        x0, x1 = lab["x0"], lab["x1"]
        narrow = x1 - x0
        where = None
        for o in lay["obstacles"]:
            r = o["rect"]
            if o["kind"] in ("column", "fsdu") and r[0] < x1 and r[2] > x0 and \
                    (SEG_S[0] <= r[1] < SEG_S[1] or SEG_N[0] <= r[1] < SEG_N[1]):
                gap = max(r[0] - x0, x1 - r[2])
                if gap < narrow:
                    narrow, where = gap, o["name"]
        out.append({"aisle": lab["aisle"], "width_mm": x1 - x0, "narrowest_mm": narrow, "narrowest_at": where,
                    "length_mm": SEG_N[1] - SEG_S[0]})
    return out
