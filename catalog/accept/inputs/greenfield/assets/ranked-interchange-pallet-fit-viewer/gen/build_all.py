#!/usr/bin/env python3
"""Build every palletplan fixture (samples/) and truth file (truth/). Stdlib only, deterministic.

python3 -I gen/build_all.py
Uses gen/refpack.py (reference packer, proves feasibility) and check_inputs/plancheck.py (the rule checker).
Seeds: 512 (s1-s2), 513 (s3), 514 (s4-s5), 519 (s6-s7), 521 (s8), 526 (s9).
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "check_inputs"))
import refpack   # noqa: E402
import plancheck  # noqa: E402

S, T = ROOT / "samples", ROOT / "truth"

SKU_HDR = "SKU,Description,CaseLength_mm,CaseWidth_mm,CaseHeight_mm,CaseWeight_kg,UnitsPerCase,ThisWayUp,MaxTopLoad_kg,StackRule"
SKUS = [
    ("WAT-2L-6", "Glenmore Still Water 6 x 2 L", 400, 300, 330, 12.6, 6, "Y", 60, ""),
    ("WAT-500-24", "Glenmore Still Water 24 x 500 ml", 400, 300, 210, 12.4, 24, "Y", 70, ""),
    ("SAU-BBQ-12", "Harbour Kitchen BBQ Sauce 12 x 480 g (glass)", 300, 200, 190, 7.9, 12, "Y", 10, "BOTTOM_ONLY"),
    ("SAU-KET-12", "Harbour Kitchen Tomato Ketchup 12 x 500 g (glass)", 300, 200, 200, 8.3, 12, "Y", 10, "BOTTOM_ONLY"),
    ("JAM-STR-12", "Harbour Kitchen Strawberry Jam 12 x 340 g (glass)", 300, 200, 140, 6.0, 12, "Y", 10, "BOTTOM_ONLY"),
    ("CRS-SLT-32", "Burren Crisps Lightly Salted 32 x 25 g", 600, 400, 380, 1.4, 32, "Y", 3, ""),
    ("CRS-CHO-32", "Burren Crisps Cheese & Onion 32 x 25 g", 600, 400, 380, 1.4, 32, "Y", 3, ""),
    ("TIN-BEA-24", "Larkin Baked Beans 24 x 415 g", 400, 300, 120, 10.6, 24, "N", 120, ""),
    ("TIN-TOM-24", "Larkin Chopped Tomatoes 24 x 400 g", 400, 300, 115, 10.2, 24, "N", 120, ""),
    ("CER-OAT-10", "Meadowfield Porridge Oats 10 x 1 kg", 600, 400, 230, 10.5, 10, "N", 40, ""),
    ("CER-CRN-12", "Meadowfield Cornflakes 12 x 500 g", 600, 400, 330, 6.4, 12, "Y", 15, ""),
    ("CAN-COL-24", "Fizzbay Cola 24 x 330 ml", 400, 300, 125, 8.4, 24, "Y", 90, ""),
    ("CAN-LEM-24", "Fizzbay Lemon 24 x 330 ml", 400, 300, 125, 8.4, 24, "Y", 90, ""),
    ("CLN-BLE-12", "Brightwash Thick Bleach 12 x 750 ml", 300, 200, 260, 10.1, 12, "Y", 35, ""),
    ("CLN-WUL-6", "Brightwash Washing-up Liquid 6 x 1 L", 300, 200, 240, 6.6, 6, "Y", 30, ""),
    ("TIS-TP9-5", "Softleaf Toilet Tissue 9 roll x 5", 600, 400, 420, 3.9, 5, "N", 8, ""),
    ("TIS-KR2-12", "Softleaf Kitchen Roll 2 roll x 12", 600, 400, 300, 4.1, 12, "N", 8, ""),
    ("PET-DOG-4", "Kennelwise Adult Dog Food 4 x 2 kg", 400, 300, 180, 8.3, 4, "N", 80, ""),
    ("MLK-UHT-12", "Lakeshore UHT Milk 12 x 1 L", 400, 300, 250, 12.8, 12, "Y", 50, ""),
    ("EGG-FR-30", "Hillcrest Free Range Eggs 30 x 6", 600, 400, 320, 11.0, 30, "Y", 5, ""),
    ("RIC-BAS-10", "Meadowfield Basmati Rice 10 x 1 kg", 400, 300, 160, 10.2, 10, "N", 100, ""),
    ("SUG-GRA-10", "Meadowfield Granulated Sugar 10 x 1 kg", 400, 300, 150, 10.1, 10, "N", 120, ""),
    ("PAR-2M-1", "Shoreline Garden Parasol 2 m", 200, 200, 1700, 9.5, 1, "Y", 20, ""),
]
NORMAL = [s[0] for s in SKUS if s[0] != "PAR-2M-1"]
STORES = [("D0412", "Quickpick Rathmines"), ("D0417", "Quickpick Ranelagh"), ("D0433", "Corner Shop Harold's Cross"),
          ("D0451", "Quickpick Terenure"), ("D0468", "Daly's Centra-style Rathgar"), ("D0502", "Quickpick Dundrum"),
          ("D0519", "Quickpick Churchtown"), ("D0527", "Corner Shop Milltown"), ("D0533", "Quickpick Clonskeagh"),
          ("D0546", "Quickpick Donnybrook"), ("D0558", "Corner Shop Sandymount"), ("D0561", "Quickpick Ringsend")]
ORD_HDR = "OrderNo;Route;Stop;StoreCode;StoreName;SKU;Qty;UOM;PalletType;DeliveryDate"


def skus_dict(rows):
    buf = io.StringIO(SKU_HDR + "\n" + "\n".join(",".join(str(v) for v in r) for r in rows) + "\n")
    tmp = ROOT / "gen" / ".tmp_skus.csv"
    tmp.write_text(buf.getvalue())
    d = plancheck.load_skus(tmp)
    tmp.unlink()
    return d


def write(rel, text, crlf=False):
    p = S / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as fh:
        fh.write(text)
    return p


def sku_csv(rows):
    out = [SKU_HDR]
    for r in rows:
        r = list(r)
        r[1] = '"%s"' % r[1] if ("," in r[1] or "&" in r[1]) else r[1]
        out.append(",".join("" if v is None else str(v) for v in r))
    return "\n".join(out) + "\n"


def make_orders(rng, date, route, stores, lines_per, ptype="EUR", extra=(), ea_lines=0, skus=NORMAL, odd_ea=None, start=0):
    rows, k = [], start
    for stop, (code, name) in enumerate(stores, 1):
        k += 1
        on = "SO-%s-%04d" % (date.replace("-", "")[2:], k)
        picks = rng.sample(skus, lines_per)
        for j, s in enumerate(picks):
            q = rng.choice([2, 3, 4, 4, 5, 6, 8, 10])
            uom = "CS"
            if ea_lines and j < ea_lines:
                upc = [x for x in SKUS if x[0] == s][0][6]
                q, uom = q * upc, "EA"
            rows.append([on, route, stop, code, name, s, q, uom, ptype, date])
        for s, q, uom in extra:
            if stop == 1:
                rows.append([on, route, stop, code, name, s, q, uom, ptype, date])
    if odd_ea:
        rows.append(odd_ea)
    return rows


def orders_csv(rows):
    return ORD_HDR + "\n" + "\n".join(";".join(str(v) for v in r) for r in rows) + "\n"


def cartons_of(rows, skus):
    out = []
    for r in rows:
        s, q, uom = r[5], int(r[6]), r[7]
        n = math.ceil(q / skus[s]["upc"]) if uom == "EA" else q
        out += [{"sku": s, "order": r[0], "drop": int(r[2])}] * n
    return [dict(c) for c in out]


def plan_csv(pallets, ptype, prefix):
    out = ["pallet,pallet_type,order,sku,drop,x_mm,y_mm,z_mm,len_mm,wid_mm,hgt_mm"]
    for k, rows in enumerate(pallets, 1):
        for r in sorted(rows, key=lambda r: (r["z"], r["y"], r["x"])):
            out.append("%s-%02d,%s,%s,%s,%d,%g,%g,%g,%g,%g,%g" % (prefix, k, ptype, r["order"], r["sku"], r["drop"], r["x"], r["y"], r["z"], r["l"], r["w"], r["h"]))
    return "\n".join(out) + "\n"


def main():
    for d in ("wms", "master", "plans", "notes"):
        shutil.rmtree(S / d, ignore_errors=True)
    skus = skus_dict(SKUS)
    pal = {"pallet_types": {"EUR": {"name": "EUR / EPAL 1", "length_mm": 1200, "width_mm": 800, "deck_height_mm": 144,
                                    "max_total_height_mm": 1800, "max_load_kg": 750},
                            "UK": {"name": "UK standard", "length_mm": 1200, "width_mm": 1000, "deck_height_mm": 150,
                                   "max_total_height_mm": 1800, "max_load_kg": 900}}}
    write("master/pallets.json", json.dumps(pal, indent=2) + "\n")
    write("master/sku_master.csv", sku_csv(SKUS), crlf=True)
    truth = {}

    # s1/s2: a day of single-drop store orders (each order its own pallets in s2)
    rng = random.Random(512)
    rows = make_orders(rng, "2026-05-12", "R07", STORES[:6], 7, ea_lines=1,
                       odd_ea=None)
    rows[3][7], rows[3][6] = "EA", 30          # one EA line that is not a whole number of cases (WAT-500-24? see truth)
    write("wms/orders_2026-05-12.csv", orders_csv(rows), crlf=True)
    per = {}
    for r in rows:
        upc = skus[r[5]]["upc"]
        n = int(r[6]) / upc if r[7] == "EA" else int(r[6])
        o = per.setdefault(r[0], {"cartons": 0.0, "kg": 0.0, "m3": 0.0, "split_case": []})
        o["cartons"] += n
        o["kg"] += n * skus[r[5]]["kg"]
        o["m3"] += n * skus[r[5]]["L"] * skus[r[5]]["W"] * skus[r[5]]["H"] / 1e9
        if r[7] == "EA" and int(r[6]) % upc:
            o["split_case"].append(r[5])
    for o in per.values():
        o["kg"] = round(o["kg"], 2); o["m3"] = round(o["m3"], 4)
    truth["s1"] = {"orders": {k: v for k, v in sorted(per.items())}, "lines": len(rows),
                   "split_case_line": {"order": rows[3][0], "sku": rows[3][5], "qty_ea": 30, "upc": skus[rows[3][5]]["upc"]},
                   "eur": pal["pallet_types"]["EUR"], "uk": pal["pallet_types"]["UK"]}
    rows_s2 = [r for r in rows]
    rows_s2[3] = rows_s2[3][:]
    # for planning the split-case line is rounded up to whole cases (plancheck does the same)
    ref = 0
    allc = []
    for on in sorted(per):
        cs = cartons_of([r for r in rows_s2 if r[0] == on], skus)
        ref += len(refpack.pack(cs, skus, pal["pallet_types"]["EUR"], "per_drop"))
        allc += cs
    truth["s2"] = {"ref_pallets": ref, "cartons": len(allc)}

    # s3: a day with the parasol (cannot stand upright on any pallet) and UK pallets for two stores
    rng = random.Random(513)
    rows3 = make_orders(rng, "2026-05-13", "R07", STORES[:4], 7, extra=[("PAR-2M-1", 2, "CS")])
    for r in rows3:
        if r[3] in ("D0433", "D0451"):
            r[8] = "UK"
    write("wms/orders_2026-05-13.csv", orders_csv(rows3), crlf=True)
    truth["s3"] = {"unplaceable": "PAR-2M-1", "unplaceable_cartons": 2, "order": rows3[0][0],
                   "cartons": len(cartons_of(rows3, skus))}

    # s4/s5: crush rules (sauces, jam, crisps, eggs, tissue) on a route with 3 stops
    rng = random.Random(514)
    heavy = ["SAU-BBQ-12", "SAU-KET-12", "JAM-STR-12", "CRS-SLT-32", "CRS-CHO-32", "EGG-FR-30", "TIS-TP9-5", "WAT-2L-6", "TIN-BEA-24", "MLK-UHT-12"]
    rows4 = []
    for stop, (code, name) in enumerate(STORES[6:9], 1):
        on = "SO-260514-%04d" % (100 + stop)
        for s in rng.sample(heavy, 7):
            rows4.append([on, "R11", stop, code, name, s, rng.choice([3, 4, 5, 6]), "CS", "EUR", "2026-05-14"])
    write("wms/orders_2026-05-14.csv", orders_csv(rows4), crlf=True)
    c4 = cartons_of(rows4, skus)
    p4 = refpack.pack(c4, skus, pal["pallet_types"]["EUR"], "per_drop")
    T.mkdir(parents=True, exist_ok=True)
    (T / "ref_plan_s4.csv").write_text(plan_csv(p4, "EUR", "REF4"))
    chk4 = plancheck.check(T / "ref_plan_s4.csv", S / "master/sku_master.csv", S / "master/pallets.json", [S / "wms/orders_2026-05-14.csv"])
    assert all(chk4[k] == 0 for k in ("overlap", "overhang", "height", "weight", "support", "orientation", "stackload", "bottom_only", "missing")), chk4
    truth["s4"] = {"ref_pallets": chk4["pallets"], "cartons": chk4["cartons"], "drops": 3}

    # s6/s7: route R12 with four drops; the rigid lorry takes N pallets
    rng = random.Random(519)
    rows6 = []
    for stop, (code, name) in enumerate(STORES[8:12], 1):
        on = "SO-260519-%04d" % (200 + stop)
        for s in rng.sample(NORMAL, 9):
            rows6.append([on, "R12", stop, code, name, s, rng.choice([4, 5, 6, 8, 10, 12]), "CS", "EUR", "2026-05-19"])
    write("wms/route_R12_2026-05-19.csv", orders_csv(rows6), crlf=True)
    c6 = cartons_of(rows6, skus)
    eur = pal["pallet_types"]["EUR"]
    pd, pr, pf = (refpack.pack(c6, skus, eur, m) for m in ("per_drop", "reach", "fewest"))
    for name, pp in (("per_drop", pd), ("reach", pr), ("fewest", pf)):
        (T / ("ref_plan_s6_%s.csv" % name)).write_text(plan_csv(pp, "EUR", "REF6"))
    chk6 = plancheck.check(T / "ref_plan_s6_reach.csv", S / "master/sku_master.csv", S / "master/pallets.json", [S / "wms/route_R12_2026-05-19.csv"])
    assert all(chk6[k] == 0 for k in ("overlap", "overhang", "height", "weight", "support", "orientation", "stackload", "bottom_only", "missing", "reach")), chk6
    truth["s6"] = {"ref_reach_pallets": len(pr), "ref_per_drop_pallets": len(pd), "ref_fewest_pallets": len(pf),
                   "lorry_pallets": len(pr), "cartons": len(c6), "ref_reach_cog_max": chk6["cog_max_mm"]}
    # s7: last week's approved R12 plan (orders of 2026-05-12, not given) and Liam's hand-calculated pallet
    rng = random.Random(518)
    rows_lw = []
    for stop, (code, name) in enumerate(STORES[8:12], 1):
        on = "SO-260512-%04d" % (500 + stop)
        for s_ in rng.sample(NORMAL, 9):
            rows_lw.append([on, "R12", stop, code, name, s_, rng.choice([4, 5, 6, 8, 10, 12]), "CS", "EUR", "2026-05-12"])
    pr = refpack.pack(cartons_of(rows_lw, skus), skus, eur, "reach")
    offs = [refpack.cog_off(p_, skus) for p_ in pr]
    exk = max(range(len(pr)), key=lambda i: offs[i])
    ex = pr[exk]
    write("plans/cog_example_R12-%02d.csv" % (exk + 1), plan_csv([ex], "EUR", "R12").replace("R12-01,", "R12-%02d," % (exk + 1)))
    kg = sum(skus[r["sku"]]["kg"] for r in ex)
    cx = sum(skus[r["sku"]]["kg"] * (r["x"] + r["l"] / 2) for r in ex) / kg
    cy = sum(skus[r["sku"]]["kg"] * (r["y"] + r["w"] / 2) for r in ex) / kg
    cz = sum(skus[r["sku"]]["kg"] * (r["z"] + r["h"] / 2) for r in ex) / kg
    truth["s7"] = {"example": {"kg": round(kg, 2), "x": round(cx, 1), "y": round(cy, 1), "z": round(cz, 1),
                               "offset": round(math.hypot(cx - 600, cy - 400), 1), "z_with_deck": round(cz + 144, 1)},
                   "limit_mm": 100}
    write("plans/R12_2026-05-12_approved.csv", plan_csv(pr, "EUR", "R12"))
    ck7 = plancheck.check(S / "plans/R12_2026-05-12_approved.csv", S / "master/sku_master.csv", S / "master/pallets.json")
    truth["s7"]["approved_over_100"] = ck7["cog_over_100_pallets"].split(",")
    truth["s7"]["approved_ok"] = sorted(p for p, v in ck7["cog_by_pallet"].items() if v <= 100)
    truth["s7"]["approved_cog_by_pallet"] = ck7["cog_by_pallet"]
    truth["s7"]["ref_reach_over_100"] = chk6["cog_over_100"]
    truth["s7"]["example_pallet"] = "R12-%02d" % (exk + 1)

    # s8: a week of five routes
    rng = random.Random(521)
    week = []
    k = 300
    for day, date in enumerate(["2026-05-25", "2026-05-26", "2026-05-27", "2026-05-28", "2026-05-29"]):
        stores = rng.sample(STORES, 4)
        for stop, (code, name) in enumerate(stores, 1):
            k += 1
            on = "SO-%s-%04d" % (date.replace("-", "")[2:], k)
            for s in rng.sample(NORMAL, 8):
                week.append([on, "R%02d" % (20 + day), stop, code, name, s, rng.choice([3, 4, 5, 6, 8]), "CS", "EUR", date])
    write("wms/orders_week22.csv", orders_csv(week), crlf=True)
    tot = {"per_drop": 0, "reach": 0, "fewest": 0}
    for route in sorted({r[1] for r in week}):
        cs = cartons_of([r for r in week if r[1] == route], skus)
        for m in tot:
            tot[m] += len(refpack.pack(cs, skus, eur, m))
    truth["s8"] = {"ref_totals": tot, "routes": 5, "cartons": len(cartons_of(week, skus))}

    # s9: SKU master v2 (supplier widened the cola tray; a new SKU without height) and last week's approved plan
    v2 = [list(r) for r in SKUS]
    for r in v2:
        if r[0] == "CAN-COL-24":
            r[3] = 310
    v2.append(["CAN-ORG-24", "Fizzbay Orange 24 x 330 ml", 400, 300, None, 8.4, 24, "Y", 90, ""])
    write("master/sku_master_v2.csv", sku_csv(v2), crlf=True)
    # which pallets break with the new width, keeping each carton's position and orientation
    broken = []
    for k2, rows_p in enumerate(pr, 1):
        newrows = []
        for r in rows_p:
            r = dict(r)
            if r["sku"] == "CAN-COL-24":
                if r["l"] == 400: r["w"] = 310
                else: r["l"] = 310
            newrows.append(r)
        tmp = T / ".tmp_plan.csv"
        tmp.write_text(plan_csv([newrows], "EUR", "R12").replace("R12-01", "R12-%02d" % k2))
        ck = plancheck.check(tmp, S / "master/sku_master_v2.csv", S / "master/pallets.json")
        tmp.unlink()
        if ck["overlap"] or ck["overhang"]:
            broken.append({"pallet": "R12-%02d" % k2, "overlap": ck["overlap"], "overhang": ck["overhang"]})
    rows9 = [list(r) for r in rows6 if r[3] == STORES[8][0]]
    rows9.append([rows9[0][0], "R12", 1, rows9[0][3], rows9[0][4], "CAN-ORG-24", 6, "CS", "EUR", "2026-05-26"])
    for r in rows9:
        r[9] = "2026-05-26"
        r[0] = r[0].replace("260519", "260526")
    write("wms/route_R12_2026-05-26.csv", orders_csv(rows9), crlf=True)
    truth["s9"] = {"broken_pallets": broken, "unbroken": ["R12-%02d" % k2 for k2 in range(1, len(pr) + 1) if "R12-%02d" % k2 not in [b["pallet"] for b in broken]],
                   "unresolved_sku": "CAN-ORG-24", "unresolved_cartons": 6, "cola_cartons": sum(1 for p_ in pr for r in p_ if r["sku"] == "CAN-COL-24")}

    # s5 and s10 notes
    write("notes/current_load_sheet.txt",
          "What the loading team lead uses today (typed from the paper sheet pinned at dock 3):\n"
          "  Route / pallet no. / store and drop / layer-by-layer list of cases, bottom layer first /\n"
          "  heavy and glass marked with a red pen / total kg / pallet height / signature of the loader.\n"
          "  Side view drawn by hand when there is time.\n")
    # s2 note: the plan file layout and the physical rules Liam agreed with the dock
    write("notes/plan_csv_format.txt",
          "Pallet plan file (CSV), one row per carton:\n"
          "  pallet,pallet_type,order,sku,drop,x_mm,y_mm,z_mm,len_mm,wid_mm,hgt_mm\n"
          "Axes: x along the 1200 mm side; y across it, y = 0 is the open (front) face; z up from the top of the deck.\n"
          "(x_mm, y_mm, z_mm) is the carton's lowest corner; len/wid/hgt are the placed sizes.\n"
          "A plan is only good if:\n"
          "  - no two cartons share space and nothing hangs over the pallet edge;\n"
          "  - the top of the load stays under the pallet's total height limit (deck included);\n"
          "  - the cartons stay under the pallet's load limit;\n"
          "  - every carton stands on the deck or has at least 70 % of its base on carton tops.\n"
          "A split case is loaded as a whole case.\n")
    write("notes/loader_sheet_columns.txt",
          "Night-shift loader sheet, one row per case, in loading order:\n"
          "  Route, Pallet, LoadSeq, Drop, StoreCode, SKU, Description, Layer, X_mm, Y_mm, Z_mm, Orientation, Kg\n"
          "Footer per pallet: cases, kg, height incl. deck, centre of gravity offset.\n")
    T.mkdir(parents=True, exist_ok=True)
    (T / "palletplan.json").write_text(json.dumps(truth, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    print("ok")


if __name__ == "__main__":
    main()
