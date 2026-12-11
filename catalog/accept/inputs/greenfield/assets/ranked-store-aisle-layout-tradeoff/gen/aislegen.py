#!/usr/bin/env python3
"""Generate Priya's store112/ folder (samples), the hidden check-time inputs (check_inputs) and the truth for aislesim.

Own work, stdlib only, deterministic (seed 112017). Run from the asset folder:
    python3 -I gen/aislegen.py --out . [--seed 112017]
Writes samples/store112/..., check_inputs/..., truth/checks.json and truth/*.json|csv.
"""
import argparse
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dxfwrite  # noqa: E402
import queuesim as Q  # noqa: E402
import storegeo as G  # noqa: E402

M = 1000.0

# --------------------------------------------------------------------------------------------- points (metres)
WAYPOINTS = {
    "entrance": (3.25, 1.0), "goods_in": (37.0, 25.2), "bakery_bay": (4.4, 19.95),
    "till_1": (15.7, 7.2), "till_2": (18.1, 7.2), "till_3": (20.5, 7.2), "till_4": (22.9, 7.2),
    "till_5": (25.3, 7.2), "till_6": (27.7, 7.2), "checkout": (20.5, 7.85),
}
ROUTE_POINTS = {
    "a3_south": (17.35, 10.0), "a3_north_end": (17.35, 14.5), "a7_south": (29.4, 10.0),
    "a7_north_end": (29.4, 14.5), "meat": (8.0, 24.3), "dairy_back": (27.0, 24.3),
    "a4_north_drop": (20.3, 21.5), "a3_front": (17.35, 9.4), "a5_mid": (22.95, 13.5), "a3_mid": (17.35, 13.5),
}
AISLE_DEPTS = {1: "cereals", 2: "world_foods", 3: "baking", 4: "tea_coffee", 5: "snacks", 6: "health_beauty",
               7: "household", 8: "drinks"}


def departments(variant, lay):
    d = {"produce": (4.45, 11.1), "bakery": (4.4, 19.95), "meat": (8.0, 24.3), "frozen": (36.0, 15.0)}
    d["dairy"] = (27.0, 24.3) if variant == "A" else (35.75, 18.0)
    for lab in lay["labels"]:
        d[AISLE_DEPTS[lab["aisle"]]] = (round((lab["x0"] + lab["x1"]) / 2 / M, 3), 13.5)
    return d


def mm(p):
    return (p[0] * M, p[1] * M)


# --------------------------------------------------------------------------------------------- DXF
def build_dxf(path, lay, rev):
    v = lay["variant"]
    layers = [("A-WALL", 7, False, False, "Continuous"), ("A-DOOR", 3, False, False, "Continuous"),
              ("S-COLS", 1, False, False, "Continuous"), ("A-FIXT-GOND", 5, False, False, "Continuous"),
              ("A-FIXT-CHIL", 4, False, False, "Continuous"), ("A-FIXT-FRZR", 4, False, False, "Continuous"),
              ("A-FIXT-TABL", 30, False, False, "Continuous"), ("A-FIXT-CNTR", 30, False, False, "Continuous"),
              ("A-FIXT-CHKT", 6, False, False, "Continuous"), ("A-FIXT-FSDU", 40, False, False, "Continuous"),
              ("A-FIXT-DEMO", 8, True, False, "DASHED"), ("A-FLOR-PATT", 9, False, False, "Continuous"),
              ("A-FLOR-MARK", 2, False, False, "DASHED"), ("A-ANNO-TEXT", 7, False, False, "Continuous"),
              ("A-ANNO-DIMS", 7, False, False, "Continuous"), ("A-ANNO-TTLB", 7, False, False, "Continuous"),
              ("DEFPOINTS", 7, False, False, "Continuous")]
    if v == "B":
        layers.insert(10, ("A-FIXT-SCO", 6, False, False, "Continuous"))
    rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    blocks = {
        "GOND_DS_1000": [{"type": "LWPOLYLINE", "layer": "0", "points": rect(0, 0, 1000, 1250)},
                         {"type": "LINE", "layer": "0", "start": (0, 625), "end": (1000, 625)}],
        "COL_400": [{"type": "LWPOLYLINE", "layer": "0", "points": rect(-200, -200, 200, 200)},
                    {"type": "LINE", "layer": "0", "start": (-200, -200), "end": (200, 200)},
                    {"type": "LINE", "layer": "0", "start": (-200, 200), "end": (200, -200)}],
        "CHKT_4200": [{"type": "LWPOLYLINE", "layer": "0", "points": rect(0, 0, 1000, 4200)},
                      {"type": "LINE", "layer": "0", "start": (500, 1600), "end": (500, 4200)},
                      {"type": "LWPOLYLINE", "layer": "0", "points": rect(150, 400, 850, 1200)}],
    }
    if v == "B":
        blocks["SCO_UNIT"] = [{"type": "LWPOLYLINE", "layer": "0", "points": rect(0, 0, 900, 700)},
                              {"type": "LWPOLYLINE", "layer": "0", "points": rect(100, 150, 500, 550)}]
    ents = []
    # walls: inside face (sales-floor boundary) + outside face 250 mm out, notch walls are part of the inside face
    ents.append({"type": "LWPOLYLINE", "layer": "A-WALL", "points": lay["floor"]})
    ents.append({"type": "LWPOLYLINE", "layer": "A-WALL",
                 "points": [(-250, -250), (42250, -250), (42250, 26250), (-250, 26250)]})
    # entrance: two sliding leaves + door opening jambs
    ents += [{"type": "LINE", "layer": "A-DOOR", "start": (2000, 0), "end": (3300, 0)},
             {"type": "LINE", "layer": "A-DOOR", "start": (3200, -120), "end": (4500, -120)},
             {"type": "LINE", "layer": "A-DOOR", "start": (36500, 26000), "end": (38500, 26000)}]
    for o in lay["obstacles"]:
        x0, y0, x1, y1 = o["rect"]
        if o["block"] == "GOND_DS_1000":
            for k in range((y1 - y0) // 1000):
                ents.append({"type": "INSERT", "layer": o["layer"], "name": "GOND_DS_1000",
                             "insert": (x1, y0 + k * 1000), "rotation": 90})
        elif o["block"] == "COL_400":
            ents.append({"type": "INSERT", "layer": o["layer"], "name": "COL_400",
                         "insert": ((x0 + x1) // 2, (y0 + y1) // 2)})
        elif o["block"] == "CHKT_4200":
            ents.append({"type": "INSERT", "layer": o["layer"], "name": "CHKT_4200", "insert": (x0, y0)})
        elif o["block"] == "SCO_UNIT":
            ents.append({"type": "INSERT", "layer": o["layer"], "name": "SCO_UNIT", "insert": (x0, y0)})
        else:
            ents.append({"type": "LWPOLYLINE", "layer": o["layer"], "points": rect(x0, y0, x1, y1)})
    for dm in lay["demo"]:
        ents.append({"type": "LWPOLYLINE", "layer": "A-FIXT-DEMO", "points": rect(*dm["rect"])})
    # queue-lane floor markings (paint, not obstacles)
    tills = [o for o in lay["obstacles"] if o["kind"] == "till"]
    for o in tills:
        x1 = o["rect"][2]
        ents.append({"type": "LINE", "layer": "A-FLOR-MARK", "start": (x1 + 700, 6700), "end": (x1 + 700, 8800)})
    # floor tile pattern, 600 mm grid, sales floor only
    for x in range(600, 42000, 600):
        top = 26000 if x < 36000 else 26000
        bot = 0 if x < 36000 else 5500
        ents.append({"type": "LINE", "layer": "A-FLOR-PATT", "start": (x, bot), "end": (x, top)})
    for y in range(600, 26000, 600):
        ents.append({"type": "LINE", "layer": "A-FLOR-PATT", "start": (0, y),
                     "end": (36000 if y < 5500 else 42000, y)})
    # labels
    for lab in lay["labels"]:
        ents.append({"type": "TEXT", "layer": "A-ANNO-TEXT", "insert": (lab["x"] - 120, lab["y"] - 700),
                     "height": 250, "text": lab["text"], "rotation": 90})
    names = {"BAKERY": (3300, 21700), "PRODUCE": (3200, 8300), "FROZEN": (37400, 21400),
             "MEAT & FISH": (7000, 25300), "DAIRY": (24000, 25300) if v == "A" else (35300, 17000),
             "ENTRANCE / EXIT": (2300, 400), "GOODS IN": (36700, 25300), "CASH OFFICE / WC": (37000, 2500)}
    for txt, (x, y) in names.items():
        ents.append({"type": "TEXT", "layer": "A-ANNO-TEXT", "insert": (x, y), "height": 300, "text": txt})
    for o in tills:
        ents.append({"type": "TEXT", "layer": "A-ANNO-TEXT", "insert": (o["rect"][0] + 250, 7000),
                     "height": 250, "text": "TILL " + o["name"][4:]})
    if v == "B":
        ents.append({"type": "TEXT", "layer": "A-ANNO-TEXT", "insert": (24800, 7000), "height": 250,
                     "text": "SCO BANK (6)"})
    # aisle dimensions (lines + text, as the design team draws them)
    for lab in lay["labels"]:
        y = 14200
        ents.append({"type": "LINE", "layer": "A-ANNO-DIMS", "start": (lab["x0"], y), "end": (lab["x1"], y)})
        ents.append({"type": "TEXT", "layer": "A-ANNO-DIMS", "insert": ((lab["x0"] + lab["x1"]) / 2 - 250, y + 80),
                     "height": 180, "text": str(lab["x1"] - lab["x0"])})
    # title block (outside the building)
    ents.append({"type": "LWPOLYLINE", "layer": "A-ANNO-TTLB", "points": rect(45000, 0, 63000, 9000)})
    tb = [f"STORE 112 - SALES FLOOR - LAYOUT {v}", rev, "SCALE 1:100 @ A1   UNITS: mm",
          "STORE DESIGN - DRAWN AT/CHECKED MR", "DO NOT SCALE - WORK TO FIGURED DIMENSIONS"]
    for i, t in enumerate(tb):
        ents.append({"type": "TEXT", "layer": "A-ANNO-TTLB", "insert": (45600, 7800 - i * 1400), "height": 400,
                     "text": t})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    dxfwrite.write(path, layers, blocks, ents, (-250, -250), (63000, 26250))


# --------------------------------------------------------------------------------------------- customers
def gen_arrivals(rng):
    rate = [(9 * 3600, 10 * 3600, 175), (10 * 3600, 10 * 3600 + 1800, 225), (10 * 3600 + 1800, 11 * 3600 + 1800, 272),
            (11 * 3600 + 1800, 12 * 3600, 235), (12 * 3600, 13 * 3600, 190)]
    custs = []
    t = 9 * 3600.0
    while True:
        r = next((x for x in rate if x[0] <= t < x[1]), None)
        if r is None:
            break
        t += rng.expovariate(r[2] / 3600.0)
        if t >= 13 * 3600:
            break
        if rng.random() < 0.36:
            items = rng.randint(1, 10)
        else:
            items = min(75, max(11, int(round(rng.lognormvariate(3.2, 0.45)))))
        u = rng.random()
        tender = "contactless" if u < 0.52 else ("card" if u < 0.85 else "cash")
        custs.append({"t": int(t), "items": items, "tender": tender})
    for i, c in enumerate(custs, 1):
        c["id"] = f"B{i:04d}"
    return custs


def tills_a(start=12, per=3.0, tend=None):
    tend = tend or {"card": 25, "contactless": 12, "cash": 40}
    out = [{"number": k, "type": "manned", "start_s": start, "per_item_s": per, "tender_s": tend} for k in range(1, 6)]
    out.append({"number": 6, "type": "express", "max_items": 10, "start_s": start, "per_item_s": per,
                "tender_s": tend})
    return out


def tills_b():
    tend = {"card": 25, "contactless": 12, "cash": 40}
    out = [{"number": k, "type": "manned", "start_s": 12, "per_item_s": 3.0, "tender_s": tend} for k in range(1, 5)]
    out.append({"number": 5, "type": "sco", "units": 6, "max_items": 20, "no_cash": True, "join_below": 6,
                "start_s": 20, "per_item_s": 4.5, "tender_s": {"card": 15, "contactless": 8, "cash": 0}})
    return out


def till_toml(tills, title, extra=""):
    lines = [f"# {title}", extra.rstrip(), "", "[service]  # seconds", "start_s = 12", "per_item_s = 3.0",
             "tender_s = { card = 25, contactless = 12, cash = 40 }", ""]
    for t in tills:
        lines.append("[[till]]")
        lines.append(f"number = {t['number']}")
        lines.append(f'type = "{t["type"]}"')
        if t.get("max_items"):
            lines.append(f"max_items = {t['max_items']}")
        if t["type"] == "sco":
            lines += [f"units = {t['units']}", "accepts_cash = false", f"join_below = {t['join_below']}",
                      f"start_s = {t['start_s']}", f"per_item_s = {t['per_item_s']}",
                      "tender_s = { card = 15, contactless = 8 }"]
        lines.append('open = "09:00"')
        lines.append('close = "13:00"')
        lines.append("")
    return "\n".join(x for x in lines if x is not None) + "\n"


def write(path, text, newline="\n"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=newline) as f:
        f.write(text)


def arrivals_csv(custs):
    lines = ["basket_id,arrive_checkouts,items,tender"]
    for c in custs:
        lines.append(f"{c['id']},{Q.fmt(c['t'])},{c['items']},{c['tender']}")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------------------------- linear algebra
def solve(A, b):
    n = len(A)
    M_ = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M_[r][c]))
        M_[c], M_[p] = M_[p], M_[c]
        for r in range(n):
            if r != c and M_[r][c] != 0:
                f = M_[r][c] / M_[c][c]
                for k in range(c, n + 1):
                    M_[r][k] -= f * M_[c][k]
    return [M_[i][n] / M_[i][i] for i in range(n)]


def ols(X, y):
    k = len(X[0])
    XtX = [[sum(r[i] * r[j] for r in X) for j in range(k)] for i in range(k)]
    Xty = [sum(r[i] * yy for r, yy in zip(X, y)) for i in range(k)]
    return solve(XtX, Xty)


# --------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=".")
    ap.add_argument("--seed", type=int, default=112017)
    a = ap.parse_args()
    out = a.out
    S = os.path.join(out, "samples", "store112")
    CI = os.path.join(out, "check_inputs")
    TR = os.path.join(out, "truth")
    for d in (S, CI, TR):
        os.makedirs(d, exist_ok=True)
    rng = random.Random(a.seed)
    truth = {}

    layA, layB = G.layout("A"), G.layout("B")
    build_dxf(os.path.join(S, "cad", "store112_salesfloor_A_rev-C.dxf"), layA, "REV C 2026-09-14 AS BUILT")
    build_dxf(os.path.join(S, "cad", "store112_salesfloor_B_proposal.dxf"), layB, "REV A 2026-11-02 PROPOSAL")
    # check-time input: layout A with run 5 nudged 200 mm east after the scenario was saved
    moved = G.layout("A")
    for o in moved["obstacles"]:
        if o["name"] in ("run5S", "run5N"):
            r = o["rect"]
            o["rect"] = (r[0] + 200, r[1], r[2] + 200, r[3])
    build_dxf(os.path.join(CI, "store112_salesfloor_A_rev-D.dxf"), moved, "REV D 2026-11-20 RUN 5 MOVED")

    # ---- s1: walkable area + aisle widths
    truth["s1"] = {"walkable_m2_A": round(G.walkable_area_m2(layA), 2),
                   "walkable_m2_B": round(G.walkable_area_m2(layB), 2),
                   "aisles_A": G.aisle_widths(layA), "aisles_B": G.aisle_widths(layB)}
    with_demo = dict(layA)
    with_demo["obstacles"] = layA["obstacles"] + [{"rect": d["rect"]} for d in layA["demo"]]
    truth["s1"]["walkable_m2_A_if_demo_counted"] = round(G.walkable_area_m2(with_demo), 2)
    truth["s1"]["floor_m2"] = G.poly_area(layA["floor"]) / 1e6
    truth["s1"]["fixture_counts_A"] = {"gondola_bays": 108, "columns": 7, "tills": 6}

    # ---- s2: routes at 300 mm
    RA = G.Router(layA, 300)
    wp = {k: mm(v) for k, v in {**WAYPOINTS, **ROUTE_POINTS}.items()}
    for k, p in wp.items():
        assert RA._free(p), k
    d, legs, poly = RA.tour([wp["entrance"], wp["bakery_bay"], wp["till_3"]])
    truth["s2"] = {"entrance_bakery_till3_m": round(d / M, 3), "legs_m": [round(x / M, 3) for x in legs],
                   "polyline_m": [[round(x / M, 3), round(y / M, 3)] for x, y in poly]}
    for name, pts in {"entrance_dairy_checkout": ["entrance", "dairy_back", "checkout"],
                      "goods_in_till6": ["goods_in", "till_6"], "entrance_till1": ["entrance", "till_1"]}.items():
        d2, _, _ = RA.tour([wp[p] for p in pts])
        truth["s2"][name + "_m"] = round(d2 / M, 3)
    # with the switched-off layer wrongly counted
    RD = G.Router(with_demo, 300)
    dd, _, _ = RD.tour([wp["entrance"], wp["bakery_bay"], wp["till_3"]])
    truth["s2"]["entrance_bakery_till3_if_demo_counted_m"] = round(dd / M, 3)

    # ---- s3: parked cages
    cages = [("RC-07", "roll cage", 19400, 11000, 20210, 11720), ("PT-1", "pallet truck + pallet", 19400, 18500,
                                                                     20400, 20100),
             ("RC-03", "roll cage", 17430, 10000, 18150, 10810), ("DL-2", "dolly", 31500, 19000, 31900, 19600),
             ("RC-11", "roll cage", 26000, 22800, 26810, 23520)]
    lines = ["cage_id,type,x_min_m,y_min_m,x_max_m,y_max_m,parked_by,since"]
    for i, (cid, typ, x0, y0, x1, y1) in enumerate(cages):
        lines.append(f"{cid},{typ},{x0 / M:.3f},{y0 / M:.3f},{x1 / M:.3f},{y1 / M:.3f},"
                     f"{['night fill', 'dairy delivery', 'night fill', 'ambient', 'dairy delivery'][i]},"
                     f"{['06:40', '06:55', '06:42', '06:50', '06:58'][i]}")
    write(os.path.join(S, "routes", "cages_sat_0700.csv"), "\n".join(lines) + "\n")
    blocked = []
    block_rects = []
    for lab in layA["labels"]:
        for sec, (ys, ye) in (("S", G.SEG_S), ("N", G.SEG_N)):
            for cid, typ, x0, y0, x1, y1 in cages:
                if x0 >= lab["x0"] and x1 <= lab["x1"] and ys <= y0 < ye:
                    left = (lab["x1"] - lab["x0"]) - (x1 - x0)
                    if left < 900:
                        blocked.append({"section": f"{lab['aisle']}{sec}", "cage": cid, "left_mm": left})
                        block_rects.append((lab["x0"], ys, lab["x1"], ye))
    truth["s3"] = {"blocked": blocked, "blocked_count": len(blocked)}
    cage_rects = [(c[2], c[3], c[4], c[5]) for c in cages]
    RS = G.Router(layA, 300, extra=cage_rects + block_rects)
    for name, pts in {"entrance_a5_meat_checkout": ["entrance", "a5_mid", "meat", "checkout"],
                      "entrance_bakery_till3": ["entrance", "bakery_bay", "till_3"],
                      "entrance_a4_drop_checkout": ["entrance", "a4_north_drop", "checkout"]}.items():
        dn, _, _ = RA.tour([wp[p] for p in pts])
        db, _, _ = RS.tour([wp[p] for p in pts])
        truth["s3"][name] = {"open_m": round(dn / M, 3), "with_cages_m": None if db is None else round(db / M, 3)}
    db, _, _ = RS.tour([wp["entrance"], wp["a3_mid"]])
    truth["s3"]["a3_mid_reachable"] = db is not None
    RC0 = G.Router(layA, 500)
    RC = G.Router(layA, 500, extra=cage_rects)
    for name, pts in {"cart_goods_in_a4_drop": ["goods_in", "a4_north_drop"],
                      "cart_goods_in_a3_mid": ["goods_in", "a3_mid"],
                      "cart_goods_in_a3_front": ["goods_in", "a3_front"]}.items():
        d0, _, _ = RC0.tour([wp[p] for p in pts])
        d1, _, _ = RC.tour([wp[p] for p in pts])
        ds, _, _ = RA.tour([wp[p] for p in pts])
        truth["s3"][name] = {"cart_open_m": round(d0 / M, 3), "cart_with_cages_m": round(d1 / M, 3),
                             "shopper_300_m": round(ds / M, 3)}

    # ---- s4: queues
    custs = gen_arrivals(rng)
    write(os.path.join(S, "pos", "arrivals_sat_2026-10-17.csv"), arrivals_csv(custs))
    bad = arrivals_csv(custs).split("\n")
    f = bad[213].split(",")            # file line 214: a mistyped time from the till export clean-up
    f[1] = f[1][:3] + "67" + f[1][5:]
    bad[213] = ",".join(f)
    write(os.path.join(CI, "arrivals_sat_bad_line214.csv"), "\n".join(bad))
    write(os.path.join(S, "pos", "tills_A.toml"), till_toml(tills_a(), "Store 112 front end, layout A (as built)",
                                                            "# defaults from the front-end manager; till 6 = express"))
    rec, tl = Q.simulate(custs, tills_a())
    truth["s4"] = {"saturday_A": Q.summary(rec, tl)}
    # hand-worked cases (inputs only in samples; results only here)
    case_a = [("A1", "09:00:00", 10, "card"), ("A2", "09:00:00", 4, "cash"), ("A3", "09:00:30", 20, "contactless"),
              ("A4", "09:01:04", 2, "card"), ("A5", "09:01:07", 6, "contactless"), ("A6", "09:01:10", 15, "cash")]
    case_b = [("B1", "10:00:00", 8, "card"), ("B2", "10:00:00", 30, "contactless"), ("B3", "10:00:00", 5, "cash"),
              ("B4", "10:00:20", 12, "card"), ("B5", "10:00:45", 3, "contactless"), ("B6", "10:01:00", 9, "card"),
              ("B7", "10:01:00", 40, "card"), ("B8", "10:01:22", 1, "cash"), ("B9", "10:02:05", 10, "contactless"),
              ("B10", "10:02:05", 11, "contactless")]
    tills_case_a = [t for t in tills_a() if t["number"] in (1, 2)]
    tills_case_b = [t for t in tills_a() if t["number"] in (1, 2, 6)]
    truth["s4"]["cases"] = {}
    for name, rows, tc in (("case_a", case_a, tills_case_a), ("case_b", case_b, tills_case_b)):
        cs = [{"id": i, "t": Q.hms(t), "items": n, "tender": p} for i, t, n, p in rows]
        lines = ["basket_id,arrive_checkouts,items,tender"] + [f"{i},{t},{n},{p}" for i, t, n, p in rows]
        write(os.path.join(S, "pos", "handworked", f"{name}_arrivals.csv"), "\n".join(lines) + "\n")
        write(os.path.join(S, "pos", "handworked", f"{name}_tills.toml"),
              till_toml(tc, f"hand-worked {name.replace('_', ' ')}: tills open", ""))
        r, t_ = Q.simulate(cs, tc)
        truth["s4"]["cases"][name] = {
            "rows": [{"id": x["id"], "till": x["till"], "start": Q.fmt(x["start"]), "end": Q.fmt(x["end"]),
                      "wait_s": x["wait"]} for x in sorted(r.values(), key=lambda z: (z["arrive"], z["id"]))],
            "summary": Q.summary(r, t_)}

    # ---- s5: layouts A vs B
    depA, depB = departments("A", layA), departments("B", layB)
    write(os.path.join(S, "routes", "departments_A.toml"), dept_toml(depA, "A"))
    write(os.path.join(S, "routes", "departments_B.toml"), dept_toml(depB, "B"))
    RB = G.Router(layB, 300)
    for k, p in depB.items():
        assert RB._free(mm(p)), ("B", k)
    for k, p in depA.items():
        assert RA._free(mm(p)), ("A", k)
    weights = {"produce": 70, "bakery": 45, "dairy": 75, "meat": 40, "frozen": 35, "cereals": 25,
               "world_foods": 12, "baking": 12, "tea_coffee": 22, "snacks": 30, "health_beauty": 15,
               "household": 20, "drinks": 35}
    names = list(weights)
    trips = []
    for i in range(1, 121):
        k = rng.choice([1, 2, 2, 3, 3, 3, 4, 4, 5, 6])
        chosen = []
        while len(chosen) < k:
            x = rng.choices(names, [weights[n] for n in names])[0]
            if x not in chosen:
                chosen.append(x)
        trips.append((f"T{i:03d}", chosen))
    lines = ["trip_id,departments"] + [f"{t},{';'.join(ds)}" for t, ds in trips]
    write(os.path.join(S, "routes", "baskets_sat_sample.csv"), "\n".join(lines) + "\n")
    walks = {"A": [], "B": []}
    for v, R, dep in (("A", RA, depA), ("B", RB, depB)):
        for tid, ds in trips:
            pts = [wp["entrance"]] + [mm(dep[x]) for x in ds] + [wp["checkout"]]
            d, _, _ = R.tour(pts)
            walks[v].append(round(d / M, 3))
    write(os.path.join(S, "pos", "tills_B.toml"),
          till_toml(tills_b(), "Store 112 front end, layout B proposal: tills 5-6 out, six-unit self-checkout bank",
                    "# SCO bank: one shared queue, card/contactless only, up to 20 items"))
    rb, tb = Q.simulate(custs, tills_b())

    def p90(v):
        s = sorted(v)
        return s[math.ceil(0.9 * len(s)) - 1]
    truth["s5"] = {"walk_mean_m": {"A": round(sum(walks["A"]) / 120, 3), "B": round(sum(walks["B"]) / 120, 3)},
                   "walk_p90_m": {"A": p90(walks["A"]), "B": p90(walks["B"])},
                   "walk_per_trip_m": {tid: [walks["A"][i], walks["B"][i]] for i, (tid, _) in enumerate(trips)},
                   "queue_A": truth["s4"]["saturday_A"], "queue_B": Q.summary(rb, tb)}
    write(os.path.join(TR, "walks_per_trip.csv"),
          "trip_id,walk_A_m,walk_B_m\n" + "".join(f"{tid},{walks['A'][i]:.3f},{walks['B'][i]:.3f}\n"
                                                   for i, (tid, _) in enumerate(trips)))

    # ---- s6: accessible routes
    routes = {"R1_bakery_from_door": ["entrance", "bakery_bay", "till_3"],
              "R2_household_aisle": ["entrance", "a7_south", "a7_north_end", "till_3"],
              "R3_baking_aisle": ["entrance", "a3_south", "a3_north_end", "till_3"],
              "R4_back_aisle_chilled": ["entrance", "meat", "dairy_back", "till_3"]}
    rt = ["# Accessible routes we audit at every relayout (points from waypoints.toml)", ""]
    for name, pts in routes.items():
        rt.append(f"[{name}]")
        rt.append("via = [" + ", ".join(f'"{p}"' for p in pts) + "]")
        rt.append("")
    write(os.path.join(S, "routes", "accessible_routes.toml"), "\n".join(rt))
    write(os.path.join(S, "routes", "waypoints.toml"), waypoints_toml())
    gaps = {"A": [("bakery_corridor", (2400, 19400, 6400, 20500), 1100, 4000),
                  ("C-E12_west", (28750, 11800, 29850, 12200), 1100, 400),
                  ("fsdu_a3", (16900, 12000, 18150, 12600), 1250, 600),
                  ("C-B24_south", (10300, 22800, 10700, 23900), 1100, 400),
                  ("C-D24_south", (20800, 22800, 21200, 23900), 1100, 400),
                  ("C-F24_south", (31300, 22800, 31700, 23900), 1100, 400),
                  ("C-D17_west", (19400, 16800, 20800, 17200), 1400, 400)],
            "B": [("bakery_corridor", (2400, 19100, 6400, 20500), 1400, 4000),
                  ("C-E12_west", (28450, 11800, 29850, 12200), 1400, 400),
                  ("fsdu_a3", (16900, 12000, 18150, 12600), 1250, 600),
                  ("C-B24_south", (10300, 22800, 10700, 23900), 1100, 400),
                  ("C-D24_south", (20800, 22800, 21200, 23900), 1100, 400),
                  ("C-F24_south", (31300, 22800, 31700, 23900), 1100, 400),
                  ("C-D17_west", (19400, 16800, 20800, 17200), 1400, 400)]}
    truth["s6"] = {}
    for v, R in (("A", RA), ("B", RB)):
        for name, pts in routes.items():
            _, _, poly = R.tour([wp[p] for p in pts])
            crossed = []
            for gname, box, width, length in gaps[v]:
                if any(seg_box(p, q, box) for p, q in zip(poly, poly[1:])):
                    crossed.append({"feature": gname, "clear_mm": width, "length_mm": length})
            fails = [c for c in crossed if c["clear_mm"] < 1000 or (c["clear_mm"] < 1200 and c["length_mm"] > 1000)]
            pinches = [c for c in crossed if c not in fails and c["clear_mm"] < 1200]
            narrow = min([c["clear_mm"] for c in crossed], default=None)
            truth["s6"][f"{v}.{name}"] = {"verdict": "fail" if fails else "pass", "fails": fails,
                                          "pinch_points": pinches, "crossed": crossed, "narrowest_mm": narrow}

    # ---- s7: till events
    ev = [("08:57:12", 1, "SIGN_ON", "0412"), ("08:57:40", 2, "SIGN_ON", "0388"), ("08:58:05", 3, "SIGN_ON", "0517"),
          ("08:58:31", 4, "SIGN_ON", "0602"), ("08:59:02", 5, "SIGN_ON", "0291"), ("08:59:47", 6, "SIGN_ON", "0455"),
          ("11:10:00", 2, "OFFLINE", "0388"), ("11:20:00", 2, "ONLINE", "0388"),
          ("12:30:00", 5, "SIGN_OFF", "0291"), ("12:45:00", 5, "SIGN_ON", "0730")]
    lines = ["timestamp,till,event,operator"] + [f"2026-10-17 {t},{n},{e},{o}" for t, n, e, o in ev]
    write(os.path.join(S, "pos", "till_events_sat_2026-10-17.csv"), "\n".join(lines) + "\n")
    events = [(Q.hms(t), n, e) for t, n, e, _ in ev]
    r7, t7 = Q.simulate(custs, tills_a(), events)
    s7 = Q.summary(r7, t7)
    moved_ids = [x["id"] for x in r7.values() if x.get("moved_from") == 2]
    win = [x for x in r7.values() if 11 * 3600 + 600 <= x["arrive"] < 11 * 3600 + 1200]
    win4 = [x for x in rec.values() if 11 * 3600 + 600 <= x["arrive"] < 11 * 3600 + 1200]
    truth["s7"] = {"with_events": s7, "moved_from_till2": moved_ids, "moved_count": len(moved_ids),
                   "window_1110_1120_mean_wait_s": round(sum(x["wait"] for x in win) / len(win), 2),
                   "window_1110_1120_mean_wait_s_no_outage": round(sum(x["wait"] for x in win4) / len(win4), 2),
                   "window_count": len(win)}

    # ---- s9: POS transactions from "reality" + observed counts
    true_p = {1: (11.0, 2.4), 2: (10.0, 2.5), 3: (12.0, 2.3), 4: (24.0, 4.6), 5: (11.0, 2.4), 6: (9.0, 2.2)}
    true_t = {"card": 21.0, "contactless": 8.0, "cash": 46.0}
    real_tills = []
    for k, (a_, b_) in true_p.items():
        t = {"number": k, "type": "express" if k == 6 else "manned", "start_s": a_, "per_item_s": b_,
             "tender_s": true_t}
        if k == 6:
            t["max_items"] = 10
        real_tills.append(t)
    nrng = random.Random(a.seed + 9)
    real_custs = [dict(c, noise_s=round(nrng.gauss(0, 5.0))) for c in custs]
    rr, rt_ = Q.simulate(real_custs, real_tills, events)
    # the till's clock records whole seconds: start rounded, end rounded
    tx = []
    for x in rr.values():
        st = int(round(x["start"]))
        en = int(round(x["end"]))
        tx.append((st, x["till"], x["items"], x["tender"], en, "OK"))
    for j in range(6):   # voids
        st = 9 * 3600 + nrng.randint(300, 14000)
        tx.append((st, nrng.randint(1, 5), nrng.randint(0, 2), "card", st + nrng.randint(4, 15), "VOID"))
    for j in range(3):   # suspended sales
        st = 9 * 3600 + nrng.randint(300, 14000)
        tx.append((st, nrng.randint(1, 5), nrng.randint(8, 40), "card", st + nrng.randint(400, 900), "SUSP"))
    for j in range(2):
        st = 9 * 3600 + nrng.randint(300, 14000)
        tx.append((st, 1, 1, "card", st + nrng.randint(60, 140), "REFUND"))
    tx.sort(key=lambda z: (z[0], z[1]))
    lines = ["store,till,txn_no,scan_start,tender_end,items,tender,status"]
    seq = {k: 4000 + 200 * k for k in range(1, 7)}
    for st, till, items, tender, en, status in tx:
        seq[till] += 1
        lines.append(f"112,{till},{seq[till]},2026-10-17T{Q.fmt(st)},2026-10-17T{Q.fmt(en)},{items},{tender},{status}")
    write(os.path.join(S, "pos", "pos_transactions_sat_2026-10-17.csv"), "\n".join(lines) + "\n")
    # fit: per till a_k (card) + b_k*items, shared contactless and cash offsets
    X, y = [], []
    for st, till, items, tender, en, status in tx:
        if status != "OK":
            continue
        row = [0.0] * 14
        row[till - 1] = 1.0
        row[6 + till - 1] = float(items)
        row[12] = 1.0 if tender == "contactless" else 0.0
        row[13] = 1.0 if tender == "cash" else 0.0
        X.append(row)
        y.append(float(en - st))
    beta = ols(X, y)
    resid = [yy - sum(bb * xx for bb, xx in zip(beta, row)) for row, yy in zip(X, y)]
    fit = {"start_s": {str(k): round(beta[k - 1], 3) for k in range(1, 7)},
           "per_item_s": {str(k): round(beta[5 + k], 4) for k in range(1, 7)},
           "contactless_vs_card_s": round(beta[12], 3), "cash_vs_card_s": round(beta[13], 3),
           "n_used": len(y), "rmse_s": round(math.sqrt(sum(r * r for r in resid) / len(resid)), 3)}
    per_till_rmse = {}
    for k in range(1, 7):
        rs = [r for row, r in zip(X, resid) if row[k - 1] == 1.0]
        per_till_rmse[str(k)] = round(math.sqrt(sum(r * r for r in rs) / len(rs)), 3)
    fit["rmse_per_till_s"] = per_till_rmse
    # observed counts every 15 min (staff tally): reality +- an occasional miscount
    obs_times = [9 * 3600 + 900 * i for i in range(1, 16)]
    lines = ["time,till_1,till_2,till_3,till_4,till_5,till_6,counted_by"]
    observed = {}
    for t in obs_times:
        row = []
        for k in range(1, 7):
            c = Q.count_at(rt_, k, t)
            u = nrng.random()
            if u < 0.06:
                c += 1
            elif u < 0.12 and c > 0:
                c -= 1
            row.append(c)
        observed[t] = row
        lines.append(f"{Q.fmt(t)[:5]}," + ",".join(map(str, row)) + f",{'SR' if t < 11 * 3600 else 'JK'}")
    write(os.path.join(S, "pos", "observed_queue_counts_2026-10-17.csv"), "\n".join(lines) + "\n")
    fitted_tills = []
    for k in range(1, 7):
        t = {"number": k, "type": "express" if k == 6 else "manned", "start_s": beta[k - 1],
             "per_item_s": beta[5 + k], "tender_s": {"card": 0.0, "contactless": beta[12], "cash": beta[13]}}
        if k == 6:
            t["max_items"] = 10
        fitted_tills.append(t)
    rf, tf = Q.simulate(custs, fitted_tills, events)
    rd, td = Q.simulate(custs, tills_a(), events)
    residual = {}
    for label, tt in (("fitted", tf), ("defaults", td)):
        residual[label] = {}
        for k in range(1, 7):
            diffs = [Q.count_at(tt, k, t) - observed[t][k - 1] for t in obs_times]
            residual[label][str(k)] = {"mean": round(sum(diffs) / len(diffs), 3),
                                      "rms": round(math.sqrt(sum(d * d for d in diffs) / len(diffs)), 3)}
    truth["s9"] = {"fit": fit, "count_residuals": residual, "excluded_rows": {"VOID": 6, "SUSP": 3, "REFUND": 2},
                   "fitted_saturday": Q.summary(rf, tf)}

    # ---- s10: decision pack metrics
    truth["s10"] = {"metrics": {
        "mean_walk_m": [truth["s5"]["walk_mean_m"]["A"], truth["s5"]["walk_mean_m"]["B"]],
        "mean_wait_s": [truth["s5"]["queue_A"]["mean_wait_s"], truth["s5"]["queue_B"]["mean_wait_s"]],
        "p90_wait_s": [truth["s5"]["queue_A"]["p90_wait_s"], truth["s5"]["queue_B"]["p90_wait_s"]],
        "walkable_m2": [truth["s1"]["walkable_m2_A"], truth["s1"]["walkable_m2_B"]],
        "accessible_routes_failing": [sum(1 for k, v in truth["s6"].items() if k.startswith("A.") and
                                          v["verdict"] == "fail"),
                                      sum(1 for k, v in truth["s6"].items() if k.startswith("B.") and
                                          v["verdict"] == "fail")]}}

    write_notes(S)
    with open(os.path.join(TR, "checks.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True)
        f.write("\n")
    write(os.path.join(TR, "case_a_handworked.csv"), case_csv(truth["s4"]["cases"]["case_a"]["rows"]))
    write(os.path.join(TR, "case_b_handworked.csv"), case_csv(truth["s4"]["cases"]["case_b"]["rows"]))


def case_csv(rows):
    return "basket_id,till,start,end,wait_s\n" + "".join(
        f"{r['id']},{r['till']},{r['start']},{r['end']},{r['wait_s']:g}\n" for r in rows)


def seg_box(p, q, box):
    # does segment p-q pass through the (closed) box with positive length?
    r = (box[0] - 1e-6, box[1] - 1e-6, box[2] + 1e-6, box[3] + 1e-6)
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
    return t1 - t0 > 1e-6


def dept_toml(dep, v):
    lines = [f"# Where shoppers stop in each department, layout {v} (metres, plan origin = SW inside corner)", ""]
    for k, (x, y) in dep.items():
        lines.append(f"{k} = [{x:.2f}, {y:.2f}]")
    return "\n".join(lines) + "\n"


def waypoints_toml():
    lines = ["# Store 112 walking points, metres from the south-west inside corner of the sales floor",
             "# (same origin as the DXF, which is in millimetres). Measured off rev C by PN.", "", "[points]"]
    for k, (x, y) in {**WAYPOINTS, **ROUTE_POINTS}.items():
        lines.append(f"{k} = [{x:.2f}, {y:.2f}]")
    lines += ["", "[walk]", "# the route I measure by hand: door -> bakery counter -> till 3",
              'hand_measured = ["entrance", "bakery_bay", "till_3"]']
    return "\n".join(lines) + "\n"


NOTES = {
    "notes/design_team_layers.txt": """From: Store Design (CAD)
To: Priya Natarajan
Subject: RE: store 112 floor plan for the relayout study
Date: 15 Sep 2026

Hi Priya,

Attached store112_salesfloor_A_rev-C.dxf, saved out of AutoCAD 2024 as "AutoCAD 2010 DXF".
Drawing units are millimetres, origin at the south-west inside corner of the sales floor.

Layers you'll care about:
  A-WALL        walls. The inner closed polyline is the inside face of the sales floor (the notch
                at the front right is the cash office and customer WCs). The outer one is the outside
                face of the external wall.
  S-COLS        structural columns (block COL_400)
  A-FIXT-*      everything a customer can't walk through: gondola bays (block GOND_DS_1000, 1000 long x
                1250 deep, double sided), chillers, freezers, produce tables, bakery counter, checkouts
                (block CHKT_4200), promo units (FSDU)
  A-DOOR        door leaves
  A-FLOR-PATT   floor tile grid, A-FLOR-MARK queue-lane paint
  A-ANNO-*      text, dimension lines, title block

Block geometry is drawn on layer 0 so it picks up the layer of the insert.
Aisle numbers are the AISLE n texts. Rev C is the as-built from the September survey.

Mark
""",
    "notes/how_i_measure_walks.txt": """How I measure a walk on the plan (PN, for anyone checking my numbers)

- Keep 300 mm off every fixture face and wall: a shopper with a basket doesn't scrape the shelf.
- Corners are squared off at 300 mm too (I grow each fixture by 300 mm with square corners and
  run a string round the grown shapes). That's how I do it with the scale rule.
- Straight lines between corners, shortest way, no diagonals through fixtures.
- Distances in metres, 2 decimals is plenty.
""",
    "notes/roll_cage_spec.txt": """Replenishment kit on the floor at 07:00 (from the night-fill team lead)

Roll cage: 720 wide x 810 deep, pushed by one colleague.
Pallet truck with a pallet on: about 1.0 m wide, 1.6 m long with the handle.
Dolly: 600 x 400.

Rules we use:
- A trolley needs 900 mm to get past something parked in an aisle. Less than that and the aisle
  section (aisle number + north or south half, split at the cross aisle) is blocked for shoppers.
- Moving a roll cage needs 500 mm off fixtures on each side (cage plus the person pushing),
  corners squared like the shopper rule.
""",
    "notes/queue_rules.txt": """How I count the checkout queues (PN) - the rules my two hand-worked cases follow

1. A customer reaches the checkouts at the time in the arrivals file and picks the open till she is
   allowed to use that has the fewest customers at it (being served + waiting). Ties: lowest till number.
   Nobody swaps queues afterwards.
2. Express tills take up to max_items items. Everyone else goes to the main bank.
3. Service time = start_s + per_item_s x items + tender time (card, contactless, cash), from the tills file.
4. Things that happen in the same second: a till finishing a customer comes first (lowest till first),
   then till events, then arrivals in the order they are in the file.
5. Wait = time service starts - arrival time. The 90th percentile is the nearest-rank one: sort the
   waits, take the ceil(0.9 x n)-th.
6. Times are HH:MM:SS on the Saturday, seconds are fine.
""",
    "notes/till_outage_policy.txt": """Front-end manager's policy when a till goes down (store 112)

OFFLINE (scanner/drawer fault): the till stops at once. The customer at the belt is walked to another
till and starts again from scratch there; then the rest of that queue, in order, go where they'd go
under the normal rule (fewest customers, lowest number) at that moment. Nobody else moves.
ONLINE: the till takes customers again, starting empty.
SIGN_OFF (break): no new customers join, the queue already there is finished.
SIGN_ON: open again.
Events in the POS export are in till_events_*.csv.
""",
    "notes/front_end_spacing.txt": """Front-end spacing (from the 2025 front-end standards pack, store 112 numbers)

- A checkout lane holds the customer being served plus 2 waiting with trolleys.
- Each further waiting customer stands 1.1 m out from the lane mouth into the front aisle.
- The front aisle in front of the tills is 2.3 m deep (lane mouths at y = 6.7 m to the gondola ends at
  y = 9.0 m). One customer spilling out (1.1 m) already takes it below 1.2 m clear at that till.
""",
    "notes/clearance-rules.md": """# Clearance rules for customer routes (store design guidance v3)

Paraphrased from our design guidance, which follows BS 8300-2 and the 2010 ADA Standards.

| Where | Minimum clear width |
|---|---|
| Any customer route | 1200 mm |
| Local pinch point (column, display end), no longer than 1000 mm along the route | 1000 mm |
| Anything narrower than 1000 mm | not accessible |

- Clear width is measured face to face between fixtures, columns and walls, at right angles to the
  direction of travel.
- A narrowing longer than 1000 mm counts as the route width, not a pinch point.
- Report pinch points even when they pass, so the store can keep them clear of promo stock.
""",
    "notes/ops_director_request.txt": """From: Regional Ops Director
To: Priya Natarajan
Subject: Store 112 - A vs B before we book the weekend refit

Priya,

For the refit board on the 9th I need one page I can read in two minutes: walking distance, queue
waits (average and the bad end), how much floor we lose or gain, and whether the accessible routes
pass. Before/after plan pictures please, and I'd like to know that if finance re-run it in March
they'll get the same numbers.

Thanks
""",
}


def write_notes(S):
    for rel, text in NOTES.items():
        write(os.path.join(S, rel), text)


if __name__ == "__main__":
    main()
