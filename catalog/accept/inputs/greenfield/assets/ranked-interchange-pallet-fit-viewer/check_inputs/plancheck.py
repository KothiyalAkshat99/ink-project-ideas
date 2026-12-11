#!/usr/bin/env python3
"""QA measurer: check a pallet plan CSV against Liam's rules and print one count per rule.

usage: python3 plancheck.py PLAN.csv SKU_MASTER.csv PALLETS.json [ORDERS.csv ...] [--rules all|basic]
Plan CSV (header names, any order, extra columns ignored): pallet, pallet_type, order, sku, drop, x_mm, y_mm, z_mm,
len_mm, wid_mm, hgt_mm. x runs along the 1200 mm side, y along the other side with y = 0 the open (front) face, z from
the top of the pallet deck; (x, y, z) is the carton's lowest corner.
Rules (tolerance 1 mm, 0.01 kg):
  overlap      two cartons on one pallet share volume
  overhang     a carton outside the pallet footprint
  height       carton top above max_total_height_mm - deck_height_mm
  weight       pallet load above max_load_kg (cartons only)
  support      carton above the deck with < 70 % of its base on carton tops at its bottom height
  orientation  placed dimensions are not the master's (any rotation), or a ThisWayUp carton is not upright
  stackload    weight of all cartons above a carton (footprints overlapping, bottom >= its top) > its MaxTopLoad_kg
  bottom_only  a BOTTOM_ONLY carton not on the deck
  reach        a carton with a later-drop carton above it, or in front of it (x and z ranges overlap, nearer y = 0)
  missing      ordered cartons (orders given) not in the plan; extra: plan cartons beyond the order (EA lines
               rounded up to whole cases); wrong_pallet_type: cartons on a pallet type other than the order's
  cog          horizontal distance of the load's centre of gravity from the pallet centre, mm (max over pallets),
               and how many pallets are more than 100 mm off
"""
import csv
import json
import math
import sys
from collections import Counter, defaultdict

TOL = 1.0


def num(s):
    s = (s or "").strip().replace(",", ".")
    return float(s) if s else None


def load_skus(path):
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            out[r["SKU"].strip()] = {"L": num(r["CaseLength_mm"]), "W": num(r["CaseWidth_mm"]), "H": num(r["CaseHeight_mm"]),
                                     "kg": num(r["CaseWeight_kg"]), "upc": int(num(r["UnitsPerCase"]) or 1),
                                     "twu": r["ThisWayUp"].strip().upper() in ("Y", "YES", "1", "TRUE"),
                                     "top": num(r["MaxTopLoad_kg"]) if num(r["MaxTopLoad_kg"]) is not None else 1e9,
                                     "rule": (r.get("StackRule") or "").strip().upper()}
    return out


def order_types(paths):
    t = {}
    for p in paths:
        with open(p, newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh, delimiter=";"):
                t[r["OrderNo"].strip()] = (r.get("PalletType") or "EUR").strip()
    return t


def ordered_cartons(paths, skus):
    want = Counter()
    for p in paths:
        with open(p, newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh, delimiter=";"):
                q = int(num(r["Qty"]))
                s = r["SKU"].strip()
                if r["UOM"].strip().upper() == "EA":
                    q = math.ceil(q / skus[s]["upc"]) if s in skus else q
                want[(r["OrderNo"].strip(), s)] += q
    return want


def check(plan_path, sku_path, pallets_path, order_paths=()):
    skus = load_skus(sku_path)
    pal = json.load(open(pallets_path))["pallet_types"]
    rows = []
    with open(plan_path, newline="", encoding="utf-8-sig") as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
            rows.append({"p": r["pallet"], "t": r.get("pallet_type", "EUR") or "EUR", "o": r.get("order", ""), "s": r["sku"],
                         "d": int(num(r.get("drop") or "0") or 0), "x": num(r["x_mm"]), "y": num(r["y_mm"]), "z": num(r["z_mm"]),
                         "l": num(r["len_mm"]), "w": num(r["wid_mm"]), "h": num(r["hgt_mm"])})
    c = Counter()
    by_p = defaultdict(list)
    for r in rows:
        by_p[r["p"]].append(r)
    cog_max = 0.0
    cog_by = {}
    for p, rs in by_p.items():
        pt = pal[rs[0]["t"]]
        L, W, Hmax = pt["length_mm"], pt["width_mm"], pt["max_total_height_mm"] - pt["deck_height_mm"]
        tot = 0.0
        mx = my = 0.0
        for a in rs:
            sk = skus.get(a["s"])
            kg = sk["kg"] if sk and sk["kg"] else 0.0
            tot += kg
            mx += kg * (a["x"] + a["l"] / 2)
            my += kg * (a["y"] + a["w"] / 2)
            if a["x"] < -TOL or a["y"] < -TOL or a["x"] + a["l"] > L + TOL or a["y"] + a["w"] > W + TOL:
                c["overhang"] += 1
            if a["z"] + a["h"] > Hmax + TOL:
                c["height"] += 1
            if sk:
                dims = sorted([a["l"], a["w"], a["h"]])
                if sk["H"] is None or any(abs(u - v) > TOL for u, v in zip(dims, sorted([sk["L"], sk["W"], sk["H"]]))) \
                        or (sk["twu"] and abs(a["h"] - sk["H"]) > TOL):
                    c["orientation"] += 1
                if sk["rule"] == "BOTTOM_ONLY" and a["z"] > TOL:
                    c["bottom_only"] += 1
        if tot > pt["max_load_kg"] + 0.01:
            c["weight"] += 1
        if tot:
            off = math.hypot(mx / tot - L / 2, my / tot - W / 2)
            cog_by[p] = round(off, 1)
            cog_max = max(cog_max, off)
        n = len(rs)
        for i in range(n):
            a = rs[i]
            sup = 0.0
            load = 0.0
            reach_bad = False
            for j in range(n):
                if i == j:
                    continue
                b = rs[j]
                ox = min(a["x"] + a["l"], b["x"] + b["l"]) - max(a["x"], b["x"])
                oy = min(a["y"] + a["w"], b["y"] + b["w"]) - max(a["y"], b["y"])
                oz = min(a["z"] + a["h"], b["z"] + b["h"]) - max(a["z"], b["z"])
                if j > i and ox > TOL and oy > TOL and oz > TOL:
                    c["overlap"] += 1
                if ox > TOL and oy > TOL and abs(b["z"] + b["h"] - a["z"]) <= TOL:
                    sup += ox * oy
                above = ox > TOL and oy > TOL and b["z"] >= a["z"] + a["h"] - TOL
                if above:
                    sk = skus.get(b["s"])
                    load += sk["kg"] if sk and sk["kg"] else 0.0
                front = ox > TOL and oz > TOL and b["y"] + b["w"] <= a["y"] + TOL
                if b["d"] > a["d"] and (above or front):
                    reach_bad = True
            if a["z"] > TOL and sup < 0.7 * a["l"] * a["w"] - 1e-6:
                c["support"] += 1
            sk = skus.get(a["s"])
            if sk and load > sk["top"] + 0.01:
                c["stackload"] += 1
            if reach_bad:
                c["reach"] += 1
    out = {"pallets": len(by_p), "cartons": len(rows)}
    for k in ("overlap", "overhang", "height", "weight", "support", "orientation", "stackload", "bottom_only", "reach"):
        out[k] = c[k]
    if order_paths:
        want = ordered_cartons(order_paths, skus)
        have = Counter((r["o"], r["s"]) for r in rows)
        out["missing"] = sum((want - have).values())
        out["extra"] = sum((have - want).values())
        ot = order_types(order_paths)
        out["wrong_pallet_type"] = sum(1 for r in rows if r["o"] in ot and r["t"] != ot[r["o"]])
        out["missing_skus"] = ",".join("%sx%d" % (s, n) for s, n in sorted(Counter(s for (o, s), k in (want - have).items() for _ in range(k)).items())) or "-"
    out["cog_max_mm"] = round(cog_max, 1)
    out["cog_over_100"] = sum(1 for v in cog_by.values() if v > 100)
    out["cog_over_100_pallets"] = ",".join(sorted(p for p, v in cog_by.items() if v > 100)) or "-"
    out["cog_by_pallet"] = cog_by
    out["by_pallet"] = {p: len(rs) for p, rs in sorted(by_p.items())}
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    r = check(args[0], args[1], args[2], args[3:])
    r.pop("by_pallet")
    r.pop("cog_by_pallet")
    for k, v in r.items():
        print("%s %s" % (k, v))
    print("violations_total %d" % sum(r[k] for k in ("overlap", "overhang", "height", "weight", "support", "orientation",
                                                       "stackload", "bottom_only")))
