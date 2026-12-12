#!/usr/bin/env python3
"""Build every adtrack fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

    python3 -I gen/build_all.py

Real: nine FAA airworthiness directives for the Cessna 208B, its PT6A-114A engine and its Hartzell propeller, as
published in the Federal Register (public domain). gen/src/fr/ holds extracts of their regulatory text; the persona's
structured transcriptions (records/ads/*.yaml) are written below from that text by hand (AD_DEFS). Everything else is
synthetic: the operator, its twelve aircraft, engines, propellers, flap bellcranks, flight logs, compliance records,
the old spreadsheet and the paper work cards.

The reference calculation (status, next due, projection, migration discrepancies) is in this file (Ref).
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random, shutil
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC, S, T, C = HERE / "src", ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
R = S / "records"
TRUTH = {}
rng = random.Random(1508)
D0 = date(2012, 1, 1)          # logs start
END = date(2015, 6, 30)        # last log day
SPLIT = {"s1": date(2015, 3, 31), "s5": date(2015, 4, 30), "s6": END}
d = date.fromisoformat


def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def wcsv(rel, header, rows, base=S):
    b = io.StringIO()
    cw = csv.writer(b, lineterminator="\n")
    cw.writerow(header)
    cw.writerows(rows)
    w(rel, b.getvalue(), base)


def ydump(o, ind=0):
    sp = "  " * ind
    out = []
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)) and v:
                out.append(f"{sp}{k}:")
                out.append(ydump(v, ind + 1))
            else:
                out.append(f"{sp}{k}: {ys(v)}")
    else:
        for v in o:
            if isinstance(v, dict):
                first = True
                for k, vv in v.items():
                    pre = f"{sp}- " if first else f"{sp}  "
                    first = False
                    if isinstance(vv, (dict, list)) and vv:
                        out.append(f"{pre}{k}:")
                        out.append(ydump(vv, ind + 2))
                    else:
                        out.append(f"{pre}{k}: {ys(vv)}")
            else:
                out.append(f"{sp}- {ys(v)}")
    return "\n".join(out)


def ys(v):
    if isinstance(v, list):
        return "[" + ", ".join(ys(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{}"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v)
    if s == "" or any(ch in s for ch in ":#{}[],&*!|>'\"%@`") or s[0] in "-?" or s.strip() != s:
        return '"' + s.replace('"', '\\"') + '"'
    return s


# ---------------------------------------------------------------- the fleet (synthetic)
FLEET = [  # fleet_no, serial, delivered, TT at 2012-01-01, landings at 2012-01-01, daily rate factor
    ("CV01", "208B0832", "2000-06-14", 21450.3, 30110, 1.00), ("CV02", "208B1036", "2004-02-11", 15880.6, 22340, 0.92),
    ("CV03", "208B1121", "2005-08-30", 14010.2, 19870, 1.08), ("CV04", "208B0955", "2002-03-20", 18240.9, 25560, 0.97),
    ("CV05", "208B2010", "2009-03-18", 6120.4, 8420, 1.12), ("CV06", "208B1216", "2006-11-07", 11630.8, 16290, 0.88),
    ("CV07", "208B1290", "2007-12-12", 10110.5, 14050, 1.04), ("CV08", "208B2033", "2009-06-02", 5890.1, 8100, 0.95),
    ("CV09", "208B2215", "2010-09-21", 3940.7, 5480, 1.10), ("CV10", "208B1012", "2003-05-05", 17320.4, 24210, 0.90)]
ADDED = [("CV11", "208B1188", "2006-04-03", 13208.6, 18820, 1.02), ("CV12", "208B2140", "2009-12-14", 7710.9, 10690, 0.96)]
ADDED_FROM = date(2015, 6, 10)
ENG = {  # esn: (fleet at start or None, ct blade P/N, TSN, CSN)
    "PCE-PC1041": ("CV01", "3034571-01", 6120.4, 7980), "PCE-PC1187": ("CV02", "3034571-01", 3310.8, 4520),
    "PCE-PC1203": ("CV03", "3034571-01", 4875.1, 6630), "PCE-PC1129": ("CV04", "3034571-01", 5502.6, 7410),
    "PCE-PC1356": ("CV05", "3079351-01", 2140.2, 2950), "PCE-PC1244": ("CV06", "3034571-01", 3988.0, 5370),
    "PCE-PC1270": ("CV07", "3034571-01", 4410.7, 6080), "PCE-PC1349": ("CV08", "3034571-01", 2380.5, 3230),
    "PCE-PC1402": ("CV09", "3072791-01", 1615.3, 2240), "PCE-PC1118": ("CV10", "3034571-01", 5960.9, 8190),
    "PCE-PC1095": (None, "3072791-02", 2210.0, 3010)}           # the spare, at the shop until April 2015
ENG_ADDED = {"PCE-PC1233": ("CV11", "3034571-01", 4712.3, 6402), "PCE-PC1388": ("CV12", "3034571-01", 2866.4, 3901)}
E = {f[0]: e for e, v in ENG.items() for f in [v] if v[0]} | {v[0]: e for e, v in ENG_ADDED.items()}
FL = {e: v[0] for e, v in ENG.items() if v[0]}
PROP_LOT = {"CV01": "231", "CV02": "240", "CV03": "231", "CV04": "236", "CV05": "240", "CV06": "231", "CV07": "236",
            "CV08": "240", "CV09": "245", "CV10": "231", "CV11": "236", "CV12": "224"}
BC_START = {  # (fleet, side): (P/N, landings since new at start)
    ("CV01", "LH"): ("2622311-7", 12010), ("CV01", "RH"): ("2622281-12", 3110), ("CV02", "LH"): ("2622281-12", 3812),
    ("CV02", "RH"): ("2622281-12", 4120), ("CV03", "LH"): ("2622311-7", 9050), ("CV03", "RH"): ("2622311-7", 9050),
    ("CV04", "LH"): ("2622281-2", 6105), ("CV04", "RH"): ("2622311-7", 8830), ("CV05", "LH"): ("2622281-12", 3320),
    ("CV05", "RH"): ("2622281-12", 3365), ("CV06", "LH"): ("2622281-12", 4610), ("CV06", "RH"): ("2622311-7", 7210),
    ("CV07", "LH"): ("2622281-12", 2830), ("CV07", "RH"): ("2622281-12", 2915), ("CV08", "LH"): ("2622281-12", 3615),
    ("CV08", "RH"): ("2622281-12", 3905), ("CV09", "LH"): ("2622311-7", 5480), ("CV09", "RH"): ("2622311-7", 5480),
    ("CV10", "LH"): ("2622311-7", 14200), ("CV10", "RH"): ("2622281-12", 5810)}
BC_ADDED = {("CV11", "LH"): ("2622311-7", 4100), ("CV11", "RH"): ("2622311-7", 4100),
            ("CV12", "LH"): ("2622281-12", 3480), ("CV12", "RH"): ("2622281-12", 3480)}
OLD_BC = {"2622281-2", "2622281-12", "2692001-2"}

# ---------------------------------------------------------------- the ADs, transcribed by the persona (real text)
AD_DEFS = [
    {"ad": "2004-08-17", "amendment": "39-13587", "effective": "2004-05-17", "subject": "Wing strut attach fitting nuts and cotter pins",
     "applies_to": "aircraft", "applicability": {"models": ["208B"], "serials": ["208B1034-208B1043", "208B1045", "208B1046", "208B1048"]},
     "requirements": [
         {"para": "(e)(1)", "action": "Inspect upper and lower wing strut attach fitting nuts for cotter pins (SSP04-2)", "type": "one-time",
          "first_due": {"hours_after_effective": 10}},
         {"para": "(e)(2)", "action": "If a cotter pin is missing: tighten nut and install cotter pin", "type": "on-condition",
          "when": "before further flight after (e)(1) finds a missing pin"}]},
    {"ad": "2004-17-01", "amendment": "39-13762", "effective": "2004-09-26", "subject": "Flap bellcranks",
     "supersedes": ["2002-22-17", "2003-21-04"], "credit": {"2003-21-04 (e)(1)": "(e)(1)", "2002-22-17 (e)(1)": "(f)(1)"},
     "applies_to": "aircraft", "applicability": {"models": ["208B"]},
     "requirements": [
         {"para": "(e)(1)", "group": 1, "action": "Inspect right inboard forward flap bellcrank (CAB03-11 R1)", "type": "one-time",
          "applies_if": {"serials": ["208B0001-208B1014", "208B1017", "208B1018", "208B1020-208B1024", "208B1026", "208B1029-208B1033"]},
          "first_due": {"landings_after_date": [25, "2003-10-21"]}, "note": "20 hours TIS may be used for 25 landings"},
         {"para": "(e)(2)", "group": 1, "action": "Inspect left inboard forward flap bellcrank", "type": "one-time",
          "applies_if": {"serials": ["208B0001-208B1014", "208B1017", "208B1018", "208B1020-208B1024", "208B1026", "208B1029-208B1033"]},
          "first_due": {"landings_after_effective": 25}},
         {"para": "(e)(3)", "group": 1, "action": "Inspect inboard aft flap bellcrank", "type": "one-time",
          "applies_if": {"serials": ["208B0001-208B1014", "208B1017", "208B1018", "208B1020-208B1024", "208B1026", "208B1029-208B1033"]},
          "first_due": {"landings_after_effective": 25}},
         {"para": "(f)(1)", "group": 2, "on": "component", "component": "inboard forward flap bellcrank",
          "applies_if": {"part_numbers": ["2622281-2", "2622281-12", "2692001-2"]},
          "action": "Eddy current inspection of inboard forward flap bellcrank (CAB02-1)", "type": "repetitive",
          "first_due": {"item_landings": 4000}, "repeat": {"item_landings": 500}, "until": "(f)(3)(i)"},
         {"para": "(f)(3)(i)", "group": 2, "on": "component", "component": "inboard forward flap bellcrank",
          "applies_if": {"part_numbers": ["2622281-2", "2622281-12", "2692001-2"]},
          "action": "Life limit: replace bellcrank", "type": "one-time", "first_due": {"item_landings": 7000}},
         {"para": "(f)(3)(ii)", "group": 2, "on": "component", "component": "inboard forward flap bellcrank",
          "applies_if": {"part_numbers": ["2622311-7"]},
          "action": "Life limit: replace bellcrank P/N 2622311-7", "type": "one-time", "first_due": {"item_landings": 40000}}]},
    {"ad": "2006-01-11R1", "amendment": "39-14515", "effective": "2006-02-22", "subject": "Ground icing: pilot assist handle, AFM limitations",
     "revises": "2006-01-11", "applies_to": "aircraft", "applicability": {"models": ["208", "208B"]},
     "requirements": [
         {"para": "(e)(1)", "action": "Install pilot assist handle SK208-146-2", "type": "one-time", "first_due": {"days_after_effective": 125}},
         {"para": "(e)(3)", "action": "Insert Appendix 1 text into POH/AFM limitations", "type": "one-time", "first_due": {"days_after_effective": 125}},
         {"para": "(e)(4)", "action": "Install cargo pod and landing gear fairing de-ice boots", "type": "one-time",
          "applies_if": {"engine_models": ["PT6A-114"]}, "first_due": {"days_after_effective": 125}}]},
    {"ad": "2007-10-15", "amendment": "39-15056", "effective": "2007-06-21", "subject": "Known icing AFM supplement, low airspeed awareness",
     "supersedes": ["2006-06-06"], "applies_to": "aircraft", "applicability": {"models": ["208", "208B"]},
     "requirements": [
         {"para": "(e)(3)", "action": "Incorporate AFM supplement S1 D1329-S1-10 (208B, PT6A-114A, 675 SHP)", "type": "one-time",
          "applies_if": {"engine_models": ["PT6A-114A"]}, "first_due": {"days_after_effective": 90}},
         {"para": "(e)(4)", "action": "Incorporate AFM supplement S1 D1309-S1-10 (208B, PT6A-114, 600 SHP)", "type": "one-time",
          "applies_if": {"engine_models": ["PT6A-114"]}, "first_due": {"days_after_effective": 90}}]},
    {"ad": "2008-13-06", "amendment": "39-15569", "effective": "2008-07-30", "subject": "Wing wire bundles (de-ice, fuel quantity)",
     "applies_to": "aircraft", "applicability": {"models": ["208B"], "serials": ["208B0001-208B1299"]},
     "requirements": [
         {"para": "(e)(1)", "action": "Inspect wing electrical wire bundles at anchor attach points (CAB08-2)", "type": "one-time",
          "first_due": {"hours_after_effective": 200, "months_after_effective": 12}, "whichever": "first"},
         {"para": "(e)(2)", "action": "Repair or replace damaged wires", "type": "on-condition", "when": "before further flight after (e)(1)"}]},
    {"ad": "2009-15-05", "amendment": "39-15968", "effective": "2009-07-27", "subject": "Roll and yaw bridle cable tension",
     "applies_to": "aircraft", "applicability": {"models": ["208B"], "serials": ["208B1216", "208B2001", "208B2003-208B2023",
                                                                                 "208B2025-208B2029", "208B2031-208B2037", "208B2040", "208B2042", "208B2043"]},
     "requirements": [
         {"para": "(e)(1)", "action": "Measure and adjust bridle cable tension, torque clamp screws (CAB08-9)", "type": "one-time",
          "first_due": {"hours_after_effective": 10}},
         {"para": "(e)(2)", "action": "Report inspection results to FAA", "type": "one-time", "first_due": {"days_after": [10, "(e)(1)"]}}]},
    {"ad": "2009-10-14", "amendment": "39-15910", "effective": "2009-06-04", "subject": "Propeller counterweight slug bolts, LFC lot 224",
     "applies_to": "propeller", "applicability": {"models": ["HC-B3MN-3", "HC-B3TN-3AEY", "HC-B3TN-3AF"], "counterweight_bolt_lot": ["224"]},
     "requirements": [
         {"para": "(f)", "action": "Remove lot 224 bolts from service, install serviceable bolts (HC-ASB-61-313 R2)", "type": "one-time",
          "first_due": {"hours_after_effective": 50}}]},
    {"ad": "2014-17-08", "amendment": "39-17961", "effective": "2014-10-08", "subject": "Compressor turbine (CT) blades",
     "applies_to": "engine", "applicability": {"models": ["PT6A-114", "PT6A-114A"], "except_ct_blade_pn": ["3072791-01", "3072791-02"]},
     "requirements": [
         {"para": "(e)(1)", "action": "Borescope inspection of CT blades", "type": "repetitive",
          "first_due": {"item_hours_after_effective": 150}, "repeat": {"item_hours": 500},
          "note": "engines with 500 h or more since new or since last inspection; a BSI done before the effective date counts"},
         {"para": "(f)", "action": "Replace complete set of CT blades with single crystal blades (terminating)", "type": "one-time",
          "first_due": {"months_after_effective": 36}, "terminates": ["(e)(1)"]}]},
    {"ad": "2014-17-08R1", "amendment": "39-18149", "effective": "2015-06-05", "subject": "Compressor turbine (CT) blades",
     "supersedes": ["2014-17-08"], "credit": {"2014-17-08 (e)(1)": "(e)(1)", "2014-17-08 (f)": "(e)(3)"},
     "applies_to": "engine",
     "applicability": {"models": ["PT6A-114", "PT6A-114A"], "except_ct_blade_pn": ["3072791-01", "3072791-02", "3079351-01"]},
     "requirements": [
         {"para": "(e)(1)", "action": "Borescope inspect CT blade leading and trailing edges", "type": "repetitive",
          "first_due": {"whichever": "later", "item_hours_after_date": [150, "2014-10-08"], "item_hours": 500,
                        "item_hours_since_last": 500},
          "repeat": {"item_hours": 500}, "note": "BSIs done under AD 2014-17-08 count (paragraph (f) credit)"},
         {"para": "(e)(3)", "action": "Replace complete set of CT blades with single crystal blades (terminating)", "type": "one-time",
          "first_due": {"by_date": "2017-10-08"}, "terminates": ["(e)(1)"]}]},
]
ADS = {a["ad"]: a for a in AD_DEFS}


def in_ranges(serial, ranges):
    for r in ranges:
        a, _, b = r.partition("-")
        if (b and a <= serial <= b) or serial == a:
            return True
    return False


def add_months(x, m):
    y, mo = divmod(x.month - 1 + m, 12)
    import calendar
    return date(x.year + y, mo + 1, min(x.day, calendar.monthrange(x.year + y, mo + 1)[1]))


# ---------------------------------------------------------------- flight logs
def make_logs():
    logs = []   # (date, fleet, page, hours, landings)
    for fl, ser, dl, tt, ld, f in FLEET + ADDED:
        page = 3000 + int(ser[-3:]) * 7 if fl not in ("CV11", "CV12") else 51000 + int(ser[-3:])
        day = D0 if fl not in ("CV11", "CV12") else ADDED_FROM
        while day <= END:
            if rng.random() < 0.84 and not (fl == "CV07" and date(2013, 2, 4) <= day <= date(2013, 3, 1)):
                h = round(rng.uniform(1.0, 3.6) * f, 1)
                n = max(1, round(h * 1.45 + rng.gauss(0, 0.6)))
                page += 1
                logs.append([day, fl, page, h, n])
            day += timedelta(days=1)
    return logs


LOGS = make_logs()
DUP = [("CV03", date(2014, 11, 18)), ("CV06", date(2015, 2, 9)), ("CV09", date(2015, 3, 23))]
dup_rows = []
for fl, dd in DUP:
    r = next(x for x in LOGS if x[1] == fl and x[0] >= dd)
    dup_rows.append(r)
BYF = {}
for r in LOGS:
    BYF.setdefault(r[1], []).append(r)


def cum(fl, upto, start=None):
    """hours, landings flown by aircraft fl from start (incl) to upto (incl)."""
    h = n = 0.0
    for r in BYF.get(fl, []):
        if (start is None or r[0] >= start) and r[0] <= upto:
            h += r[3]
            n += r[4]
    return round(h, 1), int(n)


AC = {a[0]: {"serial": a[1], "delivered": a[2], "tt0": a[3], "ld0": a[4], "from": D0 if a[0] not in ("CV11", "CV12") else ADDED_FROM}
      for a in FLEET + ADDED}


def tt(fl, x):
    h, n = cum(fl, x)
    return round(AC[fl]["tt0"] + h, 1), AC[fl]["ld0"] + n


# ---------------------------------------------------------------- installs (engines, bellcranks)
INSTALLS = []   # (date, fleet, position, removed, installed)
SWAP = [(date(2015, 4, 9), "CV03", "engine", "PCE-PC1203", "PCE-PC1095"),
        (date(2015, 4, 10), "CV07", "engine", "PCE-PC1270", "PCE-PC1203")]


def engine_on(esn, x, installs):
    """fleet the engine is installed on at the start of day x."""
    cur = FL.get(esn) or ENG_ADDED.get(esn, (None,))[0]
    for dd, fl, pos, rem, ins in sorted(installs):
        if pos != "engine" or dd > x:
            continue
        if rem == esn:
            cur = None
        if ins == esn:
            cur = fl
    return cur


def eng_hours(esn, x, installs):
    base = ENG.get(esn) or ENG_ADDED[esn]
    h, n = base[2], base[3]
    start = ADDED_FROM if esn in ENG_ADDED else D0
    for r in LOGS:
        if start <= r[0] <= x and engine_on(esn, r[0], installs) == r[1]:
            h += r[3]
            n += r[4]
    return round(h, 1), int(n)


# bellcranks: simulate inspections / replacements through END
BC = {}          # serial -> dict(pn, fleet, side, ld0, start, removed)
REC = []         # compliance events (all), dicts
sn_ctr = [4100]


def new_bc(fl, side, pn, ld0, start):
    sn_ctr[0] += rng.randint(3, 40)
    sn = f"BC{sn_ctr[0]}"
    BC[sn] = {"pn": pn, "fleet": fl, "side": side, "ld0": ld0, "start": start, "removed": None}
    return sn


for (fl, side), (pn, ld0) in sorted(BC_START.items()) + sorted(BC_ADDED.items()):
    new_bc(fl, side, pn, ld0, AC[fl]["from"])


def bc_landings(sn, x):
    b = BC[sn]
    end = min(x, b["removed"] - timedelta(days=1)) if b["removed"] else x
    if end < b["start"]:
        return b["ld0"]
    return b["ld0"] + cum(b["fleet"], end, b["start"])[1]


wo = [20311]


def wo_no():
    wo[0] += rng.randint(1, 9)
    return f"WO-{wo[0]}"


def ev(**k):
    k.setdefault("wo", wo_no())
    REC.append(k)


# simulate the bellcrank programme day by day
for fl in [a[0] for a in FLEET + ADDED]:
    day = AC[fl]["from"]
    while day <= END:
        for sn, b in list(BC.items()):
            if b["fleet"] != fl or b["removed"] or b["start"] > day or b["pn"] not in OLD_BC:
                continue
            ld = bc_landings(sn, day)
            if ld >= 7000 - rng.randint(15, 120) and not (fl == "CV02" and b["side"] == "LH" and day < date(2015, 4, 20)):
                b["removed"] = day + timedelta(days=1)
                ev(kind="bc_replace", date=day, fleet=fl, item=sn, ad="2004-17-01", para="(f)(3)(i)", item_landings=ld)
                nsn = new_bc(fl, b["side"], "2622311-7", 0, day + timedelta(days=1))
                INSTALLS.append((day + timedelta(days=1), fl, f"{b['side']} inbd fwd flap bellcrank", sn, nsn))
                continue
            last = [r for r in REC if r["item"] == sn and r["para"] == "(f)(1)"]
            due = 4000 if not last else last[-1]["item_landings"] + 500
            if ld >= 4000 and ld >= due - rng.randint(8, 60):
                if fl == "CV08" and b["side"] == "RH" and date(2015, 3, 1) <= day <= date(2015, 4, 20):
                    continue      # inspection slips past due in March 2015
                ev(kind="bc_insp", date=day, fleet=fl, item=sn, ad="2004-17-01", para="(f)(1)", item_landings=ld)
        day += timedelta(days=1)

# CT blade borescope inspections
BSI_PRE = {"PCE-PC1129": date(2014, 7, 15), "PCE-PC1187": date(2014, 8, 20), "PCE-PC1349": date(2014, 9, 2)}
for esn, (fl0, pn, _, _) in sorted(ENG.items()) + sorted(ENG_ADDED.items()):
    if pn in ("3072791-01", "3072791-02") or fl0 is None:
        continue
    eff = date(2014, 10, 8)
    start = ADDED_FROM if esn in ENG_ADDED else D0
    if esn in ENG_ADDED:
        h_eff = None
    else:
        h_eff = eng_hours(esn, eff - timedelta(days=1), SWAP)[0]
    if esn in BSI_PRE:
        first = BSI_PRE[esn]
    elif esn in ENG_ADDED:
        first = None
    else:
        target = h_eff + rng.uniform(40, 135)
        first = next(r[0] for r in LOGS if r[0] >= eff and engine_on(esn, r[0], SWAP) and eng_hours(esn, r[0], SWAP)[0] >= target)
    if esn in ENG_ADDED:       # inspected by the previous operator
        first = date(2015, 2, 3) if esn == "PCE-PC1233" else date(2014, 12, 1)
        hh = ENG_ADDED[esn][2] - (310.4 if esn == "PCE-PC1233" else 402.8)
        ev(kind="bsi", date=first, fleet=fl0, item=esn, ad="2014-17-08", para="(e)(1)", item_hours=round(hh, 1), prev_op=True)
        continue
    hh = eng_hours(esn, first, SWAP)[0]
    ev(kind="bsi", date=first, fleet=engine_on(esn, first, SWAP), item=esn, ad="2014-17-08", para="(e)(1)", item_hours=hh,
       pre_ad=first < eff)
    while True:
        due = hh + 500
        margin = rng.uniform(6, 55)
        nxt = None
        for r in LOGS:
            if r[0] <= first or r[0] > END:
                continue
            fl_on = engine_on(esn, r[0], SWAP)
            if fl_on != r[1]:
                continue
            if eng_hours(esn, r[0], SWAP)[0] >= due - margin:
                nxt = r[0]
                break
        if nxt is None:
            break
        if esn == "PCE-PC1129" and nxt <= date(2015, 4, 7):
            nxt = date(2015, 4, 7)      # done late: overdue at 31 March
        if esn == "PCE-PC1270" and nxt >= date(2015, 4, 10):
            break                       # engine left for the shop
        if engine_on(esn, nxt, SWAP) is None:
            break
        first = nxt
        hh = eng_hours(esn, first, SWAP)[0]
        ev(kind="bsi", date=first, fleet=engine_on(esn, first, SWAP), item=esn, ad="2014-17-08" if first < date(2015, 6, 5) else "2014-17-08R1",
           para="(e)(1)", item_hours=hh)

# ---------------------------------------------------------------- one-time AD history (before the logs; synthetic)
ONE = []   # (fleet, ad, para, date)


def rate(fl):
    return {a[0]: a[5] for a in FLEET + ADDED}[fl]


def applicable_aircraft_paras(fl):
    a = AC[fl]
    out = []
    for ad in AD_DEFS:
        if ad["applies_to"] != "aircraft":
            continue
        ap = ad["applicability"]
        if "serials" in ap and not in_ranges(a["serial"], ap["serials"]):
            continue
        for rq in ad["requirements"]:
            if rq.get("on") == "component" or rq["type"] == "on-condition":
                continue
            ai = rq.get("applies_if", {})
            if "serials" in ai and not in_ranges(a["serial"], ai["serials"]):
                continue
            if "engine_models" in ai and "PT6A-114A" not in ai["engine_models"]:
                continue
            out.append((ad["ad"], rq["para"]))
    return out


for fl, ser, dl, *_ in FLEET + ADDED:
    for ad, para in applicable_aircraft_paras(fl):
        eff = d(ADS[ad]["effective"])
        if d(dl) > eff:
            x = d(dl) - timedelta(days=rng.randint(3, 20))
            how = "factory"
        else:
            base = eff if not (ad == "2004-17-01" and para == "(e)(1)") else d("2003-10-21")
            x = base + timedelta(days=rng.randint(1, 6) if "hours" in str(ADS[ad]) else rng.randint(5, 60))
            how = "field"
        if ad == "2009-15-05" and para == "(e)(2)":
            x = [o for o in ONE if o[0] == fl and o[1] == ad][0][3] + timedelta(days=rng.randint(2, 8))
        ONE.append((fl, ad, para, x, how))


def back_tt(fl, x):
    """TT/landings at a date before the logs: back-extrapolated at the aircraft's rate (synthetic)."""
    days = (AC[fl]["from"] - x).days
    hpd = 2.3 * 0.84 * rate(fl)
    return round(AC[fl]["tt0"] - days * hpd, 1), int(AC[fl]["ld0"] - days * hpd * 1.45)


# ---------------------------------------------------------------- compliance files
NOTE_ONLY = {("CV01", "2006-01-11R1", "(e)(3)"): "C/W per status list", ("CV03", "2007-10-15", "(e)(3)"): "done - see old card",
             ("CV04", "2004-17-01", "(e)(2)"): "C/W 2004 per spreadsheet", ("CV06", "2008-13-06", "(e)(1)"): "C/W, card in archive box 3",
             ("CV08", "2006-01-11R1", "(e)(1)"): "factory fit per delivery docs?", ("CV10", "2007-10-15", "(e)(3)"): "AFM supp in aircraft"}
MISSING = {("CV05", "2009-15-05", "(e)(1)"), ("CV05", "2009-15-05", "(e)(2)")}   # the old spreadsheet said N/A
SHEET_DATE_ERR = ("CV02", "2004-08-17", "(e)(1)")
METH = {"2004-08-17": "Inspection per Cessna SSP04-2", "2004-17-01": "Inspection per CAB03-11 R1", "2006-01-11R1": "SK208-146 / POH insert",
        "2007-10-15": "AFM supplement D1329-S1-10 inserted", "2008-13-06": "Wire bundle inspection per CAB08-2",
        "2009-15-05": "Bridle cable tension per CAB08-9"}
HDR = ["record_id", "date", "item_type", "item_serial", "fleet_no", "ad", "paragraph", "aircraft_tt", "aircraft_landings",
       "item_hours", "item_landings", "method", "reference", "notes"]
rows_cur, rows_apr, rows_mj, rows_add = [], [], [], []
rid = [1000]


def nid():
    rid[0] += 1
    return f"CR{rid[0]}"


ONE_ROWS = {}
for fl, ad, para, x, how in sorted(ONE, key=lambda o: (o[0], o[1], o[2])):
    if (fl, ad, para) in MISSING:
        continue
    if fl in ("CV11", "CV12"):
        continue
    t_, l_ = back_tt(fl, x)
    meth = METH[ad] + (" (factory, delivery records)" if how == "factory" else "")
    ref = f"CARD {x.year}/{rng.randint(10, 399):03d}" if how == "field" else f"DELIVERY {AC[fl]['serial']}"
    if ad == "2009-15-05" and para == "(e)(2)":
        meth, ref = "Report sent to FAA Wichita ACO", ref
    note = ""
    if (fl, ad, para) in NOTE_ONLY:
        meth, ref, note = "", "", NOTE_ONLY[(fl, ad, para)]
    xd = x
    if (fl, ad, para) == SHEET_DATE_ERR:
        xd = x + timedelta(days=13)          # copied from the spreadsheet; the paper card says otherwise
    r = [nid(), xd.isoformat(), "aircraft", AC[fl]["serial"], fl, ad, para, t_, l_, "", "", meth, ref, note]
    ONE_ROWS[(fl, ad, para)] = (r, x, t_, l_)
    rows_cur.append(r)


def ev_row(e):
    fl = e["fleet"]
    t_, l_ = tt(fl, e["date"]) if not e.get("prev_op") else ("", "")
    if e["kind"] == "bsi":
        return [nid(), e["date"].isoformat(), "engine", e["item"], fl, e["ad"], e["para"], t_, l_, e["item_hours"], "",
                "Borescope inspection CT blades per P&WC SB PT6A-72-1669" + (" (before AD effective date)" if e.get("pre_ad") else ""),
                e["wo"] if not e.get("prev_op") else "PREV OPERATOR TRANSFER PKG", ""]
    if e["kind"] == "bc_insp":
        return [nid(), e["date"].isoformat(), "component", e["item"], fl, e["ad"], e["para"], t_, l_, "", e["item_landings"],
                "Eddy current inspection per CAB02-1", e["wo"], ""]
    return [nid(), e["date"].isoformat(), "component", e["item"], fl, e["ad"], e["para"], t_, l_, "", e["item_landings"],
            "Bellcrank replaced with P/N 2622311-7 per CAB02-12 R1", e["wo"], ""]


# her current file keeps the latest record per item/AD/para up to 31 March; later records go into monthly files
latest = {}
for e in sorted(REC, key=lambda e: e["date"]):
    if e["date"] <= SPLIT["s1"] and not e.get("prev_op"):
        latest[(e["item"], e["ad"], e["para"])] = e
for e in sorted(latest.values(), key=lambda e: (e["date"], e["item"])):
    rows_cur.append(ev_row(e))
for e in sorted(REC, key=lambda e: (e["date"], e["item"])):
    if e.get("prev_op"):
        rows_add.append(ev_row(e))
    elif SPLIT["s1"] < e["date"] <= SPLIT["s5"]:
        rows_apr.append(ev_row(e))
    elif e["date"] > SPLIT["s5"]:
        rows_mj.append(ev_row(e))
# the two added aircraft come with their one-time AD records from the previous operator
for fl, ad, para, x, how in sorted(ONE, key=lambda o: (o[0], o[1], o[2])):
    if fl in ("CV11", "CV12"):
        t_, l_ = back_tt(fl, x)
        rows_add.append([nid(), x.isoformat(), "aircraft", AC[fl]["serial"], fl, ad, para, t_, l_, "", "",
                         METH[ad] + (" (factory, delivery records)" if how == "factory" else ""), "PREV OPERATOR TRANSFER PKG", ""])
for (fl, side), _ in sorted(BC_ADDED.items()):
    sn = next(s for s, b in BC.items() if b["fleet"] == fl and b["side"] == side and b["start"] == ADDED_FROM)
    if BC[sn]["pn"] in OLD_BC:
        rows_add.append([nid(), "2015-03-12", "component", sn, fl, "2004-17-01", "(f)(1)", "", "", "", BC[sn]["ld0"] - 260,
                         "Eddy current inspection per CAB02-1", "PREV OPERATOR TRANSFER PKG", ""])

# ---------------------------------------------------------------- the reference calculation
ALLREC = []   # parsed records: dict


def load_records(rowsets):
    out = []
    for rs in rowsets:
        for r in rs:
            out.append(dict(zip(HDR, r)))
    return out


def as_installs(x, sessions):
    inst = [i for i in INSTALLS if i[0] <= x]
    if "s5" in sessions:
        inst += [s for s in SWAP if s[0] <= x]
    return inst


def fleet_at(x, sessions):
    return [a[0] for a in FLEET] + ([a[0] for a in ADDED] if "s7" in sessions and x >= ADDED_FROM else [])


def bc_on(fl, x):
    return sorted([sn for sn, b in BC.items() if b["fleet"] == fl and b["start"] <= x and (b["removed"] is None or b["removed"] > x)],
                  key=lambda s: BC[s]["side"])


def avg_rates(fl, x):
    start = max(x - timedelta(days=89), AC[fl]["from"])
    h, n = cum(fl, x, start)
    days = (x - start).days + 1
    return h / days, n / days


class Ref:
    def __init__(self, x, sessions, notes_count=True, history=False):
        self.x, self.ses, self.notes, self.hist = x, sessions, notes_count, history
        sets = [rows_cur]
        if "s5" in sessions:
            sets.append(rows_apr)
        if "s6" in sessions:
            sets.append(rows_mj)
        if "s7" in sessions:
            sets.append(rows_add)
        if history:
            sets.append(HIST_ROWS)
        self.recs = [r for r in load_records(sets) if d(r["date"]) <= x]
        self.inst = as_installs(x, sessions)
        self.ads = [a for a in AD_DEFS if d(a["effective"]) <= x and (a["ad"] != "2014-17-08R1" or "s6" in sessions)]
        superseded = {s for a in self.ads for s in a.get("supersedes", [])}
        self.ads = [a for a in self.ads if a["ad"] not in superseded]

    def esn_on(self, fl):
        for esn in list(ENG) + list(ENG_ADDED):
            if engine_on(esn, self.x, self.inst) == fl:
                return esn
        return None

    def ehours(self, esn):
        h = (ENG.get(esn) or ENG_ADDED[esn])[2]
        start = ADDED_FROM if esn in ENG_ADDED else D0
        for r in LOGS:
            if start <= r[0] <= self.x and engine_on(esn, r[0], self.inst) == r[1]:
                h += r[3]
        return round(h, 1)

    def last(self, serial, ad, para):
        names = {(ad, para)}
        for k, v in ADS[ad].get("credit", {}).items():
            if v == para:
                a, p = k.split(" ")
                names.add((a, p))
        c = [r for r in self.recs if r["item_serial"] == serial and (r["ad"], r["paragraph"]) in names
             and (self.notes or r["method"] or r["reference"])]
        return sorted(c, key=lambda r: r["date"])[-1] if c else None

    def items(self, fl):
        """(item_type, serial, ad, requirement) applicable to aircraft fl and what is installed on it."""
        a = AC[fl]
        esn = self.esn_on(fl)
        out = []
        for ad in self.ads:
            ap = ad["applicability"]
            if ad["applies_to"] == "aircraft":
                if "serials" in ap and not in_ranges(a["serial"], ap["serials"]):
                    continue
                for rq in ad["requirements"]:
                    if rq["type"] == "on-condition":
                        continue
                    ai = rq.get("applies_if", {})
                    if rq.get("on") == "component":
                        for sn in bc_on(fl, self.x):
                            if BC[sn]["pn"] in ai["part_numbers"]:
                                out.append(("component", sn, ad, rq))
                        continue
                    if "serials" in ai and not in_ranges(a["serial"], ai["serials"]):
                        continue
                    if "engine_models" in ai and "PT6A-114A" not in ai["engine_models"]:
                        continue
                    out.append(("aircraft", a["serial"], ad, rq))
            elif ad["applies_to"] == "engine" and esn:
                pn = (ENG.get(esn) or ENG_ADDED[esn])[1]
                if pn in ap.get("except_ct_blade_pn", []):
                    continue
                for rq in ad["requirements"]:
                    out.append(("engine", esn, ad, rq))
            elif ad["applies_to"] == "propeller":
                if PROP_LOT[fl] in ap["counterweight_bolt_lot"]:
                    for rq in ad["requirements"]:
                        out.append(("propeller", f"FWA{2000 + int(fl[2:]) * 37}", ad, rq))
        return out

    def status(self, fl, kind, serial, ad, rq):
        x = self.x
        eff = d(ad["effective"])
        tt_now, ld_now = tt(fl, x)
        cur = {"aircraft": (tt_now, ld_now), "engine": (self.ehours(serial) if kind == "engine" else None, None),
               "component": (None, bc_landings(serial, x) if kind == "component" else None)}
        last = self.last(serial, ad["ad"], rq["para"])
        # terminated?
        for orq in ad["requirements"]:
            if rq["para"] in orq.get("terminates", []) and self.last(serial, ad["ad"], orq["para"]):
                return {"status": "terminated"}
        if rq["type"] == "one-time" and last:
            return {"status": "complied", "last": last["date"], "record": last["record_id"]}
        if rq["type"] == "repetitive" and rq.get("until"):
            if self.last(serial, ad["ad"], rq["until"]):
                return {"status": "terminated"}
        due = {}
        if last:                                      # repetitive, from the last one
            for k, v in rq["repeat"].items():
                if k == "item_hours":
                    due["item_hours"] = round(float(last["item_hours"]) + v, 1)
                elif k == "item_landings":
                    due["item_landings"] = int(last["item_landings"]) + v
        else:
            fd = rq["first_due"]
            if "item_landings" in fd and kind == "component":
                due["item_landings"] = fd["item_landings"]
            if "item_hours_after_effective" in fd:
                due["item_hours"] = round(engine_hours_before(serial, eff, self.inst) + fd["item_hours_after_effective"], 1)
            if "days_after_effective" in fd:
                due["date"] = eff + timedelta(days=fd["days_after_effective"])
            if "months_after_effective" in fd:
                due["date"] = add_months(eff, fd["months_after_effective"])
            if "by_date" in fd:
                due["date"] = d(fd["by_date"])
            if any(k in fd for k in ("hours_after_effective", "landings_after_effective", "landings_after_date")):
                if eff < AC[fl]["from"] or "landings_after_date" in fd:
                    return {"status": "overdue", "reason": "no compliance record; effective before the logs begin"}
                h0, l0 = tt(fl, eff - timedelta(days=1))
                if "hours_after_effective" in fd:
                    due["tt"] = round(h0 + fd["hours_after_effective"], 1)
                if "landings_after_effective" in fd:
                    due["landings"] = l0 + fd["landings_after_effective"]
            if "days_after" in fd:
                return {"status": "open", "reason": "after (e)(1)"}
        over = False
        if "tt" in due and tt_now > due["tt"]:
            over = True
        if "landings" in due and ld_now > due["landings"]:
            over = True
        if "item_hours" in due and cur["engine"][0] > due["item_hours"]:
            over = True
        if "item_landings" in due and cur["component"][1] > due["item_landings"]:
            over = True
        if "date" in due and x > due["date"]:
            over = True
        hpd, lpd = avg_rates(fl, x)
        proj = []
        if "tt" in due:
            proj.append(x + timedelta(days=math.ceil(max(0, due["tt"] - tt_now) / hpd)))
        if "item_hours" in due:
            proj.append(x + timedelta(days=math.ceil(max(0, due["item_hours"] - cur["engine"][0]) / hpd)))
        if "item_landings" in due:
            proj.append(x + timedelta(days=math.ceil(max(0, due["item_landings"] - cur["component"][1]) / lpd)))
        if "landings" in due:
            proj.append(x + timedelta(days=math.ceil(max(0, due["landings"] - ld_now) / lpd)))
        if "date" in due:
            proj.append(due["date"])
        out = {"status": "overdue" if over else "open", "due": {k: (v.isoformat() if isinstance(v, date) else v) for k, v in due.items()},
               "projected": min(proj).isoformat() if proj else None}
        if last:
            out["last"] = last["date"]
            out["record"] = last["record_id"]
        out["now"] = {"tt": tt_now, "landings": ld_now, "item_hours": cur["engine"][0], "item_landings": cur["component"][1]}
        return out

    def fleet_status(self):
        res = {}
        for fl in fleet_at(self.x, self.ses):
            for kind, serial, ad, rq in self.items(fl):
                res[f"{fl}|{serial}|{ad['ad']}|{rq['para']}"] = self.status(fl, kind, serial, ad, rq)
        return res

    def due_within(self, days=60):
        lim = self.x + timedelta(days=days)
        return sorted(k for k, v in self.fleet_status().items()
                      if v["status"] == "overdue" or (v["status"] == "open" and v.get("projected") and d(v["projected"]) <= lim))


def engine_hours_before(esn, eff, inst):
    h = (ENG.get(esn) or ENG_ADDED[esn])[2]
    start = ADDED_FROM if esn in ENG_ADDED else D0
    for r in LOGS:
        if start <= r[0] < eff and engine_on(esn, r[0], inst) == r[1]:
            h += r[3]
    return h


# ---------------------------------------------------------------- old records (s9): spreadsheet + paper cards
HIST_ROWS = []


def build_history():
    sheet, cards = [], []
    cn = [100]

    def card(x, fl, item, ad, para, t_, l_, ih, il, ref, meth):
        cn[0] += rng.randint(1, 5)
        cards.append([f"{x.year}/{cn[0]:03d}", x.isoformat(), fl, item, ad, para, t_, l_, ih, il, ref, meth,
                      f"INSP-{rng.randint(2, 9):02d}"])
        return cards[-1]

    # one-time ADs: a paper card for every one done in the field, plus the delivery records
    for fl, ad, para, x, how in sorted(ONE, key=lambda o: (o[0], o[1], o[2])):
        if fl in ("CV11", "CV12") or how != "field":
            continue
        if (fl, ad, para) in NOTE_ONLY:
            continue          # the card is not in the box
        t_, l_ = back_tt(fl, x)
        c = card(x, fl, AC[fl]["serial"], ad if not (ad == "2004-17-01" and para == "(e)(1)") else "2003-21-04", para, t_, l_, "", "",
                 ONE_ROWS.get((fl, ad, para), [[None] * 13])[0][12] if (fl, ad, para) in ONE_ROWS else f"CARD {x.year}/{rng.randint(10, 399):03d}",
                 METH[ad])
        if (fl, ad, para) in MISSING:
            HIST_ROWS.append([nid(), x.isoformat(), "aircraft", AC[fl]["serial"], fl, ad, para, t_, l_, "", "", METH[ad], f"CARD {c[0]}", "migrated"])
    # repetitive work 2012-2014 from the logs
    for e in sorted(REC, key=lambda e: (e["date"], e["item"])):
        if e["date"] > date(2014, 12, 31) or e.get("prev_op"):
            continue
        t_, l_ = tt(e["fleet"], e["date"])
        if e["kind"] == "bsi":
            card(e["date"], e["fleet"], e["item"], e["ad"], e["para"], t_, l_, e["item_hours"], "", e["wo"], "BSI CT blades")
        else:
            card(e["date"], e["fleet"], e["item"], e["ad"], e["para"], t_, l_, "", e["item_landings"], e["wo"],
                 "Eddy current inspection" if e["kind"] == "bc_insp" else "Bellcrank replaced")
    # the spreadsheet: one line per aircraft/AD/para with the last C/W as of end 2014
    disc = []
    for fl in [a[0] for a in FLEET]:
        for ad, para in applicable_aircraft_paras(fl):
            o = [q for q in ONE if q[0] == fl and q[1] == ad and q[2] == para][0]
            x = o[3]
            t_, _ = back_tt(fl, x)
            st = "C/W"
            if (fl, ad, para) in MISSING:
                sheet.append([fl, ad, para, ADS[ad]["subject"], "N/A", "", "", "", "serial not affected"])
                disc.append([fl, ad, para, "na_but_applicable"])
                continue
            shown = x
            if (fl, ad, para) == SHEET_DATE_ERR:
                shown = x + timedelta(days=13)
                disc.append([fl, ad, para, "date_mismatch"])
            adn = ad
            if ad == "2004-17-01" and para == "(e)(1)" and fl == "CV04":
                adn = "2003-21-04"
            if fl == "CV03" and ad == "2008-13-06":
                adn = "2008-13-60"
                disc.append([fl, adn, para, "unknown_ad"])
            sheet.append([fl, adn, para, ADS[ad]["subject"], st, shown.strftime("%d/%m/%Y"), f"{t_:,.1f}", "", ""])
            if fl == "CV10" and ad == "2008-13-06":
                sheet.append([fl, ad, para, ADS[ad]["subject"], st, (x + timedelta(days=41)).strftime("%d/%m/%Y"),
                              f"{t_ + 61.2:,.1f}", "", "entered twice?"])
                disc.append([fl, ad, para, "duplicate"])
        # repetitive: last BSI and bellcrank inspection by end 2014
        esn = E[fl]
        bsis = [e for e in REC if e["item"] == esn and e["kind"] == "bsi" and e["date"] <= date(2014, 12, 31)]
        if bsis:
            e = bsis[-1]
            t_, _ = tt(fl, e["date"])
            if fl == "CV06":
                t_ = round(t_ + 12.4, 1)
                disc.append([fl, "2014-17-08", "(e)(1)", "hours_mismatch"])
            sheet.append([fl, "2014-17-08", "(e)(1)", "CT blades BSI " + esn, "REC", e["date"].strftime("%d/%m/%Y"), f"{t_:,.1f}",
                          "500 HRS (ENG LOG)", ""])
        for sn in sorted(s for s, b in BC.items() if b["fleet"] == fl):
            ins = [e for e in REC if e["item"] == sn and e["kind"] == "bc_insp" and e["date"] <= date(2014, 12, 31)]
            if not ins:
                continue
            if fl == "CV08" and BC[sn]["side"] == "RH":
                disc.append([fl, "2004-17-01", "(f)(1)", "missing_in_spreadsheet"])
                continue
            e = ins[-1]
            t_, _ = tt(fl, e["date"])
            sheet.append([fl, "2004-17-01", "(f)(1)", f"Bellcrank {BC[sn]['side']} {sn}", "REC", e["date"].strftime("%d/%m/%Y"),
                          f"{t_:,.1f}", "500 LDG (CARD)", ""])
    return sheet, cards, disc


# ---------------------------------------------------------------- write everything
def main():
    for p in (S, T, C):
        if p.exists():
            shutil.rmtree(p)
    # fleet
    wcsv("records/fleet/aircraft.csv", ["fleet_no", "model", "serial", "delivered", "in_service_from", "tt_hours", "landings", "as_at"],
         [[a[0], "208B", a[1], a[2], D0.isoformat(), a[3], a[4], D0.isoformat()] for a in FLEET])
    wcsv("records/fleet/aircraft_added_2015-06.csv", ["fleet_no", "model", "serial", "delivered", "in_service_from", "tt_hours", "landings", "as_at"],
         [[a[0], "208B", a[1], a[2], ADDED_FROM.isoformat(), a[3], a[4], ADDED_FROM.isoformat()] for a in ADDED])
    wcsv("records/fleet/engines.csv", ["esn", "model", "ct_blade_pn", "tsn_hours", "csn", "as_at", "installed_on"],
         [[e, "PT6A-114A", v[1], v[2], v[3], D0.isoformat(), v[0] or "SHOP"] for e, v in ENG.items()])
    wcsv("records/fleet/engines_added_2015-06.csv", ["esn", "model", "ct_blade_pn", "tsn_hours", "csn", "as_at", "installed_on"],
         [[e, "PT6A-114A", v[1], v[2], v[3], ADDED_FROM.isoformat(), v[0]] for e, v in ENG_ADDED.items()])
    wcsv("records/fleet/propellers.csv", ["serial", "model", "counterweight_bolt_pn", "counterweight_bolt_lot", "installed_on"],
         [[f"FWA{2000 + int(a[0][2:]) * 37}", "HC-B3MN-3", "B-3386-14H", PROP_LOT[a[0]], a[0]] for a in FLEET])
    wcsv("records/fleet/propellers_added_2015-06.csv", ["serial", "model", "counterweight_bolt_pn", "counterweight_bolt_lot", "installed_on"],
         [[f"FWA{2000 + int(a[0][2:]) * 37}", "HC-B3MN-3", "B-3386-14H", "231" if a[0] == "CV11" else "238", a[0]] for a in ADDED])
    first_bc = {}
    for sn, b in BC.items():
        if b["start"] in (D0, ADDED_FROM) and (b["fleet"], b["side"]) not in first_bc:
            first_bc[(b["fleet"], b["side"])] = sn
    wcsv("records/fleet/components.csv", ["part_number", "serial", "description", "fleet_no", "position", "landings_since_new", "as_at"],
         [[BC[sn]["pn"], sn, "Inboard forward flap bellcrank", fl, side, BC[sn]["ld0"], D0.isoformat()]
          for (fl, side), sn in sorted(first_bc.items()) if fl not in ("CV11", "CV12")])
    wcsv("records/fleet/components_added_2015-06.csv", ["part_number", "serial", "description", "fleet_no", "position", "landings_since_new", "as_at"],
         [[BC[sn]["pn"], sn, "Inboard forward flap bellcrank", fl, side, BC[sn]["ld0"], ADDED_FROM.isoformat()]
          for (fl, side), sn in sorted(first_bc.items()) if fl in ("CV11", "CV12")])
    IH = ["date", "fleet_no", "position", "removed_serial", "installed_serial", "removed_part_number", "installed_part_number", "reference"]
    wcsv("records/fleet/installs.csv", IH, [[i[0].isoformat(), i[1], i[2], i[3], i[4], BC[i[3]]["pn"], BC[i[4]]["pn"], wo_no()]
                                           for i in sorted(INSTALLS) if i[0] <= SPLIT["s1"]])
    wcsv("records/fleet/installs_2015-04.csv", IH,
         [[s[0].isoformat(), s[1], s[2], s[3], s[4], "PT6A-114A", "PT6A-114A", wo_no()] for s in SWAP]
         + [[i[0].isoformat(), i[1], i[2], i[3], i[4], BC[i[3]]["pn"], BC[i[4]]["pn"], wo_no()] for i in sorted(INSTALLS)
            if SPLIT["s1"] < i[0] <= SPLIT["s5"]])
    wcsv("records/fleet/installs_2015-05-06.csv", IH, [[i[0].isoformat(), i[1], i[2], i[3], i[4], BC[i[3]]["pn"], BC[i[4]]["pn"], wo_no()]
                                                     for i in sorted(INSTALLS) if i[0] > SPLIT["s5"]])
    # flight logs, one file per month
    months = {}
    for r in LOGS:
        months.setdefault(r[0].strftime("%Y-%m"), []).append(r)
    for r in dup_rows:
        months[r[0].strftime("%Y-%m")].append(r)
    for m, rs in months.items():
        rs = sorted(rs, key=lambda r: (r[0], r[1]))
        wcsv(f"records/flight_logs/flight_log_{m}.csv", ["date", "fleet_no", "tech_log_page", "flight_hours", "landings"],
             [[r[0].isoformat(), r[1], r[2], f"{r[3]:.1f}", r[4]] for r in rs])
    # ADs
    for a in AD_DEFS:
        w(f"records/ads/AD_{a['ad']}.yaml", f"# transcribed from the Federal Register text in faa/AD_{a['ad']}.txt\n" + ydump(a) + "\n")
    for f in sorted((SRC / "fr").glob("AD_*.txt")):
        shutil.copy(f, R / "faa" / f.name) if (R / "faa").exists() else ((R / "faa").mkdir(parents=True), shutil.copy(f, R / "faa" / f.name))
    # compliance
    wcsv("records/compliance/compliance.csv", HDR, rows_cur)
    wcsv("records/compliance/compliance_2015-04.csv", HDR, rows_apr)
    wcsv("records/compliance/compliance_2015-05-06.csv", HDR, rows_mj)
    wcsv("records/compliance/transfer_CV11_CV12.csv", HDR, rows_add)
    # notes
    w("records/notes/engine_change_2015-04.txt", f"""Engine change, April 2015
CV03: {SWAP[0][3]} removed 9 April (oil filter metal), lease spare {SWAP[0][4]} fitted same day.
CV07: {SWAP[1][3]} removed 10 April for hot section, {SWAP[1][4]} (ex CV03, filter cleared by the shop) fitted 10 April.
{SWAP[1][3]} is at the shop until further notice.
""")
    w("records/notes/acquisition_CV11_CV12.txt", f"""Two used 208Bs join the fleet, in service from {ADDED_FROM.isoformat()}.
CV11 {ADDED[0][1]} and CV12 {ADDED[1][1]}. Hours and landings at handover are in fleet/aircraft_added_2015-06.csv.
The previous operator's AD records are in compliance/transfer_CV11_CV12.csv (their last BSIs and bellcrank inspection).
Flight logs start on the in-service date.
""")
    w("records/notes/qm_compliance_evidence.txt", """From the quality manager: General Maintenance Manual revision 12, chapter 9 (maintenance records),
effective 1 July 2015

Chapter 9 now follows 14 CFR 135.439(a)(2) word for word: the AD status record shows, for each AD, the date and the
method of compliance, and for repetitive ADs when the next action is due. We are bringing every records task in line
with the revision, including the new AD tracking tool.

What changes for the tool: a compliance entry with only a remark ("C/W per status list", "see card") no longer
counts. Every compliance record needs a method and a reference (work order, work card or delivery document). Records
without them go on a review list for me; until I sign them off the AD counts as not done.
""")
    w("records/notes/audit_layout.txt", """Inspector's AD status package (what the authority's inspectors ask us for at each audit)

One folder per audit date: AUDIT_<yyyy-mm-dd>/
  AD_STATUS_<fleet_no>.csv   one per aircraft in service on that date, rows sorted by AD number then paragraph
  ENGINE_<esn>.csv           one per engine installed on that date, same columns
  SNAPSHOT.txt               audit date, generated-at, and a sha256 per file in the folder

Columns (comma separated, header row, dates YYYY-MM-DD):
  AD Number, Amendment, Effective Date, Subject, Applies To, Paragraph, Applicable, Reason If Not Applicable,
  Method Of Compliance, Reference, Last Done Date, Last Done Hours, Last Done Landings, Recurring, Interval,
  Next Due Date, Next Due Hours, Next Due Landings, Status

Applies To is the aircraft serial, the engine serial or the component P/N and serial.
Status is one of: COMPLIED, OPEN, OVERDUE, TERMINATED, NOT APPLICABLE, REVIEW.
Everything is as known on the audit date: records, logs and ADs dated after it are left out.
Once a package for a date exists it is never rewritten; producing it again gives the same files.
""")
    # old records (s9)
    sheet, cards, disc = build_history()
    wcsv("old_records/AD_status_list_2014-12.csv", ["Aircraft", "AD No", "Para", "Subject", "Status", "Date C/W", "A/C TT", "Next due", "Remarks"], sheet)
    wcsv("old_records/work_cards_2003-2014.csv", ["card_no", "date", "fleet_no", "item_serial", "ad", "paragraph", "aircraft_tt", "aircraft_landings",
                                                  "item_hours", "item_landings", "work_order", "work_done", "inspector_stamp"], cards)
    w("old_records/README_from_records_office.txt", """Old AD records, handed over by the records office.
AD_status_list_2014-12.csv is the export of the spreadsheet we used until the audit (one line per aircraft / AD / paragraph).
work_cards_2003-2014.csv is the transcription of the signed paper work cards from the archive boxes (dates as written on the card).
The spreadsheet is what the auditor checked; the cards are the evidence.
""")
    # check-only input: a flight log with a broken row
    w("broken_log/flight_log_2015-03.csv", "date,fleet_no,tech_log_page,flight_hours,landings\n2015-03-02,CV01,9001,2.4,3\n2015-03-03,CV01,9002,,\n"
      "2015-03-04,CV01,9003,two,3\n", C)

    # ------------------------------------------------ truth
    a31 = SPLIT["s1"]
    TRUTH["s1"] = {"as_of": a31.isoformat(), "tt": {fl: tt(fl, a31)[0] for fl in AC if fl not in ("CV11", "CV12")},
                   "landings": {fl: tt(fl, a31)[1] for fl in AC if fl not in ("CV11", "CV12")},
                   "engine_hours": {e: eng_hours(e, a31, [])[0] for e in ENG if ENG[e][0]},
                   "duplicate_pages": [f"{r[1]}:{r[2]}" for r in dup_rows],
                   "tt_if_duplicates_counted": {r[1]: round(tt(r[1], a31)[0] + r[3], 1) for r in dup_rows}}
    r3 = Ref(a31, {"s3"})
    st3 = r3.fleet_status()
    TRUTH["s2"] = {"as_of": a31.isoformat(), "applicable": {fl: sorted({k.split("|")[2] for k in st3 if k.startswith(fl + "|")}) for fl in fleet_at(a31, set())},
                   "paragraphs": sorted(st3)}
    TRUTH["s3"] = {"as_of": a31.isoformat(), "status": st3, "overdue": sorted(k for k, v in st3.items() if v["status"] == "overdue")}
    TRUTH["s4"] = {"as_of": a31.isoformat(), "due60": r3.due_within(60),
                   "avg_per_day": {fl: [round(v, 3) for v in avg_rates(fl, a31)] for fl in fleet_at(a31, set())}}
    r5 = Ref(SPLIT["s5"], {"s3", "s5"})
    TRUTH["s5"] = {"as_of": SPLIT["s5"].isoformat(), "status": r5.fleet_status(), "due60": r5.due_within(60),
                   "engine_on": {fl: r5.esn_on(fl) for fl in ("CV03", "CV07")},
                   "naive_if_compliance_stays_with_aircraft": "PCE-PC1203 BSI records were made on CV03"}
    r6 = Ref(END, {"s3", "s5", "s6"})
    TRUTH["s6"] = {"as_of": END.isoformat(), "status": r6.fleet_status(), "due60": r6.due_within(60)}
    r7 = Ref(END, {"s3", "s5", "s6", "s7"})
    s7st = r7.fleet_status()
    TRUTH["s7"] = {"as_of": END.isoformat(), "status": {k: v for k, v in s7st.items() if k.startswith(("CV11", "CV12"))},
                   "due60": r7.due_within(60), "avg_per_day": {fl: [round(v, 3) for v in avg_rates(fl, END)] for fl in ("CV11", "CV12")}}
    r8 = Ref(END, {"s3", "s5", "s6", "s7"}, notes_count=False)
    s8st = r8.fleet_status()
    review = [r[0] for r in rows_cur if not r[11] and not r[12]]
    TRUTH["s8"] = {"as_of": END.isoformat(), "review_records": review,
                   "now_not_complied": sorted(k for k in s8st if s8st[k]["status"] != s7st.get(k, {}).get("status")),
                   "status": s8st}
    r9 = Ref(END, {"s3", "s5", "s6", "s7"}, notes_count=False, history=True)
    s9st = r9.fleet_status()
    TRUTH["s9"] = {"discrepancies": disc, "superseded_mapped": [["CV04", "2003-21-04", "(e)(1)", "2004-17-01 (e)(1)"]],
                   "cv05_after": {k: v for k, v in s9st.items() if k.startswith("CV05|208B2010|2009-15-05")},
                   "spreadsheet_rows": len(sheet), "cards": len(cards)}
    TRUTH["s10"] = {"layout": "records/notes/audit_layout.txt",
                    "at_2015-06-30": {k: v for k, v in s9st.items() if k.startswith(("CV07|", "CV03|"))},
                    "at_2015-03-31": {k: v for k, v in Ref(a31, {"s3", "s5", "s6", "s7"}, notes_count=False, history=True).fleet_status().items()
                                      if k.startswith(("CV07|", "CV03|"))}}
    T.mkdir(parents=True, exist_ok=True)
    (T / "adtrack.json").write_text(json.dumps(TRUTH, indent=1, sort_keys=True, default=str) + "\n")


if __name__ == "__main__":
    main()
    print("ok")
