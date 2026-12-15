#!/usr/bin/env python3
"""glasshouse asset generator: levels, notes, check inputs and truth (stdlib only, deterministic).

Usage: python3 -I gen/glassgen.py --out <assets dir>      (writes samples/, check_inputs/, truth/)

Reference model (the rules Marisol states in her notes; truth is computed with exactly these):
  * grid row 0 is the north edge, column 0 the west edge; cell (c, r) spans x in [c, c+1], y in [H-r-1, H-r] (m).
  * blockers: W brick back wall 4.0 m, F cast-iron frame pier 3.0 m, B potting bench 0.9 m (full cells).
    '.' glass-roofed floor, 'P' plant, 'S' panel slot do not block.
  * a shade panel sits in a slot cell on one edge: rot 0 north edge, 90 east, 180 south, 270 west; 2.0 m tall.
  * a cell is lit when the sun is above the horizon and the ray from the CELL CENTRE (height 0) towards the sun
    does not pass through a blocker below its height (full cells: height at the ray's entry point into the cell;
    panels: height where the ray crosses the panel edge). Glass never shades. No refraction.
  * sun position: NOAA general solar position formulas; declination for the day from the fractional year at
    12:00 (gamma = 2*pi/365*(doy-1)); times are local apparent solar time, hour angle = 15*(t-12) deg;
    elevation = asin(sin(lat)sin(dec)+cos(lat)cos(dec)cos(ha)); azimuth clockwise from north
    = atan2(sin(ha), cos(ha)sin(lat) - tan(dec)cos(lat)) + 180.
  * day: samples at 06:00, 06:15 ... 19:45 (56); each lit sample counts 0.25 sun-hours.
  * quota: min_hours <= hours <= max_hours (inclusive).
  * seasons: spring 2025-03-20, summer 2025-06-21, autumn 2025-09-22, winter 2025-12-21; default latitude 52.0.
  * a solution = a set of (slot, rotation) with at most one panel per slot and at most panel_budget panels such
    that every plant meets its quota; rotations count separately; the empty set counts if it works.
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys

HEIGHTS = {"W": 4.0, "F": 3.0, "B": 0.9}
PANEL_H = 2.0
OPEN = set(".PS")
SEASONS = {"spring": "2025-03-20", "summer": "2025-06-21", "autumn": "2025-09-22", "winter": "2025-12-21"}
SAMPLES = [6.0 + 0.25 * k for k in range(56)]
EPS_DEG = 1e-6          # near-tie guard: every truth decision must survive +-1e-6 deg on az and el (~1e-7 m)
NEAR_TIES = []


# ---------------------------------------------------------------- sun
def doy(date):
    y, m, d = (int(x) for x in date.split("-"))
    cum = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
    return cum[m - 1] + d + (1 if leap and m > 2 else 0)


def declination(date):
    g = 2 * math.pi / 365.0 * (doy(date) - 1)
    return (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))


def sun(date, lat, t):
    dec = declination(date)
    phi = math.radians(lat)
    ha = math.radians(15.0 * (t - 12.0))
    el = math.asin(math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(ha))
    az = math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(phi) - math.tan(dec) * math.cos(phi))) + 180.0
    return az % 360.0, math.degrees(el)


# ---------------------------------------------------------------- geometry
class Level:
    def __init__(self, d):
        self.d = d
        self.grid = d["grid"]
        self.H = len(self.grid)
        self.W = len(self.grid[0])
        self.plants = d.get("plants", [])
        self.slots = [tuple(s) for s in d.get("slots", [])]
        self.budget = d.get("panel_budget", 0)
        self.lat = d.get("latitude", 52.0)
        self.date = d.get("date") or SEASONS[d.get("season", "spring")]
        self.boxes = []
        for r, row in enumerate(self.grid):
            for c, ch in enumerate(row):
                if ch in HEIGHTS:
                    self.boxes.append((c, self.H - r - 1, HEIGHTS[ch], (c, r)))

    def centre(self, c, r):
        return c + 0.5, self.H - r - 0.5


def panel_segment(lv, c, r, rot):
    x0, y0 = c, lv.H - r - 1
    return {0: ((x0, y0 + 1), (x0 + 1, y0 + 1)), 90: ((x0 + 1, y0), (x0 + 1, y0 + 1)),
            180: ((x0, y0), (x0 + 1, y0)), 270: ((x0, y0), (x0, y0 + 1))}[rot]


def box_entry(px, py, dx, dy, x0, y0):
    tmin, tmax = -1e30, 1e30
    for p, d, lo in ((px, dx, x0), (py, dy, y0)):
        hi = lo + 1
        if abs(d) < 1e-15:
            if p <= lo or p >= hi:
                return None
            continue
        t1, t2 = (lo - p) / d, (hi - p) / d
        if t1 > t2:
            t1, t2 = t2, t1
        tmin, tmax = max(tmin, t1), min(tmax, t2)
    if tmin > tmax or tmax <= 0:
        return None
    return max(tmin, 0.0)


def seg_cross(px, py, dx, dy, a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]
    den = dx * ey - dy * ex
    if abs(den) < 1e-15:
        return None
    wx, wy = a[0] - px, a[1] - py
    t = (wx * ey - wy * ex) / den
    s = (wx * dy - wy * dx) / den
    if t <= 0 or s < 0 or s > 1:
        return None
    return t


def _blockers(lv, c, r, az, el, panels):
    """list of (t, label) of everything that blocks the cell centre; [] = lit. el must be > 0."""
    px, py = lv.centre(c, r)
    dx, dy = math.sin(math.radians(az)), math.cos(math.radians(az))
    slope = math.tan(math.radians(el))
    hits = []
    for (x0, y0, h, cr) in lv.boxes:
        if cr == (c, r):
            continue
        t = box_entry(px, py, dx, dy, x0, y0)
        if t is not None and t * slope < h:
            hits.append((t, "%s@%d,%d" % (lv.grid[cr[1]][cr[0]], cr[0], cr[1])))
    for (pc, pr, rot) in panels:
        a, b = panel_segment(lv, pc, pr, rot)
        t = seg_cross(px, py, dx, dy, a, b)
        if t is not None and t * slope < PANEL_H:
            hits.append((t, "panel@%d,%d/%d" % (pc, pr, rot)))
    hits.sort()
    return hits


def lit(lv, c, r, az, el, panels, guard=True):
    def raw(a, e):
        return e > 0 and not _blockers(lv, c, r, a, e, panels)
    v = raw(az, el)
    if guard:
        for da in (-EPS_DEG, EPS_DEG):
            for de in (-EPS_DEG, EPS_DEG):
                if raw(az + da, el + de) != v:
                    NEAR_TIES.append((lv.d.get("id"), c, r, round(az, 4), round(el, 4), tuple(panels)))
    return v


def shadow_grid(lv, az, el, panels=()):
    out = []
    for r, row in enumerate(lv.grid):
        s = ""
        for c, ch in enumerate(row):
            if ch in OPEN:
                s += ch if lit(lv, c, r, az, el, list(panels)) else {".": ":", "P": "p", "S": "s"}[ch]
            else:
                s += ch
        out.append(s)
    return out


def hhmm(t):
    m = int(round(t * 60))
    return "%02d:%02d" % (m // 60, m % 60)


def day_masks(lv, panels=()):
    """per plant id: bitmask of lit samples."""
    suns = [sun(lv.date, lv.lat, t) for t in SAMPLES]
    res = {}
    for p in lv.plants:
        c, r = p["at"]
        m = 0
        for k, (az, el) in enumerate(suns):
            if lit(lv, c, r, az, el, list(panels)):
                m |= 1 << k
        res[p["id"]] = m
    return res


def hours(mask):
    return bin(mask).count("1") * 0.25


def day_report(lv, panels=()):
    ms = day_masks(lv, panels)
    out = {}
    for p in lv.plants:
        h = hours(ms[p["id"]])
        st = "ok" if p["min_hours"] <= h <= p["max_hours"] else ("under" if h < p["min_hours"] else "over")
        out[p["id"]] = {"hours": h, "min": p["min_hours"], "max": p["max_hours"], "status": st}
    return out


def explain(lv, panels=()):
    suns = [sun(lv.date, lv.lat, t) for t in SAMPLES]
    rep = day_report(lv, panels)
    out = {}
    for p in lv.plants:
        st = rep[p["id"]]
        if st["status"] == "ok":
            continue
        c, r = p["at"]
        runs, cur, blk = [], None, {}
        for k, (az, el) in enumerate(suns):
            shaded = el > 0 and not lit(lv, c, r, az, el, list(panels))
            if shaded:
                first = _blockers(lv, c, r, az, el, list(panels))[0][1]
                blk[first] = blk.get(first, 0) + 1
            want = shaded if st["status"] == "under" else (el > 0 and not shaded)
            if want and cur is None:
                cur = k
            if not want and cur is not None:
                runs.append((cur, k))
                cur = None
        if cur is not None:
            runs.append((cur, len(SAMPLES)))
        e = {"status": st["status"], "hours": st["hours"]}
        if st["status"] == "under":
            e["deficit"] = round(st["min"] - st["hours"], 4)
            e["shaded_runs"] = ["%s-%s" % (hhmm(SAMPLES[a]), hhmm(SAMPLES[b - 1] + 0.25)) for a, b in runs]
            e["main_blocker"] = sorted(blk.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if blk else None
        else:
            e["excess"] = round(st["hours"] - st["max"], 4)
            longest = max(runs, key=lambda ab: (ab[1] - ab[0], -ab[0]))
            e["longest_lit_run"] = "%s-%s" % (hhmm(SAMPLES[longest[0]]), hhmm(SAMPLES[longest[1] - 1] + 0.25))
        out[p["id"]] = e
    return out


# ---------------------------------------------------------------- solver
def solver_tables(lv):
    suns = [sun(lv.date, lv.lat, t) for t in SAMPLES]
    base = day_masks(lv, ())
    shade = {}   # (slot, rot) -> {pid: mask of samples this panel removes}
    for (sc, sr) in lv.slots:
        for rot in (0, 90, 180, 270):
            d = {}
            for p in lv.plants:
                c, r = p["at"]
                m = 0
                for k, (az, el) in enumerate(suns):
                    if base[p["id"]] >> k & 1 and not lit(lv, c, r, az, el, [(sc, sr, rot)]):
                        m |= 1 << k
                d[p["id"]] = m
            shade[(sc, sr, rot)] = d
    return base, shade


def solve(lv, keep=0):
    """count all solutions (placements <= budget). Panels only remove light, so a plant under its minimum can never
    recover: prune there. Returns (count, by_size, first `keep` solutions in DFS order)."""
    base, shade = solver_tables(lv)
    pids = [p["id"] for p in lv.plants]
    mins = {p["id"]: p["min_hours"] for p in lv.plants}
    maxs = {p["id"]: p["max_hours"] for p in lv.plants}
    slots = lv.slots
    count = 0
    by_size = {}
    sols = []

    def ok_max(cur):
        return all(hours(cur[i]) <= maxs[i] for i in pids)

    def dfs(i, used, cur, chosen):
        nonlocal count
        if i == len(slots):
            if ok_max(cur):
                count += 1
                by_size[used] = by_size.get(used, 0) + 1
                if len(sols) < keep:
                    sols.append(list(chosen))
            return
        dfs(i + 1, used, cur, chosen)
        if used < lv.budget:
            sc, sr = slots[i]
            for rot in (0, 90, 180, 270):
                sh = shade[(sc, sr, rot)]
                nxt = {pid: cur[pid] & ~sh[pid] for pid in pids}
                if all(hours(nxt[pid]) >= mins[pid] for pid in pids):
                    chosen.append((sc, sr, rot))
                    dfs(i + 1, used + 1, nxt, chosen)
                    chosen.pop()

    start = dict(base)
    if all(hours(start[p]) >= mins[p] for p in pids):
        dfs(0, 0, start, [])
    return count, by_size, sols


def stars(n):
    return 0 if n == 0 else (3 if n <= 4 else (2 if n <= 19 else 1))


# ---------------------------------------------------------------- level design helpers
def qround(x):
    """quota values to 0.1 h, never on a 0.25 multiple (so <= vs < cannot matter)."""
    v = round(x * 10) / 10.0
    if abs(v * 4 - round(v * 4)) < 1e-9:
        v = round(v + 0.1, 1)
    return v


def v2(lid, name, grid, plants, slots=(), budget=0, extra=None):
    d = {"format": "glasshouse-level", "version": 2, "id": lid, "name": name, "width": len(grid[0]),
         "height": len(grid)}
    if extra:
        d.update(extra)
    d["grid"] = grid
    d["plants"] = plants
    if slots or budget:
        d["slots"] = [list(s) for s in slots]
        d["panel_budget"] = budget
    return d


SPECIES = [("fern", "Maidenhair fern"), ("begonia", "Begonia rex"), ("palm", "Kentia palm"), ("aloe", "Aloe vera"),
           ("orchid", "Moth orchid"), ("lemon", "Meyer lemon"), ("pelargonium", "Pelargonium"),
           ("camellia", "Camellia japonica"), ("coleus", "Coleus"), ("strelitzia", "Bird of paradise"),
           ("banana", "Dwarf banana"), ("agave", "Agave americana"), ("tomato", "Tomato 'Gardener's Delight'"),
           ("vanilla", "Vanilla orchid")]


def plants_from(grid, ids):
    pos = [(c, r) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "P"]
    assert len(pos) == len(ids), (grid, ids)
    sp = dict(SPECIES)
    return [{"id": i, "species": sp[i.split("-")[0]], "at": [c, r]} for i, (c, r) in zip(ids, pos)]


def slots_of(grid):
    return [(c, r) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"]


def set_quotas(lv_d, target_panels, rnd, lo=(0.4, 0.9), hi=(0.4, 0.9)):
    lv = Level(lv_d)
    ms = day_masks(lv, target_panels)
    for p in lv_d["plants"]:
        h = hours(ms[p["id"]])
        p["min_hours"] = qround(max(0.3, h - rnd.uniform(*lo)))
        p["max_hours"] = qround(h + rnd.uniform(*hi))


# ---------------------------------------------------------------- hand-made levels
W1 = {
    "w1-01": ("The Potting Shed", ["WWWWWWWW",
                                   "F..P...F",
                                   "..B.....",
                                   ".P...P..",
                                   ".....B..",
                                   "F...P..F"], ["fern", "begonia", "aloe", "pelargonium"]),
    "w1-02": ("Fernery Corner", ["WWWWWWWWW",
                                 "F.P..P..F",
                                 "....F....",
                                 "..P...P..",
                                 ".B.....B.",
                                 "F...P...F"], ["fern", "fern-2", "begonia", "coleus", "aloe"]),
    "w1-03": ("Palm Walk", ["WWWWWWWWWW",
                            "F...P....F",
                            "..F....F..",
                            ".P.......P",
                            "....BB....",
                            "..P....P..",
                            "F........F"], ["palm", "fern", "orchid", "lemon", "aloe"]),
    "w1-04": ("The Long Bench", ["WWWWWWWW",
                                 "P.....P.",
                                 "BBBBBB..",
                                 "......P.",
                                 ".P......",
                                 "F..F..F."], ["orchid", "vanilla", "camellia", "agave"]),
    "w1-05": ("Lemon House", ["WWWWWWWWW",
                              "F.......F",
                              "..P...P..",
                              "....F....",
                              ".P.....P.",
                              "F...P...F"], ["camellia", "lemon", "orchid", "tomato", "agave"]),
    "w1-06": ("Two Piers", ["WWWWWWW",
                            "..P.P..",
                            "..F.F..",
                            ".......",
                            ".P...P.",
                            "......."], ["fern", "begonia", "aloe", "agave"]),
    "w1-07": ("Orchid Alcove", ["WWWWWWWW",
                                "WP....PW",
                                "W..F...W",
                                "W.P..P.W",
                                "W......W",
                                "F..BB..F"], ["orchid", "vanilla", "begonia", "pelargonium"]),
    "w1-08": ("Open Glass", ["........",
                             ".P....P.",
                             "........",
                             "...P....",
                             "........"], ["aloe", "agave", "tomato"]),
}

# panel levels (world 2) -- the w1 rooms with slots, used from s5 on
W2 = {
    "w2-01": ("Shade the Aloe", ["WWWWWWWW",
                                 "F..P...F",
                                 "..B.S...",
                                 ".P..SP..",
                                 "...S.B..",
                                 "F...P..F"], ["fern", "begonia", "aloe", "pelargonium"], 2),
    "w2-02": ("Fernery Screens", ["WWWWWWWWW",
                                  "F.P..P..F",
                                  "...SF....",
                                  "..P..SP..",
                                  ".B..S..B.",
                                  "F...P..SF"], ["fern", "fern-2", "begonia", "coleus", "aloe"], 2),
    "w2-03": ("Palm Walk Screens", ["WWWWWWWWWW",
                                    "F...P....F",
                                    "..F..S.F..",
                                    ".P.S.....P",
                                    "....BB.S..",
                                    "..P.S..P..",
                                    "F......S.F"], ["palm", "fern", "orchid", "lemon", "aloe"], 3),
    "w2-04": ("Lemon House Screens", ["WWWWWWWWW",
                                      "F.......F",
                                      "..P.S.P..",
                                      "...SF.S..",
                                      ".P.....P.",
                                      "F..SP...F"], ["camellia", "lemon", "orchid", "tomato", "agave"], 3),
}


def proto_tiles(grid):
    return "/".join(g.replace("P", "p") for g in grid)


def make_proto(n, name, grid, flora, origin=None, tiles=None, bom=False, extra_keys=None):
    rows = grid if origin != "bottom-left" else list(reversed(grid))
    d = {"lvl": n, "name": name, "size": [len(grid[0]), len(grid)], "tiles": tiles or proto_tiles(rows),
         "flora": flora, "sun": "equinox"}
    if origin:
        d["origin"] = origin
    if extra_keys:
        d.update(extra_keys)
    txt = json.dumps(d, indent=1, ensure_ascii=False) + "\n"
    return ("﻿" + txt) if bom else txt


# ---------------------------------------------------------------- writing
class Out:
    def __init__(self, root):
        self.root = root

    def text(self, rel, s):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)

    def json(self, rel, d):
        self.text(rel, json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def gen_random_level(rnd, lid, name, W, H, n_plants, n_slots, budget, want_unsolvable=False, tries=400):
    """procedural demo/big level. Solvable: quotas around a random target placement and the empty placement fails.
    Unsolvable: every plant can be satisfied on its own, but no placement satisfies all."""
    names = [s for s, _ in SPECIES]
    for _ in range(tries):
        g = [["." for _ in range(W)] for _ in range(H)]
        g[0] = ["W"] * W
        for c in (0, W - 1):
            for r in range(1, H, 3):
                g[r][c] = "F"
        free = [(c, r) for r in range(1, H) for c in range(W) if g[r][c] == "."]
        rnd.shuffle(free)
        k = 0
        for _ in range(max(1, W * H // 22)):
            c, r = free[k]; k += 1
            g[r][c] = "F"
        for _ in range(max(1, W * H // 30)):
            c, r = free[k]; k += 1
            g[r][c] = "B"
        pl = free[k:k + n_plants]; k += n_plants
        # slots next to plants (within 2 cells), so panels matter
        cand = [(c, r) for (c, r) in free[k:] if any(abs(c - pc) + abs(r - pr) <= 2 for pc, pr in pl)]
        if len(cand) < n_slots:
            continue
        sl = cand[:n_slots]
        for c, r in pl:
            g[r][c] = "P"
        for c, r in sl:
            g[r][c] = "S"
        grid = ["".join(row) for row in g]
        ids, seen = [], {}
        posorder = [(c, r) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "P"]
        for _p in posorder:
            base = rnd.choice(names)
            seen[base] = seen.get(base, 0) + 1
            ids.append(base if seen[base] == 1 else "%s-%d" % (base, seen[base]))
        d = v2(lid, name, grid, plants_from(grid, ids), slots_of(grid), budget)
        lv = Level(d)
        nt = len(NEAR_TIES)
        k_used = rnd.randint(max(1, budget - 1), budget)
        target = [(c, r, rnd.choice((0, 90, 180, 270))) for (c, r) in rnd.sample(lv.slots, k_used)]
        set_quotas(d, target, rnd, lo=(0.3, 0.8), hi=(0.2, 0.6))
        if want_unsolvable:
            # tighten one plant's minimum just above what it gets under the target, keeping it individually feasible
            ms = day_masks(Level(d), target)
            p = rnd.choice(d["plants"])
            p["min_hours"] = qround(hours(ms[p["id"]]) + 0.2)
            if p["min_hours"] >= p["max_hours"]:
                p["max_hours"] = qround(p["min_hours"] + 0.5)
        lv = Level(d)
        if len(NEAR_TIES) > nt:
            del NEAR_TIES[nt:]
            continue
        cnt, by, _s = solve(lv, 0)
        if len(NEAR_TIES) > nt:
            del NEAR_TIES[nt:]
            continue
        empty_ok = all(v["status"] == "ok" for v in day_report(lv).values())
        if want_unsolvable:
            if cnt != 0:
                continue
            # each plant individually satisfiable within the budget
            base, shade = solver_tables(lv)
            fine = True
            for pp in d["plants"]:
                okp = False
                opts = [None] + list(shade.keys())
                for o1 in opts:
                    m = base[pp["id"]] & ~(shade[o1][pp["id"]] if o1 else 0)
                    if pp["min_hours"] <= hours(m) <= pp["max_hours"]:
                        okp = True
                        break
                if not okp and budget >= 2:
                    for i1, o1 in enumerate(shade):
                        for o2 in list(shade)[i1 + 1:]:
                            if o1[:2] == o2[:2]:
                                continue
                            m = base[pp["id"]] & ~shade[o1][pp["id"]] & ~shade[o2][pp["id"]]
                            if pp["min_hours"] <= hours(m) <= pp["max_hours"]:
                                okp = True
                                break
                        if okp:
                            break
                fine = fine and okp
            if fine:
                return d
        else:
            if cnt >= 1 and not empty_ok and cnt <= 400:
                return d
    raise SystemExit("could not make level %s" % lid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=3121)
    a = ap.parse_args()
    o = Out(a.out)
    rnd = random.Random(a.seed)
    T = {}

    # ---------------- notes (Marisol's own words, rules only, no answers)
    o.text("samples/notes/proto_format.txt", PROTO_NOTE)
    o.text("samples/notes/level_format_v2.txt", V2_NOTE)
    o.text("samples/notes/shadow_rules.txt", SHADOW_NOTE)
    o.text("samples/notes/sun_and_day.txt", SUN_NOTE)
    o.text("samples/notes/panel_rules.txt", PANEL_NOTE)
    o.text("samples/notes/pack_format.txt", PACK_NOTE)
    o.text("samples/notes/playtest_feedback_demo.txt", FEEDBACK_NOTE)

    # ---------------- world 1 (v2) with quotas from the no-panel day
    w1 = {}
    for lid, (name, grid, ids) in W1.items():
        d = v2(lid, name, grid, plants_from(grid, ids))
        lv = Level(d)
        ms = day_masks(lv)
        for i, p in enumerate(d["plants"]):
            h = hours(ms[p["id"]])
            # every third plant deliberately mis-specified so a day check has failures to show
            if i % 3 == 1:
                p["min_hours"], p["max_hours"] = qround(h + 0.6), qround(h + 3.1)
            elif i % 3 == 2:
                p["min_hours"], p["max_hours"] = qround(max(0.3, h - 3.4)), qround(h - 0.7)
            else:
                p["min_hours"], p["max_hours"] = qround(max(0.3, h - 1.2)), qround(h + 1.3)
        w1[lid] = d
        o.json("samples/levels/world1/%s.json" % lid, d)

    # ---------------- prototype files (s1), made from world-1 rooms
    def flora_of(d, origin=None, minutes=True):
        out = []
        for p in d["plants"]:
            c, r = p["at"]
            y = r if origin != "bottom-left" else (len(d["grid"]) - 1 - r)
            out.append({"x": c, "y": y, "kind": p["id"].split("-")[0],
                        "need": int(round(p["min_hours"] * 60)), "burn": int(round(p["max_hours"] * 60))})
        return out

    protos = {}
    order = ["w1-01", "w1-02", "w1-03", "w1-04", "w1-05", "w1-06", "w1-07", "w1-08"]
    for i, lid in enumerate(order[:5], 1):
        d = w1[lid]
        origin = "bottom-left" if i == 5 else None
        protos["proto_%02d" % i] = (d, make_proto(i, d["name"], d["grid"], flora_of(d, origin), origin=origin,
                                                  bom=(i == 4)))
    # proto_06: valid, trailing "/" after the last row (old exporter quirk) and minute values as strings
    d6 = w1["w1-06"]
    fl6 = flora_of(d6)
    for f in fl6:
        f["need"], f["burn"] = str(f["need"]), str(f["burn"])
    protos["proto_06"] = (d6, make_proto(6, d6["name"], d6["grid"], fl6, tiles=proto_tiles(d6["grid"]) + "/"))
    # broken ones
    g7 = list(w1["w1-07"]["grid"]); g7[3] = g7[3][:-1]
    protos["proto_07"] = (None, make_proto(7, "Orchid Alcove (draft)", g7, flora_of(w1["w1-07"]), tiles=proto_tiles(g7)))
    fl8 = flora_of(w1["w1-05"]); fl8[2] = dict(fl8[2], x=4, y=3)      # (4,3) is the F pier
    protos["proto_08"] = (None, make_proto(8, "Lemon House (old)", w1["w1-05"]["grid"], fl8))
    fl9 = flora_of(w1["w1-08"]); fl9[1] = dict(fl9[1], need=420, burn=300)
    protos["proto_09"] = (None, make_proto(9, "Open Glass (old)", w1["w1-08"]["grid"], fl9))
    g10 = list(w1["w1-02"]["grid"]); g10[4] = g10[4][:3] + "X" + g10[4][4:]
    protos["proto_10"] = (None, make_proto(10, "Fernery (cat statue)", g10, flora_of(w1["w1-02"]), tiles=proto_tiles(g10)))
    for k, (_d, txt) in protos.items():
        o.text("samples/levels/proto/%s.json" % k, txt)
    T["s1"] = {
        "grids": {k: d["grid"] for k, (d, _t) in protos.items() if d},
        "convert_hours": {k: {p["id"]: [p["min_hours"], p["max_hours"]] for p in d["plants"]}
                          for k, (d, _t) in protos.items() if d},
        "invalid": {"proto_07": {"row": 4, "found": len(g7[3]), "expected": len(g7[0])},
                    "proto_08": {"plant": fl8[2]["kind"], "cell": [4, 3], "tile": "F"},
                    "proto_09": {"plant": fl9[1]["kind"], "need": 420, "burn": 300},
                    "proto_10": {"tile": "X", "row": 5, "col": 4}},
        "valid": ["proto_01", "proto_02", "proto_03", "proto_04", "proto_05", "proto_06"],
        "proto_05_origin": "bottom-left",
    }

    # ---------------- s2: single sun positions
    cases = [("w1-01", 180.0, 30.0), ("w1-03", 137.5, 25.0), ("w1-04", 241.3, 18.5), ("w1-06", 200.0, 12.0),
             ("w1-08", 160.0, 40.0), ("w1-02", 98.0, 9.0)]
    T["s2"] = {"cases": {}}
    for lid, az, el in cases:
        lv = Level(w1[lid])
        g = shadow_grid(lv, az, el)
        T["s2"]["cases"]["%s@%g/%g" % (lid, az, el)] = {"grid": g, "shaded_cells": sum(r.count(":") + r.count("p") for r in g),
                                                        "shaded_plants": [p["id"] for p in lv.plants
                                                                          if g[p["at"][1]][p["at"][0]] == "p"]}
    # check-time level: a conservatory not in her folder
    hid = v2("h-01", "Conservatory annex", ["WWWWWWWWWW",
                                             "W...P....W",
                                             "W.F...B..W",
                                             "W....P...W",
                                             "W.B...F..W",
                                             "W..P.....W",
                                             "F........F"], [])
    hid["plants"] = plants_from(hid["grid"], ["orchid", "fern", "aloe"])
    for p in hid["plants"]:
        p["min_hours"], p["max_hours"] = 2.1, 9.1
    o.json("check_inputs/h-01.json", hid)
    for az, el in ((150.0, 22.0), (228.0, 35.0)):
        g = shadow_grid(Level(hid), az, el)
        T["s2"]["cases"]["h-01@%g/%g" % (az, el)] = {"grid": g, "shaded_cells": sum(r.count(":") + r.count("p") for r in g)}
    T["s2"]["below_horizon"] = {"level": "w1-01", "az": 10.0, "el": -4.0}

    # ---------------- s3: whole day (spring, 52N)
    T["s3"] = {"days": {}, "sun_table": {}}
    for lid, d in w1.items():
        T["s3"]["days"][lid] = day_report(Level(d))
    for t in (6.0, 9.0, 12.0, 15.25, 19.75):
        az, el = sun("2025-03-20", 52.0, t)
        T["s3"]["sun_table"][hhmm(t)] = {"az": round(az, 3), "el": round(el, 3)}
    T["s3"]["declination_deg_2025-03-20"] = round(math.degrees(declination("2025-03-20")), 4)
    T["s3"]["h-01"] = day_report(Level(hid))

    # ---------------- s4: editor (edits applied to w1-06, render sizes)
    ed = json.loads(json.dumps(w1["w1-06"]))
    ed["grid"] = [list(r) for r in ed["grid"]]
    ed["grid"][3][3] = "B"          # paint a bench at col 3 row 3
    ed["grid"][5][3] = "P"          # drop a plant at col 3 row 5
    ed["grid"][2][2] = "."          # erase the west pier
    ed["grid"] = ["".join(r) for r in ed["grid"]]
    ed["plants"].append({"id": "camellia", "species": "Camellia japonica", "at": [3, 5], "min_hours": 3.4, "max_hours": 8.1})
    ed["plants"].sort(key=lambda p: (p["at"][1], p["at"][0]))
    T["s4"] = {"edited_w1-06": {"grid": ed["grid"], "plant": {"id": "camellia", "at": [3, 5], "min": 3.4, "max": 8.1},
                                "day": day_report(Level(ed))},
               "render_px": {lid: [Level(d).W * 32, Level(d).H * 32] for lid, d in w1.items()}}

    # ---------------- s5: panel levels (world 2)
    w2 = {}
    T["s5"] = {"levels": {}}
    for lid, (name, grid, ids, budget) in W2.items():
        d = v2(lid, name, grid, plants_from(grid, ids), slots_of(grid), budget)
        lv = Level(d)
        sl = lv.slots
        target = [(sl[0][0], sl[0][1], 90), (sl[1][0], sl[1][1], 180)] + ([(sl[2][0], sl[2][1], 270)] if budget >= 3 else [])
        set_quotas(d, target, rnd)
        w2[lid] = d
        o.json("samples/levels/world2/%s.json" % lid, d)
        lv = Level(d)
        T["s5"]["levels"][lid] = {"target": [list(t) for t in target], "day_with_target": day_report(lv, target),
                                  "day_empty": day_report(lv)}
    # shadow with one panel in each rotation (X1)
    lv = Level(w2["w2-01"])
    T["s5"]["rot_cases"] = {}
    pick = None
    for (saz, sel) in ((150.0, 17.0), (205.0, 21.0), (170.0, 14.0), (115.0, 19.0), (245.0, 16.0)):
        for s0 in lv.slots:
            gs = [tuple(shadow_grid(lv, saz, sel, [(s0[0], s0[1], rot)])) for rot in (0, 90, 180, 270)]
            if len(set(gs)) == 4:
                pick = (saz, sel, s0, gs)
                break
        if pick:
            break
    saz, sel, s0, gs = pick
    for rot, g in zip((0, 90, 180, 270), gs):
        T["s5"]["rot_cases"][str(rot)] = {"slot": list(s0), "az": saz, "el": sel, "grid": list(g)}
    # playtest saves with panels placed (some invalid) -> check_inputs + samples
    bad = {
        "bad_not_slot.json": dict(w2["w2-01"], panels=[{"at": [2, 2], "rot": 90}]),     # (2,2) is the bench
        "bad_rot45.json": dict(w2["w2-01"], panels=[{"at": list(lv.slots[0]), "rot": 45}]),
        "bad_over_budget.json": dict(w2["w2-01"], panels=[{"at": list(s), "rot": 0} for s in lv.slots[:3]]),
        "bad_two_in_slot.json": dict(w2["w2-01"], panels=[{"at": list(lv.slots[0]), "rot": 0},
                                                         {"at": list(lv.slots[0]), "rot": 180}]),
    }
    for fn, d in bad.items():
        o.json("check_inputs/panels/%s" % fn, d)
    T["s5"]["invalid"] = {"bad_not_slot.json": "2,2 bench", "bad_rot45.json": "rot 45",
                          "bad_over_budget.json": "3 panels > budget 2", "bad_two_in_slot.json": "two panels in one slot"}
    good = dict(w2["w2-02"], panels=[{"at": [3, 2], "rot": 90}, {"at": [5, 3], "rot": 0}])
    o.json("check_inputs/panels/good_w2-02.json", good)
    T["s5"]["good_w2-02"] = day_report(Level(good), [(3, 2, 90), (5, 3, 0)])

    # ---------------- s6: seasons
    T["s6"] = {"seasons": {}, "sun": {}}
    sea = {}
    for season in ("spring", "summer", "autumn", "winter"):
        d = json.loads(json.dumps(w1["w1-05"]))
        d["id"] = "w1-05-%s" % season
        d["name"] = "Lemon House (%s)" % season
        d = {k: d[k] for k in ("format", "version", "id", "name", "width", "height")} | {"season": season} | \
            {k: d[k] for k in ("grid", "plants")}
        sea[season] = d
        o.json("samples/levels/seasons/lemon_house_%s.json" % season, d)
        T["s6"]["seasons"][season] = day_report(Level(d))
    dated = dict(sea["spring"], id="w1-05-may", name="Lemon House (1 May)", date="2025-05-01")
    dated.pop("season")
    o.json("samples/levels/seasons/lemon_house_1may.json", dated)
    T["s6"]["seasons"]["date_2025-05-01"] = day_report(Level(dated))
    for date in ("2025-06-21", "2025-12-21"):
        for t in (6.0, 8.0, 12.0, 19.75):
            az, el = sun(date, 52.0, t)
            T["s6"]["sun"]["%s %s" % (date, hhmm(t))] = {"az": round(az, 3), "el": round(el, 3)}
    # June morning shadow falls to the south-west of the pier (sun north of east)
    lvs = Level(sea["summer"])
    az, el = sun("2025-06-21", 52.0, 6.5)
    T["s6"]["june_0630_grid"] = {"az": round(az, 4), "el": round(el, 4), "grid": shadow_grid(lvs, az, el)}
    lat = dict(sea["winter"], id="h-lat40", name="Lemon House (Seville test)", latitude=37.4)
    o.json("check_inputs/h-lat37.json", lat)
    T["s6"]["lat37_winter"] = day_report(Level(lat))

    # ---------------- s7: playtest saves that fail -> explain
    T["s7"] = {}
    def failing_try(lid, n, want_under):
        lv = Level(w2[lid])
        import itertools
        for combo in itertools.combinations(lv.slots, n):
            for rots in itertools.product((0, 90, 180, 270), repeat=n):
                pan = [(c, r, rot) for (c, r), rot in zip(combo, rots)]
                st = [v["status"] for v in day_report(lv, pan).values()]
                if "ok" in st and (("under" in st) if want_under else ("over" in st)):
                    return pan
        raise SystemExit("no failing try for " + lid)
    saves = {"w2-01_try3.json": ("w2-01", [(lambda s: (s[0], s[1], 0))(Level(w2["w2-01"]).slots[0])]),
             "w2-03_try1.json": ("w2-03", failing_try("w2-03", 2, True)),
             "w2-04_try2.json": ("w2-04", [(c, r, 90) for c, r in Level(w2["w2-04"]).slots[1:4]])}
    for fn, (lid, pan) in saves.items():
        d = dict(w2[lid], panels=[{"at": [c, r], "rot": rot} for c, r, rot in pan])
        o.json("samples/levels/playtests/%s" % fn, d)
        lv = Level(d)
        T["s7"][fn] = {"day": day_report(lv, pan), "explain": explain(lv, pan)}

    # ---------------- s8: demo pack (16 levels, two unsolvable)
    T["s8"] = {"demo": {}}
    demo_names = ["First Light", "Morning Bench", "The Lean-to", "Fern Shade", "Citrus Row", "Noon Glare",
                  "Pier Shadows", "Two Screens", "Orchid Shelf", "Long Afternoon", "Palm Court", "The Cactus Bed",
                  "West Window", "Tomato House", "Low Sun", "Evening Glass"]
    unsolv = {7, 13}
    for i, nm in enumerate(demo_names, 1):
        lid = "demo-%02d" % i
        W, H = (8 + i % 3, 7 + (i % 2))
        budget = 2 if i <= 6 else 3
        d = gen_random_level(rnd, lid, nm, W, H, 4 + i % 2, 6 + i % 3, budget, want_unsolvable=(i in unsolv))
        o.json("samples/levels/demo/%s.json" % lid, d)
        cnt, by, sols = solve(Level(d), 3)
        T["s8"]["demo"][lid] = {"solutions": cnt, "by_panels": {str(k): v for k, v in sorted(by.items())},
                                "min_panels": (min(by) if by else None), "examples": [[list(x) for x in s] for s in sols],
                                "slots": len(Level(d).slots), "budget": budget}
    hs = gen_random_level(rnd, "h-solve", "Hidden Solve", 9, 8, 5, 7, 3)
    o.json("check_inputs/h-solve.json", hs)
    cnt, by, sols = solve(Level(hs), 1)
    T["s8"]["h-solve"] = {"solutions": cnt, "min_panels": min(by) if by else None,
                          "by_panels": {str(k): v for k, v in sorted(by.items())}}
    for lid in w2:
        cnt, by, _s = solve(Level(w2[lid]), 0)
        T["s8"].setdefault("world2", {})[lid] = {"solutions": cnt, "min_panels": min(by) if by else None,
                                                 "by_panels": {str(k): v for k, v in sorted(by.items())}}

    # ---------------- s9: 12x12 levels
    T["s9"] = {"big": {}}
    for i in range(1, 5):
        lid = "big-%02d" % i
        d = gen_random_level(rnd, lid, ["Great Palm House", "The Orangery", "Victoria Regia House", "Temperate House"][i - 1],
                             12, 12, 8, 14, 4)
        o.json("samples/levels/big/%s.json" % lid, d)
        cnt, by, _s = solve(Level(d), 0)
        T["s9"]["big"][lid] = {"solutions": cnt, "min_panels": min(by) if by else None,
                               "by_panels": {str(k): v for k, v in sorted(by.items())},
                               "configs_searched_upper_bound": sum(math.comb(14, k) * 4 ** k for k in range(5))}
    hb = gen_random_level(rnd, "h-big", "Hidden Big", 12, 12, 8, 14, 4)
    o.json("check_inputs/h-big.json", hb)
    cnt, by, _s = solve(Level(hb), 0)
    T["s9"]["h-big"] = {"solutions": cnt, "min_panels": min(by) if by else None}

    # ---------------- s10: pack manifest truth (demo pack)
    man = []
    for lid, t in T["s8"]["demo"].items():
        if t["solutions"]:
            man.append({"id": lid, "solutions": t["solutions"], "min_panels": t["min_panels"], "stars": stars(t["solutions"])})
    T["s10"] = {"pack_levels": man, "refused": [l for l, t in T["s8"]["demo"].items() if t["solutions"] == 0],
                "stars_rule": "1-4 solutions = 3 stars, 5-19 = 2, 20+ = 1"}

    T["near_ties"] = len(NEAR_TIES)
    if NEAR_TIES:
        print("near ties:", NEAR_TIES[:10], file=sys.stderr)
        raise SystemExit("near ties in truth: change a level")
    o.json("truth/truth.json", T)
    print("ok", file=sys.stderr)


PROTO_NOTE = """Old prototype level files (the Godot jam build, 2024)
=====================================================

Written by the GDScript exporter in the jam prototype. Nobody has touched it since, so it has habits:

- "lvl"   level number
- "size"  [width, height] in cells
- "tiles" all rows in one string, rows separated by "/". Row order is north first, unless the file
          says "origin": "bottom-left" -- then the first row in the string is the SOUTH row and flora "y"
          counts from the south too (Ines exported a couple from her tablet build like that).
- tile letters: W brick back wall, F cast-iron frame pier, B potting bench, p plant, . glass floor
- "flora" one entry per plant: x, y (cell), kind, need and burn in MINUTES of sun per day
          (need = at least, burn = at most before the leaves scorch). Some exports wrote the minutes
          as strings ("150"), same meaning.
- "sun"   always "equinox" in the jam build.

Things I know are wrong in some of them: a row that is one cell short, a plant entry pointing at a
pier, a plant that needs more than it can take, and a cat statue tile "X" Ines added for fun that the
game never had. Those files should be refused with what is wrong and where, not loaded half-way.
Sometimes the exporter wrote a byte-order mark at the start, and sometimes a "/" after the last row.
"""

V2_NOTE = """Level format v2 (what the game will load from now on)
====================================================

{
  "format": "glasshouse-level", "version": 2,
  "id": "w1-03", "name": "Palm Walk",
  "width": 10, "height": 7,
  "grid": ["WWWWWWWWWW", "F...P....F", ...],     row 0 = north, column 0 = west, one cell = 1 m
  "plants": [ {"id": "palm", "species": "Kentia palm", "at": [col, row],
               "min_hours": 3.4, "max_hours": 6.2}, ... ],
  optional: "season" (spring|summer|autumn|winter) or "date" (YYYY-MM-DD), "latitude" (deg N),
            "slots": [[col, row], ...], "panel_budget": n, "panels": [{"at": [col, row], "rot": 0|90|180|270}]
}

Grid letters: W brick back wall, F cast-iron frame pier, B potting bench, P plant, S panel slot,
. glass-roofed floor. Plant ids are unique within a level. Hours are sun-hours per day.
Keep key order and 2-space indentation when writing files back, Ines diffs them in git.
"""

SHADOW_NOTE = """How shade works in the game (my rules, from the design doc)
==========================================================

Heights: brick back wall 4.0 m, frame pier 3.0 m, potting bench 0.9 m. Glass shades nothing, plants
shade nothing, an empty slot shades nothing.

A cell is in shade when the straight line from the CENTRE of that cell (at floor level) towards the sun
passes through a wall, pier or bench lower than that thing's height. For a whole block, use the height of
the line where it enters the block's square. Only the cell centre counts, not "any part of the cell".
If the sun is at or below the horizon, nothing is lit.

Sun direction: azimuth in degrees clockwise from north (90 = east, 180 = south), elevation in degrees
above the horizon. North is the top of the grid.

Worked example I did on paper (not a real level): a single pier at column 2, row 1 in an empty 4x4
room, sun due south (azimuth 180) at elevation 45: the pier's shadow reaches 3 m north, so with the pier
in row 1 only the cell north of it (column 2, row 0) is in shade. At elevation 30 it is still only that
cell, because there is no row above row 0.

Text view I want: the level's grid, with every shaded floor cell as ':' , a shaded plant as 'p' and a
shaded slot as 's'. Walls, piers and benches print as their own letter.
"""

SUN_NOTE = """Sun and the day
===============

The game is set in an English Victorian glasshouse at 52 deg N. Clock times in levels are sundial time
(local apparent solar time): noon is when the sun is due south, so the hour angle is 15 deg per hour from
noon. Use the NOAA "General Solar Position Calculations" formulas: fractional year
gamma = 2*pi/365*(day_of_year - 1) (taken at 12:00 for the whole day), declination from the NOAA series,
elevation = asin(sin(lat)sin(dec) + cos(lat)cos(dec)cos(ha)), azimuth from north. No refraction.

A day is 06:00 to 20:00 in 15-minute steps: look at 06:00, 06:15, ... 19:45, and every step where the plant
is lit counts a quarter of an hour. A plant passes when min_hours <= hours <= max_hours.

Seasons for levels: spring = 20 March 2025, summer = 21 June, autumn = 22 September, winter = 21 December.
A level can give an exact "date" instead, and a "latitude" if it is not 52.
"""

PANEL_NOTE = """Shade panels
============

A panel is a 2.0 m tall canvas screen that the player hangs on ONE edge of a slot cell ('S').
rot 0 = on the north edge of the slot, 90 = east edge, 180 = south edge, 270 = west edge. It is as wide as
the cell and thin: it shades a cell when the line from that cell's centre to the sun crosses the panel's
edge below 2.0 m. Only slots can hold a panel, one panel per slot, rotations only in 90 degree steps, and
never more panels than the level's panel_budget. Panels shade plants and floor like anything else.
"""

PACK_NOTE = """What the Godot build loads for a level pack
==========================================

A folder with pack.json and the level files next to it. pack.json:

{ "pack": "demo", "version": 1,
  "levels": [ {"file": "level-01.json", "id": "level-01", "name": "...", "solutions": N, "min_panels": k,
               "stars": 1|2|3, "replay": "replays/level-01.json"}, ... ] }

stars (difficulty shown in the level select): 1-4 solutions = 3 stars, 5-19 = 2 stars, 20 or more = 1 star.
A replay is one known solution as the list of panel placements in the order the hint system shows them:
[{"at": [col, row], "rot": 90}, ...]. Every level in a pack must have at least one solution.
"""

FEEDBACK_NOTE = """Steam Next Fest demo -- feedback that matters
=============================================

- "Level 7 (Pier Shadows) is impossible?? tried for an hour" (3 reports)
- "Tomato House (14) cannot be done, something always burns or starves" (2 reports)
- "Loved First Light"
I checked two levels by hand in the game and missed these. Never again.
"""


if __name__ == "__main__":
    main()
