#!/usr/bin/env python3
"""Generator + QA reference engine for the grainsettle card (new50 #44).

Makes Lena's coop/ folder (scale-house ticket exports, grade limits, board discount schedules, contracts, bids, splits,
pricing requests, payments set-up, the AS/400 settlement export), the check-only inputs and the truth files the hidden
checks compare against. Python stdlib only, deterministic (random.Random seeded per data set).

  python3 -I gen/grainsettle_gen.py --out samples --truth truth --check-inputs check_inputs

All members, farms, lenders, banks, elevators and the co-op are fictional. Grade limits are transcribed from the US
Standards for Grain (7 CFR 810, public domain) as the persona keeps them; discount schedules are invented.
"""
import argparse
import csv
import datetime as dt
import io
import json
import os
import random
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_CEILING, ROUND_FLOOR

CENT = D("0.01")


def r2(x):
    return D(x).quantize(CENT, rounding=ROUND_HALF_UP)


def ceil_div(a, b):
    return int((D(a) / D(b)).to_integral_value(rounding=ROUND_CEILING))


def fmt(x):
    return format(D(x), "f")


STD_WT = {"CORN": 56, "SORGHUM": 56, "SOYBEANS": 60, "WHEAT": 60}
COMMS = ["CORN", "SOYBEANS", "SORGHUM", "WHEAT"]
ELEVATORS = [("E1", "Hadley", "main house, 2 truck scales"), ("E2", "Ludell Spur", "shuttle loader, 2 scales"),
             ("E3", "Wexford", "older scale PC, semicolon export"), ("E4", "Pine Ridge", "seasonal, 1 scale")]
TKT_BASE = {"E1": 41000, "E2": 20100, "E3": 7300, "E4": 88000}

# ---------------------------------------------------------------- grade limits (7 CFR 810, as Lena keeps them)
# factor order: min test weight; max heat damaged; max total damaged; max FM (BCFM/BNFM/FM); max splits (soybeans)
GRADES = {
    "CORN": [("US1", 56.0, 0.1, 3.0, 2.0, None), ("US2", 54.0, 0.2, 5.0, 3.0, None), ("US3", 52.0, 0.5, 7.0, 4.0, None),
             ("US4", 49.0, 1.0, 10.0, 5.0, None), ("US5", 46.0, 3.0, 15.0, 7.0, None)],
    "SOYBEANS": [("US1", 56.0, 0.2, 2.0, 1.0, 10.0), ("US2", 54.0, 0.5, 3.0, 2.0, 20.0),
                 ("US3", 52.0, 1.0, 5.0, 3.0, 30.0), ("US4", 49.0, 3.0, 8.0, 5.0, 40.0)],
    "SORGHUM": [("US1", 57.0, 0.2, 2.0, 4.0, None), ("US2", 55.0, 0.5, 5.0, 7.0, None),
                ("US3", 53.0, 1.0, 10.0, 10.0, None), ("US4", 51.0, 3.0, 15.0, 13.0, None)],
    "WHEAT": [("US1", 60.0, 0.2, 2.0, 0.4, None), ("US2", 58.0, 0.2, 4.0, 0.7, None), ("US3", 56.0, 0.5, 7.0, 1.3, None),
              ("US4", 54.0, 1.0, 10.0, 3.0, None), ("US5", 51.0, 3.0, 15.0, 5.0, None)],
}


def grade(t):
    for g, tw, heat, dmg, fm, spl in GRADES[t["commodity"]]:
        if (D(t["test_weight"]) >= D(str(tw)) and D(t["heat"]) <= D(str(heat)) and D(t["damage"]) <= D(str(dmg))
                and D(t["fm"]) <= D(str(fm)) and (spl is None or D(t["splits"] or "0") <= D(str(spl)))):
            return g
    return "SG"


def grade_limits_text():
    out = ["# US grade limits as used at the scale houses (transcribed from the US Standards for Grain, 7 CFR 810).",
           "# One line per commodity and grade: minimum test weight lb/bu, then maximum percent for heat damaged,",
           "# total damaged kernels, foreign material (BCFM for corn, BNFM for sorghum, FM for soybeans and wheat)",
           "# and splits (soybeans only). A sample that meets no grade is Sample grade (SG).",
           "# commodity grade min_tw max_heat max_damage max_fm max_splits"]
    for c in ["CORN", "SOYBEANS", "SORGHUM", "WHEAT"]:
        for g, tw, heat, dmg, fm, spl in GRADES[c]:
            out.append(f"{c:<9} {g}  {tw:>4.1f}  {heat:>3.1f}  {dmg:>4.1f}  {fm:>4.1f}  {'-' if spl is None else f'{spl:.1f}'}")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- board discount schedules
SCHED = {
    2025: {
        "CORN": dict(base_moisture="15.0", shrink_per_point="1.4", handling_shrink="0.5", drying_cents_per_point="4.0",
                     tw_base="54.0", tw_floor="50.0", tw_step="0.5", tw_cents="2", tw_cents_below="3",
                     fm_free="3.0", fm_rule="deduct", damage_free="5.0", damage_cents="2", sample_grade_cents="15",
                     storage_free_until="2025-12-31", storage_cents_per_day="0.10",
                     dp_flat_cents="1.5", dp_cents_per_day="0.05"),
        "SOYBEANS": dict(base_moisture="13.0", shrink_per_point="1.3", handling_shrink="0.0", drying_cents_per_point="5.0",
                         tw_base="", tw_floor="", tw_step="", tw_cents="", tw_cents_below="",
                         fm_free="1.0", fm_rule="deduct", damage_free="2.0", damage_cents="3", sample_grade_cents="15",
                         storage_free_until="2025-12-31", storage_cents_per_day="0.10",
                         dp_flat_cents="1.5", dp_cents_per_day="0.05"),
        "SORGHUM": dict(base_moisture="14.0", shrink_per_point="1.4", handling_shrink="0.5", drying_cents_per_point="4.0",
                        tw_base="55.0", tw_floor="51.0", tw_step="1.0", tw_cents="2", tw_cents_below="3",
                        fm_free="4.0", fm_rule="deduct", damage_free="5.0", damage_cents="2", sample_grade_cents="15",
                        storage_free_until="2025-12-31", storage_cents_per_day="0.10",
                        dp_flat_cents="1.5", dp_cents_per_day="0.05"),
        "WHEAT": dict(base_moisture="13.5", shrink_per_point="1.3", handling_shrink="0.0", drying_cents_per_point="5.0",
                      tw_base="58.0", tw_floor="55.0", tw_step="0.5", tw_cents="3", tw_cents_below="5",
                      fm_free="", fm_rule="dockage", damage_free="4.0", damage_cents="2", sample_grade_cents="15",
                      storage_free_until="2025-09-30", storage_cents_per_day="0.10",
                      dp_flat_cents="1.5", dp_cents_per_day="0.05"),
    },
}
SCHED[2026] = json.loads(json.dumps(SCHED[2025]))
SCHED[2026]["WHEAT"].update(tw_base="58.0", tw_floor="56.0", tw_cents="4", tw_cents_below="6", damage_cents="3",
                            storage_free_until="2026-09-30")
SCHED[2026]["CORN"].update(drying_cents_per_point="4.5", handling_shrink="0.6", tw_cents="3", storage_free_until="2026-12-31")
for c in ("SOYBEANS", "SORGHUM"):
    SCHED[2026][c].update(storage_free_until="2026-12-31")
CROP_YEAR_START = {"WHEAT": (6, 1), "CORN": (9, 1), "SOYBEANS": (9, 1), "SORGHUM": (9, 1)}


def crop_year(comm, date):
    m, d = CROP_YEAR_START[comm]
    return date.year if (date.month, date.day) >= (m, d) else date.year - 1


def schedule_text(year, with_storage=True, typo=False):
    head = [f"# Discount and charge schedule, crop year {year}, as adopted by the board ({'June' if year == 2025 else 'May'} meeting).",
            "# Crop year: wheat from June 1, fall crops (corn, soybeans, sorghum) from September 1.",
            "# Order the board wrote down: weights -> bushels at the standard weight -> weight deductions",
            "#   (wheat: dockage, reported in whole and half percent, fractions below a half dropped;",
            "#    other crops: foreign material above the free level) -> moisture shrink on the clean bushels",
            "#   (shrink = points over base x shrink per point, plus handling shrink when any drying) ->",
            "#   drying charge per point (prorated by tenths) on the clean wet bushels -> discounts in cents per",
            "#   dry bushel (test weight per step or fraction below base, damage per started percent over the free",
            "#   level, sample grade). Bushels and money to the cent, half up.",
            "# Keys: base_moisture, shrink_per_point and handling_shrink in percent; drying_cents_per_point;",
            "#   tw_base = no discount at or above; tw_cents per tw_step (or fraction) below tw_base down to tw_floor,",
            "#   tw_cents_below per tw_step (or fraction) below tw_floor; fm_free = foreign material allowed before the",
            "#   excess is deducted from the weight (fm_rule = deduct), or wheat dockage (fm_rule = dockage);",
            "#   damage_free, damage_cents per started percent over it; sample_grade_cents on Sample grade loads;",
            "#   storage_free_until, storage_cents_per_day (per bushel per day after the free date);",
            "#   dp_flat_cents (once) and dp_cents_per_day (from delivery) for delayed price.",
            f"crop_year = {year}", ""]
    out = list(head)
    for c in ["CORN", "SOYBEANS", "SORGHUM", "WHEAT"]:
        out.append(f"[{c.lower()}]")
        for k, v in SCHED[year][c].items():
            if not with_storage and k.startswith("storage_"):
                continue
            if v == "":
                continue
            if typo and c == "CORN" and k == "shrink_per_point":
                k = "shrink_per_piont"
            out.append(f"{k} = {v}")
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- people (all fictional)
FIRST = ["Dale", "Marvin", "Carol", "Jerome", "Brenda", "Lyle", "Darlene", "Wade", "Kurt", "Elaine", "Roger", "Nadine",
         "Curtis", "Arlene", "Gene", "Loretta", "Dwight", "Janice", "Clint", "Verna", "Hal", "Bonnie", "Rex", "Deb",
         "Trent", "Shelby", "Cody", "Tamara", "Lonnie", "Rita", "Merle", "Joleen", "Garth", "Irene", "Russ", "Fern"]
LAST = ["Brandvold", "Hartzell", "Ostermann", "Kreutzer", "Fahrnbach", "Lindgren", "Schaal", "Vossberg", "Ehrlund",
        "Pankratz", "Dreiling", "Kuhlmeyer", "Strand", "Wetzbarger", "Rauscher", "Elmquist", "Haverkamp", "Brunsell",
        "Toevs", "Unruh", "Kaufmeier", "Achten", "Sporleder", "Mettlen", "Grabbe", "Nusser", "Ochsner", "Yoder-Platt",
        "Siebert", "Kohlrus", "Wendling", "Ruppert", "Feist", "Lohrding", "Merklein", "Zielke", "Abeldt", "Harnly"]
LENDERS = ["Cottonwood Valley Bank", "High Line Ag Credit", "Sappa Creek State Bank"]


def make_members(rng):
    members = []
    used = set()
    no = 1001
    while len(members) < 118:
        f, l = rng.choice(FIRST), rng.choice(LAST)
        if (f, l) in used:
            continue
        used.add((f, l))
        kind = rng.random()
        if kind < 0.18:
            name = f"{l} Farms LLC"
        elif kind < 0.27:
            name = f"{f} & {rng.choice(FIRST)} {l}"
        else:
            name = f"{f} {l}"
        members.append({"member": str(no), "name": name})
        no += rng.choice([1, 1, 2, 3])
    return members


def make_farms(rng, members):
    farms = []
    ops = members[:96]
    landlords = members[96:]
    fid = 1
    for m in ops:
        for _ in range(rng.choice([1, 1, 2, 2, 3])):
            ll, pct = "", ""
            if rng.random() < 0.3:
                ll = rng.choice(landlords + ops[:20])["member"]
                if ll == m["member"]:
                    ll = landlords[0]["member"]
                pct = rng.choice(["33.33", "40", "25", "50", "33.33"])
            farms.append({"farm": f"F{fid:03d}", "operator": m["member"], "landlord": ll, "landlord_pct": pct,
                          "legal": f"{rng.choice(['NE','NW','SE','SW'])}/4 S{rng.randint(1,36)}-T{rng.randint(2,9)}S-R{rng.randint(25,33)}W"})
            fid += 1
    return farms


# ---------------------------------------------------------------- tickets
def tenth(rng, lo, hi):
    return (D(rng.randint(int(lo * 10), int(hi * 10))) / 10).quantize(D("0.1"))


def gen_ticket(rng, comm, date, elev, num, farm, disp_weights=(0.7, 0.2, 0.1), t_in=None):
    semi = rng.random() < 0.8
    tare = rng.randint(27800, 33400) if semi else rng.randint(19800, 22600)
    gross = tare + (rng.randint(44000, 52000) if semi else rng.randint(24000, 30000))
    gross -= gross % 20
    tare -= tare % 20
    if comm == "CORN":
        mo = tenth(rng, 13.6, 19.5) if rng.random() < 0.85 else tenth(rng, 19.6, 24.8)
        tw = tenth(rng, 51.5, 58.4) if rng.random() < 0.9 else tenth(rng, 47.0, 51.4)
        fm, dmg, heat = tenth(rng, 0.6, 3.6), tenth(rng, 0.8, 6.8), tenth(rng, 0.0, 0.1)
        spl = ""
    elif comm == "SOYBEANS":
        mo = tenth(rng, 10.8, 14.6)
        tw = tenth(rng, 53.5, 57.8)
        fm, dmg, heat = tenth(rng, 0.3, 1.9), tenth(rng, 0.2, 3.4), D("0.0")
        spl = str(tenth(rng, 3.0, 16.0))
    elif comm == "SORGHUM":
        mo = tenth(rng, 12.4, 17.8)
        tw = tenth(rng, 52.5, 58.6)
        fm, dmg, heat = tenth(rng, 1.0, 5.6), tenth(rng, 0.4, 6.0), D("0.0")
        spl = ""
    else:
        mo = tenth(rng, 10.9, 14.4)
        tw = tenth(rng, 55.0, 62.6)
        fm, dmg, heat = tenth(rng, 0.0, 0.8), tenth(rng, 0.2, 4.8), D("0.0")
        spl = ""
    dock = str(tenth(rng, 0.0, 2.4)) if comm == "WHEAT" else ""
    r = rng.random()
    disp = "C" if r < disp_weights[0] else ("S" if r < disp_weights[0] + disp_weights[1] else "D")
    if t_in is None:
        t_in = rng.randint(7 * 60, 19 * 60)
    t_out = t_in + rng.randint(6, 22)
    return {"elevator": elev, "ticket": str(num), "date": date.isoformat(),
            "time_in": f"{t_in // 60:02d}:{t_in % 60:02d}", "time_out": f"{t_out // 60:02d}:{t_out % 60:02d}",
            "truck": f"T{rng.randint(10, 99)}", "member": farm["operator"], "farm": farm["farm"], "commodity": comm,
            "gross_lb": str(gross), "tare_lb": str(tare), "moisture": str(mo), "test_weight": str(tw), "fm": str(fm),
            "damage": str(dmg), "heat": str(heat), "dockage": dock, "splits": spl, "disp": disp}


def day_tickets(rng, date, elev, comms, n, farms, counter):
    out = []
    times = sorted(rng.randint(7 * 60, 19 * 60) for _ in range(n))
    for t_in in times:
        comm = rng.choice(comms)
        counter[elev] += 1
        out.append(gen_ticket(rng, comm, date, elev, counter[elev], rng.choice(farms), t_in=t_in))
    return out


STD_COLS = ["Loc", "Ticket", "Date", "TimeIn", "TimeOut", "Truck", "Member", "Farm", "Commodity", "Gross", "Tare",
            "Moisture", "TestWt", "FM", "Damage", "Heat", "Dockage", "Splits", "Disp"]
KEYS = ["elevator", "ticket", "date", "time_in", "time_out", "truck", "member", "farm", "commodity", "gross_lb",
        "tare_lb", "moisture", "test_weight", "fm", "damage", "heat", "dockage", "splits", "disp"]
E3_COLS = ["TKT", "LOC", "DATE", "IN", "OUT", "TRUCK", "CUST", "FARM", "CROP", "GROSS LB", "TARE LB", "MOIST", "TW",
           "FM", "DMG", "HT", "DKG", "SPL", "DSP"]
E3_CROP = {"CORN": "YC", "SOYBEANS": "SB", "SORGHUM": "MILO", "WHEAT": "HRW"}


def write_std(path, tickets, crlf=False, trailer=False, extra_rows=()):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\r\n" if crlf else "\n")
    w.writerow(STD_COLS)
    for t in tickets:
        w.writerow([t[k] for k in KEYS])
    for row in extra_rows:
        w.writerow(row)
    if trailer:
        w.writerow(["TOTAL TICKETS", str(len(tickets))] + [""] * (len(STD_COLS) - 2))
    write(path, buf.getvalue())


def write_e3(path, tickets):
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    w.writerow(E3_COLS)
    for t in tickets:
        d = dt.date.fromisoformat(t["date"])
        row = [t["ticket"], t["elevator"], d.strftime("%m/%d/%y"), t["time_in"], t["time_out"], t["truck"], t["member"],
               t["farm"], E3_CROP[t["commodity"]], t["gross_lb"], t["tare_lb"], t["moisture"], t["test_weight"], t["fm"],
               t["damage"], t["heat"], t["dockage"], t["splits"], t["disp"]]
        w.writerow(row)
    write(path, buf.getvalue())


# ---------------------------------------------------------------- reference engine
def sched_for(t):
    d = dt.date.fromisoformat(t["date"])
    return SCHED[crop_year(t["commodity"], d)][t["commodity"]]


def worksheet(t, sched=None):
    s = sched or sched_for(t)
    comm = t["commodity"]
    net = int(t["gross_lb"]) - int(t["tare_lb"])
    wet = r2(D(net) / D(STD_WT[comm]))
    if s["fm_rule"] == "dockage":
        dock = D(t["dockage"] or "0")
        dock = (dock * 2).to_integral_value(rounding=ROUND_FLOOR) / 2
        ded = r2(wet * dock / 100)
    else:
        over = D(t["fm"]) - D(s["fm_free"])
        ded = r2(wet * over / 100) if over > 0 else D("0.00")
    clean = wet - ded
    mo, base = D(t["moisture"]), D(s["base_moisture"])
    if mo > base:
        shrink = r2((mo - base) * D(s["shrink_per_point"]) + D(s["handling_shrink"]))
        dry_c = (mo - base) * D(s["drying_cents_per_point"])
    else:
        shrink, dry_c = D("0.00"), D("0")
    dry = r2(clean * (1 - shrink / 100))
    drying = r2(clean * dry_c / 100)
    cents = D("0")
    if s["tw_base"]:
        tw, b, fl, st = D(t["test_weight"]), D(s["tw_base"]), D(s["tw_floor"]), D(s["tw_step"])
        if tw < b:
            upper = min(b - tw, b - fl)
            cents += ceil_div(upper, st) * D(s["tw_cents"])
            if tw < fl:
                cents += ceil_div(fl - tw, st) * D(s["tw_cents_below"])
    over = D(t["damage"]) - D(s["damage_free"])
    if over > 0:
        cents += ceil_div(over, 1) * D(s["damage_cents"])
    g = grade(t)
    if g == "SG":
        cents += D(s["sample_grade_cents"])
    disc = r2(dry * cents / 100)
    return {"net_lb": net, "wet_bu": wet, "deduct_bu": ded, "clean_bu": clean, "shrink_pct": shrink, "dry_bu": dry,
            "drying": drying, "disc_cents": cents, "discount": disc, "grade": g}


def apply_corrections(tickets, corrections):
    """tickets: list (original order). corrections: rows in file order (applied by date then file order)."""
    by = {(t["elevator"], t["ticket"]): dict(t) for t in tickets}
    order = [(t["elevator"], t["ticket"]) for t in tickets]
    log = []
    for c in sorted(corrections, key=lambda c: c["date"]):
        key = (c["elevator"], c["ticket"])
        if key not in by:
            log.append(("unknown", key, c))
            continue
        if c["type"] == "VOID":
            by[key]["_void"] = True
        elif c["type"] == "REGRADE":
            for f in ("moisture", "test_weight", "fm", "damage", "heat", "dockage", "splits"):
                if c.get(f):
                    by[key][f] = c[f]
        elif c["type"] == "RETARE":
            by[key]["tare_lb"] = c["tare_lb"]
        elif c["type"] == "REISSUE":
            by[key]["_void"] = True
            nt = dict(by[key])
            nt.pop("_void")
            nt["ticket"] = c["new_ticket"]
            for f in ("member", "farm", "commodity"):
                if c.get(f):
                    nt[f] = c[f]
            nk = (c["elevator"], c["new_ticket"])
            by[nk] = nt
            order.insert(order.index(key) + 1, nk)
        log.append((c["type"], key, c))
    return [by[k] for k in order if not by[k].get("_void")], log


def tkey(t):
    return (t["date"], t["time_out"], t["elevator"], t["ticket"])


def shares(t, farms_by, ws):
    f = farms_by[t["farm"]]
    if not f["landlord"]:
        return [(t["member"], ws["dry_bu"], ws["drying"], ws["discount"], "op")]
    pct = D(f["landlord_pct"])
    lb, ld, lc = r2(ws["dry_bu"] * pct / 100), r2(ws["drying"] * pct / 100), r2(ws["discount"] * pct / 100)
    return [(t["member"], ws["dry_bu"] - lb, ws["drying"] - ld, ws["discount"] - lc, "op"),
            (f["landlord"], lb, ld, lc, "ll")]


def bid(bids, elev, comm, date):
    return bids[(elev, comm, date)]


def settle(tickets, farms, contracts, bids, basis_prices, d_from, d_to, mode="fifo", instructions=None):
    farms_by = {f["farm"]: f for f in farms}
    remaining = {c["contract"]: D(c["bushels"]) - D(c["delivered"]) for c in contracts}
    rows, charges = [], {}
    sel = sorted([t for t in tickets if d_from <= t["date"] <= d_to and t["disp"] == "C"], key=tkey)
    for t in sel:
        ws = worksheet(t)
        for member, bu, drying, disc, role in shares(t, farms_by, ws):
            ch = charges.setdefault(member, [D(0), D(0)])
            ch[0] += drying
            ch[1] += disc
            elig = [c for c in contracts if c["member"] == member and c["commodity"] == t["commodity"]
                    and c["start"] <= t["date"] <= c["end"] and remaining[c["contract"]] > 0]

            def price_of(c):
                if c["type"] == "BASIS":
                    p = basis_prices.get(c["contract"])
                    return None if p is None else D(p) + D(c["basis"])
                return D(c["price"])
            if mode == "best-price":
                elig.sort(key=lambda c: (price_of(c) is None, -(price_of(c) or 0), c["date"], c["contract"]))
            else:
                elig.sort(key=lambda c: (c["date"], c["contract"]))
                if instructions and (member, t["commodity"]) in instructions:
                    pref = instructions[(member, t["commodity"])]
                    elig.sort(key=lambda c: (pref.index(c["contract"]) if c["contract"] in pref else len(pref),
                                             c["date"], c["contract"]))
            left = bu
            for c in elig:
                if left <= 0:
                    break
                take = min(left, remaining[c["contract"]])
                remaining[c["contract"]] -= take
                left -= take
                p = price_of(c)
                rows.append({"member": member, "ticket": f"{t['elevator']}-{t['ticket']}", "contract": c["contract"],
                             "bushels": take, "price": p, "amount": None if p is None else r2(take * p)})
            if left > 0:
                p = D(bid(bids, t["elevator"], t["commodity"], t["date"]))
                rows.append({"member": member, "ticket": f"{t['elevator']}-{t['ticket']}", "contract": "SPOT",
                             "bushels": left, "price": p, "amount": r2(left * p)})
    return rows, charges


def settle_csv(rows):
    out = ["member,ticket,contract,bushels,price,amount"]
    for r in rows:
        out.append(f"{r['member']},{r['ticket']},{r['contract']},{fmt(r['bushels'])},"
                   f"{'' if r['price'] is None else fmt(r['price'])},{'' if r['amount'] is None else fmt(r['amount'])}")
    return "\n".join(out) + "\n"


def stored_lots(tickets, farms, kind):
    farms_by = {f["farm"]: f for f in farms}
    lots = []
    for t in sorted([t for t in tickets if t["disp"] == kind], key=tkey):
        ws = worksheet(t)
        for member, bu, drying, disc, role in shares(t, farms_by, ws):
            lots.append({"member": member, "ticket": f"{t['elevator']}-{t['ticket']}", "elevator": t["elevator"],
                         "commodity": t["commodity"], "date": t["date"], "bu": bu, "kind": kind, "t": t,
                         "conv_date": None, "fixed_storage": D(0)})
    return lots


def lot_charge(lot, bu, on, removed_storage=False):
    s = sched_for(lot["t"])
    on_d = dt.date.fromisoformat(on)
    if lot["kind"] == "S":
        free = dt.date.fromisoformat(s["storage_free_until"])
        days = max(0, (on_d - free).days)
        return days, r2(bu * days * D(s["storage_cents_per_day"]) / 100)
    if lot["conv_date"]:
        days = (on_d - dt.date.fromisoformat(lot["conv_date"])).days
        return days, r2(bu * days * D(s["dp_cents_per_day"]) / 100)
    days = (on_d - dt.date.fromisoformat(lot["date"])).days
    return days, r2(bu * (D(s["dp_flat_cents"]) + days * D(s["dp_cents_per_day"])) / 100)


def price_requests(lots, requests, bids):
    rows, problems = [], []
    for rq in requests:
        want = D(rq["bushels"])
        cand = [l for l in lots if l["member"] == rq["member"] and l["commodity"] == rq["commodity"]
                and l["kind"] == rq["kind"] and l["bu"] > 0]
        avail = sum((l["bu"] for l in cand), D(0))
        if want > avail:
            problems.append((rq, avail))
            continue
        for l in cand:
            if want <= 0:
                break
            take = min(want, l["bu"])
            l["bu"] -= take
            want -= take
            p = D(bid(bids, l["elevator"], l["commodity"], rq["date"]))
            days, ch = lot_charge(l, take, rq["date"])
            fixed = D(0)
            if l["fixed_storage"] and l["fixed_left"] > 0:
                # the office's final storage amount goes with the bushels in proportion; last portion takes the rest
                if take == l["bu"] + take and l["bu"] == 0:
                    fixed = l["fixed_left"]
                else:
                    fixed = r2(l["fixed_storage"] * take / l["conv_bu"])
                l["fixed_left"] -= fixed
            rows.append({"member": l["member"], "ticket": l["ticket"], "kind": l["kind"], "bushels": take, "price": p,
                         "amount": r2(take * p), "charge": ch + fixed, "date": rq["date"]})
    return rows, problems


# ---------------------------------------------------------------- ACH (NACHA)
def aba_ok(r):
    w = [3, 7, 1] * 3
    return len(r) == 9 and r.isdigit() and sum(int(a) * b for a, b in zip(r, w)) % 10 == 0


def aba_make(rng, prefix):
    while True:
        r8 = prefix + "".join(str(rng.randint(0, 9)) for _ in range(8 - len(prefix)))
        for c in range(10):
            if aba_ok(r8 + str(c)):
                return r8 + str(c)


def write(path, text, binary=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb" if binary else "w", newline="" if not binary else None, **({} if binary else {"encoding": "utf-8"})) as f:
        f.write(text)


def write_csv(path, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow([r[h] if isinstance(r, dict) else r[i] for i, h in enumerate(header)])
    write(path, buf.getvalue())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--truth", required=True)
    ap.add_argument("--check-inputs", required=True)
    a = ap.parse_args()
    S = lambda p: os.path.join(a.out, "coop", p)
    T = lambda p: os.path.join(a.truth, p)
    C = lambda p: os.path.join(a.check_inputs, p)
    rng = random.Random(4401)
    members = make_members(rng)
    farms = make_farms(rng, members)
    mem_by = {m["member"]: m for m in members}
    write_csv(S("members.csv"), ["member", "name"], members)
    write_csv(S("elevators.csv"), ["code", "name", "note"], [dict(code=c, name=n, note=x) for c, n, x in ELEVATORS])
    write(S("grades/usda_grade_limits.txt"), grade_limits_text())

    # ---------------- crop year 2025 season (wheat July, fall crops Sep-Nov), all four elevators
    srng = random.Random(4402)
    counter = dict(TKT_BASE)
    season = []
    d = dt.date(2025, 6, 30)
    while d <= dt.date(2025, 7, 25):
        if d.weekday() != 6:
            for e in ("E1", "E2", "E3", "E4"):
                season += day_tickets(srng, d, e, ["WHEAT"], srng.randint(40, 75), farms, counter)
        d += dt.timedelta(days=1)
    d = dt.date(2025, 9, 15)
    while d <= dt.date(2025, 11, 22):
        if d.weekday() != 6:
            comms = ["CORN"] + (["SOYBEANS", "SOYBEANS"] if dt.date(2025, 9, 24) <= d <= dt.date(2025, 10, 31) else []) \
                + (["SORGHUM"] if d >= dt.date(2025, 10, 8) else [])
            for e in ("E1", "E2", "E3", "E4"):
                n = srng.randint(14, 28) if e != "E4" else srng.randint(8, 16)
                season += day_tickets(srng, d, e, comms, n, farms, counter)
        d += dt.timedelta(days=1)
    # planted values in the s1/s2 week (2025-10-06 .. 2025-10-11) for exact edge cases
    week = [t for t in season if "2025-10-06" <= t["date"] <= "2025-10-11"]
    plant = {
        ("E1", 0): dict(commodity="CORN", moisture="15.0", test_weight="54.0", damage="5.0", fm="3.0"),  # all at base
        ("E1", 1): dict(commodity="CORN", moisture="15.1", test_weight="53.5", damage="5.1", fm="3.1"),  # one step each
        ("E1", 2): dict(commodity="CORN", moisture="21.7", test_weight="49.3", damage="7.0", fm="3.6", heat="0.1"),
        ("E2", 0): dict(commodity="CORN", moisture="18.4", test_weight="44.8", damage="16.2", fm="2.1", heat="0.6"),  # SG
        ("E2", 1): dict(commodity="SOYBEANS", moisture="13.0", test_weight="55.9", damage="2.0", fm="1.0", splits="10.0"),
        ("E3", 0): dict(commodity="SORGHUM", moisture="16.3", test_weight="50.2", damage="5.4", fm="4.6"),
        ("E4", 0): dict(commodity="SOYBEANS", moisture="14.2", test_weight="54.1", damage="3.5", fm="1.7", splits="21.0"),
    }
    seen = {}
    for t in week:
        k = (t["elevator"], seen.get(t["elevator"], 0))
        seen[t["elevator"]] = k[1] + 1
        if k in plant:
            t.update(plant[k])
            if t["commodity"] != "SOYBEANS":
                t["splits"] = ""
            if t["disp"] != "C":
                t["disp"] = "C"
    july = [t for t in season if t["date"] in ("2025-07-07", "2025-07-08") and t["elevator"] in ("E1", "E3")]
    jplant = [dict(dockage="1.4", test_weight="57.5"), dict(dockage="0.4", test_weight="58.0"),
              dict(dockage="2.0", test_weight="54.6", moisture="14.1"), dict(dockage="0.5", test_weight="55.0")]
    for t, p in zip(july, jplant):
        t.update(p)

    # ---------------- s1: the week's scale exports
    wk = lambda e: [t for t in week if t["elevator"] == e]
    e1 = wk("E1")
    dup = e1[17]
    write_std(S("scale/2025-10-06/E1.csv"), e1[:18] + [dup] + e1[18:])
    e2 = wk("E2")
    bad = dict(e2[30])
    bad_row = [bad[k] for k in KEYS]
    bad_row[1] = str(int(e2[-1]["ticket"]) + 1)
    bad_row[9], bad_row[10] = "31240", "31260"  # tare above gross: a re-weigh keyed the wrong way round
    write_std(S("scale/2025-10-06/E2.csv"), e2, extra_rows=[bad_row])
    write_e3(S("scale/2025-10-06/E3.csv"), wk("E3"))
    write_std(S("scale/2025-10-06/E4.csv"), wk("E4"), crlf=True, trailer=True)
    reg = sorted(week, key=lambda t: (t["elevator"], int(t["ticket"])))
    write_csv(T("s1_register.csv"), ["elevator", "ticket", "date", "member", "commodity", "net_lb", "gross_bu", "grade"],
              [dict(elevator=t["elevator"], ticket=t["ticket"], date=t["date"], member=t["member"], commodity=t["commodity"],
                    net_lb=worksheet(t)["net_lb"], gross_bu=fmt(worksheet(t)["wet_bu"]), grade=grade(t)) for t in reg])
    write_csv(T("s1_register_E4.csv"), ["elevator", "ticket", "date", "member", "commodity", "net_lb", "gross_bu", "grade"],
              [dict(elevator=t["elevator"], ticket=t["ticket"], date=t["date"], member=t["member"], commodity=t["commodity"],
                    net_lb=worksheet(t)["net_lb"], gross_bu=fmt(worksheet(t)["wet_bu"]), grade=grade(t)) for t in reg
               if t["elevator"] == "E4"])
    rec = {}
    for t in week:
        k = (t["date"], t["elevator"], t["commodity"])
        r = rec.setdefault(k, [0, D(0)])
        r[0] += 1
        r[1] += worksheet(t)["wet_bu"]
    write_csv(T("s1_receipts.csv"), ["date", "elevator", "commodity", "tickets", "bushels"],
              [dict(date=k[0], elevator=k[1], commodity=k[2], tickets=v[0], bushels=fmt(v[1])) for k, v in sorted(rec.items())])
    s1 = {"tickets": len(week), "per_elevator": {e: len(wk(e)) for e in ("E1", "E2", "E3", "E4")},
          "duplicate": {"elevator": "E1", "ticket": dup["ticket"]},
          "tare_over_gross": {"elevator": "E2", "ticket": bad_row[1], "line": len(e2) + 2},
          "planted": {f"{e}-{wk(e)[i]['ticket']}": grade(wk(e)[i]) for (e, i) in plant},
          "e4_trailer": True}
    write(T("s1_week.json"), json.dumps(s1, indent=1) + "\n")

    # ---------------- s2: schedules + worksheet
    write(S("schedules/cy2025.txt"), schedule_text(2025))
    write(C("cy2025_typo.txt"), schedule_text(2025, typo=True))
    write_std(S("scale/2025-07-wheat/E1.csv"), [t for t in july if t["elevator"] == "E1"])
    write_e3(S("scale/2025-07-wheat/E3.csv"), [t for t in july if t["elevator"] == "E3"])
    WS_H = ["elevator", "ticket", "commodity", "wet_bu", "deduct_bu", "shrink_pct", "dry_bu", "drying", "disc_cents",
            "discount"]

    def ws_rows(ts):
        out = []
        for t in sorted(ts, key=lambda t: (t["elevator"], t["ticket"])):
            w = worksheet(t)
            out.append(dict(elevator=t["elevator"], ticket=t["ticket"], commodity=t["commodity"], wet_bu=fmt(w["wet_bu"]),
                            deduct_bu=fmt(w["deduct_bu"]), shrink_pct=fmt(w["shrink_pct"]), dry_bu=fmt(w["dry_bu"]),
                            drying=fmt(w["drying"]), disc_cents=fmt(w["disc_cents"]), discount=fmt(w["discount"])))
        return out
    write_csv(T("s2_worksheet_week.csv"), WS_H, ws_rows(week))
    write_csv(T("s2_worksheet_july_wheat.csv"), WS_H, ws_rows(july))
    s2 = {"planted": {}}
    for (e, i) in plant:
        t = wk(e)[i]
        w = worksheet(t)
        s2["planted"][f"{e}-{t['ticket']}"] = {k: fmt(w[k]) for k in ("wet_bu", "deduct_bu", "shrink_pct", "dry_bu", "drying",
                                                                    "disc_cents", "discount")}
    for t in july:
        w = worksheet(t)
        s2["planted"][f"{t['elevator']}-{t['ticket']}"] = {k: fmt(w[k]) for k in ("wet_bu", "deduct_bu", "dry_bu", "disc_cents")}
    write(T("s2_planted.json"), json.dumps(s2, indent=1) + "\n")

    # ---------------- s3: corrections from the Ludell Spur scale office + the auditor's letter
    e2w = wk("E2")
    crng = random.Random(4403)
    corr = []
    picks = [t for t in e2w if t["commodity"] == "CORN" and D(t["moisture"]) > D("17")][:5]
    for i, t in enumerate(picks[:3]):
        corr.append(dict(date="2025-10-14", type="REGRADE", elevator="E2", ticket=t["ticket"],
                         moisture=str(D(t["moisture"]) - D("1.2") - D(i) / 10), test_weight=str(D(t["test_weight"]) + D("0.5")),
                         fm="", damage="", heat="", dockage="", splits="", tare_lb="", new_ticket="", member="", farm="",
                         commodity="", reason="official resample at Wexford lab"))
    # second regrade of the first one, later date: latest wins
    corr.append(dict(date="2025-10-21", type="REGRADE", elevator="E2", ticket=picks[0]["ticket"], moisture=str(D(picks[0]["moisture"]) - D("0.8")),
                     test_weight="", fm="", damage="", heat="", dockage="", splits="", tare_lb="", new_ticket="", member="",
                     farm="", commodity="", reason="member appeal, third sample"))
    rt = e2w[11]
    corr.append(dict(date="2025-10-15", type="RETARE", elevator="E2", ticket=rt["ticket"], moisture="", test_weight="",
                     fm="", damage="", heat="", dockage="", splits="", tare_lb=str(int(rt["tare_lb"]) + 1460), new_ticket="",
                     member="", farm="", commodity="", reason="truck re-tared with grain left in the hopper"))
    vt = e2w[19]
    corr.append(dict(date="2025-10-15", type="VOID", elevator="E2", ticket=vt["ticket"], moisture="", test_weight="",
                     fm="", damage="", heat="", dockage="", splits="", tare_lb="", new_ticket="", member="", farm="",
                     commodity="", reason="test weigh, no grain"))
    it = [t for t in e2w if t["commodity"] == "SOYBEANS"][3]
    other = [f for f in farms if f["operator"] != it["member"] and not f["landlord"]][7]
    corr.append(dict(date="2025-10-16", type="REISSUE", elevator="E2", ticket=it["ticket"], moisture="", test_weight="",
                     fm="", damage="", heat="", dockage="", splits="", tare_lb="", new_ticket=it["ticket"] + "A",
                     member=other["operator"], farm=other["farm"], commodity="", reason="wrong customer keyed at scale"))
    corr.append(dict(date="2025-10-16", type="REGRADE", elevator="E2", ticket="20999", moisture="16.0", test_weight="",
                     fm="", damage="", heat="", dockage="", splits="", tare_lb="", new_ticket="", member="", farm="",
                     commodity="", reason="keyed by night shift"))
    CORR_H = ["date", "type", "elevator", "ticket", "moisture", "test_weight", "fm", "damage", "heat", "dockage", "splits",
              "tare_lb", "new_ticket", "member", "farm", "commodity", "reason"]
    write_csv(S("scale/2025-10-06/corrections_E2.csv"), CORR_H, corr)
    week_c, log = apply_corrections(week, [c for c in corr])
    write_csv(T("s3_worksheet_week_corrected.csv"), WS_H, ws_rows(week_c))
    before = {(t["elevator"], t["ticket"]): worksheet(t) for t in week}
    after = {(t["elevator"], t["ticket"]): worksheet(t) for t in week_c}
    ch_rows = []
    for k in sorted(set(before) | set(after)):
        b, af = before.get(k), after.get(k)
        if b and af and b["dry_bu"] == af["dry_bu"] and b["discount"] == af["discount"] and b["drying"] == af["drying"]:
            continue
        ch_rows.append(dict(elevator=k[0], ticket=k[1], dry_bu_before=fmt(b["dry_bu"]) if b else "",
                            dry_bu_after=fmt(af["dry_bu"]) if af else ""))
    write_csv(T("s3_corrections.csv"), ["elevator", "ticket", "dry_bu_before", "dry_bu_after"], ch_rows)
    s3 = {"regrade_twice": picks[0]["ticket"], "retare": rt["ticket"], "void": vt["ticket"], "reissue": it["ticket"],
          "reissue_new": it["ticket"] + "A", "reissue_member": other["operator"], "unknown_ticket": "20999",
          "tickets_after": len(week_c)}
    for k in ("regrade_twice", "retare", "reissue_new"):
        tk = s3[k]
        s3[k + "_ws"] = {f: fmt(after[("E2", tk)][f]) for f in ("wet_bu", "shrink_pct", "dry_bu", "drying", "discount")}
    write(T("s3_expect.json"), json.dumps(s3, indent=1) + "\n")
    ex = picks[1]
    exc = dict(ex)
    exc.update(moisture=corr[1]["moisture"], test_weight=corr[1]["test_weight"])
    wb, wa = worksheet(ex), worksheet(exc)
    letter = f"""Hollis & Brandt, Certified Public Accountants  (fictional)
To: the general manager and the board                                   2025-10-28

Re: re-graded loads, interim review of the fall 2025 settlements

During our interim review we traced the re-grades the Ludell Spur scale office keys after an official resample.
The scale software sends them as correction records against the original ticket number; the original ticket is
never edited. The board's rule, as we read it, is that a re-graded load is settled as if the new sample had been
on the ticket: start again from the ticket's original gross and tare, take the new moisture, test weight and
damage, and run the schedule once. Shrink is never applied to bushels that were already shrunk.

Worked example, ticket E2-{ex['ticket']} ({ex['commodity'].lower()}, {ex['date']}):
  gross {ex['gross_lb']} lb, tare {ex['tare_lb']} lb, net {wb['net_lb']} lb = {fmt(wb['wet_bu'])} bu at 56 lb
  original sample: moisture {ex['moisture']} %, test weight {ex['test_weight']}
     -> shrink {fmt(wb['shrink_pct'])} %, dry {fmt(wb['dry_bu'])} bu, drying ${fmt(wb['drying'])}, discounts ${fmt(wb['discount'])}
  resample (2025-10-14): moisture {exc['moisture']} %, test weight {exc['test_weight']}
     -> shrink {fmt(wa['shrink_pct'])} %, dry {fmt(wa['dry_bu'])} bu, drying ${fmt(wa['drying'])}, discounts ${fmt(wa['discount'])}

Two further points for the new program:
 1. When a ticket is re-graded twice (member appeal after an official resample), the records apply in date
    order: the later one replaces the values it carries; values it leaves blank stay as the earlier re-grade set them.
 2. A voided ticket leaves the day totals; a re-issued ticket (suffix A) carries the original weights and sample.
We would like a listing of every corrected ticket with its dry bushels before and after, for the year-end file.
"""
    write(S("audit/regrade_letter_2025-10-28.txt"), letter)

    # ---------------- s4: farms, contracts, bids, basis pricing; settlement of the week
    write_csv(S("farms.csv"), ["farm", "operator", "landlord", "landlord_pct", "legal"], farms)
    brng = random.Random(4404)
    bids = {}
    lvl = {"CORN": D("3.92"), "SOYBEANS": D("9.88"), "SORGHUM": D("3.71"), "WHEAT": D("5.31")}
    off = {"E1": D("0.00"), "E2": D("0.03"), "E3": D("-0.04"), "E4": D("-0.06")}
    d = dt.date(2025, 6, 30)
    while d <= dt.date(2026, 10, 31):
        for c in COMMS:
            lvl[c] = (lvl[c] + D(brng.randint(-6, 6)) / 100).max(D("2.80"))
            for e in ("E1", "E2", "E3", "E4"):
                bids[(e, c, d.isoformat())] = fmt(lvl[c] + off[e])
        d += dt.timedelta(days=1)

    def write_bids(path, a_, b_):
        rows = [dict(date=k[2], elevator=k[0], commodity=k[1], cash_bid=v) for k, v in sorted(bids.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1]))
                if a_ <= k[2] <= b_]
        write_csv(path, ["date", "elevator", "commodity", "cash_bid"], rows)
    write_bids(S("bids/cash_bids_2025.csv"), "2025-06-30", "2025-12-31")
    write_bids(S("bids/cash_bids_2026h1.csv"), "2026-01-01", "2026-06-30")
    write_bids(S("bids/cash_bids_2026h2.csv"), "2026-07-01", "2026-10-31")
    krng = random.Random(4405)
    contracts = []
    cn = 300
    week_members = sorted({m for t in week_c for m in [t["member"]] + [f["landlord"] for f in farms if f["farm"] == t["farm"] and f["landlord"]]})
    for m in week_members:
        for _ in range(krng.choice([0, 1, 1, 2, 3])):
            comm = krng.choice(["CORN", "CORN", "SOYBEANS", "SORGHUM"])
            typ = krng.choice(["CASH", "FWD", "FWD", "BASIS"])
            cn += krng.randint(1, 4)
            cdate = (dt.date(2025, 3, 1) + dt.timedelta(days=krng.randint(0, 200))).isoformat()
            start = krng.choice(["2025-09-15", "2025-10-01", "2025-10-06", "2025-10-08"])
            end = krng.choice(["2025-10-09", "2025-10-31", "2025-11-30"])
            qty = krng.choice([1000, 2000, 2500, 3000, 5000, 8000])
            price = fmt((D({"CORN": "4.05", "SOYBEANS": "10.12", "SORGHUM": "3.86"}[comm]) + D(krng.randint(-30, 30)) / 400))
            contracts.append(dict(contract=f"C25-{cn:04d}", member=m, commodity=comm, type=typ, date=cdate, start=start, end=end,
                                  bushels=str(qty), delivered=str(krng.choice([0, 0, 0, 500, 1200])) if qty > 1500 else "0",
                                  price="" if typ == "BASIS" else price,
                                  basis="" if typ != "BASIS" else fmt(D(krng.randint(-48, -22)) / 100),
                                  futures_month="" if typ != "BASIS" else {"CORN": "CZ25", "SOYBEANS": "SX25", "SORGHUM": "CZ25"}[comm]))
    # planted: a member with a cheap old contract and a dearer new one, so best-price differs from FIFO
    pm = sorted({t["member"] for t in week_c if t["disp"] == "C" and t["commodity"] == "CORN"
                 and not [f for f in farms if f["farm"] == t["farm"] and f["landlord"]]})
    best_member = pm[3]
    contracts = [c for c in contracts if c["member"] != best_member]
    contracts += [dict(contract="C25-0101", member=best_member, commodity="CORN", type="FWD", date="2025-02-11",
                       start="2025-09-15", end="2025-11-30", bushels="1500", delivered="0", price="3.9425", basis="", futures_month=""),
                  dict(contract="C25-0477", member=best_member, commodity="CORN", type="CASH", date="2025-08-28",
                       start="2025-10-01", end="2025-10-31", bushels="1500", delivered="0", price="4.2650", basis="", futures_month="")]
    contracts.sort(key=lambda c: c["contract"])
    CON_H = ["contract", "member", "commodity", "type", "date", "start", "end", "bushels", "delivered", "price", "basis",
             "futures_month"]
    write_csv(S("contracts.csv"), CON_H, contracts)
    basis_prices = {}
    for c in contracts:
        if c["type"] == "BASIS" and krng.random() < 0.6:
            basis_prices[c["contract"]] = fmt(D({"CORN": "4.3125", "SOYBEANS": "10.4450", "SORGHUM": "4.3125"}[c["commodity"]]) + D(krng.randint(-8, 8)) / 400)
    write_csv(S("basis_pricing.csv"), ["contract", "priced_on", "futures"],
              [dict(contract=k, priced_on="2025-10-03", futures=v) for k, v in sorted(basis_prices.items())])
    rows_f, charges_f = settle(week_c, farms, contracts, bids, basis_prices, "2025-10-06", "2025-10-11")
    write(T("s4_settle_fifo.csv"), settle_csv(rows_f))
    rows_b, _ = settle(week_c, farms, contracts, bids, basis_prices, "2025-10-06", "2025-10-11", mode="best-price")
    write(T("s4_settle_best_member.csv"), settle_csv([r for r in rows_b if r["member"] == best_member]))
    write(T("s4_settle_fifo_member.csv"), settle_csv([r for r in rows_f if r["member"] == best_member]))
    # statement totals per member
    tot = {}
    for r in rows_f:
        tot.setdefault(r["member"], D(0))
        tot[r["member"]] += r["amount"] or 0
    stm = []
    for m in sorted(tot):
        dr, dc = charges_f.get(m, [D(0), D(0)])
        stm.append(dict(member=m, gross=fmt(tot[m]), drying=fmt(dr), discounts=fmt(dc), net=fmt(tot[m] - dr - dc)))
    write_csv(T("s4_statement_totals.csv"), ["member", "gross", "drying", "discounts", "net"], stm)
    ll_ticket = next(t for t in week_c if t["disp"] == "C" and [f for f in farms if f["farm"] == t["farm"] and f["landlord"]])
    llf = next(f for f in farms if f["farm"] == ll_ticket["farm"])
    unpriced = [r for r in rows_f if r["price"] is None]
    s4 = {"best_member": best_member, "split_ticket": f"{ll_ticket['elevator']}-{ll_ticket['ticket']}",
          "split_operator": ll_ticket["member"], "split_landlord": llf["landlord"], "split_pct": llf["landlord_pct"],
          "split_dry_bu": fmt(worksheet(ll_ticket)["dry_bu"]),
          "split_rows": [dict(member=r["member"], bushels=fmt(r["bushels"])) for r in rows_f
                         if r["ticket"] == f"{ll_ticket['elevator']}-{ll_ticket['ticket']}"],
          "unpriced_rows": len(unpriced), "rows": len(rows_f),
          "stmt_member": stm[5]["member"], "stmt_net": stm[5]["net"]}
    write(T("s4_expect.json"), json.dumps(s4, indent=1) + "\n")
    write(C("contracts_unknown_member.csv"), open(S("contracts.csv")).read().rstrip("\n") +
          "\nC25-0999,1999,CORN,FWD,2025-07-01,2025-10-01,2025-10-31,2000,0,4.0100,,\n")

    # ---------------- s5: storage + DP lots, pricing requests Jan-Apr 2026
    lots = stored_lots(week_c, farms, "S") + stored_lots(week_c, farms, "D")
    lots.sort(key=lambda l: (tkey(l["t"]), l["kind"]))
    prng = random.Random(4406)
    reqs = []
    holders = sorted({(l["member"], l["commodity"], l["kind"]) for l in lots})
    for (m, c, k) in holders:
        have = sum((l["bu"] for l in lots if (l["member"], l["commodity"], l["kind"]) == (m, c, k)), D(0))
        if prng.random() < 0.55:
            dd = (dt.date(2026, 1, 5) + dt.timedelta(days=prng.randint(0, 100))).isoformat()
            part = (have * D(prng.choice(["0.4", "0.5", "1", "1", "0.75"]))).quantize(D("1"), rounding=ROUND_FLOOR)
            if part > 0:
                reqs.append(dict(date=dd, member=m, commodity=c, kind=k, bushels=fmt(part if part < have else have)))
    over_m = holders[2]
    have_over = sum((l["bu"] for l in lots if (l["member"], l["commodity"], l["kind"]) == over_m), D(0))
    reqs.sort(key=lambda r: (r["date"], r["member"]))
    REQ_H = ["date", "member", "commodity", "kind", "bushels"]
    write_csv(S("pricing/requests_2026q1.csv"), REQ_H, reqs)
    write_csv(C("requests_overdraw.csv"), REQ_H, [dict(date="2026-02-02", member=over_m[0], commodity=over_m[1], kind=over_m[2],
                                                      bushels=fmt((have_over + 250).quantize(D("1"))))])
    import copy
    lots5 = copy.deepcopy(lots)
    for l in lots5:
        l["t"] = next(t for t in week_c if f"{t['elevator']}-{t['ticket']}" == l["ticket"])
    rows5, prob = price_requests(lots5, reqs, bids)
    assert not prob
    for kind, name in (("D", "s5_priced_dp.csv"), ("S", "s5_priced_storage.csv")):
        write_csv(T(name), ["member", "ticket", "kind", "bushels", "price", "amount", "charge"],
                  [dict(member=r["member"], ticket=r["ticket"], kind=r["kind"], bushels=fmt(r["bushels"]), price=fmt(r["price"]),
                        amount=fmt(r["amount"]), charge=fmt(r["charge"])) for r in rows5 if r["kind"] == kind])
    # accrual as of 2026-01-31 on what is still open after requests dated up to then
    lotsA = copy.deepcopy(lots)
    for l in lotsA:
        l["t"] = next(t for t in week_c if f"{t['elevator']}-{t['ticket']}" == l["ticket"])
    price_requests(lotsA, [r for r in reqs if r["date"] <= "2026-01-31"], bids)
    acc = []
    for l in lotsA:
        if l["bu"] > 0:
            days, ch = lot_charge(l, l["bu"], "2026-01-31")
            acc.append(dict(member=l["member"], ticket=l["ticket"], kind=l["kind"], bushels=fmt(l["bu"]), days=days, charge=fmt(ch)))
    for kind, name in (("D", "s5_accrual_dp_2026-01-31.csv"), ("S", "s5_accrual_storage_2026-01-31.csv")):
        write_csv(T(name), ["member", "ticket", "kind", "bushels", "days", "charge"], [r for r in acc if r["kind"] == kind])
    s5 = {"overdraw_member": over_m[0], "overdraw_available": fmt(have_over), "priced_rows": len(rows5),
          "open_lots_2026-01-31": len(acc),
          "storage_charge_total_priced": fmt(sum((r["charge"] for r in rows5 if r["kind"] == "S"), D(0))),
          "dp_charge_total_priced": fmt(sum((r["charge"] for r in rows5 if r["kind"] == "D"), D(0)))}
    write(T("s5_expect.json"), json.dumps(s5, indent=1) + "\n")

    # ---------------- s6: crop year 2026 schedule, July 2026 wheat, crop-year boundary corn, GL map
    write(S("schedules/cy2026.txt"), schedule_text(2026))
    w26rng = random.Random(4407)
    c26 = {"E1": 43900, "E3": 9800, "E2": 24400}
    w26 = []
    for day in ("2026-07-06", "2026-07-07"):
        for e in ("E1", "E3"):
            w26 += day_tickets(w26rng, dt.date.fromisoformat(day), e, ["WHEAT"], 22, farms, c26)
    for t, p in zip(w26, [dict(test_weight="57.5", damage="4.2"), dict(test_weight="55.6", dockage="1.0"),
                          dict(test_weight="56.0", damage="5.0")]):
        t.update(p)
    write_std(S("scale/2026-07-wheat/E1.csv"), [t for t in w26 if t["elevator"] == "E1"])
    write_e3(S("scale/2026-07-wheat/E3.csv"), [t for t in w26 if t["elevator"] == "E3"])
    bnd = []
    for day in ("2026-08-31", "2026-09-01", "2026-09-02"):
        bnd += day_tickets(w26rng, dt.date.fromisoformat(day), "E2", ["CORN"], 9, farms, c26)
    for t in bnd:
        if t["date"] == "2026-08-31":
            t["moisture"] = str(tenth(w26rng, 15.4, 16.9))
    write_std(S("scale/2026-08-31/E2.csv"), bnd)
    write_csv(T("s6_worksheet_wheat_2026.csv"), WS_H, ws_rows(w26))
    write_csv(T("s6_worksheet_boundary.csv"), WS_H, ws_rows(bnd))
    write_csv(T("s6_worksheet_wheat_2026_on_2025_rules.csv"), WS_H,
              [r for r in [dict(zip(WS_H, [t["elevator"], t["ticket"], t["commodity"]] +
                                    [fmt(worksheet(t, SCHED[2025]["WHEAT"])[k]) for k in WS_H[3:]])) for t in w26]])
    gl_map = """# GL account map from the co-op's accountant (fiscal year Sept-Aug). One line per posting type.
# posting            account   description
purchases.CORN       5010      Grain purchases - corn
purchases.SOYBEANS   5020      Grain purchases - soybeans
purchases.SORGHUM    5030      Grain purchases - grain sorghum
purchases.WHEAT      5040      Grain purchases - wheat
drying               4310      Drying income
discounts            4320      Grade discount income
storage              4330      Storage income
dp_service           4340      Delayed price service charges
payable              2110      Grain settlements payable
"""
    write(S("accounting/gl_map.txt"), gl_map)
    gl = {}
    tk_comm = {f"{t['elevator']}-{t['ticket']}": t["commodity"] for t in week_c}
    for r in rows_f:
        if r["amount"] is not None:
            a_ = "5010 5020 5030 5040".split()[COMMS.index(tk_comm[r["ticket"]])]
            gl[a_] = gl.get(a_, D(0)) + r["amount"]
    gl["4310"] = sum((v[0] for v in charges_f.values()), D(0))
    gl["4320"] = sum((v[1] for v in charges_f.values()), D(0))
    gl["2110"] = sum((gl[k] for k in ("5010", "5020", "5030", "5040") if k in gl), D(0)) - gl["4310"] - gl["4320"]
    write_csv(T("s6_gl_week.csv"), ["account", "amount"], [dict(account=k, amount=fmt(v)) for k, v in sorted(gl.items())])
    write(T("s6_expect.json"), json.dumps({"boundary_last_cy2025": next(t["ticket"] for t in reversed(bnd) if t["date"] == "2026-08-31"),
                                           "boundary_first_cy2026": next(t["ticket"] for t in bnd if t["date"] == "2026-09-01"),
                                           "gl": {k: fmt(v) for k, v in gl.items()}}, indent=1) + "\n")

    # ---------------- s7: explicit application instructions (best-price removed)
    instr_members = [best_member] + sorted({c["member"] for c in contracts if c["member"] != best_member
                                            and sum(1 for x in contracts if x["member"] == c["member"] and x["commodity"] == c["commodity"]) > 1})[:3]
    instr = []
    for m in instr_members:
        for comm in ("CORN", "SOYBEANS", "SORGHUM"):
            cs = [c["contract"] for c in contracts if c["member"] == m and c["commodity"] == comm]
            if len(cs) > 1:
                instr.append(dict(member=m, commodity=comm, order=" ".join(reversed(cs)), signed="2026-08-12"))
    write_csv(S("apply-instructions.csv"), ["member", "commodity", "order", "signed"], instr)
    write_csv(C("apply-instructions_bad.csv"), ["member", "commodity", "order", "signed"],
              instr + [dict(member=instr[1]["member"], commodity="SOYBEANS", order="C25-0998 " + instr[1]["order"].split()[0],
                            signed="2026-08-20")])
    inst = {(r["member"], r["commodity"]): r["order"].split() for r in instr}
    rows_i, _ = settle(week_c, farms, contracts, bids, basis_prices, "2025-10-06", "2025-10-11", instructions=inst)
    write(T("s7_settle_instructions.csv"), settle_csv(rows_i))
    write(T("s7_settle_instructions_member.csv"), settle_csv([r for r in rows_i if r["member"] == best_member]))
    minutes7 = f"""Board of directors, regular meeting 2026-08-11 (extract)

7. Contract application. The board adopts the marketing committee's proposal for the 2026 harvest: every member
may sign written application instructions listing his open contracts in the order he wants them filled; a member
who wants his highest-priced contract filled first lists it first. Without signed instructions, delivered bushels are
applied in contract-date order (oldest open contract first). The office's separate "best price" setting is replaced
by the instructions and is to be taken out of the settlement program, so that every application can be traced to a
signed instruction or to the default order. Settlement statements already issued stand as issued. Motion carried 7-0.
"""
    write(S("board/minutes_2026-08-11.txt"), minutes7)

    # ---------------- s8: payments: checkoffs, liens, ACH
    deductions = """# Deductions taken from settlements, per commodity (as remitted by the co-op).
# kind = percent: percent of the gross value of each settlement line, to the cent half up
# kind = per_bushel: cents per settled bushel, to the cent half up
soybeans   percent      0.5    national soybean checkoff
sorghum    percent      0.6    national sorghum checkoff
corn       per_bushel   1.0    state corn checkoff
wheat      per_bushel   2.0    state wheat assessment
"""
    write(S("payments/deductions.txt"), deductions)
    DED = {"SOYBEANS": ("percent", D("0.5")), "SORGHUM": ("percent", D("0.6")), "CORN": ("per_bushel", D("1.0")),
           "WHEAT": ("per_bushel", D("2.0"))}
    pay_members = sorted(tot)
    arng = random.Random(4408)
    liens = []
    for m in arng.sample(pay_members, 6):
        liens.append(dict(member=m, lender=arng.choice(LENDERS), commodity=arng.choice(["CORN", "ALL"]), crop_year="2025",
                          filed="2025-03-14"))
    liens.sort(key=lambda r: r["member"])
    write_csv(S("payments/liens.csv"), ["member", "lender", "commodity", "crop_year", "filed"], liens)
    banks = []
    for m in pay_members:
        if arng.random() < 0.65:
            banks.append(dict(member=m, routing=aba_make(arng, "1011"), account=str(arng.randint(10 ** 7, 10 ** 10)),
                              type=arng.choice(["checking", "checking", "savings"])))
    bad_bank = banks[4]
    bad_bank["routing"] = bad_bank["routing"][:8] + str((int(bad_bank["routing"][8]) + 3) % 10)
    assert not aba_ok(bad_bank["routing"])
    write_csv(S("payments/banks.csv"), ["member", "routing", "account", "type"], banks)
    write(S("payments/ach_setup.txt"), """# ACH origination set-up from the co-op's bank (fictional), for the NACHA file upload
immediate_destination = 101100029
immediate_destination_name = PRAIRIE NATIONAL BANK
immediate_origin = 1481234567
immediate_origin_name = KETTLE BEND GRAIN COOP
company_id = 1481234567
company_name = KETTLEBENDGRAIN
entry_description = GRAIN STL
odfi = 10110002
sec = PPD
""")
    assert aba_ok("101100029")
    lien_by = {}
    for r in liens:
        lien_by.setdefault(r["member"], []).append(r)
    comm_by_member = {}
    for r in rows_f:
        comm_by_member.setdefault(r["member"], set()).add(tk_comm[r["ticket"]])
    payrows, entries, checks = [], [], []
    bank_by = {b["member"]: b for b in banks}
    for m in pay_members:
        ded = D(0)
        for r in rows_f:
            if r["member"] != m or r["amount"] is None:
                continue
            kind, rate = DED[tk_comm[r["ticket"]]]
            ded += r2(r["amount"] * rate / 100) if kind == "percent" else r2(r["bushels"] * rate / 100)
        dr, dc = charges_f.get(m, [D(0), D(0)])
        net = tot[m] - dr - dc - ded
        lns = [l for l in lien_by.get(m, []) if l["commodity"] == "ALL" or l["commodity"] in comm_by_member.get(m, set())]
        if net <= 0:
            continue
        name = mem_by[m]["name"]
        if lns:
            checks.append(dict(member=m, payee=f"{name} and {lns[0]['lender']}", amount=fmt(net)))
        elif m in bank_by and aba_ok(bank_by[m]["routing"]):
            entries.append(dict(member=m, amount=net, b=bank_by[m], name=name))
        else:
            checks.append(dict(member=m, payee=name, amount=fmt(net)))
        payrows.append(dict(member=m, gross=fmt(tot[m]), drying=fmt(dr), discounts=fmt(dc), checkoff=fmt(ded), net=fmt(net),
                            method="check" if (lns or not (m in bank_by and aba_ok(bank_by[m]["routing"]))) else "ach"))
    write_csv(T("s8_payments.csv"), ["member", "gross", "drying", "discounts", "checkoff", "net", "method"], payrows)
    write_csv(T("s8_check_register.csv"), ["member", "payee", "amount"], checks)
    eh = sum(int(e["b"]["routing"][:8]) for e in entries)
    total = sum((e["amount"] for e in entries), D(0))
    ach = {"entries": len(entries), "entry_hash": f"{eh % 10 ** 10:010d}", "total_credit_cents": f"{int(total * 100):012d}",
           "lines": 4 + len(entries), "lines_padded": ((4 + len(entries) + 9) // 10) * 10,
           "blocks": (4 + len(entries) + 9) // 10, "bad_routing_member": bad_bank["member"],
           "entry_lines": [("22" if e["b"]["type"] == "checking" else "32") + e["b"]["routing"] + f"{e['b']['account']:<17}" + f"{int(e['amount'] * 100):010d}"
                           for e in entries]}
    write(T("s8_ach.json"), json.dumps(ach, indent=1) + "\n")

    # ---------------- s9: storage ends; remaining 2025 storage converted to DP on 2026-09-01 with the office's amounts
    lots9 = copy.deepcopy(lots)
    for l in lots9:
        l["t"] = next(t for t in week_c if f"{t['elevator']}-{t['ticket']}" == l["ticket"])
    price_requests(lots9, reqs, bids)
    conv = []
    for l in lots9:
        if l["kind"] == "S" and l["bu"] > 0:
            _, fixed = lot_charge(l, l["bu"], "2026-08-31")
            conv.append(dict(member=l["member"], ticket=l["ticket"], bushels=fmt(l["bu"]), storage_through="2026-08-31",
                             final_storage=fmt(fixed), converted_to="DP", on="2026-09-01"))
            l["kind"] = "D"
            l["conv_date"] = "2026-09-01"
            l["fixed_storage"] = fixed
            l["fixed_left"] = fixed
            l["conv_bu"] = l["bu"]
    write_csv(S("storage/conversion_2026-09-01.csv"), ["member", "ticket", "bushels", "storage_through", "final_storage",
                                                         "converted_to", "on"], conv)
    r9rng = random.Random(4409)
    req9 = []
    for (m, c) in sorted({(l["member"], l["commodity"]) for l in lots9 if l["conv_date"]}):
        if r9rng.random() < 0.6:
            have = sum((l["bu"] for l in lots9 if l["member"] == m and l["commodity"] == c and l["kind"] == "D" and l["conv_date"]), D(0))
            # only converted lots: price them all or part; pick dates in Sept/Oct 2026
            req9.append(dict(date=(dt.date(2026, 9, 8) + dt.timedelta(days=r9rng.randint(0, 40))).isoformat(), member=m,
                             commodity=c, kind="D", bushels=fmt(have if r9rng.random() < 0.6 else (have / 2).quantize(D("1"), rounding=ROUND_FLOOR))))
    req9.sort(key=lambda r: (r["date"], r["member"]))
    # keep the September requests to members with no delayed-price lot of their own in that commodity, so they draw
    # only on converted lots (whose open bushels the conversion file states)
    req9 = [r for r in req9 if all(l["conv_date"] for l in lots9 if l["member"] == r["member"] and l["commodity"] == r["commodity"]
                                   and l["kind"] == "D")]
    write_csv(S("pricing/requests_2026-09.csv"), REQ_H, req9)
    rows9, prob9 = price_requests(lots9, req9, bids)
    assert not prob9
    write_csv(T("s9_priced_converted.csv"), ["member", "ticket", "kind", "bushels", "price", "amount", "charge"],
              [dict(member=r["member"], ticket=r["ticket"], kind=r["kind"], bushels=fmt(r["bushels"]), price=fmt(r["price"]),
                    amount=fmt(r["amount"]), charge=fmt(r["charge"])) for r in rows9])
    write(C("cy2026_with_storage.txt"), schedule_text(2026))
    write(S("schedules/cy2026.txt"), schedule_text(2026))  # s6 file still has storage keys (board removed them later)
    write(S("schedules/cy2026_rev2.txt"), schedule_text(2026, with_storage=False).replace(
        "(May meeting)", "(May meeting; storage lines struck at the August meeting)"))
    write(S("board/minutes_2026-08-25.txt"), """Board of directors, special meeting 2026-08-25 (extract)

3. Paid storage. The co-op will no longer offer paid open storage from 2026-09-01: the space is needed for the
shuttle program. Storage bushels still open on 2026-08-31 are converted to delayed price on 2026-09-01. The office
will compute each member's storage owed through 2026-08-31 under the 2025 schedule and post it as a fixed amount
(storage/conversion_2026-09-01.csv); from then on only the delayed-price service charge accrues, from the
conversion date, with no second flat charge. Storage statements already issued stand as issued.
Motion carried 6-1.
""")
    write(T("s9_expect.json"), json.dumps({"converted_lots": len(conv), "priced_rows": len(rows9)}, indent=1) + "\n")

    # ---------------- s10: the AS/400 settlement export for crop year 2025 and the season's tickets
    corr_season = list(corr[:-1])  # the unknown-ticket record was cleared by the office
    # a few more corrections across the season
    zrng = random.Random(4410)
    more = zrng.sample([t for t in season if t["commodity"] == "CORN" and t not in week and D(t["moisture"]) > D("16")], 6)
    for t in more[:4]:
        corr_season.append(dict(date=(dt.date.fromisoformat(t["date"]) + dt.timedelta(days=9)).isoformat(), type="REGRADE",
                                elevator=t["elevator"], ticket=t["ticket"], moisture=str(D(t["moisture"]) - D("1.0")),
                                test_weight="", fm="", damage="", heat="", dockage="", splits="", tare_lb="", new_ticket="",
                                member="", farm="", commodity="", reason="official resample"))
    for t in more[4:]:
        corr_season.append(dict(date=(dt.date.fromisoformat(t["date"]) + dt.timedelta(days=30)).isoformat(), type="VOID",
                                elevator=t["elevator"], ticket=t["ticket"], moisture="", test_weight="", fm="", damage="",
                                heat="", dockage="", splits="", tare_lb="", new_ticket="", member="", farm="", commodity="",
                                reason="duplicate weigh found at month end"))
    season_new, _ = apply_corrections(season, corr_season)
    write_std(S("season/tickets_cy2025.csv"), season)
    write_csv(S("season/corrections_cy2025.csv"), CORR_H, corr_season)
    # the old system: same board rules, but it only got the s3-week corrections that were keyed into it; the four
    # later re-grades were never keyed there (sent by email), the two month-end voids came after its export, and it
    # cannot hold a ticket number with a suffix. Three manual adjustment records (AJ) were keyed by the office.
    late = {(t["elevator"], t["ticket"]) for t in more}
    old_corr = [c for c in corr_season if (c["elevator"], c["ticket"]) not in late and c["type"] != "REISSUE"]
    old_view, _ = apply_corrections(season, old_corr)
    ccode = {"CORN": "01", "SOYBEANS": "02", "SORGHUM": "05", "WHEAT": "07"}
    lines = []
    for t in sorted(old_view, key=lambda t: (t["elevator"], int(t["ticket"]))):
        tt = dict(t)
        if (tt["elevator"], tt["ticket"]) == ("E2", it["ticket"]):
            tt["member"] = other["operator"]  # the old program re-keyed the customer on the same number
        w = worksheet(tt)
        lines.append("ST" + f"{int(tt['elevator'][1]):02d}" + f"{int(tt['ticket']):08d}" + tt["date"].replace("-", "") +
                     f"{int(tt['member']):06d}" + ccode[tt["commodity"]] + f"{int(w['dry_bu'] * 100):010d}" +
                     f"{int(w['drying'] * 100):08d}" + f"{int(w['discount'] * 100):08d}" + f"{tt['disp']:<2}" + " " * 30)
    adj_members = zrng.sample(sorted({t["member"] for t in season}), 3)
    for i, m in enumerate(adj_members):
        amt = zrng.randint(1500, 48000)
        lines.append("AJ" + "00" + f"{0:08d}" + f"2025112{i + 1}" + f"{int(m):06d}" + "00" + f"{0:010d}" + f"{amt:08d}" +
                     f"{0:08d}" + "  " + f"{'SCALE CREDIT PER GM' if i != 1 else 'HAULING BACKCHARGE':<30}")
    for ln in lines:
        assert len(ln) == 86, len(ln)
    write(S("legacy/SETL2025.DAT"), "".join(ln + "\r\n" for ln in lines))
    write(S("legacy/SETL_LAYOUT.txt"), """SETL2025.DAT  -- settlement detail exported from the old settlement program (IBM i, CPYTOIMPF, fixed width)
One record per line, CRLF, 86 characters, no header. Numbers are unsigned, zero-padded, implied decimals.

 pos  len  field
   1    2  record type: ST = ticket settlement, AJ = manual adjustment keyed by the office
   3    2  elevator number (01 Hadley, 02 Ludell Spur, 03 Wexford, 04 Pine Ridge); 00 on AJ
   5    8  scale ticket number; 0 on AJ
  13    8  date YYYYMMDD (ticket date; keying date on AJ)
  21    6  member number
  27    2  commodity: 01 corn, 02 soybeans, 05 grain sorghum, 07 wheat; 00 on AJ
  29   10  dry bushels, 2 implied decimals
  39    8  drying charge, cents (on AJ: the adjustment amount, cents)
  47    8  discounts, cents
  55    2  disposition (C, S, D) blank on AJ
  57   30  memo
""")
    new_by = {(t["elevator"], t["ticket"]): worksheet(t) for t in season_new}
    old_by = {}
    for ln in lines:
        if ln[:2] == "ST":
            old_by[(f"E{int(ln[2:4])}", str(int(ln[4:12])))] = (D(int(ln[28:38])) / 100, D(int(ln[38:46])) / 100, D(int(ln[46:54])) / 100)
    rec_rows = []
    for k in sorted(set(old_by) | set(new_by), key=lambda k: (k[0], k[1])):
        o, n = old_by.get(k), new_by.get(k)
        if o and n:
            st = "match" if (o[0], o[1], o[2]) == (n["dry_bu"], n["drying"], n["discount"]) else "differs"
        else:
            st = "only_old" if o else "only_new"
        if st != "match":
            rec_rows.append(dict(elevator=k[0], ticket=k[1], status=st))
    write_csv(T("s10_reconcile_exceptions.csv"), ["elevator", "ticket", "status"], rec_rows)
    s10 = {"season_tickets": len(season), "after_corrections": len(season_new),
           "matched": len([k for k in old_by if k in new_by]) - len([r for r in rec_rows if r["status"] == "differs"]),
           "differs": len([r for r in rec_rows if r["status"] == "differs"]),
           "only_old": len([r for r in rec_rows if r["status"] == "only_old"]),
           "only_new": len([r for r in rec_rows if r["status"] == "only_new"]),
           "adjustments": [dict(member=m) for m in adj_members]}
    write(T("s10_expect.json"), json.dumps(s10, indent=1) + "\n")
    write(S("office-notes.txt"), """Notes for the new settlement program (Lena)

- Four elevators: E1 Hadley, E2 Ludell Spur, E3 Wexford, E4 Pine Ridge. Each scale house PC exports the day's tickets.
  Wexford's PC is the old one: semicolons, MM/DD/YY dates, crop codes YC / SB / MILO / HRW.
- Ticket numbers are per elevator. Weights in pounds. Standard bushel weights: corn and sorghum 56 lb, soybeans and
  wheat 60 lb. Bushels to the hundredth.
- Dispositions on the ticket: C = sold (cash or contract), S = open storage, D = delayed price.
- The old settlement program runs on the IBM i in the back office. It still prints the statements until we switch.
- Member and farm lists come from the office (members.csv, farms.csv). Crop-share farms split every load between
  operator and landlord.
""")


if __name__ == "__main__":
    main()
