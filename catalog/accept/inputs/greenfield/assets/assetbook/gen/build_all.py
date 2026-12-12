#!/usr/bin/env python3
"""assetbook asset generator (stdlib only, deterministic, seed 9025).

Clodagh's files for a 90-person geotechnical consultancy (three offices after a merger): categories, the accountant's
legacy register export, 2025 additions, movements, meter readings, a field log, tag-scanner files, trial balances and
the second-book rules. The `Book` class is the reference engine that writes truth/assetbook.json.
All names, tags, suppliers and staff IDs are fictional. Run from the assets folder: python3 -I gen/build_all.py
"""
import calendar
import csv
import json
import os
import random
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 9025
C2 = Decimal("0.01")
Z = Decimal("0.00")


def q2(x):
    return Decimal(x).quantize(C2, rounding=ROUND_HALF_UP)


def d(s):
    return date(int(s[0:4]), int(s[5:7]), int(s[8:10]))


def ym(x):
    return "%04d-%02d" % (x.year, x.month)


def month_end(y, m):
    return date(y, m, calendar.monthrange(y, m)[1])


def months_between(a_ym, b_ym):
    return (b_ym[0] - a_ym[0]) * 12 + (b_ym[1] - a_ym[1])


def wcsv(path, header, rows, delim=",", crlf=False, pre=()):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delim, lineterminator="\r\n" if crlf else "\n")
        for r in pre:
            w.writerow(r)
        if header:
            w.writerow(header)
        for r in rows:
            w.writerow(r)


def wtext(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


CATS = [  # code, name, cost, accum, expense, method, life months, residual %
    ("RIG", "Drill rigs", "0710", "0711", "7810", "SL", 120, 10),
    ("VEH", "Vehicles", "0720", "0721", "7820", "SL", 60, 15),
    ("SUR", "Survey instruments", "0730", "0731", "7830", "SL", 60, 0),
    ("LAB", "Laboratory equipment", "0740", "0741", "7840", "SL", 84, 0),
    ("SIT", "Site equipment", "0750", "0751", "7850", "SL", 60, 5),
    ("ITE", "IT equipment", "0760", "0761", "7860", "SL", 36, 0),
    ("FFE", "Furniture and fittings", "0770", "0771", "7870", "SL", 120, 0),
]
CAT = {c[0]: dict(code=c[0], name=c[1], gl_cost=c[2], gl_accum=c[3], gl_exp=c[4], method=c[5], life=c[6],
                  resid=c[7]) for c in CATS}
UNITS = {"RIG": ("metres drilled", 60000), "VEH": ("km", 250000)}
CCS = {"COR": ["COR-DRL", "COR-SUR", "COR-LAB", "COR-ADM"], "GAL": ["GAL-DRL", "GAL-SUR", "GAL-ADM"],
       "LIM": ["LIM-DRL", "LIM-ADM"]}
LOCS = {"COR": ["COR-YARD", "COR-STORE", "COR-LAB", "COR-OFFICE"], "GAL": ["GAL-YARD", "GAL-STORE", "GAL-OFFICE"],
        "LIM": ["LIM-YARD", "LIM-OFFICE"]}
DESC = {
    "RIG": ["Comacchio MC 450P rotary rig", "Geotool GTR 790 rig", "Dando Terrier 2002 windowless sampler",
            "Atlas Copco Mustang A32 rig", "Fraste Multidrill XL rig", "cable percussion rig 2 tonne winch"],
    "VEH": ["Toyota Hilux 2.8 D-4D crew cab", "Ford Ranger XLT double cab", "Isuzu D-Max 1.9 utility",
            "Ford Transit Custom van", "Iveco Daily 7.2 t tipper", "Mitsubishi L200 double cab"],
    "SUR": ["Leica TS16 total station", "Trimble S7 total station", "Leica GS18 GNSS rover", "Trimble R12i GNSS",
            "Leica LS15 digital level", "Riegl VZ-400i scanner tripod kit", "Geomax Zoom90 robotic station"],
    "LAB": ["GDS triaxial cell 100 mm", "Controls oedometer frame", "Wille shear box", "Casagrande cone apparatus",
            "Matest compression frame 2000 kN", "drying oven 250 L", "Mettler balance 6 kg 0.01 g"],
    "SIT": ["Honda WB30 water pump", "Atlas Copco QAS 20 generator", "piezometer readout unit",
            "Geonor H-60 shear vane", "dynamic cone penetrometer", "Hilti TE 1000 breaker", "inclinometer probe"],
    "ITE": ["Dell Latitude 5450 laptop", "HP ZBook Power G10", "Panasonic Toughbook 40", "Synology NAS RS1221+",
            "Dell U2723QE monitor", "Zebra TC21 handheld", "Lenovo ThinkPad P16s"],
    "FFE": ["office desk bank of four", "plan chest A0 10 drawer", "core store racking bay", "meeting table 8 seat",
            "fireproof safe", "kitchen fit-out", "sample cold store shelving"],
}
COST_RANGE = {"RIG": (180000, 620000), "VEH": (28000, 76000), "SUR": (4200, 46000), "LAB": (1800, 58000),
              "SIT": (800, 24000), "ITE": (700, 4200), "FFE": (300, 9200)}
COUNTS = {"RIG": 38, "VEH": 74, "SUR": 420, "LAB": 380, "SIT": 520, "ITE": 900, "FFE": 260}


def home_cc(cat, office, rng):
    ccs = CCS[office]
    if cat in ("RIG", "SIT"):
        return [c for c in ccs if c.endswith("DRL")][0]
    if cat == "SUR":
        return [c for c in ccs if c.endswith("SUR")][0] if office != "LIM" else "LIM-DRL"
    if cat == "LAB":
        return "COR-LAB"
    if cat == "VEH":
        return rng.choice([c for c in ccs if c.endswith("DRL") or c.endswith("SUR")])
    return [c for c in ccs if c.endswith("ADM")][0]


def home_loc(cat, office, rng):
    if cat in ("RIG", "VEH", "SIT"):
        return office + "-YARD"
    if cat == "LAB":
        return "COR-LAB"
    if cat == "SUR":
        return office + ("-STORE" if office != "LIM" else "-OFFICE")
    return office + "-OFFICE"


# ---------------------------------------------------------------------------------------------- the engine
class Asset:
    def __init__(self, tag, cat, cost, inservice, cc, loc, accum=Z, legacy=False, months_elapsed=0):
        self.tag, self.cat, self.cost, self.inservice, self.cc, self.loc = tag, cat, cost, inservice, cc, loc
        c = CAT[cat]
        self.residual = q2(cost * c["resid"] / 100)
        self.accum = accum
        self.method = "SL"
        self.disposed = None
        if legacy:
            self.months_left = c["life"] - months_elapsed
            dep = cost - self.residual - accum
            self.monthly = q2(dep / self.months_left) if self.months_left > 0 and dep > 0 else Z
            self.start = (2025, 1)
        else:
            self.months_left = c["life"]
            self.monthly = q2((cost - self.residual) / c["life"])
            y, m = inservice.year, inservice.month + 1
            if m == 13:
                y, m = y + 1, 1
            self.start = (y, m)
        self.rate = None       # per-unit rate after the units-of-use switch
        self.est_units = 0     # estimated units charged since the last actual reading
        self.last_reading = None

    def nbv(self):
        return self.cost - self.accum

    def remaining(self):
        return self.cost - self.residual - self.accum

    def sl_charge(self, y, m):
        if self.disposed or (y, m) < self.start or self.months_left <= 0 or self.remaining() <= 0:
            return Z
        if self.months_left == 1:
            return self.remaining()
        return min(self.monthly, self.remaining())


class Book:
    def __init__(self, assets):
        self.assets = {a.tag: a for a in assets}
        self.lines = []        # (month, tag, cc, cat, amount)
        self.disposals = []    # dict
        self.flags = []
        self.closed = []

    def run_month(self, y, m, transfers=(), disposals=(), readings=None, uou_from=None, s6_rule=True):
        me = month_end(y, m)
        tr_by = {}
        for t in transfers:
            if t["date"].year == y and t["date"].month == m:
                tr_by.setdefault(t["tag"], []).append(t)
        dp_by = {}
        for x in disposals:
            if x["date"].year == y and x["date"].month == m:
                dp_by[x["tag"]] = x
        for tag in sorted(self.assets):
            a = self.assets[tag]
            if a.disposed:
                continue
            if uou_from and a.cat in UNITS and (y, m) >= uou_from and a.method == "SL":
                life_units = UNITS[a.cat][1]
                r30 = readings[tag].get((uou_from[0], uou_from[1] - 1), 0)
                a.rate = (a.remaining() / Decimal(life_units - r30)) if life_units > r30 else Decimal(0)
                a.rate = a.rate.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
                a.method = "UOU"
                a.last_reading = r30
            # charge for the month
            if a.method == "UOU":
                rd = readings[tag].get((y, m))
                if rd is None:
                    hist = [readings[tag].get((yy, mm)) for (yy, mm) in _prev_months(y, m, 4)]
                    deltas = [hist[i + 1] - hist[i] for i in range(3) if hist[i] is not None and hist[i + 1] is not None]
                    units = round(sum(deltas) / len(deltas)) if deltas else 0
                    a.est_units += units
                    self.flags.append(dict(tag=tag, month="%04d-%02d" % (y, m), estimated_units=units))
                else:
                    units = max(0, rd - a.last_reading - a.est_units)
                    a.last_reading = rd
                    a.est_units = 0
                charge = min(q2(a.rate * units), a.remaining()) if (y, m) >= a.start else Z
            else:
                charge = a.sl_charge(y, m)
            dp = dp_by.get(tag)
            trs = tr_by.get(tag, [])
            if dp and dp.get("pct") is None:
                # full disposal: the disposal month is not charged
                holder = trs[-1]["to"] if trs else a.cc
                nbv = a.nbv()
                gain = dp["proceeds"] - nbv
                self.disposals.append(dict(tag=tag, date=dp["date"].isoformat(), kind=dp["kind"], cost=str(a.cost),
                                           accum=str(a.accum), nbv=str(nbv), proceeds=str(dp["proceeds"]),
                                           gain=str(gain), cc=holder, cat=a.cat))
                a.disposed = dp["date"]
                if trs:
                    a.cc = trs[-1]["to"]
                    a.loc = trs[-1].get("loc", a.loc)
                continue
            if dp and dp.get("pct") is not None:
                pct = dp["pct"] / Decimal(100)
                rc, ra = q2(a.cost * pct), q2(a.accum * pct)
                rres = q2(a.residual * pct)
                gain = dp["proceeds"] - (rc - ra)
                self.disposals.append(dict(tag=tag, date=dp["date"].isoformat(), kind=dp["kind"] + " (partial %s%%)" %
                                           dp["pct"], cost=str(rc), accum=str(ra), nbv=str(rc - ra),
                                           proceeds=str(dp["proceeds"]), gain=str(gain), cc=a.cc, cat=a.cat))
                a.cost -= rc
                a.accum -= ra
                a.residual -= rres
                a.monthly = q2(a.monthly * (1 - pct))
                charge = a.sl_charge(y, m) if a.method == "SL" else q2(charge * (1 - pct))
            if charge > 0:
                if trs:
                    t = trs[0]
                    dim = calendar.monthrange(y, m)[1]
                    share_from = q2(charge * Decimal(t["date"].day - 1) / Decimal(dim))
                    self.lines.append(("%04d-%02d" % (y, m), tag, a.cc, a.cat, share_from))
                    self.lines.append(("%04d-%02d" % (y, m), tag, t["to"], a.cat, charge - share_from))
                else:
                    self.lines.append(("%04d-%02d" % (y, m), tag, a.cc, a.cat, charge))
                a.accum += charge
                if a.method == "SL":
                    a.months_left -= 1
            for t in trs:
                a.cc = t["to"]
                a.loc = t.get("loc", a.loc)
        self.closed.append((y, m))

    def month_total(self, mon, by="cc"):
        out = {}
        for (mm, tag, cc, cat, amt) in self.lines:
            if mm == mon:
                k = cc if by == "cc" else cat
                out[k] = out.get(k, Z) + amt
        return out


def _prev_months(y, m, n):
    out = []
    for i in range(n, 0, -1):
        mm, yy = m - i, y
        while mm <= 0:
            mm += 12
            yy -= 1
        out.append((yy, mm))
    return out


# ---------------------------------------------------------------------------------------------- data
def main():
    rng = random.Random(SEED)
    # ---- legacy register (as at 31 Dec 2024)
    legacy = []
    n_c, n_l = 0, 0
    for cat in ("RIG", "VEH", "SUR", "LAB", "SIT", "ITE", "FFE"):
        for i in range(COUNTS[cat]):
            office = rng.choices(["COR", "GAL", "LIM"], [5, 3, 3])[0]
            if cat == "LAB":
                office = "COR"
            life = CAT[cat]["life"]
            # in-service between 2010 and 2024; IT newer
            lo = 2021 if cat == "ITE" else 2010
            ins = date(lo, 1, 1) + timedelta(days=rng.randint(0, (date(2024, 12, 20) - date(lo, 1, 1)).days))
            if office == "LIM":
                n_l += 1
                tag = "LDS%04d" % (1000 + n_l * 3)
            else:
                n_c += 1
                tag = "GT-%05d" % (n_c * 2 + 101)
            lo_c, hi_c = COST_RANGE[cat]
            cost = q2(Decimal(rng.randint(lo_c * 100, hi_c * 100)) / 100)
            resid = q2(cost * CAT[cat]["resid"] / 100)
            start = (ins.year, ins.month + 1) if ins.month < 12 else (ins.year + 1, 1)
            elapsed = max(0, months_between(start, (2024, 12)) + 1)
            elapsed_c = min(elapsed, life)
            monthly = q2((cost - resid) / life)
            accum = min(cost - resid, monthly * elapsed_c) if elapsed_c < life else cost - resid
            if office == "LIM" and elapsed_c < life and elapsed_c > 0:
                # the contractor charged from the in-service month: one month more
                accum = min(cost - resid, monthly * (elapsed_c + 1))
            legacy.append(dict(tag=tag, cat=cat, desc=rng.choice(DESC[cat]), cost=cost, ins=ins, office=office,
                               cc=home_cc(cat, office, rng), loc=home_loc(cat, office, rng), accum=accum,
                               elapsed=elapsed_c, serial="%s%06d" % (rng.choice("ABCDEFGHJKLMNPRSTVWXYZ"),
                                                                     rng.randint(0, 999999)),
                               custodian="EMP%04d" % rng.randint(1001, 1190), note=""))
    # notes: 14 scrapped-but-not-written-off, 1 sold vehicle the GL already removed
    scr = rng.sample([a for a in legacy if a["cat"] in ("SIT", "ITE", "LAB")], 14)
    for a in scr:
        a["note"] = rng.choice(["scrapped 2023 - not written off", "scrapped 2023, still on books",
                                "scrapped Mar 2023 (water damage) - not written off"])
    sold = [a for a in legacy if a["cat"] == "VEH" and a["office"] == "GAL" and a["elapsed"] < 60][0]
    sold["note"] = "sold 18/11/24 - GL updated, remove from register"
    legacy.sort(key=lambda a: (a["office"] == "LIM", a["tag"]))

    # ---- additions 2025 H1
    additions = []
    for i in range(150):
        cat = rng.choices(["RIG", "VEH", "SUR", "LAB", "SIT", "ITE", "FFE"], [2, 8, 22, 14, 30, 60, 14])[0]
        office = rng.choices(["COR", "GAL", "LIM"], [5, 3, 3])[0]
        if cat == "LAB":
            office = "COR"
        ins = date(2025, 1, 6) + timedelta(days=rng.randint(0, 170))
        lo_c, hi_c = COST_RANGE[cat]
        cost = q2(Decimal(rng.randint(lo_c * 100, hi_c * 100)) / 100)
        additions.append(dict(tag="GT-%05d" % (6001 + i * 2), cat=cat, desc=rng.choice(DESC[cat]), cost=cost, ins=ins,
                              office=office, cc=home_cc(cat, office, rng), loc=home_loc(cat, office, rng),
                              invoice="PI-25-%05d" % rng.randint(100, 99999),
                              supplier=rng.choice(["Irish Survey Supplies Ltd", "Geotest Instruments Ltd",
                                                   "Shannon Plant Sales", "Atlantic Fleet Motors",
                                                   "Midland IT Distribution", "Corrib Office Interiors",
                                                   "Lee Valley Lab Services"]),
                              custodian="EMP%04d" % rng.randint(1001, 1190)))
    additions.sort(key=lambda a: (a["ins"], a["tag"]))
    # pin one easy asset for s1 checks: a total station bought on 14 Mar 2025
    pin = dict(tag="GT-06999", cat="SUR", desc="Leica TS16 total station", cost=Decimal("38450.00"),
               ins=date(2025, 3, 14), office="GAL", cc="GAL-SUR", loc="GAL-STORE", invoice="PI-25-04471",
               supplier="Irish Survey Supplies Ltd", custodian="EMP1044")
    pin_it = dict(tag="GT-06997", cat="ITE", desc="Panasonic Toughbook 40", cost=Decimal("3999.00"),
                  ins=date(2025, 1, 31), office="COR", cc="COR-ADM", loc="COR-OFFICE", invoice="PI-25-00388",
                  supplier="Midland IT Distribution", custodian="EMP1102")
    additions += [pin, pin_it]
    additions.sort(key=lambda a: (a["ins"], a["tag"]))

    # ---- movements 2025 (s4): disposals incl. the 14 scraps (31 Jan), sales, trade-ins, partials; transfers
    reg = [a for a in legacy if a is not sold]
    disposals = []
    for a in scr:
        disposals.append(dict(tag=a["tag"], date=date(2025, 1, 31), kind="scrap", proceeds=Z, pct=None))
    pool = [a for a in reg if a not in scr and a["cat"] in ("VEH", "SIT", "SUR", "ITE")]
    for a in rng.sample(pool, 22):
        kind = rng.choice(["sale", "sale", "trade-in", "scrap"])
        dt = date(2025, rng.randint(2, 6), rng.randint(1, 28))
        proceeds = Z if kind == "scrap" else q2(a["cost"] * Decimal(rng.randint(5, 45)) / 100)
        disposals.append(dict(tag=a["tag"], date=dt, kind=kind, proceeds=proceeds, pct=None))
    part = [a for a in reg if a["cat"] in ("LAB", "FFE") and a not in scr and a["elapsed"] < 50][:2]
    disposals.append(dict(tag=part[0]["tag"], date=date(2025, 4, 22), kind="sale", proceeds=Decimal("1850.00"),
                          pct=Decimal(40)))
    disposals.append(dict(tag=part[1]["tag"], date=date(2025, 5, 9), kind="scrap", proceeds=Z, pct=Decimal(25)))
    disposed_tags = {x["tag"] for x in disposals}
    transfers = []
    movable = [a for a in reg if a["cat"] in ("RIG", "VEH", "SUR", "SIT") and a["tag"] not in disposed_tags
               and a["elapsed"] < CAT[a["cat"]]["life"] - 14]
    for a in rng.sample(movable, 26):
        to_office = rng.choice([o for o in ("COR", "GAL", "LIM") if o != a["office"]])
        to_cc = home_cc(a["cat"], to_office, rng)
        dt = date(2025, rng.randint(2, 6), rng.randint(2, 27))
        transfers.append(dict(tag=a["tag"], date=dt, frm=a["cc"], to=to_cc, loc=home_loc(a["cat"], to_office, rng)))
    transfers.sort(key=lambda t: (t["date"], t["tag"]))
    # pin a clear transfer example: a rig moved from Cork to Limerick on 11 March
    rig_pin = [a for a in movable if a["cat"] == "RIG" and a["office"] == "COR" and
               a["tag"] not in {t["tag"] for t in transfers}][0]
    transfers.append(dict(tag=rig_pin["tag"], date=date(2025, 3, 11), frm=rig_pin["cc"], to="LIM-DRL", loc="LIM-YARD"))
    transfers.sort(key=lambda t: (t["date"], t["tag"]))

    # ---- readings (s5): cumulative counters for rigs and vehicles, Dec 2024 .. Dec 2025, some months missing
    live = [a for a in reg if a["cat"] in UNITS] + [a for a in additions if a["cat"] in UNITS]
    readings = {}
    missing = set()
    for a in live:
        base = rng.randint(4000, 30000) if a["cat"] == "RIG" else rng.randint(20000, 160000)
        if a in additions:
            base = 0
        cur = base
        r = {}
        for (yy, mm) in [(2024, 12)] + [(2025, k) for k in range(1, 13)]:
            if a in additions and date(yy, mm, 28) < a["ins"]:
                continue
            step = rng.randint(250, 1300) if a["cat"] == "RIG" else rng.randint(1200, 4200)
            cur += step
            r[(yy, mm)] = cur
        readings[a["tag"]] = r
    for a in rng.sample([a for a in live if a in reg], 9):
        mm = rng.choice([6, 7, 9, 10])
        missing.add((a["tag"], (2025, mm)))

    # ---- s6 field log: September movements at the Galway yard, two same-month transfer-then-sale
    g_pool = [a for a in reg if a["cat"] in ("SIT", "SUR") and a["office"] == "GAL" and
              a["elapsed"] < CAT[a["cat"]]["life"] - 14 and
              a["tag"] not in disposed_tags and a["tag"] not in {t["tag"] for t in transfers}]
    gl = rng.sample(g_pool, 5)
    s6_transfers = [dict(tag=gl[0]["tag"], date=date(2025, 9, 3), frm=gl[0]["cc"], to=home_cc(gl[0]["cat"], "LIM", rng),
                         loc="LIM-YARD"),
                    dict(tag=gl[1]["tag"], date=date(2025, 9, 8), frm=gl[1]["cc"], to=home_cc(gl[1]["cat"], "COR", rng),
                         loc="COR-YARD"),
                    dict(tag=gl[2]["tag"], date=date(2025, 9, 15), frm=gl[2]["cc"], to=home_cc(gl[2]["cat"], "LIM", rng),
                         loc="LIM-YARD")]
    s6_disposals = [dict(tag=gl[0]["tag"], date=date(2025, 9, 24), kind="sale",
                         proceeds=q2(gl[0]["cost"] * Decimal("0.22")), pct=None),
                    dict(tag=gl[1]["tag"], date=date(2025, 9, 26), kind="trade-in",
                         proceeds=q2(gl[1]["cost"] * Decimal("0.18")), pct=None),
                    dict(tag=gl[3]["tag"], date=date(2025, 9, 19), kind="scrap", proceeds=Z, pct=None)]

    # ---------------------------------------------------------------------------------- write samples
    wcsv(os.path.join(S, "register/categories.csv"),
         ["category", "name", "gl_cost", "gl_accumulated", "gl_expense", "method", "life_months", "residual_pct"],
         [[c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7]] for c in CATS])
    wcsv(os.path.join(S, "register/cost_centres.csv"), ["cost_centre", "office", "description"],
         [[cc, cc[:3], {"DRL": "Drilling", "SUR": "Survey", "LAB": "Laboratory", "ADM": "Office and admin"}[cc[4:]]]
          for o in ("COR", "GAL", "LIM") for cc in CCS[o]])
    wcsv(os.path.join(S, "register/additions_2025-H1.csv"),
         ["Tag", "Description", "Category", "Cost EUR", "In service", "Cost centre", "Location", "Custodian",
          "Purchase invoice", "Supplier"],
         [[a["tag"], a["desc"], a["cat"], str(a["cost"]), a["ins"].strftime("%d/%m/%Y"), a["cc"], a["loc"],
           a["custodian"], a["invoice"], a["supplier"]] for a in additions])

    def money(x, style):
        s = "{:,.2f}".format(x)
        return ("€" + s) if style else s

    rows = []
    for i, a in enumerate(legacy):
        style = i % 3 == 0
        dstr = a["ins"].strftime("%d/%m/%Y") if a["office"] != "LIM" else a["ins"].isoformat()
        rows.append([a["tag"], a["desc"], a["serial"], a["cat"], a["office"], a["cc"], a["loc"], a["custodian"],
                     dstr, money(a["cost"], style), CAT[a["cat"]]["life"] // 12, money(a["accum"], not style),
                     money(a["cost"] - a["accum"], False), a["note"]])
    pre = [["Fixed asset register - all offices (Cork, Galway, Limerick from 1 May 2024) - exported 08/01/2025"],
           ["Identification", "", "", "", "Where", "", "", "", "Cost", "", "", "Depreciation to 31/12/2024", "", ""]]
    hdr = ["Tag No", "Description", "Serial", "Cat", "Office", "Cost centre", "Location", "Custodian", "Date in service",
           "Cost", "Life (yrs)", "Acc dep", "NBV", "Notes"]
    tot_cost = sum(a["cost"] for a in legacy)
    tot_acc = sum(a["accum"] for a in legacy)
    rows.append([])
    rows.append(["TOTAL", "", "", "", "", "", "", "", "", money(tot_cost, False), "", money(tot_acc, False),
                 money(tot_cost - tot_acc, False), ""])
    wcsv(os.path.join(S, "legacy/fixed_asset_register_export_2025-01-08.csv"), hdr, rows, crlf=True, pre=pre)
    # trial balance at 31 Dec 2024 (fixed-asset accounts only), the sold vehicle already out of the GL
    tb = []
    for c in CATS:
        cs = sum(a["cost"] for a in reg if a["cat"] == c[0])
        ac = sum(a["accum"] for a in reg if a["cat"] == c[0])
        tb.append([c[2], "%s - cost" % c[1], str(cs), ""])
        tb.append([c[3], "%s - accumulated depreciation" % c[1], "", str(ac)])
    wcsv(os.path.join(S, "ledger/trial_balance_2024-12-31_fixed_assets.csv"), ["Account", "Name", "Debit", "Credit"], tb)
    wcsv(os.path.join(S, "movements/disposals_2025-H1.csv"), ["Tag", "Date", "Type", "Proceeds EUR", "Percent"],
         [[x["tag"], x["date"].isoformat(), x["kind"], str(x["proceeds"]), "" if x["pct"] is None else str(x["pct"])]
          for x in sorted(disposals, key=lambda x: (x["date"], x["tag"]))])
    wcsv(os.path.join(S, "movements/transfers_2025-H1.csv"), ["Tag", "Date", "From cost centre", "To cost centre",
                                                              "To location"],
         [[t["tag"], t["date"].isoformat(), t["frm"], t["to"], t["loc"]] for t in transfers])
    wcsv(os.path.join(S, "register/units_of_use.csv"), ["category", "unit", "life_units", "from_month"],
         [["RIG", "metres drilled", 60000, "2025-05"], ["VEH", "km", 250000, "2025-05"]])
    rrows = []
    for tag in sorted(readings):
        for (yy, mm), v in sorted(readings[tag].items()):
            if (tag, (yy, mm)) in missing:
                continue
            rrows.append([tag, month_end(yy, mm).isoformat(), v])
    wcsv(os.path.join(S, "readings/meter_readings_2025.csv"), ["Tag", "Reading date", "Counter"], rrows)
    log = []
    for t in s6_transfers:
        log.append([t["date"].isoformat(), t["tag"], "TRANSFER", t["frm"], t["to"], t["loc"], ""])
    for x in s6_disposals:
        log.append([x["date"].isoformat(), x["tag"], x["kind"].upper(), "", "", "", str(x["proceeds"])])
    log.sort()
    wcsv(os.path.join(S, "movements/galway_yard_log_2025-09.csv"), ["Date", "Tag", "Movement", "From CC", "To CC",
                                                                    "To location", "Proceeds EUR"], log)

    # ---------------------------------------------------------------------------------- the reference runs
    def build(with_legacy=True, with_additions=True):
        assets = []
        if with_legacy:
            for a in reg:
                assets.append(Asset(a["tag"], a["cat"], a["cost"], a["ins"], a["cc"], a["loc"], accum=a["accum"],
                                    legacy=True, months_elapsed=a["elapsed"]))
        if with_additions:
            for a in additions:
                assets.append(Asset(a["tag"], a["cat"], a["cost"], a["ins"], a["cc"], a["loc"]))
        return Book(assets)

    rd_eff = {tag: {k: v for k, v in r.items() if (tag, k) not in missing} for tag, r in readings.items()}
    truth = {}
    # s1: additions only, schedules
    b = build(False, True)
    p = b.assets["GT-06999"]
    truth["s1"] = {"GT-06999": {"monthly": str(p.monthly), "first_month": "2025-04", "last_month": "2030-03",
                                "months": 60, "residual": str(p.residual)},
                   "GT-06997": {"monthly": str(b.assets["GT-06997"].monthly), "first_month": "2025-02",
                                "last_month": "2028-01", "last_charge": str(q2(Decimal("3999.00")) -
                                                                             b.assets["GT-06997"].monthly * 35)},
                   "additions": len(additions),
                   "rig_add": {a["tag"]: {"monthly": str(b.assets[a["tag"]].monthly),
                                          "residual": str(b.assets[a["tag"]].residual)}
                               for a in additions if a["cat"] == "RIG"}}
    # s2: close Jan..Apr on additions only
    b = build(False, True)
    for mth in range(1, 5):
        b.run_month(2025, mth)
    truth["s2"] = {"apr_by_cc": {k: str(v) for k, v in sorted(b.month_total("2025-04").items())},
                   "apr_total": str(sum(b.month_total("2025-04").values(), Z)),
                   "mar_total": str(sum(b.month_total("2025-03").values(), Z)),
                   "feb_total": str(sum(b.month_total("2025-02").values(), Z)),
                   "apr_by_cat": {k: str(v) for k, v in sorted(b.month_total("2025-04", "cat").items())},
                   "catchup_feb_mar": str(sum(b.month_total("2025-02").values(), Z) +
                                          sum(b.month_total("2025-03").values(), Z))}
    # s3: migration + opening balance + January
    ob = {}
    for c in CATS:
        ob[c[0]] = {"cost": str(sum(a["cost"] for a in reg if a["cat"] == c[0])),
                    "accum": str(sum(a["accum"] for a in reg if a["cat"] == c[0])),
                    "count": sum(1 for a in reg if a["cat"] == c[0])}
    b = build(True, True)
    b.run_month(2025, 1)
    jan = b.month_total("2025-01")
    lim_one = [a for a in reg if a["office"] == "LIM" and 0 < a["elapsed"] < CAT[a["cat"]]["life"] - 2][0]
    la = b.assets[lim_one["tag"]]
    truth["s3"] = {"imported": len(reg), "rows_in_export": len(legacy), "excluded_sold": sold["tag"],
                   "excluded_sold_cost": str(sold["cost"]), "excluded_sold_accum": str(sold["accum"]),
                   "flagged_scrapped": sorted(a["tag"] for a in scr), "opening": ob,
                   "opening_total_cost": str(sum(a["cost"] for a in reg)),
                   "opening_total_accum": str(sum(a["accum"] for a in reg)),
                   "jan_total": str(sum(jan.values(), Z)), "jan_by_cc": {k: str(v) for k, v in sorted(jan.items())},
                   "limerick_example": {"tag": lim_one["tag"], "jan_charge": str(la.monthly),
                                        "accum_2024": str(lim_one["accum"])}}
    # s4: + disposals and transfers, Jan..Jun
    b = build(True, True)
    for mth in range(1, 7):
        b.run_month(2025, mth, transfers=transfers, disposals=disposals)
    dsp = {x["tag"]: x for x in b.disposals}
    rig_mar = [l for l in b.lines if l[0] == "2025-03" and l[1] == rig_pin["tag"]]
    truth["s4"] = {"disposals": dsp, "gain_total_h1": str(sum(Decimal(x["gain"]) for x in b.disposals)),
                   "partials": [part[0]["tag"], part[1]["tag"]],
                   "rig_transfer": {"tag": rig_pin["tag"], "from": rig_pin["cc"], "to": "LIM-DRL",
                                    "mar_from": str(rig_mar[0][4]), "mar_to": str(rig_mar[1][4])},
                   "jun_by_cc": {k: str(v) for k, v in sorted(b.month_total("2025-06").items())},
                   "jun_total": str(sum(b.month_total("2025-06").values(), Z)),
                   "scrap_jan_count": len(scr)}
    sale_pins = sorted([x for x in b.disposals if x["kind"] == "sale" and "partial" not in x["kind"]],
                       key=lambda x: x["tag"])[:2]
    truth["s4"]["sale_examples"] = [x["tag"] for x in sale_pins]
    # s5: units of use from May
    b = build(True, True)
    for mth in range(1, 13):
        b.run_month(2025, mth, transfers=transfers, disposals=disposals, readings=rd_eff, uou_from=(2025, 5))
    rig_ex = sorted(t for t in readings if t.startswith(("GT", "LDS")) and
                    next(a for a in reg + additions if a["tag"] == t)["cat"] == "RIG" and t in b.assets and
                    not b.assets[t].disposed and t != rig_pin["tag"] and b.assets[t].rate and
                    b.assets[t].rate > 0 and t not in {t2["tag"] for t2 in transfers})[0]
    lines_rig = {l[0]: str(l[4]) for l in b.lines if l[1] == rig_ex}
    est = sorted(b.flags, key=lambda f: (f["tag"], f["month"]))
    est_tag = est[0]["tag"]
    lines_est = {l[0]: str(sum((x[4] for x in b.lines if x[1] == est_tag and x[0] == l[0]), Z))
                 for l in b.lines if l[1] == est_tag}
    truth["s5"] = {"rig_example": {"tag": rig_ex, "rate": str(b.assets[rig_ex].rate), "charges": lines_rig},
                   "estimated": est, "estimated_example": {"tag": est_tag, "charges": lines_est},
                   "may_total": str(sum(b.month_total("2025-05").values(), Z)),
                   "may_by_cat": {k: str(v) for k, v in sorted(b.month_total("2025-05", "cat").items())}}
    # s6: + the September yard log (same-month transfer and disposal)
    b6 = build(True, True)
    for mth in range(1, 13):
        b6.run_month(2025, mth, transfers=transfers + s6_transfers, disposals=disposals + s6_disposals,
                     readings=rd_eff, uou_from=(2025, 5))
    sep = {x["tag"]: x for x in b6.disposals if x["date"].startswith("2025-09")}
    sep_lines = [l for l in b6.lines if l[0] == "2025-09" and l[1] in (gl[0]["tag"], gl[1]["tag"], gl[2]["tag"],
                                                                         gl[3]["tag"])]
    truth["s6"] = {"sep_disposals": sep, "sep_lines": [[l[1], l[2], str(l[4])] for l in sep_lines],
                   "same_month": [gl[0]["tag"], gl[1]["tag"]], "transfer_only": gl[2]["tag"],
                   "sep_total": str(sum(b6.month_total("2025-09").values(), Z)),
                   "sep_by_cc": {k: str(v) for k, v in sorted(b6.month_total("2025-09").items())}}
    # s7: catch-up removed (no truth beyond s2's numbers)
    truth["s7"] = {"missing_month": "2025-02"}
    # s8: stocktake on 14 Nov 2025 (register state after Oct close)
    bst = build(True, True)
    for mth in range(1, 11):
        bst.run_month(2025, mth, transfers=transfers + s6_transfers, disposals=disposals + s6_disposals,
                      readings=rd_eff, uou_from=(2025, 5))
    tagged = [a for a in bst.assets.values() if not a.disposed and a.cat in ("SUR", "LAB", "SIT", "ITE", "FFE")]
    srng = random.Random(SEED + 8)
    not_found = set(x.tag for x in srng.sample(tagged, 23))
    wrong = srng.sample([a for a in tagged if a.tag not in not_found and a.loc[:3] != "LIM"], 11)
    unexpected = ["GT-07311", "GT-07315", "LDS0988", "GT-00099", "GT-07320"]
    scans = {"COR": [], "GAL": [], "LIM": []}
    wrong_map = {}
    for a in sorted(tagged, key=lambda a: a.tag):
        if a.tag in not_found:
            continue
        office = a.loc[:3]
        loc = a.loc
        if a in wrong:
            office = "LIM" if office != "LIM" else "COR"
            loc = office + ("-YARD" if a.cat == "SIT" else "-OFFICE")
            wrong_map[a.tag] = {"registered": a.loc, "scanned": loc}
        scans[office].append([a.tag, loc])
    for i, u in enumerate(unexpected):
        scans[["COR", "GAL", "LIM", "COR", "GAL"][i]].append([u, ["COR-STORE", "GAL-STORE", "LIM-OFFICE", "COR-OFFICE",
                                                                  "GAL-OFFICE"][i]])
    dup = scans["COR"][5][:]
    scans["COR"].append(dup)
    for office, rows_ in scans.items():
        srng.shuffle(rows_)
        out = []
        t0 = 8 * 3600 + 12 * 60
        for j, (tag, loc) in enumerate(rows_):
            tt = t0 + j * srng.randint(6, 40)
            out.append(["2025-11-14 %02d:%02d:%02d" % (tt // 3600 % 24, tt // 60 % 60, tt % 60),
                        {"COR": "TC21-0417", "GAL": "TC21-0422", "LIM": "TC21-0436"}[office], tag, loc])
        wcsv(os.path.join(S, "stocktake/2025-11-14_%s_scan.csv" % office), ["ScanTime", "DeviceID", "Barcode",
                                                                             "Location"], out)
    nf_sorted = sorted(not_found)
    res_rows = []
    for t in sorted(wrong_map)[:6]:
        res_rows.append([t, "relocate", wrong_map[t]["scanned"], "confirmed by site lead"])
    for t in nf_sorted[:4]:
        res_rows.append([t, "write-off", "", "not found after second search"])
    res_rows.append([unexpected[0], "register", "COR-STORE", "bought on card in October, invoice to follow"])
    wcsv(os.path.join(S, "stocktake/resolutions_2025-11-21.csv"), ["Tag", "Action", "Location", "Comment"], res_rows)
    truth["s8"] = {"expected_tagged": len(tagged), "missing": nf_sorted, "missing_count": len(nf_sorted),
                   "wrong_location": wrong_map, "wrong_count": len(wrong_map), "unexpected": sorted(unexpected),
                   "duplicate_scan": dup[0], "found_count": len(tagged) - len(nf_sorted),
                   "after_resolutions": {"missing_count": len(nf_sorted) - 4, "written_off": nf_sorted[:4],
                                         "relocated": sorted(wrong_map)[:6],
                                         "wrong_count": len(wrong_map) - 6}}
    # s9: year-end roll-forward 2025 per category, tied to the TB (one unregistered GNSS receiver in 0730)
    b9 = build(True, True)
    for mth in range(1, 13):
        b9.run_month(2025, mth, transfers=transfers + s6_transfers, disposals=disposals + s6_disposals,
                     readings=rd_eff, uou_from=(2025, 5))
    rf = {}
    for c in CATS:
        k = c[0]
        oc = sum(a["cost"] for a in reg if a["cat"] == k)
        oa = sum(a["accum"] for a in reg if a["cat"] == k)
        add = sum(a["cost"] for a in additions if a["cat"] == k)
        dc = sum(Decimal(x["cost"]) for x in b9.disposals if x["cat"] == k)
        da = sum(Decimal(x["accum"]) for x in b9.disposals if x["cat"] == k)
        dep = sum((l[4] for l in b9.lines if l[3] == k), Z)
        cc_ = sum((a.cost for a in b9.assets.values() if a.cat == k and not a.disposed), Z)
        ca = sum((a.accum for a in b9.assets.values() if a.cat == k and not a.disposed), Z)
        assert oc + add - dc == cc_, (k, oc + add - dc, cc_)
        assert oa - da + dep == ca, (k, oa - da + dep, ca)
        rf[k] = {"opening_cost": str(oc), "additions": str(add), "disposals_cost": str(dc), "closing_cost": str(cc_),
                 "opening_accum": str(oa), "depreciation": str(dep), "disposals_accum": str(da),
                 "closing_accum": str(ca), "closing_nbv": str(cc_ - ca)}
    gs18 = Decimal("27840.00")
    tb25 = []
    for c in CATS:
        cs = Decimal(rf[c[0]]["closing_cost"]) + (gs18 if c[0] == "SUR" else Z)
        tb25.append([c[2], "%s - cost" % c[1], str(cs), ""])
        tb25.append([c[3], "%s - accumulated depreciation" % c[1], "", rf[c[0]]["closing_accum"]])
    wcsv(os.path.join(S, "ledger/trial_balance_2025-12-31_fixed_assets.csv"), ["Account", "Name", "Debit", "Credit"],
         tb25)
    truth["s9"] = {"rollforward": rf, "tie_difference": {"SUR": {"cost": str(-gs18)}},
                   "total_depreciation": str(sum((l[4] for l in b9.lines), Z)),
                   "total_closing_nbv": str(sum(Decimal(v["closing_nbv"]) for v in rf.values()))}
    # s10: second book (lender's covenant view), rules file
    rules = {"RIG": ("SL", 180, 10), "VEH": ("DB", 25, 0), "SUR": ("SL", 96, 0), "LAB": ("SL", 120, 0),
             "SIT": ("DB", 20, 0), "ITE": ("SL", 48, 0), "FFE": ("SL", 120, 0)}
    toml = ["# Second book: the lender's covenant view (Clodagh's rules, agreed with the finance manager).",
            "# Not tax law. SL = straight line monthly from the month after in service, life in months;",
            "# DB = declining balance, annual rate in percent applied monthly (rate/12) to the NBV at the start of",
            "# the year; the disposal month is not charged; rounding to the cent each month.", "",
            "[book]", 'name = "lender"', 'starts = "2025-01-01"', 'opening = "recomputed from cost and in-service date"', ""]
    for k, (meth, v, res) in rules.items():
        toml.append("[category.%s]" % k)
        toml.append('method = "%s"' % meth)
        toml.append(("life_months = %d" if meth == "SL" else "rate_pct = %d") % v)
        toml.append("residual_pct = %d" % res)
        toml.append("")
    wtext(os.path.join(S, "rules/second_book.toml"), "\n".join(toml))
    sb = {}
    for k in rules:
        sb[k] = {"dep_2025": Z, "nbv_end": Z}
    all_assets = [dict(a, legacy=True) for a in reg] + [dict(a, legacy=False) for a in additions]
    disp_month = {x["tag"]: (d(x["date"]).year, d(x["date"]).month) for x in b9.disposals if "partial" not in x["kind"]}
    partial = {x["tag"]: (x, x["date"]) for x in disposals + s6_disposals if x.get("pct") is not None}
    for a in all_assets:
        k = a["cat"]
        meth, v, res = rules[k]
        cost = a["cost"]
        resid = q2(cost * res / 100)
        start = (a["ins"].year, a["ins"].month + 1) if a["ins"].month < 12 else (a["ins"].year + 1, 1)
        if meth == "SL":
            monthly = q2((cost - resid) / v)
            el = max(0, months_between(start, (2024, 12)) + 1) if a["legacy"] else 0
            el = min(el, v)
            accum = min(cost - resid, monthly * el)
            left = v - el
            dep = Z
            for mth in range(1, 13):
                if (2025, mth) < start or left <= 0:
                    continue
                if a["tag"] in disp_month and (2025, mth) >= disp_month[a["tag"]]:
                    break
                if a["tag"] in partial and partial[a["tag"]][1].month == mth:
                    pct = partial[a["tag"]][0]["pct"] / 100
                    cost, accum, resid = cost - q2(cost * pct), accum - q2(accum * pct), resid - q2(resid * pct)
                    monthly = q2(monthly * (1 - pct))
                ch = (cost - resid - accum) if left == 1 else min(monthly, cost - resid - accum)
                dep += ch
                accum += ch
                left -= 1
        else:
            rate = Decimal(v) / 100
            nbv = cost
            if a["legacy"]:
                y0 = start[0]
                mth0 = start[1]
                # declining balance by year since in service: first year pro rata by months
                yy = y0
                first = True
                while yy <= 2024:
                    months = (12 - mth0 + 1) if first else 12
                    nbv -= q2(nbv * rate * months / 12)
                    first = False
                    yy += 1
            dep = Z
            base = nbv
            for mth in range(1, 13):
                if (2025, mth) < start:
                    continue
                if a["tag"] in disp_month and (2025, mth) >= disp_month[a["tag"]]:
                    break
                ch = q2(base * rate / 12)
                dep += ch
                nbv -= ch
            accum = cost - nbv
        if a["tag"] in disp_month:
            continue_nbv = Z
        else:
            continue_nbv = cost - accum
        sb[k]["dep_2025"] += dep
        sb[k]["nbv_end"] += continue_nbv
    book_dep = {k: sum((l[4] for l in b9.lines if l[3] == k), Z) for k in rules}
    truth["s10"] = {k: {"second_dep_2025": str(sb[k]["dep_2025"]), "book_dep_2025": str(book_dep[k]),
                        "difference": str(book_dep[k] - sb[k]["dep_2025"])} for k in rules}
    # ---- notes
    wtext(os.path.join(S, "notes/depreciation_policy.txt"), POLICY)
    wtext(os.path.join(S, "notes/xero_manual_journal_layout.txt"), XERO)
    wtext(os.path.join(S, "notes/finance_manager_2025-07-01.txt"), FM_NOTE)
    wtext(os.path.join(S, "notes/merger_register_notes.txt"), MERGER_NOTE)
    # ---- check-only inputs
    os.makedirs(CI, exist_ok=True)
    wcsv(os.path.join(CI, "additions_bad.csv"),
         ["Tag", "Description", "Category", "Cost EUR", "In service", "Cost centre", "Location", "Custodian",
          "Purchase invoice", "Supplier"],
         [["GT-09001", "Leica TS16 total station", "SUR", "-38450.00", "14/03/2025", "GAL-SUR", "GAL-STORE", "EMP1044",
           "PI-25-09999", "Irish Survey Supplies Ltd"],
          ["GT-09003", "drying oven 250 L", "OVN", "2100.00", "31/02/2025", "COR-LAB", "COR-LAB", "EMP1101",
           "PI-25-09998", "Lee Valley Lab Services"]])
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "assetbook.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True, default=str)
        f.write("\n")


POLICY = """Depreciation policy (Clodagh's summary of what the accountant does, agreed 2025)

- Straight line, monthly. Depreciation starts on the first day of the month AFTER the asset is put into service.
- Monthly charge = (cost - residual) / life in months, rounded to the cent; the last month takes whatever is left so
  that the asset ends exactly at its residual value.
- Residual value = cost x the category's residual percent, rounded to the cent.
- Category defaults (method, life, residual, GL accounts) are in register/categories.csv; an asset may override life.
- Money in euro, to the cent, never floating point.
- Journal per month: debit the category's expense account, credit its accumulated depreciation account, one line per
  cost centre (Xero tracking category "Cost Centre").
"""

XERO = """How the accountant imports journals into Xero (manual journal CSV import)

Columns, in this order, header row exactly as below:
*Narration,*Date,Description,*AccountCode,*TaxRate,*Amount,TrackingName1,TrackingOption1

- One narration per journal; every line of the journal repeats the narration and the date.
- *Date as DD/MM/YYYY (the last day of the month for depreciation).
- *TaxRate is "No VAT" for these journals.
- *Amount: debits positive, credits negative; each journal must sum to 0.00.
- TrackingName1 = Cost Centre, TrackingOption1 = the cost centre code (e.g. GAL-SUR).
- Example narration: "Depreciation March 2025".
"""

FM_NOTE = """From the finance manager, 1 July 2025

From July the bank gets monthly management accounts under the new facility (covenant reporting on monthly EBITDA).
That means every month's depreciation has to sit in its own month. If a month was not closed, we close it first, in
order; nothing posts two months into one period any more, and the old combined journals need to be identifiable in
the history so I can explain them to the bank.
"""

MERGER_NOTE = """Register notes (Clodagh, January 2025)

- The Limerick drilling contractor joined on 1 May 2024. Their assets came into the accountant's register with their
  own LDS tags and ISO dates; their old system charged depreciation from the month of purchase, not the month after,
  so their accumulated depreciation is one month ahead of ours. We keep their figures as the opening position and
  spread what is left over what is left.
- Rows whose Notes say an asset was sold are already out of the general ledger: do not bring them in, list them.
- Rows marked scrapped but not written off come in as they are and get scrapped on 31 January 2025 (see the H1
  disposals file).
- Opening position is 31 December 2024 and must tie, per category, to the trial balance.
"""


if __name__ == "__main__":
    main()
