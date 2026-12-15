#!/usr/bin/env python3
"""walkshed asset generator (stdlib only, seeded, deterministic).

Writes Lea's `walk/` folder into samples/, check-only inputs into check_inputs/ and the answers into truth/.
Run from the assets folder:   python3 -I gen/build.py          (committed set, ~5 s)
                              python3 -I gen/build.py --city   (also the s9 whole-town extract, gitignored, ~1-2 min)

The study quartier ("les Pentes") and the s9 town are generated OSM XML in osmium's layout. The small real extract
samples/walk/osm/chambery_vieille_ville.osm (OSM contributors, ODbL) was fetched once from the Overpass API and is
only READ here (s1 truth); it is never rewritten.

Every number in truth/ comes from the reference implementation below of the rules Lea states in the idea file:
graph building (s1), walking times and the edge-splitting convention (s2), wheelchair rules (s3), opening_hours at the
time you reach the gate (s4), single fixes (s5), population without double counting (s6), verified / possible kerbs
(s7), scenarios (s8), the whole town (s9) and the worksheet (s10).
"""
import heapq
import json
import math
import os
import random
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WALK = os.path.join(ROOT, "samples", "walk")
T = os.path.join(ROOT, "truth")
CI = os.path.join(ROOT, "check_inputs")
TRUTH = {}

R_EARTH = 6371008.8
LAT0, LON0 = 45.61840, 5.96210          # SW corner of the study quartier's local frame (fictional town)
M_LAT = 111132.954
M_LON = 111319.49 * math.cos(math.radians(LAT0))

WALK_HW = {"footway", "pedestrian", "path", "steps", "living_street", "residential", "service", "unclassified",
           "tertiary", "secondary", "primary", "tertiary_link", "secondary_link", "primary_link", "track"}
FOOT_OK = {"yes", "designated", "permissive"}
WHEEL_BLOCK_BARRIERS = {"cycle_barrier", "kissing_gate", "stile", "turnstile"}
LIMIT_S = 600.0


def hav(a, b):
    la1, lo1 = math.radians(a[0]), math.radians(a[1])
    la2, lo2 = math.radians(b[0]), math.radians(b[1])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R_EARTH * math.asin(math.sqrt(h))


def ll(x, y):
    return (round(LAT0 + y / M_LAT, 7), round(LON0 + x / M_LON, 7))


def wfile(path, text, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=enc, newline="") as f:
        f.write(text)


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
            .replace("'", "&apos;"))


# ------------------------------------------------------------------------------------------------ OSM writer
class Net:
    """Position-keyed node registry + ways; written as osmium-style OSM XML."""

    def __init__(self, rng, node0, way0):
        self.rng = rng
        self.nodes = {}      # id -> [(lat, lon), {tags}]
        self.order = []
        self.pos = {}
        self.ways = []       # [id, refs, {tags}]
        self.nid = node0
        self.wid = way0

    def node(self, x, y, tags=None, share=True):
        k = (round(x * 100), round(y * 100))
        if share and k in self.pos:
            n = self.pos[k]
            if tags:
                self.nodes[n][1].update(tags)
            return n
        self.nid += self.rng.randint(1, 37)
        self.nodes[self.nid] = [ll(x, y), dict(tags or {})]
        self.order.append(self.nid)
        if share:
            self.pos[k] = self.nid
        return self.nid

    def way(self, pts, tags):
        refs = [p if isinstance(p, int) else self.node(*p) for p in pts]
        self.wid += self.rng.randint(1, 23)
        self.ways.append([self.wid, refs, dict(tags)])
        return self.wid

    def write(self, path, ts_seed, extra_ways=()):
        r = random.Random(ts_seed)
        lats = [v[0][0] for v in self.nodes.values()]
        lons = [v[0][1] for v in self.nodes.values()]
        out = ["<?xml version='1.0' encoding='UTF-8'?>",
               '<osm version="0.6" generator="osmium/1.16.0">',
               '  <bounds minlat="%.7f" minlon="%.7f" maxlat="%.7f" maxlon="%.7f"/>'
               % (min(lats), min(lons), max(lats), max(lons))]

        def stamp():
            return "20%02d-%02d-%02dT%02d:%02d:%02dZ" % (r.choice([19, 21, 22, 23, 24, 25, 26]), r.randint(1, 12),
                                                         r.randint(1, 28), r.randint(6, 22), r.randint(0, 59),
                                                         r.randint(0, 59))
        for nid in sorted(self.nodes):
            (la, lo), tags = self.nodes[nid]
            head = '  <node id="%d" version="%d" timestamp="%s" lat="%.7f" lon="%.7f"' % (
                nid, r.randint(1, 6), stamp(), la, lo)
            if tags:
                out.append(head + ">")
                for k in sorted(tags):
                    out.append('    <tag k="%s" v="%s"/>' % (esc(k), esc(tags[k])))
                out.append("  </node>")
            else:
                out.append(head + "/>")
        for wid, refs, tags in sorted(list(self.ways) + list(extra_ways)):
            out.append('  <way id="%d" version="%d" timestamp="%s">' % (wid, r.randint(1, 9), stamp()))
            for n in refs:
                out.append('    <nd ref="%d"/>' % n)
            for k in sorted(tags):
                out.append('    <tag k="%s" v="%s"/>' % (esc(k), esc(tags[k])))
            out.append("  </way>")
        out.append("</osm>")
        wfile(path, "\n".join(out) + "\n")


def parse_osm(path):
    nodes, ways = {}, []
    for ev, el in ET.iterparse(path, events=("end",)):
        if el.tag == "node":
            nodes[int(el.get("id"))] = ((float(el.get("lat")), float(el.get("lon"))),
                                        {t.get("k"): t.get("v") for t in el.findall("tag")})
            el.clear()
        elif el.tag == "way":
            ways.append((int(el.get("id")), [int(n.get("ref")) for n in el.findall("nd")],
                         {t.get("k"): t.get("v") for t in el.findall("tag")}))
            el.clear()
    return nodes, ways


# ------------------------------------------------------------------------------------------------ reference: s1 graph
def skip_reason(tags):
    hw = tags.get("highway")
    if hw not in WALK_HW and not (hw == "cycleway" and tags.get("foot") in FOOT_OK):
        return "not a walkable highway type"
    if tags.get("area") == "yes":
        return "area=yes"
    if tags.get("foot") == "no":
        return "foot=no"
    if tags.get("access") in ("no", "private") and tags.get("foot") not in FOOT_OK:
        return "access=%s" % tags.get("access")
    if tags.get("sidewalk") == "separate" or tags.get("sidewalk:both") == "separate":
        return "sidewalks mapped separately"
    return None


class Graph:
    def __init__(self, nodes, ways):
        self.nodes = nodes
        self.skipped = {}
        self.missing_refs = 0
        kept = []
        for wid, refs, tags in ways:
            if "highway" not in tags:
                continue
            r = skip_reason(tags)
            if r:
                self.skipped[r] = self.skipped.get(r, 0) + 1
                continue
            cur = []
            for n in refs + [None]:
                if n is not None and n in nodes:
                    cur.append(n)
                    continue
                if n is not None:
                    self.missing_refs += 1
                if len(cur) >= 2:
                    kept.append((wid, cur, tags))
                cur = []
        use = {}
        for wid, p, tags in kept:
            for n in p:
                use[n] = use.get(n, 0) + 1
        g = {n for n, c in use.items() if c >= 2}
        for wid, p, tags in kept:
            g.add(p[0])
            g.add(p[-1])
        self.gnodes = sorted(g)
        self.way_len = {}
        self.way_tags = {}
        self.way_refs = {}
        self.edges = []      # dicts
        for wid, p, tags in kept:
            self.way_tags[wid] = tags
            self.way_refs.setdefault(wid, []).extend(p)
            s, run, cum = 0, 0.0, [0.0]
            for i in range(1, len(p)):
                d = hav(nodes[p[i - 1]][0], nodes[p[i]][0])
                run += d
                cum.append(run)
                self.way_len[wid] = self.way_len.get(wid, 0.0) + d
                if p[i] in g:
                    self.edges.append({"u": p[s], "v": p[i], "len": run, "way": wid, "inner": p[s + 1:i],
                                       "cum": [c - cum[0] for c in cum[1:-1]]})
                    s, run, cum = i, 0.0, [0.0]
        self.adj = {}
        for i, e in enumerate(self.edges):
            self.adj.setdefault(e["u"], []).append((i, e["v"], True))
            self.adj.setdefault(e["v"], []).append((i, e["u"], False))
        self.kerb = {}
        for wid, tags in self.way_tags.items():
            if tags.get("footway") == "crossing":
                ks = [nodes[n][1].get("kerb") for n in self.way_refs[wid] if nodes[n][1].get("kerb")]
                self.kerb[wid] = "raised" if "raised" in ks else ("ok" if ks else "unknown")

    def total_km(self):
        return sum(e["len"] for e in self.edges) / 1000.0

    # -------------------------------------------------------------------- profiles
    def speed(self, e, prof):
        """Speed in m/s for edge e under profile prof, or None if the profile can't use it."""
        tags = self.way_tags[e["way"]]
        hw = tags.get("highway")
        name = prof["name"]
        if e["way"] in prof.get("closed", ()):
            return None
        if name == "foot":
            return 0.6 if hw == "steps" else 1.2
        if name == "car":
            return None if hw == "steps" else 30 / 3.6
        # wheelchair
        if prof.get("open_way") == e["way"]:
            return 1.0
        if hw == "steps" and tags.get("ramp:wheelchair") != "yes":
            return None
        if tags.get("wheelchair") == "no":
            return None
        inc = incline_pct(tags.get("incline"))
        if inc is not None and abs(inc) > 6.0 and self.way_len[e["way"]] > 15.0:
            return None
        k = self.kerb.get(e["way"])
        if k == "raised" or (k == "unknown" and prof.get("kerb_unknown") == "block"):
            return None
        for n in e["inner"]:
            if self.nodes[n][1].get("barrier") in WHEEL_BLOCK_BARRIERS:
                return None
        return 1.0

    def blocked_reason(self, wid):
        tags = self.way_tags[wid]
        if tags.get("highway") == "steps" and tags.get("ramp:wheelchair") != "yes":
            return "steps"
        if tags.get("wheelchair") == "no":
            return "wheelchair=no"
        inc = incline_pct(tags.get("incline"))
        if inc is not None and abs(inc) > 6.0 and self.way_len[wid] > 15.0:
            return "incline %s over %.0f m" % (tags.get("incline"), self.way_len[wid])
        if self.kerb.get(wid) == "raised":
            return "raised kerb"
        for n in self.way_refs[wid]:
            if self.nodes[n][1].get("barrier") in WHEEL_BLOCK_BARRIERS:
                return self.nodes[n][1]["barrier"]
        return None

    def run(self, prof, sources, clock=None, cutoff=None):
        """Dijkstra. clock = (month, weekday, seconds_of_day) of departure: gates with opening_hours must be open
        when you reach them. Returns {node: seconds}."""
        sp = [self.speed(e, prof) for e in self.edges]
        dist = {}
        h = [(0.0, s) for s in sorted(set(sources))]
        heapq.heapify(h)
        while h:
            t, u = heapq.heappop(h)
            if u in dist:
                continue
            if cutoff is not None and t > cutoff:
                break
            dist[u] = t
            for i, v, fwd in self.adj.get(u, ()):
                s = sp[i]
                if s is None or v in dist:
                    continue
                e = self.edges[i]
                if clock is not None and not self.gates_open(e, fwd, t, s, clock):
                    continue
                heapq.heappush(h, (t + e["len"] / s, v))
        return dist

    def gates_open(self, e, fwd, t, s, clock):
        for n, c in zip(e["inner"], e["cum"]):
            oh = self.nodes[n][1].get("opening_hours")
            if self.nodes[n][1].get("barrier") == "gate" and oh:
                d = c if fwd else e["len"] - c
                if not oh_open(oh, clock[0], clock[1], clock[2] + t + d / s):
                    return False
        return True

    def gate_arrivals(self, prof, dist, clock):
        """Arrival clock (seconds of day) at each gate along the best side, for margin checks."""
        out = {}
        for e in self.edges:
            s = self.speed(e, prof)
            for n, c in zip(e["inner"], e["cum"]):
                if s and self.nodes[n][1].get("opening_hours"):
                    cands = []
                    if e["u"] in dist:
                        cands.append(dist[e["u"]] + c / s)
                    if e["v"] in dist:
                        cands.append(dist[e["v"]] + (e["len"] - c) / s)
                    if cands:
                        out[n] = clock[2] + min(cands)
        return out

    def reached_len(self, prof, dist, limit=LIMIT_S):
        tot = 0.0
        for e in self.edges:
            s = self.speed(e, prof)
            if s is None:
                continue
            a = max(0.0, (limit - dist[e["u"]]) * s) if e["u"] in dist else 0.0
            b = max(0.0, (limit - dist[e["v"]]) * s) if e["v"] in dist else 0.0
            tot += min(e["len"], a + b)
        return tot

    def nearest(self, latlon, cand=None):
        best = None
        for n in (cand if cand is not None else self.gnodes):
            d = hav(latlon, self.nodes[n][0])
            if best is None or d < best[0]:
                best = (d, n)
        return best


def incline_pct(v):
    if not v:
        return None
    v = v.strip().replace(" ", "")
    if v.endswith("%"):
        try:
            return float(v[:-1])
        except ValueError:
            return None
    return None


DAYS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _rng(spec, names):
    a, _, b = spec.partition("-")
    i, j = names.index(a), names.index(b or a)
    return {k % len(names) for k in range(i, j + 1 if j >= i else j + len(names) + 1)}


def oh_open(spec, month, wd, sec):
    """The opening_hours forms present in Lea's extracts: '24/7'; '[Mon-Mon ]Dd[-Dd] HH:MM-HH:MM|off' rules joined by
    '; ' where a later rule replaces earlier ones for the days it names; start inclusive, end exclusive; month ranges
    may wrap (Oct-Mar)."""
    spec = spec.strip()
    if spec == "24/7":
        return True
    sec = sec % 86400
    state = False
    for rule in spec.split(";"):
        parts = rule.split()
        if not parts:
            continue
        if parts[0][:3] in MONTHS:
            if month - 1 not in _rng(parts[0], MONTHS):
                continue
            parts = parts[1:]
        if wd not in _rng(parts[0], DAYS):
            continue
        if parts[1] == "off":
            state = False
            continue
        state = False
        for span in parts[1].split(","):
            a, b = span.split("-")
            a = int(a[:2]) * 3600 + int(a[3:]) * 60
            b = int(b[:2]) * 3600 + int(b[3:]) * 60
            if a <= sec < b:
                state = True
    return state


FOOT = {"name": "foot"}
WHEEL = {"name": "wheelchair", "kerb_unknown": "pass"}
WHEEL_V = {"name": "wheelchair", "kerb_unknown": "block"}
CAR = {"name": "car"}


def mmss(t):
    return round(t / 60.0, 2)


# ------------------------------------------------------------------------------------------------ study quartier
XS = [0, 130, 260, 390, 520, 650, 780]
YS = [650, 770, 890, 1010]
OFF = 6

PLATEAU_STREETS_NS = ["Rue Jean-Jaurès", "Rue des Écoles", "Rue Victor-Hugo", "Rue de la Poste", "Rue Pasteur",
                      "Rue des Tilleuls", "Rue du Clos"]
PLATEAU_STREETS_EW = ["Boulevard du Plateau", "Rue de la République", "Rue Lamartine", "Rue des Charmettes"]

# entrances: id -> (name, kind, base point on the network, entrance point)
SERVICES = [
    ("cms_pentes", "Centre médico-social des Pentes", "sante", (480, 430), (480, 446)),
    ("msp_plateau", "Maison de santé du Plateau", "sante", (585, 776), (585, 792)),
    ("cds_riviere", "Centre de santé de la Rivière", "sante", (640, -50), (640, -62)),
    ("ecole_tisserands", "École élémentaire des Tisserands", "ecole", (300, 540), (300, 556)),
    ("ecole_mat_tilleuls", "École maternelle des Tilleuls", "ecole", (560, 180), (560, 196)),
    ("pharma_belvedere", "Pharmacie du Belvédère", "pharmacie", (650, 430), (650, 446)),
    ("pharma_avenue", "Pharmacie de l'Avenue", "pharmacie", (1000, 180), (1000, 196)),
    ("mairie_annexe", "Mairie annexe du Plateau", "mairie", (195, 896), (195, 912)),
    ("mediatheque", "Médiathèque des Pentes", "culture", (455, 656), (455, 672)),
]
SVC = {s[0] for s in SERVICES}
SITE_B = ("site_b_poste", "Ancienne poste (site B)", (325, 776), (325, 792))

GATE_OH_PARK = "Oct-Mar Mo-Su 07:30-19:00; Apr-Sep Mo-Su 07:00-21:30"
GATE_OH_SCHOOL = "Mo-Fr 07:45-18:30; Sa 08:00-12:30"


def line(a, b, step):
    (x0, y0), (x1, y1) = a, b
    n = max(1, int(round(math.hypot(x1 - x0, y1 - y0) / step)))
    return [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1)]


def side_points(a, b, step, extra):
    pts = line(a, b, step)
    pts += [p for p in extra if p not in pts]
    if a[0] == b[0]:
        pts.sort(key=lambda p: p[1], reverse=b[1] < a[1])
    else:
        pts.sort(key=lambda p: p[0], reverse=b[0] < a[0])
    return pts


def build_quartier(opening_hours):
    rng = random.Random(4071)
    net = Net(rng, 11873400000, 1276500000)
    attach = [s[3] for s in SERVICES] + [SITE_B[2]]
    kerb_rng = random.Random(4072)

    # ---- plateau: roads (sidewalks mapped separately), block sidewalks, crossings with kerbs
    corners = set()
    for i in range(6):
        for j in range(3):
            x0, x1, y0, y1 = XS[i] + OFF, XS[i + 1] - OFF, YS[j] + OFF, YS[j + 1] - OFF
            corners |= {(x0, y0), (x1, y0), (x1, y1), (x0, y1)}
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                ex = [p for p in attach if (a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1])) or
                      (a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]))]
                net.way(side_points(a, b, 30, ex), {"highway": "footway", "footway": "sidewalk",
                                                    "surface": rng.choice(["asphalt", "asphalt", "paving_stones"])})
    # promenade along the top of the slope (south side of Boulevard du Plateau)
    prom = sorted({(x, 644) for x in [-OFF] + [X + d for X in XS for d in (-OFF, OFF)] + XS if -OFF <= x <= 786})
    prom = [p for p in prom if p[0] <= 786]
    corners |= set(prom)
    net.way(prom, {"highway": "footway", "footway": "sidewalk", "name": "Promenade du Belvédère",
                   "surface": "paving_stones"})
    crossing_ways = []

    def crossing(a, b, c):
        cat = kerb_rng.choices(["lowered", "flush", "raised", "unknown"], [38, 4, 12, 46])[0]
        ctags = {"highway": "crossing", "crossing": kerb_rng.choice(["marked", "marked", "uncontrolled"])}
        if cat == "unknown":
            pts = [a, net.node(c[0], c[1], ctags), b]
        else:
            k1, k2 = cat, ("lowered" if cat == "raised" and kerb_rng.random() < 0.5 else cat)
            if kerb_rng.random() < 0.5:
                k1, k2 = k2, k1
            fa = (a[0] + (c[0] - a[0]) * 1.0 / math.hypot(c[0] - a[0], c[1] - a[1]),
                  a[1] + (c[1] - a[1]) * 1.0 / math.hypot(c[0] - a[0], c[1] - a[1]))
            fb = (b[0] + (c[0] - b[0]) * 1.0 / math.hypot(c[0] - b[0], c[1] - b[1]),
                  b[1] + (c[1] - b[1]) * 1.0 / math.hypot(c[0] - b[0], c[1] - b[1]))
            kt = lambda k: {"barrier": "kerb", "kerb": k, "tactile_paving": "yes" if k == "lowered" else "no"}
            pts = [a, net.node(fa[0], fa[1], kt(k1)), net.node(c[0], c[1], ctags), net.node(fb[0], fb[1], kt(k2)), b]
        w = net.way(pts, {"highway": "footway", "footway": "crossing", "crossing": ctags["crossing"]})
        crossing_ways.append((w, cat))

    road_nodes_ns = {X: set() for X in XS}
    road_nodes_ew = {Y: set() for Y in YS}
    for X in XS:
        for Y in YS:
            arms = [((X - OFF, Y + OFF), (X + OFF, Y + OFF), (X, Y + OFF), "ns"),
                    ((X - OFF, Y - OFF), (X + OFF, Y - OFF), (X, Y - OFF), "ns"),
                    ((X - OFF, Y - OFF), (X - OFF, Y + OFF), (X - OFF, Y), "ew"),
                    ((X + OFF, Y - OFF), (X + OFF, Y + OFF), (X + OFF, Y), "ew")]
            for a, b, c, kind in arms:
                if a in corners and b in corners and not (a[1] == b[1] == 644):
                    crossing(a, b, c)
                    (road_nodes_ns[X] if kind == "ns" else road_nodes_ew[Y]).add(c)
    for k, X in enumerate(XS):
        pts = sorted({(X, y) for y in YS} | road_nodes_ns[X] | {(X, 630)}, key=lambda p: p[1])
        pts = [p for p in pts if p[1] >= 650]
        t = {"highway": "residential", "name": PLATEAU_STREETS_NS[k], "maxspeed": "30", "surface": "asphalt",
             ("sidewalk:both" if k % 3 == 1 else "sidewalk"): "separate"}
        net.way(pts, t)
    for k, Y in enumerate(YS):
        pts = sorted({(x, Y) for x in XS} | road_nodes_ew[Y] | {(-40, Y), (820, Y)}, key=lambda p: p[0])
        t = {"highway": "tertiary" if k == 0 else "residential", "name": PLATEAU_STREETS_EW[k], "maxspeed": "30",
             "surface": "asphalt", ("sidewalk:both" if k == 2 else "sidewalk"): "separate"}
        net.way(pts, t)

    # ---- les Pentes: terraces walked directly, links between them (steps, slopes, passages)
    links = [
        ("Rue Neuve", {"highway": "residential", "sidewalk": "both", "incline": "-5%", "maxspeed": "20"},
         [(-6, 644), (0, 540)]),
        ("Montée des Carmes", {"highway": "steps", "step_count": "96", "handrail": "yes", "incline": "down"},
         [(130, 644), (130, 610), (130, 575), (130, 540)]),
        ("Passage du Jardin", {"highway": "steps", "step_count": "88", "ramp:wheelchair": "yes", "handrail": "yes"},
         [(260, 644), (262, 590), (260, 540)]),
        ("Rue du Bon-Pasteur", {"highway": "living_street", "incline": "-9%", "surface": "sett"},
         [(390, 644), (450, 615), (380, 580), (440, 540)]),
        ("Escaliers du Lavoir", {"highway": "steps", "step_count": "90", "incline": "down"},
         [(520, 644), (520, 590), (520, 540)]),
        ("Chemin des Vignes", {"highway": "path", "incline": "-5%", "surface": "compacted"},
         [(650, 644), (760, 622), (640, 598), (760, 572), (700, 540)]),
        ("Rue Neuve", {"highway": "residential", "sidewalk": "both", "incline": "-5%", "maxspeed": "20"},
         [(0, 540), (60, 430)]),
        ("Montée du Calvaire", {"highway": "steps", "step_count": "92", "handrail": "yes"},
         [(200, 540), (200, 485), (200, 430)]),
        ("Passage de l'École", {"highway": "footway", "covered": "no", "surface": "paving_stones"},
         [(330, 540), "GATE_SCHOOL", (330, 430)]),
        (None, {"highway": "footway", "incline": "8%", "surface": "concrete"}, [(600, 540), (600, 528)]),
        ("Rampe de la Fontaine", {"highway": "footway", "incline": "4%", "surface": "concrete"},
         [(600, 528), (640, 480), (600, 430)]),
        ("Escalier des Pénitents", {"highway": "steps", "step_count": "94"}, [(760, 540), (760, 485), (760, 430)]),
        (None, {"highway": "path", "surface": "gravel"}, [(820, 540), "CYCLE_BARRIER", (900, 430)]),
        ("Rue de la Vieille-Côte", {"highway": "residential", "sidewalk": "both", "incline": "-11%"},
         [(60, 430), (100, 310)]),
        ("Montée des Capucins", {"highway": "steps", "step_count": "104"}, [(450, 430), (450, 370), (450, 310)]),
        ("Rampe Sainte-Claire", {"highway": "footway", "incline": "6%", "surface": "asphalt"},
         [(700, 430), (760, 370), (700, 310)]),
        ("Escalier du Belvédère", {"highway": "steps", "step_count": "100"}, [(900, 430), (905, 370), (900, 310)]),
        ("Rue du Pont", {"highway": "residential", "sidewalk": "both", "incline": "-3%"}, [(150, 310), (150, 180)]),
        ("Rue des Teinturiers", {"highway": "residential", "sidewalk": "both"}, [(600, 310), (600, 180)]),
        ("Impasse des Glycines", {"highway": "service", "access": "private", "service": "driveway"},
         [(950, 310), (950, 180)]),
        ("Escalier de la Gare", {"highway": "steps", "step_count": "112"}, [(980, 310), (1000, 245), (1020, 180)]),
        ("Rue du Pont", {"highway": "residential", "sidewalk": "both"}, [(150, 180), (150, -50)]),
        ("Rue de l'Écluse", {"highway": "residential", "sidewalk": "both"}, [(1050, 180), (1050, -50)]),
    ]
    terr = {540: set(), 430: set(), 310: set(), 180: set(), -50: set()}
    for nm, t, pts in links:
        for p in pts:
            if isinstance(p, tuple) and p[1] in terr:
                terr[p[1]].add(p[0])
    for (bx, by), _ in [(s[3], 0) for s in SERVICES]:
        if by in terr:
            terr[by].add(bx)
    for nm, t, pts in links:
        real = []
        for p in pts:
            if p == "GATE_SCHOOL":
                real.append(net.node(330, 485, {"barrier": "gate", **({"opening_hours": GATE_OH_SCHOOL}
                                                                      if opening_hours else {})}))
            elif p == "CYCLE_BARRIER":
                real.append(net.node(880, 480, {"barrier": "cycle_barrier", "cycle_barrier": "double"}))
            else:
                real.append(p)
        tags = dict(t)
        if nm:
            tags["name"] = nm
        net.way(real, tags)
    # park gates and paths (Parc des Tilleuls), the quai
    terr[180] |= {340, 760}
    terr[-50] |= {550}
    gate_tags = {"barrier": "gate", "access": "yes"}
    if opening_hours:
        gate_tags["opening_hours"] = GATE_OH_PARK
    for gx in (340, 760):
        net.way([(gx, 180), net.node(gx, 166, dict(gate_tags)), (gx, 150)],
                {"highway": "footway", "name": "Entrée du parc des Tilleuls"})
    net.way([(550, -50), net.node(550, -34, dict(gate_tags)), (550, -20)],
            {"highway": "footway", "name": "Entrée du parc des Tilleuls"})
    park = {"highway": "footway", "surface": "compacted", "lit": "yes"}
    net.way([(340, 150), (395, 120), (450, 90)], park)
    net.way([(450, 90), (500, 60), (550, 30)], park)
    net.way([(760, 150), (705, 120), (650, 90)], park)
    net.way([(650, 90), (600, 60), (550, 30)], park)
    net.way([(450, 90), (550, 90), (650, 90)], dict(park, name="Allée des Tilleuls"))
    net.way([(550, 30), (550, -20)], park)

    def terrace(y, x0, x1, splits, tags):
        xs = sorted(terr[y] | {x0, x1} | set(splits) | set(range(int(x0 // 40) * 40 + 40, int(x1), 40)))
        xs = [x for x in xs if x0 <= x <= x1]
        cut = [x0] + sorted(splits) + [x1]
        for a, b in zip(cut, cut[1:]):
            net.way([(x, y) for x in xs if a <= x <= b], tags)
    terrace(540, 0, 820, [260, 520], {"highway": "living_street", "name": "Rue des Tisserands", "surface": "sett"})
    terrace(430, 60, 900, [450], {"highway": "living_street", "name": "Rue du Belvédère", "surface": "paving_stones"})
    terrace(310, 0, 980, [600], {"highway": "residential", "name": "Rue Basse", "sidewalk": "both",
                                 "maxspeed": "30"})
    terrace(180, -20, 1100, [560], {"highway": "primary", "name": "Avenue de la Rivière", "sidewalk": "both",
                                    "maxspeed": "50", "lanes": "2", "ref": "D 1201"})
    terrace(-50, -20, 1100, [], {"highway": "footway", "name": "Quai de la Rivière", "surface": "asphalt",
                                 "bicycle": "yes"})
    # services: short entrance footways ending at the door
    for sid, name, kind, base, door in SERVICES + [(SITE_B[0], SITE_B[1], "sante", SITE_B[2], SITE_B[3])]:
        dn = net.node(door[0], door[1], {"entrance": "main", "door": "hinged", "wheelchair": "yes"})
        net.way([base, dn], {"highway": "footway"})
    # roads that end at the extract edge (clipped with osmium's simple strategy: refs to nodes not in the file)
    return net, crossing_ways


def clipped_ways(net):
    """Three ways at the extract edge whose tails point at nodes outside the file (osmium extract -s simple)."""
    out = []
    r = random.Random(4073)
    starts = [((-6, 644), "Promenade du Belvédère", "footway"), ((1100, 180), "Avenue de la Rivière", "primary"),
              ((-20, -50), "Quai de la Rivière", "footway")]
    wid = 1276400000
    for (x, y), nm, hw in starts:
        n0 = net.pos[(round(x * 100), round(y * 100))]
        refs = [n0] + [11873300000 + r.randint(0, 99999) for _ in range(r.randint(2, 4))]
        tags = {"highway": hw, "name": nm}
        if hw == "primary":
            tags["sidewalk"] = "both"
        wid += r.randint(1, 50)
        out.append([wid, refs, tags])
    return out


def write_quartier():
    net1, cw = build_quartier(False)
    extra = clipped_ways(net1)
    p1 = os.path.join(WALK, "osm", "quartier_pentes.osm")
    net1.write(p1, 9101, extra)
    net2, _ = build_quartier(True)
    p2 = os.path.join(WALK, "osm", "quartier_pentes_2026-12.osm")
    net2.write(p2, 9102, extra)
    return p1, p2, net1, cw


# ------------------------------------------------------------------------------------------------ persona files
def services_csv(G, nodes):
    rows = ["id,name,kind,entrance_node,lat,lon"]
    ids = {}
    for sid, name, kind, base, door in SERVICES:
        la, lo = ll(*door)
        n = [k for k, v in nodes.items() if v[0] == (la, lo)][0]
        ids[sid] = n
        rows.append('%s,"%s",%s,%d,%.7f,%.7f' % (sid, name, kind, n, la, lo))
    wfile(os.path.join(WALK, "services.csv"), "\n".join(rows) + "\n")
    la, lo = ll(*SITE_B[3])
    ids[SITE_B[0]] = [k for k, v in nodes.items() if v[0] == (la, lo)][0]
    return ids


def addresses(G, nodes, rng):
    """BAN-style address points (Base Adresse Nationale CSV layout, ';' separated)."""
    streets = [
        ("Rue des Tisserands", [(x, 552) for x in range(20, 810, 37)] + [(x, 528) for x in range(35, 800, 41)]),
        ("Rue du Belvédère", [(x, 442) for x in range(75, 890, 45)] + [(x, 418) for x in range(90, 880, 52)]),
        ("Rue Basse", [(x, 322) for x in range(20, 970, 55)] + [(x, 298) for x in range(40, 960, 60)]),
        ("Montée des Carmes", [(140, 620), (120, 600), (140, 585), (120, 565), (140, 552)]),
        ("Rue du Bon-Pasteur", [(430, 628), (400, 596), (420, 570), (445, 552)]),
        ("Escaliers du Lavoir", [(530, 620), (510, 600), (530, 575)]),
        ("Avenue de la Rivière", [(x, 194) for x in range(10, 1090, 48)]),
        ("Rue Lamartine", [(x, 898) for x in range(20, 770, 50)]),
        ("Rue de la République", [(x, 778) for x in range(20, 770, 45)]),
        ("Rue des Charmettes", [(x, 1002) for x in range(20, 770, 55)]),
        ("Boulevard du Plateau", [(x, 658) for x in range(20, 770, 40)]),
    ]
    rows = ["id;id_fantoir;numero;rep;nom_voie;code_postal;code_insee;nom_commune;lon;lat;source_position"]
    out = []
    for si, (st, pts) in enumerate(streets):
        num = 1
        for x, y in pts:
            x += rng.uniform(-3, 3)
            y += rng.uniform(-2, 2)
            la, lo = ll(x, y)
            rep = "bis" if rng.random() < 0.05 else ""
            aid = "73999_%04d_%05d%s" % (100 + si * 10, num, "_" + rep if rep else "")
            rows.append("%s;73999_%04d;%d;%s;%s;73990;73999;Saint-Alban-des-Pentes;%.6f;%.6f;entrée" % (
                aid, 100 + si * 10, num, rep, st, lo, la))
            out.append({"id": aid, "label": "%d%s %s" % (num, " " + rep if rep else "", st),
                        "latlon": (round(la, 6), round(lo, 6))})
            num += rng.choice([1, 2, 2, 2, 3])
    wfile(os.path.join(WALK, "adresses_pentes.csv"), "\n".join(rows) + "\n")
    return out


def grid_cells(rng, x0, y0, nx, ny, popfn, laea0=(2539200, 4018400)):
    cells = []
    for j in range(ny):
        for i in range(nx):
            cx, cy = x0 + 200 * i + 100, y0 + 200 * j + 100
            pop = popfn(cx, cy, rng)
            if pop <= 0:
                continue
            n, e = laea0[0] + 200 * j, laea0[1] + 200 * i
            la, lo = ll(cx, cy)
            cells.append({"id": "CRS3035RES200mN%dE%d" % (n, e), "ind": pop, "men": round(pop / rng.uniform(1.8, 2.4), 1),
                          "latlon": (round(la, 6), round(lo, 6))})
    return cells


def write_grid(path, cells):
    rows = ["idcar_200m;ind;men;lon;lat"]
    for c in cells:
        rows.append("%s;%s;%s;%s;%s" % (c["id"], ("%.1f" % c["ind"]).replace(".", ","),
                                        ("%.1f" % c["men"]).replace(".", ","),
                                        ("%.6f" % c["latlon"][1]).replace(".", ","),
                                        ("%.6f" % c["latlon"][0]).replace(".", ",")))
    wfile(path, "\n".join(rows) + "\n")


def pentes_pop(cx, cy, rng):
    if cy < -100:
        return 0
    if cy < 0:                                   # quai / river bank
        return round(rng.uniform(8, 40) * 2) / 2
    if 0 < cy < 200 and 300 < cx < 800:          # park cells
        return round(rng.uniform(4, 30) * 2) / 2
    if cx > 1000 and cy > 650:                   # beyond the plateau's east edge: fields, one hamlet
        return round(rng.uniform(14, 30) * 2) / 2 if cy == 900 else 0
    if cy > 640:
        return round(rng.uniform(260, 540) * 2) / 2
    return round(rng.uniform(110, 360) * 2) / 2


# ------------------------------------------------------------------------------------------------ reference analyses
def pop_union(G, cells, dist, limit=LIMIT_S):
    tot, nonet, inside = 0.0, 0.0, []
    for c in cells:
        if c["snap"][0] > 200:
            nonet += c["ind"]
            continue
        t = dist.get(c["snap"][1])
        if t is not None and t <= limit:
            tot += c["ind"]
            inside.append(c["id"])
    return round(tot, 1), inside


def near_limit(dist, lo=LIMIT_S - 1.0, hi=LIMIT_S + 1.0):
    return sum(1 for t in dist.values() if lo <= t <= hi)


def summary_graph(G):
    return {"nodes": len(G.gnodes), "edges": len(G.edges), "length_km": round(G.total_km(), 3),
            "skipped": dict(sorted(G.skipped.items())), "missing_refs": G.missing_refs}


def build():
    os.makedirs(T, exist_ok=True)
    os.makedirs(CI, exist_ok=True)
    # ---------------- s1
    real = parse_osm(os.path.join(WALK, "osm", "chambery_vieille_ville.osm"))
    Greal = Graph(*real)
    TRUTH["s1_real"] = summary_graph(Greal)
    p1, p2, net1, cw = write_quartier()
    osm1 = parse_osm(p1)
    G = Graph(*osm1)
    TRUTH["s1_pentes"] = summary_graph(G)
    TRUTH["s1_pentes"]["crossings"] = {k: sum(1 for w, c in cw if c == k) for k in ("lowered", "flush", "raised",
                                                                                     "unknown")}
    # a walker who also walks roads with separate sidewalks (the trap) gets a different length
    nodes = osm1[0]
    ids = services_csv(G, nodes)
    src = ids["cms_pentes"]

    # ---------------- s2: foot from the CMS, 10 min, 1.2 m/s, steps 0.6 m/s
    dF = G.run(FOOT, [src])
    s2 = {"reached_nodes": sum(1 for t in dist_vals(dF) if t <= LIMIT_S),
          "reached_len_m": round(G.reached_len(FOOT, dF), 1),
          "near_limit_nodes": near_limit(dF),
          "minutes_to": {sid: mmss(dF[n]) for sid, n in ids.items() if sid in SVC and sid != "cms_pentes" and n in dF}}
    # the private impasse and the separate-sidewalk roads must stay out: what a version that walks them would give
    s2["car_reached_len_m"] = round(G.reached_len(CAR, G.run(CAR, [src])), 1)
    s2["car_reached_nodes"] = sum(1 for t in G.run(CAR, [src]).values() if t <= LIMIT_S)
    TRUTH["s2"] = s2

    # ---------------- s3: wheelchair (missing kerb = fine)
    dW = G.run(WHEEL, [src])
    s3 = {"reached_nodes": sum(1 for t in dW.values() if t <= LIMIT_S),
          "reached_len_m": round(G.reached_len(WHEEL, dW), 1),
          "near_limit_nodes": near_limit(dW),
          "foot_only_nodes": sum(1 for n, t in dF.items() if t <= LIMIT_S and dW.get(n, 1e18) > LIMIT_S),
          "minutes_to": {sid: (mmss(dW[n]) if n in dW else None) for sid, n in ids.items() if sid in SVC and sid != "cms_pentes"},
          "blocked_ways": {}}
    for wid in sorted(G.way_tags):
        r = G.blocked_reason(wid)
        if r:
            s3["blocked_ways"][str(wid)] = {"why": r, "name": G.way_tags[wid].get("name", "")}
    TRUTH["s3"] = s3

    # ---------------- s4: gates with opening_hours at the time you reach them (December export)
    osm2 = parse_osm(p2)
    G2 = Graph(*osm2)
    assert len(G2.edges) == len(G.edges)
    s4 = {}
    cases = {"tue_1215_1000": (12, 1, 10 * 3600), "tue_1215_1847": (12, 1, 18 * 3600 + 47 * 60),
             "tue_1215_1905": (12, 1, 19 * 3600 + 5 * 60), "sat_1219_1400": (12, 5, 14 * 3600),
             "tue_0707_2030": (7, 1, 20 * 3600 + 30 * 60)}
    for key, clock in cases.items():
        for pname, prof in (("foot", FOOT), ("wheelchair", WHEEL)):
            d = G2.run(prof, [src], clock=clock)
            ga = G2.gate_arrivals(prof, d, clock)
            s4["%s_%s" % (key, pname)] = {
                "reached_nodes": sum(1 for t in d.values() if t <= LIMIT_S),
                "minutes_to": {sid: (mmss(d[n]) if n in d else None) for sid, n in ids.items()
                               if sid in SVC and sid != "cms_pentes"},
                "gate_arrivals": {str(n): "%02d:%02d:%02d" % (a // 3600, a % 3600 // 60, a % 60)
                                  for n, a in sorted(ga.items())}}
    TRUTH["s4"] = s4

    # ---------------- s5: addresses lost by wheelchair and single fixes
    rng = random.Random(4074)
    addrs = addresses(G, nodes, rng)
    for a in addrs:
        a["snap"] = G.nearest(a["latlon"])
    lost = [a for a in addrs if dF.get(a["snap"][1], 1e18) <= LIMIT_S < dW.get(a["snap"][1], 1e18)]
    s5 = {"lost_count": len(lost), "lost": [a["label"] for a in lost], "fixes": {}}
    blocked = [int(w) for w in s3["blocked_ways"]]
    for a in lost:
        tgt = a["snap"][1]
        fx = []
        for w in blocked:
            prof = dict(WHEEL)
            prof["open_way"] = w
            dd = G.run(prof, [src])
            if dd.get(tgt, 1e18) <= LIMIT_S:
                fx.append((round(dd[tgt], 1), w))
        fx.sort()
        s5["fixes"][a["id"]] = {"label": a["label"], "snap_node": tgt, "foot_min": mmss(dF[tgt]),
                                "wheel_min": mmss(dW[tgt]) if tgt in dW else None,
                                "fixes": [{"way": str(w), "name": G.way_tags[w].get("name", ""),
                                           "why": G.blocked_reason(w), "new_min": mmss(t)} for t, w in fx]}
    TRUTH["s5"] = s5

    # ---------------- s6: population, 200 m grid, three health centres, union
    rng = random.Random(4075)
    cells = grid_cells(rng, -200, -200, 7, 7, pentes_pop)
    write_grid(os.path.join(WALK, "insee", "grille200m_pentes.csv"), cells)
    for c in cells:
        c["snap"] = G.nearest(c["latlon"])
    sante = [ids[s] for s, _, k, _, _ in SERVICES if k == "sante"]
    s6 = {"total_pop": round(sum(c["ind"] for c in cells), 1), "cells": len(cells),
          "no_network_cells": [c["id"] for c in cells if c["snap"][0] > 200],
          "no_network_pop": round(sum(c["ind"] for c in cells if c["snap"][0] > 200), 1), "per_centre": {}}
    for pname, prof in (("foot", FOOT), ("wheelchair", WHEEL)):
        per = {}
        for s, _, k, _, _ in SERVICES:
            if k == "sante":
                per[s] = pop_union(G, cells, G.run(prof, [ids[s]]))[0]
        s6["per_centre"][pname] = per
        s6["sum_of_centres_" + pname] = round(sum(per.values()), 1)
        u, inside = pop_union(G, cells, G.run(prof, sante))
        s6["union_" + pname] = u
        s6["outside_" + pname] = round(s6["total_pop"] - s6["no_network_pop"] - u, 1)
    TRUTH["s6"] = s6
    fragile = []
    for c in cells:
        for pname, prof in (("foot", FOOT), ("wheelchair", WHEEL), ("wheel_v", WHEEL_V)):
            t = G.run(prof, sante).get(c["snap"][1])
            if t is not None and abs(t - LIMIT_S) < 5:
                fragile.append((c["id"], pname, t))
    TRUTH["_fragile_cells"] = fragile

    # ---------------- s7: verified vs possible (missing kerb tags)
    dV = G.run(WHEEL_V, [src])
    s7 = {"verified_nodes": sum(1 for t in dV.values() if t <= LIMIT_S),
          "possible_nodes": s3["reached_nodes"],
          "verified_len_m": round(G.reached_len(WHEEL_V, dV), 1),
          "possible_len_m": s3["reached_len_m"],
          "unknown_crossings": sum(1 for v in G.kerb.values() if v == "unknown"),
          "union_verified": pop_union(G, cells, G.run(WHEEL_V, sante))[0],
          "union_possible": s6["union_wheelchair"]}
    TRUTH["s7"] = s7

    # ---------------- s8: scenarios
    tiss = [w for w, t in G.way_tags.items() if t.get("name") == "Rue des Tisserands"]
    tiss.sort(key=lambda w: G.nodes[G.way_refs[w][0]][0][1])
    works = [tiss[1]]                                   # the middle piece, x 260..520
    sante_b = [ids["site_b_poste"] if s == ids["cms_pentes"] else s for s in sante]
    s8 = {"works_ways": [str(w) for w in works]}
    for scen, srcs, closed in (("baseline", sante, ()), ("site_b", sante_b, ()), ("travaux", sante, tuple(works)),
                               ("site_b_travaux", sante_b, tuple(works))):
        row = {}
        for pname, prof in (("foot", FOOT), ("wheelchair_verified", WHEEL_V)):
            p = dict(prof, closed=closed)
            row[pname] = pop_union(G, cells, G.run(p, srcs))[0]
        s8[scen] = row
    TRUTH["s8"] = s8
    write_notes(ids, works, G)

    # ---------------- s10: worksheet (one row per inhabited cell with network)
    dFa = G.run(FOOT, sante)
    dVa = G.run(WHEEL_V, sante)
    dPa = G.run(WHEEL, sante)
    rows = {}
    for c in cells:
        if c["snap"][0] > 200:
            continue
        n = c["snap"][1]
        rows[c["id"]] = {"ind": c["ind"], "foot_min": mmss(dFa[n]) if n in dFa else None,
                         "wheel_verified_min": mmss(dVa[n]) if n in dVa else None,
                         "wheel_possible_min": mmss(dPa[n]) if n in dPa else None}
    TRUTH["s10"] = {"rows": len(rows), "cells": rows,
                    "pop_foot_10": s6["union_foot"], "pop_wheel_verified_10": s7["union_verified"],
                    "pop_wheel_possible_10": s6["union_wheelchair"]}
    # pick two example cells for checks: one far, one where wheelchair verified > 10 > foot
    ex = [k for k, v in rows.items() if v["foot_min"] is not None and v["foot_min"] <= 10 and
          (v["wheel_verified_min"] is None or v["wheel_verified_min"] > 10)]
    TRUTH["s10"]["example_lost_cells"] = sorted(ex)

    write_misc(ids)
    with open(os.path.join(T, "truth.json"), "w") as f:
        json.dump(TRUTH, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")


def dist_vals(d):
    return d.values()


def write_notes(ids, works, G):
    wfile(os.path.join(WALK, "scenarios", "note_site_B.txt"),
          "Objet : CMS des Pentes - hypothèse site B\n"
          "De : direction de la santé publique\n\n"
          "Bonjour Léa,\n\n"
          "Pour la commission du 14 janvier, pouvez-vous refaire les chiffres d'accès avec le centre médico-social\n"
          "installé dans l'ancienne poste du Plateau (site B) au lieu de la rue du Belvédère ? L'entrée accessible\n"
          "serait celle de la rue de la République, nœud OSM %d (porte principale, déjà cartographiée).\n"
          "Les deux autres centres (maison de santé du Plateau, centre de santé de la Rivière) ne bougent pas.\n\n"
          "Merci,\nM. Garnier\n" % ids["site_b_poste"])
    wfile(os.path.join(WALK, "scenarios", "note_travaux_rue_des_tisserands.txt"),
          "Arrêté de voirie - travaux réseau de chaleur\n\n"
          "Rue des Tisserands, tronçon entre le passage du Jardin et les escaliers du Lavoir :\n"
          "fermeture totale aux piétons du 11 janvier au 26 mars 2027 (tranchée sur toute la largeur).\n"
          "Voie OSM concernée : way %s.\n"
          "Déviation piétonne par la rue du Belvédère.\n" % ", ".join(str(w) for w in works))


def write_misc(ids):
    wfile(os.path.join(WALK, "notes", "regles_profils.md"),
          "# Profils de marche - notes de travail (Léa)\n\n"
          "Agreed with the accessibility committee (CCA) in October; English because the regional report is in English.\n\n"
          "## Walking network (what counts as walkable)\n"
          "- Ways with highway = footway, pedestrian, path, steps, living_street, residential, service, unclassified,\n"
          "  tertiary, secondary, primary, their _link roads, track; cycleway only with foot=yes|designated|permissive.\n"
          "- Left out: area=yes; foot=no; access=no|private unless foot= allows it; roads whose sidewalks are drawn\n"
          "  separately (sidewalk=separate or sidewalk:both=separate) - the sidewalks are walked instead.\n"
          "- A graph node is a way end, or a node shared by two walkable ways (or used twice by one way).\n"
          "  An edge runs between two consecutive graph nodes along a way.\n"
          "- Lengths are great-circle (haversine, R = 6,371,008.8 m).\n\n"
          "## Walker\n- 1.2 m/s on everything walkable, 0.6 m/s on steps.\n"
          "- 10 minutes = 600 s, a node is inside if its time is at most 600 s.\n\n"
          "## Wheelchair user\n- 1.0 m/s.\n"
          "- No steps, unless the steps are tagged ramp:wheelchair=yes (then 1.0 m/s over the steps' length).\n"
          "- No way tagged wheelchair=no.\n"
          "- Slopes: a way with a numeric incline over 6 % (either sign) is out if the whole way is longer than 15 m;\n"
          "  short steep bits (landings, driveway ramps) are fine. incline=up/down without a number: no information.\n"
          "- Crossings: a crossing way (footway=crossing) with any kerb=raised node is out.\n"
          "- Cycle barriers, kissing gates, stiles and turnstiles on a path put that path out.\n\n"
          "## Open questions\n- Half the crossings on the Plateau have no kerb tag at all. For now: assume fine.\n"
          "- Gates of the parc des Tilleuls: opening hours added by the parks service in December.\n\n"
          "## Gates with opening hours (how I read them)\n"
          "- A gate (barrier=gate with opening_hours) can be passed only if it is open at the moment you reach it\n"
          "  (departure + time walked so far); no waiting. Departure is a local date and time (2026-12-15T18:47).\n"
          "- Forms the parks service uses: day ranges with times (Mo-Su 07:30-19:00), month ranges in front\n"
          "  (Oct-Mar ...; Apr-Sep ...), several rules joined by '; ' - a later rule replaces the earlier ones for\n"
          "  the days it names. Start included, end excluded; any day or month not covered is closed.\n"
          "- Without a departure time, gates count as open.\n")
    la, lo = ll(*SERVICES[0][4])
    rows = ["id,name,kind,entrance_node,lat,lon",
            "cms_pentes,\"Centre médico-social des Pentes\",sante,%d,%.7f,%.7f" % (ids["cms_pentes"], la, lo),
            "cms_annexe,\"Antenne médico-sociale (porte hors extrait)\",sante,11873299999,45.6261420,5.9529870"]
    wfile(os.path.join(CI, "services_hors_extrait.csv"), "\n".join(rows) + "\n")


# ------------------------------------------------------------------------------------------------ s9 whole town
def city():
    rng = random.Random(9090)
    net = Net(rng, 11874000000, 1277000000)
    NX, NY, P = 60, 48, 125                 # 7.5 km x 6 km of blocks
    kr = random.Random(9091)
    corners = set()
    services = []
    kinds = [("sante", 6), ("ecole", 14), ("pharmacie", 10), ("mairie", 4)]
    slots = []
    sr = random.Random(9092)
    while len(slots) < 34:
        i, j = sr.randrange(1, NX - 1), sr.randrange(1, NY - 1)
        if (i, j) not in slots:
            slots.append((i, j))
    slot_set = {s: k for k, s in enumerate(slots)}
    attach = {}
    for (i, j), k in slot_set.items():
        x0, y0 = i * P + OFF, j * P + OFF
        attach[(i, j)] = ((x0 + 47, y0), (x0 + 47, y0 + 16))
    names_ns = ["Rue %s" % n for n in ["Jean-Moulin", "de la Gare", "Gambetta", "Voltaire", "des Lilas", "Carnot",
                                         "du Stade", "Pasteur", "Émile-Zola", "de la Paix", "Molière", "des Alpes"]]
    for i in range(NX):
        for j in range(NY):
            x0, x1, y0, y1 = i * P + OFF, (i + 1) * P - OFF, j * P + OFF, (j + 1) * P - OFF
            corners |= {(x0, y0), (x1, y0), (x1, y1), (x0, y1)}
            att = attach.get((i, j))
            u = kr.random()
            xm = round((x0 + x1) / 2)
            passage = u < 0.22
            for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                ex = []
                if att and a[1] == b[1] == y0 and a[0] < b[0]:
                    ex.append(att[0])
                if passage and a[1] == b[1]:
                    ex.append((xm, a[1]))
                net.way(side_points(a, b, 22, ex), {"highway": "footway", "footway": "sidewalk"})
            # a mid-block passage in some blocks: footway, steps, a steep lane or a path with a cycle barrier
            if passage:
                mid = [(xm, y0), (xm + kr.uniform(-8, 8), (y0 + y1) / 2), (xm, y1)]
                if u < 0.08:
                    t = {"highway": "steps", "step_count": str(kr.randint(30, 120))}
                elif u < 0.13:
                    t = {"highway": "footway", "incline": "%d%%" % kr.choice([8, 9, 10, 12, -8, -10])}
                elif u < 0.15:
                    mid.insert(2, net.node(xm, (y0 + y1) / 2 + 20, {"barrier": "cycle_barrier"}, share=False))
                    t = {"highway": "path"}
                else:
                    t = {"highway": "footway", "name": "Passage %d" % (i * NY + j)}
                net.way(mid, t)
            # buildings and address points (not part of the network; they make the file the size a real town is)
            for b in range(kr.randint(8, 14)):
                bx, by = kr.uniform(x0 + 8, x1 - 22), kr.uniform(y0 + 8, y1 - 22)
                w, h = kr.uniform(9, 16), kr.uniform(9, 14)
                ring = [net.node(bx + w * cx, by + h * cy, share=False)
                        for cx, cy in ((0, 0), (0.45, 0), (1, 0), (1, 0.6), (0.85, 0.6), (0.85, 1), (0.3, 1),
                                       (0, 1), (0, 0.5))]
                net.way(ring + [ring[0]], {"building": kr.choice(["yes", "house", "apartments", "residential"]),
                                           "building:levels": str(kr.randint(1, 6))})
                net.node(bx + w / 2, by + h / 2, {"addr:housenumber": str(kr.randint(1, 140)),
                                                  "addr:street": kr.choice(names_ns), "addr:postcode": "73990",
                                                  "addr:city": "Saint-Alban-des-Pentes"}, share=False)
    for (i, j), (base, door) in attach.items():
        dn = net.node(door[0], door[1], {"entrance": "main", "wheelchair": "yes"})
        net.way([base, dn], {"highway": "footway"})
        services.append(((i, j), dn))
    # crossings at every intersection arm, kerbs as in the quartier
    for X in range(0, (NX + 1) * P, P):
        for Y in range(0, (NY + 1) * P, P):
            arms = [((X - OFF, Y + OFF), (X + OFF, Y + OFF), (X, Y + OFF)),
                    ((X - OFF, Y - OFF), (X + OFF, Y - OFF), (X, Y - OFF)),
                    ((X - OFF, Y - OFF), (X - OFF, Y + OFF), (X - OFF, Y)),
                    ((X + OFF, Y - OFF), (X + OFF, Y + OFF), (X + OFF, Y))]
            for a, b, c in arms:
                if a in corners and b in corners:
                    cat = kr.choices(["lowered", "raised", "unknown"], [45, 10, 45])[0]
                    ct = {"highway": "crossing", "crossing": "marked"}
                    if cat == "unknown":
                        pts = [a, net.node(c[0], c[1], ct), b]
                    else:
                        kn = net.node((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, {"barrier": "kerb", "kerb": cat})
                        pts = [a, kn, net.node(c[0], c[1], ct), b]
                    net.way(pts, {"highway": "footway", "footway": "crossing"})
    for k, X in enumerate(range(0, (NX + 1) * P, P)):
        pts = [(X, y) for y in range(0, (NY + 1) * P, P)]
        net.way(pts, {"highway": "residential", "sidewalk": "separate", "name": names_ns[k % len(names_ns)]})
    for k, Y in enumerate(range(0, (NY + 1) * P, P)):
        pts = [(x, Y) for x in range(0, (NX + 1) * P, P)]
        net.way(pts, {"highway": "tertiary" if k % 6 == 0 else "residential", "sidewalk": "separate",
                      "name": "Avenue %d" % (k + 1)})
    path = os.path.join(WALK, "ville", "ville_complete.osm")
    net.write(path, 9093)
    # services file, kinds in slot order
    rows = ["id,name,kind,entrance_node,lat,lon"]
    ids = {}
    k = 0
    kind_names = {"sante": "Centre de santé", "ecole": "École", "pharmacie": "Pharmacie", "mairie": "Mairie annexe"}
    for kind, cnt in kinds:
        for q in range(cnt):
            (i, j), dn = services[k]
            sid = "%s_%02d" % (kind, q + 1)
            la, lo = net.nodes[dn][0]
            rows.append('%s,"%s %d",%s,%d,%.7f,%.7f' % (sid, kind_names[kind], q + 1, kind, dn, la, lo))
            ids[sid] = (kind, dn)
            k += 1
    wfile(os.path.join(WALK, "ville", "services_ville.csv"), "\n".join(rows) + "\n")
    # population grid
    gr = random.Random(9094)

    def cpop(cx, cy, r):
        if cx > NX * P + 150 or cy > NY * P + 150:
            return 0
        base = 125 - 0.0135 * math.hypot(cx - 3700, cy - 2900)
        return round(max(4.0, base * r.uniform(0.6, 1.3)) * 2) / 2
    cells = grid_cells(gr, -100, -100, 39, 31, cpop)
    write_grid(os.path.join(WALK, "ville", "grille200m_ville.csv"), cells)
    G = Graph({n: (v[0], v[1]) for n, v in net.nodes.items()}, [tuple(w) for w in net.ways])
    # snap with a bucket grid
    buckets = {}
    for n in G.gnodes:
        la, lo = G.nodes[n][0]
        buckets.setdefault((int(la * 1000), int(lo * 1000)), []).append(n)
    for c in cells:
        la, lo = c["latlon"]
        cand = []
        for di in range(-3, 4):
            for dj in range(-4, 5):
                cand += buckets.get((int(la * 1000) + di, int(lo * 1000) + dj), [])
        c["snap"] = G.nearest(c["latlon"], cand) if cand else (1e9, None)
    out = {"graph": {"nodes": len(G.gnodes), "edges": len(G.edges), "length_km": round(G.total_km(), 3)},
           "total_pop": round(sum(c["ind"] for c in cells), 1), "per_service": {}, "per_kind": {}}
    for sid, (kind, dn) in sorted(ids.items()):
        out["per_service"][sid] = {p: pop_union(G, cells, G.run(prof, [dn], cutoff=LIMIT_S + 1))[0]
                                   for p, prof in (("foot", FOOT), ("wheelchair_verified", WHEEL_V))}
    for kind, cnt in kinds:
        srcs = [dn for sid, (k2, dn) in ids.items() if k2 == kind]
        out["per_kind"][kind] = {p: pop_union(G, cells, G.run(prof, srcs, cutoff=LIMIT_S + 1))[0]
                                 for p, prof in (("foot", FOOT), ("wheelchair_verified", WHEEL_V))}
        out["per_kind"][kind]["sum_of_services_foot"] = round(sum(out["per_service"][s]["foot"] for s in ids
                                                                  if ids[s][0] == kind), 1)
    allsrc = {p: G.run(prof, [dn for k2, dn in ids.values()], cutoff=LIMIT_S + 1)
              for p, prof in (("foot", FOOT), ("wheelchair_verified", WHEEL_V))}
    out["fragile_cells"] = sum(1 for c in cells for d in allsrc.values()
                               if c["snap"][1] in d and abs(d[c["snap"][1]] - LIMIT_S) < 0.05)
    with open(os.path.join(T, "city_totals.json"), "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    build()
    if "--city" in sys.argv:
        city()
