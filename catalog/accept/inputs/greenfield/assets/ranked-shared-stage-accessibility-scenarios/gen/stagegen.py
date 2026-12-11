#!/usr/bin/env python3
"""Femi's venue/ folder for sightcheck (ranked-shared-stage-accessibility-scenarios) + truth. Stdlib only, deterministic.

  python3 -I gen/stagegen.py --out samples --truth truth --check-inputs check_inputs

Layouts are Femi's own JSON export from the venue CAD (millimetres, plan x east from the stage lip, y north from the
south wall, z up from the hall floor). Truth is computed here with the rules written in venue/README_femi.txt:
C-value (closed form) per seated row and wheelchair bay, obstruction clearance over furniture in a bay's sightline,
step-free routes (width >= 1200 mm, gradient <= 1:12) by Dijkstra on the corridor graph, time windows
[from, until), turn words from the heading change, width tolerances.
"""
import argparse
import csv
import heapq
import json
import math
from pathlib import Path

SEATED_EYE, STANDING_EYE, WHEELCHAIR_EYE = 1200, 1600, 1250        # mm above the floor the person is on
SEATED_EYE_X, WHEELCHAIR_EYE_X, STANDING_EYE_X = 450, 600, 300      # mm behind the row/bay front edge
MIN_WIDTH, MAX_GRADIENT = 1200, 1 / 12
OPERATOR_TOP = 1750                                                  # FOH desk with a standing operator


def hall_a(rev):
    """rev 1: stage, three riser rows, two doors. rev 2: full access layout. rev 3: rev 2 + surveyed tolerances."""
    L = {"venue": "Hall A, Brennick Leisure Centre (4-court sports hall)", "drawing": f"FA-HALLA-{rev:02d}",
         "units": "mm", "exported_by": "venue CAD -> sightcheck JSON (Femi's export script)", "revision": rev,
         "hall": {"x_from": -7000, "x_to": 31000, "y_from": 0, "y_to": 18000},
         "stage": {"lip_x": 0, "depth": 6000, "y_from": 3000, "y_to": 15000, "height": 1000},
         "standing_rows": [], "riser_rows": [], "bays": [], "doors": [], "nodes": [], "corridors": []}
    nrows = 3 if rev == 1 else 6
    for i in range(nrows):
        L["riser_rows"].append({"id": f"R{i + 1}", "front_x": 7600 + 850 * i, "tread": 850, "floor_z": 900 + 300 * i,
                                "y_from": 3000, "y_to": 15000, "in_front": "S3" if i == 0 else f"R{i}"})
    L["doors"] = [{"id": "D1", "name": "main entrance", "x": 30000, "y": 9000, "clear_width": 1800, "clear_height": 2100},
                  {"id": "D2", "name": "side door (get-in)", "x": 12000, "y": 0, "clear_width": 2400, "clear_height": 3000}]
    if rev == 1:
        return L
    L["stage"]["height_options"] = [1000, 1200]
    L["standing_rows"] = [{"id": f"S{i + 1}", "front_x": 1200 + 900 * i, "depth": 900, "floor_z": 0,
                           "y_from": 3000, "y_to": 15000} for i in range(3)]
    L["bays"] = [{"id": "W1", "front_x": 4400, "depth": 1400, "y_from": 1800, "y_to": 4200, "floor_z": 800, "in_front": "S3",
                  "spaces": 2, "note": "platform, ramp from the south end of the cross aisle"},
                 {"id": "W2", "front_x": 4400, "depth": 1400, "y_from": 13800, "y_to": 16200, "floor_z": 0, "in_front": "S3",
                  "spaces": 2, "note": "on the hall floor"}]
    L["doors"].append({"id": "D3", "name": "fire exit (north)", "x": 4000, "y": 18000, "clear_width": 1200,
                       "clear_height": 2100})
    L["nodes"] = [
        {"id": "D1", "x": 30000, "y": 9000, "landmark": "the main entrance doors"},
        {"id": "D2", "x": 12000, "y": 0, "landmark": "the side door"},
        {"id": "D3", "x": 4000, "y": 18000, "landmark": "the north fire exit"},
        {"id": "N1", "x": 26000, "y": 9000, "landmark": "the bar counter"},
        {"id": "N2", "x": 26000, "y": 1500, "landmark": "the merchandise table in the south-east corner"},
        {"id": "N3", "x": 26000, "y": 16500, "landmark": "the toilets in the north-east corner"},
        {"id": "N4", "x": 12000, "y": 1500, "landmark": "the inside of the side door"},
        {"id": "N5", "x": 6700, "y": 1500, "landmark": "the south end of the cross aisle"},
        {"id": "N6", "x": 6700, "y": 9000, "landmark": "the foot of the riser steps"},
        {"id": "N7", "x": 6700, "y": 16500, "landmark": "the north end of the cross aisle"},
        {"id": "N8", "x": 4000, "y": 16500, "landmark": "the inside of the fire exit"},
        {"id": "W1", "x": 5100, "y": 3000, "landmark": "wheelchair platform W1"},
        {"id": "W2", "x": 5100, "y": 15000, "landmark": "wheelchair bay W2"}]
    C = [("C1", "D1", "N1", 3000, None, "foyer"), ("C2", "N1", "N2", 2400, None, "back of the hall, south"),
         ("C3", "N1", "N3", 2000, None, "back of the hall, north"), ("C4", "N2", "N4", 1500, None, "south aisle"),
         ("C5", "N4", "N5", 1500, None, "south aisle, front"), ("C6", "N3", "N7", 1400, None, "north aisle"),
         ("C8", "N5", "N6", 1800, None, "cross aisle, south half"), ("C9", "N6", "N7", 1800, None, "cross aisle, north half"),
         ("C10", "N7", "N8", 1600, None, "fire exit lobby"), ("RA1", "N5", "W1", 1200, {"length": 10200, "rise": 800},
                                                                "ramp to W1 (dog-leg, two landings)"),
         ("C11", "N7", "W2", 1250, None, "gap between the riser end and the PA wing"),
         ("E2", "D2", "N4", 2400, None, "side door threshold"),
         ("E3", "D3", "N8", 1800, {"length": 1500, "rise": 150}, "external ramp at the fire exit")]
    for cid, a, b, w, ramp, desc in C:
        c = {"id": cid, "from": a, "to": b, "clear_width": w, "desc": desc}
        if ramp:
            c.update(ramp)
        if rev == 3 and cid in ("C11", "C6"):
            c["width_tol"] = 100
            c["survey_note"] = "tape measure past the PA wing" if cid == "C11" else "guessed from the photo"
        L["corridors"].append(c)
    return L


def marquee():
    """hidden: a 15 x 30 m marquee; lower stage, steeper risers, one bay on a 0.45 m platform behind seated rows."""
    L = {"venue": "Marquee B, riverside field", "units": "mm", "revision": 1,
         "stage": {"lip_x": 0, "depth": 5000, "y_from": 2500, "y_to": 12500, "height": 800, "height_options": [800, 1000]},
         "standing_rows": [], "riser_rows": [], "doors": [], "nodes": [], "corridors": []}
    L["riser_rows"] = [{"id": f"R{i + 1}", "front_x": 4000 + 800 * i, "tread": 800, "floor_z": 0 if i == 0 else 380 * i,
                        "y_from": 2500, "y_to": 12500, "in_front": None if i == 0 else f"R{i}"} for i in range(8)]
    L["bays"] = [{"id": "W1", "front_x": 3000, "depth": 1400, "y_from": 1000, "y_to": 2400, "floor_z": 450, "in_front": None},
                 {"id": "W2", "front_x": 10800, "depth": 1400, "y_from": 11100, "y_to": 12500, "floor_z": 3040, "in_front": "R8"}]
    return L


# ------------------------------------------------------------------------------------------------ sightlines
def eye(L, pid):
    for r in L.get("standing_rows", []):
        if r["id"] == pid:
            return r["front_x"] + STANDING_EYE_X, r["floor_z"] + STANDING_EYE
    for r in L.get("riser_rows", []):
        if r["id"] == pid:
            return r["front_x"] + SEATED_EYE_X, r["floor_z"] + SEATED_EYE
    for b in L.get("bays", []):
        if b["id"] == pid:
            return b["front_x"] + WHEELCHAIR_EYE_X, b["floor_z"] + WHEELCHAIR_EYE
    raise KeyError(pid)


def line_at(ex, ez, f, x):
    """height of the sightline from the eye (ex, ez) to the focal point (0, f) at plan distance x."""
    return f + (ez - f) * x / ex


def cvalue(L, pid, stage):
    ex, ez = eye(L, pid)
    pos = next(p for p in L["riser_rows"] + L["bays"] if p["id"] == pid)
    if not pos.get("in_front"):
        return None
    fx, fz = eye(L, pos["in_front"])
    return line_at(ex, ez, stage, fx) - fz


def rating(c):
    if c is None:
        return "front"
    return "good" if c >= 120 else "acceptable" if c >= 90 else "minimum" if c >= 60 else "fail"


def obstruction(L, bay, stage, foh):
    """clearance (mm) of the bay's sightline over a FOH desk in its plan strip, or None if the desk is not in it."""
    if not foh:
        return None
    b = next(x for x in L["bays"] if x["id"] == bay)
    if foh["y_to"] <= b["y_from"] or foh["y_from"] >= b["y_to"]:
        return None
    ex, ez = eye(L, bay)
    if foh["x_from"] >= ex:
        return None
    xs = [foh["x_from"], min(foh["x_to"], ex)]
    return min(line_at(ex, ez, stage, x) for x in xs) - foh["top_z"]


def cvalue_rows(L, stages, foh=None):
    rows = []
    for p in L["riser_rows"] + L["bays"]:
        for s in stages:
            c = cvalue(L, p["id"], s)
            o = obstruction(L, p["id"], s, foh) if p in L["bays"] else None
            worst = min([v for v in (c, o) if v is not None], default=None)
            rows.append([p["id"], f"{s / 1000:.1f}", "" if c is None else round(c), "" if o is None else round(o),
                         rating(worst)])
    return rows


# ------------------------------------------------------------------------------------------------ routes
def node_xy(L):
    return {n["id"]: (n["x"], n["y"]) for n in L["nodes"]}


def clen(L, c):
    if "length" in c:
        return c["length"]
    xy = node_xy(L)
    (ax, ay), (bx, by) = xy[c["from"]], xy[c["to"]]
    return math.hypot(bx - ax, by - ay)


def overlap_width(c, L, foh):
    """width taken out of a corridor strip by the desk footprint (perpendicular overlap where the rectangles meet)."""
    if not foh:
        return 0
    xy = node_xy(L)
    (ax, ay), (bx, by) = xy[c["from"]], xy[c["to"]]
    w = c["clear_width"] / 2
    if ax == bx:      # north-south strip
        sx = (ax - w, ax + w)
        sy = (min(ay, by), max(ay, by))
        if foh["y_to"] <= sy[0] or foh["y_from"] >= sy[1]:
            return 0
        return max(0, min(sx[1], foh["x_to"]) - max(sx[0], foh["x_from"]))
    if ay == by:      # east-west strip
        sy = (ay - w, ay + w)
        sx = (min(ax, bx), max(ax, bx))
        if foh["x_to"] <= sx[0] or foh["x_from"] >= sx[1]:
            return 0
        return max(0, min(sy[1], foh["y_to"]) - max(sy[0], foh["y_from"]))
    return 0


def widths(L, foh=None):
    return {c["id"]: c["clear_width"] - overlap_width(c, L, foh) for c in L["corridors"]}


def usable(L, c, t=None, timing=(), closed=(), foh=None, width_case="nominal"):
    w = widths(L, foh)[c["id"]]
    tol = c.get("width_tol", 0)
    w = w - tol if width_case == "low" else w + tol if width_case == "high" else w
    if w < MIN_WIDTH:
        return False
    if "rise" in c and c["rise"] / c["length"] > MAX_GRADIENT + 1e-9:
        return False
    for el in (c["id"], c["from"], c["to"]):
        if el in closed:
            return False
        for (e, a, b) in timing:
            if e == el and t is not None and a <= t < b:
                return False
    return True


def route(L, bay, doors=None, **kw):
    """shortest usable route from any accessible door (or the given ones) to the bay: (door, [nodes], length) or None."""
    doors = doors or [d["id"] for d in L["doors"]]
    adj = {}
    for c in L["corridors"]:
        if usable(L, c, **kw):
            ln = clen(L, c)
            adj.setdefault(c["from"], []).append((c["to"], ln))
            adj.setdefault(c["to"], []).append((c["from"], ln))
    best = None
    for d in doors:
        if any(d == e and kw.get("t") is not None and a <= kw["t"] < b for e, a, b in kw.get("timing", ())) or d in kw.get("closed", ()):
            continue
        dist, prev, pq = {d: 0}, {}, [(0, d)]
        while pq:
            dd, u = heapq.heappop(pq)
            if dd > dist[u]:
                continue
            for v, ln in sorted(adj.get(u, [])):
                if dd + ln < dist.get(v, 1e18) - 1e-9:
                    dist[v], prev[v] = dd + ln, u
                    heapq.heappush(pq, (dd + ln, v))
        if bay in dist:
            path = [bay]
            while path[-1] != d:
                path.append(prev[path[-1]])
            cand = (dist[bay], d, list(reversed(path)))
            if best is None or cand[0] < best[0] - 1e-9:
                best = cand
    if best is None:
        return None
    return best[1], best[2], best[0]


def turns(L, path):
    xy = node_xy(L)
    out = [(1, path[0], "start")]
    for i in range(1, len(path) - 1):
        (ax, ay), (bx, by), (cx, cy) = xy[path[i - 1]], xy[path[i]], xy[path[i + 1]]
        h1, h2 = (bx - ax, by - ay), (cx - bx, cy - by)
        ang = math.degrees(math.atan2(h1[0] * h2[1] - h1[1] * h2[0], h1[0] * h2[0] + h1[1] * h2[1]))
        out.append((i + 1, path[i], "straight" if abs(ang) < 20 else "left" if ang > 0 else "right"))
    out.append((len(path), path[-1], "arrive"))
    return out


def hm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def write_csv(p, header, rows):
    with open(p, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def dump(p, obj):
    p.write_text(json.dumps(obj, indent=2) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="samples")
    ap.add_argument("--truth", default="truth")
    ap.add_argument("--check-inputs", default="check_inputs")
    a = ap.parse_args()
    V, TR, CI = Path(a.out) / "venue", Path(a.truth), Path(a.check_inputs)
    for d in (V, TR, CI):
        d.mkdir(parents=True, exist_ok=True)
    T = {}
    r1, r2, r3 = hall_a(1), hall_a(2), hall_a(3)
    dump(V / "hall_a_rev01.json", r1)
    dump(V / "hall_a_rev02.json", r2)
    dump(V / "hall_a_rev03_survey.json", r3)
    dump(CI / "marquee_b.json", marquee())

    # s1 summary of rev 1 (metres)
    rows = [["stage", "stage", 12.0, 6.0, 1.0]]
    rows += [[r["id"], "riser_row", (r["y_to"] - r["y_from"]) / 1000, r["tread"] / 1000, r["floor_z"] / 1000] for r in r1["riser_rows"]]
    rows += [[d["id"], "door", d["clear_width"] / 1000, "", d["clear_height"] / 1000] for d in r1["doors"]]
    write_csv(TR / "summary_rev01.csv", ["id", "kind", "width_m", "depth_m", "height_m"], rows)

    # s2 routes with no timing
    rr = []
    for bay in ("W1", "W2"):
        d, p, ln = route(r2, bay)
        w = widths(r2)
        cs = [c for c in r2["corridors"] if (c["from"], c["to"]) in zip(p, p[1:]) or (c["to"], c["from"]) in zip(p, p[1:])]
        rr.append([bay, d, ">".join(p), round(ln / 1000, 1), min(w[c["id"]] for c in cs) / 1000])
    write_csv(TR / "routes_rev02.csv", ["bay", "door", "route", "length_m", "min_width_m"], rr)

    # s3 C-values
    write_csv(TR / "cvalues_rev02.csv", ["position", "stage_m", "c_mm", "obstruction_mm", "rating"], cvalue_rows(r2, [1000, 1200]))
    write_csv(TR / "cvalues_marquee_b.csv", ["position", "stage_m", "c_mm", "obstruction_mm", "rating"],
              cvalue_rows(marquee(), [800, 1000]))
    (V / "sightline_notes.md").write_text(
        "# Sightline notes (Femi, hand calc for Hall A rev 02)\n\n"
        "Focal point = stage lip (front edge), at stage height, straight ahead of the seat (plan y unchanged).\n"
        "Eyes: seated 1200 mm above the row floor, 450 mm behind the row front edge; standing 1600 mm, 300 mm behind;\n"
        "wheelchair user 1250 mm above the bay floor, 600 mm behind the bay front edge.\n\n"
        "C = height of my sightline where it passes over the eye of the person in front, minus their eye height.\n"
        "With D = my eye's distance from the lip, d = theirs, E = my eye height, e = theirs, F = stage height:\n\n"
        "    C = F + (E - F) * d / D - e\n\n"
        "Bands we use: >= 120 good, 90-119 acceptable, 60-89 minimum, < 60 fail. Front rows (nobody in front): n/a.\n"
        "Wheelchair bays are checked against the people in front STANDING (gig rule), seated rows against the row in\n"
        "front as laid out (R1 against standing row S3).\n\n"
        "Row R2 by hand, 1.0 m stage:\n"
        f"  D = 8450 + 450 = {8450 + 450} mm, E = 1200 + 1200 = 2400 mm; d = 7600 + 450 = 8050 mm, e = 900 + 1200 = 2100 mm\n"
        f"  C = 1000 + 1400 * 8050 / 8900 - 2100 = {1000 + 1400 * 8050 / 8900 - 2100:.0f} mm  -> good\n\n"
        "(the risers step 300 mm a row; the supplier says that's the max for this deck system)\n")
    T["s3_r2_1000"] = round(cvalue(r2, "R2", 1000))

    # s4 timing
    timing_rows = [("D2", "13:00", "16:30", "truss lift parked in the side doorway"),
                   ("C8", "14:00", "14:40", "cable crossing being laid across the cross aisle"),
                   ("C6", "15:00", "15:45", "flight cases staged in the north aisle")]
    with open(V / "getin_timing.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["element", "blocked_from", "blocked_until", "reason"])
        w.writerows(timing_rows)
    timing = [(e, hm(f), hm(u)) for e, f, u, _ in timing_rows]
    trows = []
    for t in ("14:15", "15:15", "16:00", "16:30"):
        for bay in ("W1", "W2"):
            r = route(r2, bay, t=hm(t), timing=timing)
            trows.append([t, bay] + (["NONE", "", ""] if r is None else [r[0], ">".join(r[1]), round(r[2] / 1000, 1)]))
    write_csv(TR / "routes_timed.csv", ["time", "bay", "door", "route", "length_m"], trows)
    hidden_timing = [("D2", "13:00", "16:30", "truss lift"), ("C6", "15:00", "15:30", "flight cases"),
                     ("C9", "15:00", "15:40", "PA wing being flown")]
    with open(CI / "getin_timing_day2.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["element", "blocked_from", "blocked_until", "reason"])
        w.writerows(hidden_timing)
    ht = [(e, hm(f), hm(u)) for e, f, u, _ in hidden_timing]
    hrows = []
    for t in ("15:10", "15:35", "15:50"):
        for bay in ("W1", "W2"):
            r = route(r2, bay, t=hm(t), timing=ht)
            hrows.append([t, bay] + (["NONE", "", ""] if r is None else [r[0], ">".join(r[1]), round(r[2] / 1000, 1)]))
    write_csv(TR / "routes_timed_day2.csv", ["time", "bay", "door", "route", "length_m"], hrows)

    # s5 FOH options
    foh = {"A": {"x_from": 6100, "x_to": 7300, "y_from": 8000, "y_to": 10000, "top_z": OPERATOR_TOP,
                 "where": "centre of the cross aisle, in front of the riser steps"},
           "B": {"x_from": 3600, "x_to": 4300, "y_from": 1800, "y_to": 3600, "top_z": OPERATOR_TOP,
                 "where": "south edge of the standing area, in front of W1"},
           "C": {"x_from": 14000, "x_to": 15200, "y_from": 8000, "y_to": 10000, "top_z": OPERATOR_TOP,
                 "where": "on the floor behind the risers"}}
    dump(V / "foh_options.json", {"units": "mm", "note": "desk 2000 x 1200 (B: 700 deep, side-on), operator standing; "
                                  "top_z = top of the operator's head", "options": {k: foh[k] for k in ("A", "B")}})
    wrows, vrows = [], []
    for opt in ("none", "A", "B"):
        f = foh.get(opt)
        for cid, w in widths(r2, f).items():
            wrows.append([opt, cid, w / 1000])
        for row in cvalue_rows(r2, [1000, 1200], f):
            if row[0].startswith("W"):
                vrows.append([opt] + row)
    write_csv(TR / "foh_widths.csv", ["option", "corridor", "clear_width_m"], wrows)
    write_csv(TR / "foh_bay_views.csv", ["option", "bay", "stage_m", "c_mm", "obstruction_mm", "rating"], vrows)
    frows = []
    for opt in ("A", "B"):
        for bay in ("W1", "W2"):
            r = route(r2, bay, foh=foh[opt])
            frows.append([opt, bay, r[0], ">".join(r[1]), round(r[2] / 1000, 1)])
    write_csv(TR / "foh_routes.csv", ["option", "bay", "door", "route", "length_m"], frows)

    # s6 spoken route D1 -> W1 (and hidden D1 -> W2)
    for bay in ("W1", "W2"):
        d, p, _ = route(r2, bay, doors=["D1"])
        write_csv(TR / f"spoken_D1_{bay}.csv", ["step", "node", "turn"], turns(r2, p))

    # s7 fire-door test: D1 closed 18:00-18:20; hidden: same test at 15:00 during the get-in
    (V / "fire_door_test.txt").write_text(
        "From: venue duty manager\nSubject: fire door test Saturday\n\n"
        "Hi Femi, the alarm contractor needs the main entrance (D1) closed 18:00-18:20 on Saturday for the fire door\n"
        "test. Doors open to the public at 19:00 so it shouldn't affect you, but your access crew will be in.\n"
        "If the contractor runs late it may move to 15:00. Can you tell me how wheelchair users get to their bays\n"
        "while D1 is shut?\n")
    crows = []
    for t, closed in (("18:10", ["D1"]), ("15:10", ["D1"])):
        for bay in ("W1", "W2"):
            r = route(r2, bay, t=hm(t), timing=timing, closed=closed)
            crows.append([t, bay] + (["NONE", "", ""] if r is None else [r[0], ">".join(r[1]), round(r[2] / 1000, 1)]))
    write_csv(TR / "routes_closed_D1.csv", ["time", "bay", "door", "route", "length_m"], crows)

    # s8 tolerances (rev 3)
    urows = []
    for bay in ("W1", "W2"):
        res = {}
        for case in ("low", "nominal", "high"):
            r = route(r3, bay, width_case=case)
            res[case] = None if r is None else (r[0], ">".join(r[1]))
        if res["low"] == res["high"]:
            urows.append([bay, "ok" if res["nominal"] else "none", ""])
        else:
            dep = sorted(c["id"] for c in r3["corridors"] if c.get("width_tol")
                         and c["clear_width"] - c["width_tol"] < MIN_WIDTH <= c["clear_width"] + c["width_tol"])
            urows.append([bay, "depends", ";".join(dep)])
    write_csv(TR / "routes_tolerance_rev03.csv", ["bay", "status", "depends_on"], urows)

    # s9 scenarios
    (V / "scenarios.txt").write_text(
        "Two layouts we keep going back and forth on (Femi, after the site visit 2026-12-03)\n\n"
        "proposed: drawing rev 02, stage 1.0 m, FOH desk option A, get-in timing as in getin_timing.csv\n"
        "approved: drawing rev 03 (survey), stage 1.2 m, FOH desk on the floor behind the risers\n"
        "          (x 14000-15200, y 8000-10000, operator standing), same get-in timing\n\n"
        "Both need to rebuild exactly from saved files, renders included, so I can send either to the licensing\n"
        "officer and to the venue without redoing anything by hand.\n")
    write_csv(TR / "scenario_proposed_cvalues.csv", ["position", "stage_m", "c_mm", "obstruction_mm", "rating"],
              cvalue_rows(r2, [1000], foh["A"]))
    write_csv(TR / "scenario_approved_cvalues.csv", ["position", "stage_m", "c_mm", "obstruction_mm", "rating"],
              cvalue_rows(r3, [1200], foh["C"]))
    arows = []
    for t in ("14:15", "16:00", "16:30"):
        for bay in ("W1", "W2"):
            r = route(r3, bay, t=hm(t), timing=timing, foh=foh["C"])
            arows.append([t, bay] + (["NONE", "", ""] if r is None else [r[0], ">".join(r[1]), round(r[2] / 1000, 1)]))
    write_csv(TR / "scenario_approved_routes.csv", ["time", "bay", "door", "route", "length_m"], arows)

    # s10 access statement format
    (V / "access_statement_format.txt").write_text(
        "What the licensing officer asked for (email 2026-12-05), in plain text, one file per event + the plan PNG:\n\n"
        "1. Event, venue, drawing revision, stage height.\n"
        "2. Per wheelchair position: number of spaces, floor height, C-value at the chosen stage height and its band,\n"
        "   anything in the sightline.\n"
        "3. Per wheelchair position: the step-free route from the main entrance read out as steps a steward can\n"
        "   follow, the narrowest point, and any times during the get-in when that route is not available and what\n"
        "   to use instead.\n"
        "4. What is measured and what is assumed (eye heights, widths with tolerances).\n"
        "Not a compliance certificate; it is our evidence.\n")
    (V / "README_femi.txt").write_text(
        "Femi's conventions for sightcheck\n\n"
        "Layouts: my export from the venue CAD, all lengths in millimetres. Plan x = east from the stage lip (stage is\n"
        "on the west wall), y = north from the south wall, z = up from the hall floor. Outputs in metres (widths,\n"
        "lengths, heights) and millimetres for C-values.\n"
        "Sightlines: see sightline_notes.md.\n"
        "Step-free route: every corridor on it at least 1200 mm clear, every ramp 1:12 or shallower (rise/length),\n"
        "no closed or blocked element. A door is an element; a corridor is blocked if either of its end nodes is.\n"
        "Time windows: blocked_from inclusive, blocked_until exclusive (blocked until 16:30 = open at 16:30).\n"
        "Furniture in a corridor takes its overlap off the corridor's clear width.\n"
        "Route choice: shortest usable route from any usable door unless I name the door.\n"
        "Steps read out: start, then at each junction left / right / straight (within 20 degrees), then arrive.\n"
        "Widths with a tolerance (width_tol): if the answer is different at width - tol and width + tol, say it\n"
        "depends on that corridor; don't pick one.\n")
    T["s10"] = {"W1_c_1200": round(cvalue(r3, "W1", 1200)), "W2_c_1200": round(cvalue(r3, "W2", 1200))}
    (TR / "checks.json").write_text(json.dumps(T, indent=1, sort_keys=True) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
