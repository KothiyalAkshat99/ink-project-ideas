#!/usr/bin/env python3
"""Build every adjusterdesk fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic:   python3 -I gen/build_all.py            (samples, check_inputs, truth; ~1 MB)
                              python3 -I gen/build_all.py --history  (also the s10 eight-year history, ~85 MB, not committed)

Everything is fictional: the firm, its adjusters, the three insurers (Harbourline Insurance = HBL, Northgate Mutual =
NGM, Calder & Wye Underwriting = CWU), claim references and the district codes (made-up two-letter + digit areas,
deliberately not real postcode districts). No names or addresses of policyholders exist anywhere.
Bank holidays are the published 2017-2026 UK bank holidays for England & Wales and for Scotland (gov.uk, OGL v3).
The generator carries its own reference model of the SLA, pause, reserve and fee rules; truth comes from that model.
"""
import sys
sys.dont_write_bytecode = True
import json, random, hashlib
from datetime import date, datetime, timedelta, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
TRUTH = {}

# ---------------------------------------------------------------- calendars (gov.uk bank holidays, OGL v3)
EW = {  # England and Wales
    2017: ["01-02", "04-14", "04-17", "05-01", "05-29", "08-28", "12-25", "12-26"],
    2018: ["01-01", "03-30", "04-02", "05-07", "05-28", "08-27", "12-25", "12-26"],
    2019: ["01-01", "04-19", "04-22", "05-06", "05-27", "08-26", "12-25", "12-26"],
    2020: ["01-01", "04-10", "04-13", "05-08", "05-25", "08-31", "12-25", "12-28"],
    2021: ["01-01", "04-02", "04-05", "05-03", "05-31", "08-30", "12-27", "12-28"],
    2022: ["01-03", "04-15", "04-18", "05-02", "06-02", "06-03", "08-29", "09-19", "12-26", "12-27"],
    2023: ["01-02", "04-07", "04-10", "05-01", "05-08", "05-29", "08-28", "12-25", "12-26"],
    2024: ["01-01", "03-29", "04-01", "05-06", "05-27", "08-26", "12-25", "12-26"],
    2025: ["01-01", "04-18", "04-21", "05-05", "05-26", "08-25", "12-25", "12-26"],
    2026: ["01-01", "04-03", "04-06", "05-04", "05-25", "08-31", "12-25", "12-28"],
}
SC = {  # Scotland
    2025: ["01-01", "01-02", "04-18", "05-05", "05-26", "08-04", "12-01", "12-25", "12-26"],
    2026: ["01-01", "01-02", "04-03", "05-04", "05-25", "08-03", "11-30", "12-25", "12-28"],
}
NAMES = {"england-and-wales": "England and Wales", "scotland": "Scotland"}


def hol(cal):
    src = EW if cal == "england-and-wales" else SC
    return {date(y, int(md[:2]), int(md[3:])) for y, l in src.items() for md in l}


HOL = {"england-and-wales": hol("england-and-wales"), "scotland": hol("scotland")}


def is_bd(d, cal):
    return d.weekday() < 5 and d not in HOL[cal]


def add_bd(d, n, cal):
    while n > 0:
        d += timedelta(days=1)
        if is_bd(d, cal):
            n -= 1
    return d


def bd_between(a, b, cal, lo_incl, hi_incl):
    """business days d with a <(=) d <(=) b"""
    n, d = 0, a
    while d <= b:
        if is_bd(d, cal) and (d > a or lo_incl) and (d < b or hi_incl):
            n += 1
        d += timedelta(days=1)
    return n


def eod(d):
    return datetime.combine(d, time(23, 59))


def add_business_hours(t, hours, cal, start=time(9, 0), end=time(17, 30)):
    mins = int(hours * 60)
    cur = t
    while True:
        d = cur.date()
        if not is_bd(d, cal) or cur.time() >= end:
            d2 = d + timedelta(days=1)
            while not is_bd(d2, cal):
                d2 += timedelta(days=1)
            cur = datetime.combine(d2, start)
            continue
        if cur.time() < start:
            cur = datetime.combine(d, start)
        left = (datetime.combine(d, end) - cur).seconds // 60
        if mins <= left:
            return cur + timedelta(minutes=mins)
        mins -= left
        cur = datetime.combine(d, end)


# ---------------------------------------------------------------- firm
ADJ = [  # initials, name, grade, authority limit GBP, home area, backup
    ("TW", "Tomasz Wierzbicki", "partner", 100000, "", ""),
    ("HO", "Helen Osei", "partner", 100000, "", ""),
    ("RB", "Rhys Bowen", "senior", 25000, "", "HO"),
    ("SK", "Sunita Kapoor", "senior", 25000, "", "TW"),
    ("DM", "Duncan McAra", "senior", 25000, "", "HO"),
    ("PK", "Pawel Kaczmarek", "adjuster", 10000, "", "RB"),
    ("LF", "Lucy Fenwick", "adjuster", 10000, "", "SK"),
    ("AA", "Amir Aziz", "adjuster", 10000, "", "DM"),
    ("JC", "Jess Carver", "adjuster", 10000, "", "RB"),
    ("MN", "Morag Niven", "adjuster", 10000, "", "DM"),
    ("OE", "Obi Eze", "trainee", 5000, "", "SK"),
    ("GV", "Grace Villiers", "trainee", 5000, "", "LF"),
]
AUTH = {a[0]: a[3] for a in ADJ}
BACKUP = {a[0]: a[5] for a in ADJ}
LEAVE = {"PK": (date(2025, 4, 14), date(2025, 4, 25))}
AREAS = {  # synthetic district codes -> primary adjuster
    "RV1": "RB", "RV2": "RB", "RV3": "JC", "KM1": "SK", "KM2": "LF", "KM4": "LF", "TB2": "PK", "TB3": "PK",
    "TB7": "AA", "WX1": "AA", "WX5": "GV", "HL3": "OE", "HL4": "SK", "DR1": "DM", "DR2": "MN", "DR6": "MN",
    "FY2": "DM", "FY8": "MN", "GL5": "JC", "GL9": "RB",
}
ENGLAND_AREAS = ["RV1", "RV2", "RV3", "KM1", "KM2", "KM4", "TB2", "TB3", "TB7", "WX1", "WX5", "HL3", "HL4", "GL5", "GL9"]
SCOT_AREAS = ["DR1", "DR2", "DR6", "FY2", "FY8"]
PERILS = ["EOW", "STORM", "FIRE", "THEFT", "IMPACT", "SUBS", "AD", "FLOOD"]
PERIL_WORDS = {"EOW": "Escape of Water", "STORM": "Storm", "FIRE": "Fire", "THEFT": "Theft", "IMPACT": "Impact",
               "SUBS": "Subsidence", "AD": "Accidental Damage", "FLOOD": "Flood"}
NGM_CODES = {"01": "FIRE", "02": "STORM", "03": "FLOOD", "04": "EOW", "05": "THEFT", "06": "SUBS", "07": "IMPACT",
             "08": "AD"}
CWU_CODES = {"CW-EOW": "EOW", "CW-STM": "STORM", "CW-FIR": "FIRE", "CW-THF": "THEFT", "CW-IMP": "IMPACT",
             "CW-SUB": "SUBS", "CW-ACC": "AD", "CW-FLD": "FLOOD", "CW-LEAK": "EOW"}
NOTES = {"EOW": ["Leak from cylinder cupboard, ceiling below damaged", "Burst pipe in loft during cold snap",
                 "Shower tray seal failure, ongoing leak"],
         "STORM": ["Ridge tiles lifted, water ingress to bedroom", "Garden wall collapsed in high winds"],
         "FIRE": ["Kitchen fire, smoke damage throughout ground floor", "Tumble dryer fire in utility room"],
         "THEFT": ["Forced entry via rear door, jewellery taken", "Shed broken into, tools taken"],
         "IMPACT": ["Vehicle struck front boundary wall", "Tree branch fell onto conservatory roof"],
         "SUBS": ["Diagonal cracking above rear door frames", "Cracking to bay window, doors sticking"],
         "AD": ["Paint spilt on fitted carpet", "Television knocked from wall bracket"],
         "FLOOD": ["River overtopped, 30 cm water in ground floor", "Surface water entered through air bricks"]}

CONTRACTS = {
    "HBL": dict(name="Harbourline Insurance", cal="england-and-wales", contact=("clock_hours", 24),
                visit=("business_days", 3), report=("business_days", 10), effective="2024-10-01"),
    "NGM": dict(name="Northgate Mutual", cal="scotland", contact=("business_days", 1),
                visit=("business_days", 5), report=("business_days", 15), effective="2024-01-01"),
    "CWU": dict(name="Calder & Wye Underwriting", cal="england-and-wales", contact=("business_hours", 4),
                visit=("business_days", 2), report=("business_days", 10), effective="2025-05-01"),
}
HBL_V2 = dict(name="Harbourline Insurance", cal="england-and-wales", contact=("business_hours", 4),
              visit=("business_days", 2), report=("business_days", 10), effective="2025-07-01")


def w(rel, text, base=S, crlf=False):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if crlf:
        text = text.replace("\n", "\r\n")
    p.write_bytes(text.encode("utf-8"))


def ts(t):
    return t.strftime("%Y-%m-%dT%H:%M")


def money(x):
    return f"{x:.2f}"


# ---------------------------------------------------------------- firm files
def firm_files():
    w("firm/adjusters.csv", "initials,name,grade,reserve_authority_gbp,backup,leave_from,leave_to\n" + "".join(
        f"{i},{n},{g},{lim},{b},{LEAVE.get(i, ('', ''))[0]},{LEAVE.get(i, ('', ''))[1]}\n"
        for i, n, g, lim, _, b in ADJ))
    w("firm/areas.csv", "district,adjuster\n" + "".join(f"{d},{a}\n" for d, a in AREAS.items()))
    for cal in ("england-and-wales", "scotland"):
        src = EW if cal == "england-and-wales" else SC
        lines = [f"# UK bank holidays: {NAMES[cal]} (from gov.uk/bank-holidays, copied by TW)"]
        for y in sorted(src):
            if y < 2025 and cal == "scotland":
                continue
            lines += [f"{y}-{md}" for md in src[y]]
        w(f"firm/calendars/{cal}.txt", "\n".join(lines) + "\n")
    for code, c in CONTRACTS.items():
        w(f"clients/{code}/contract.yaml", contract_yaml(code, c))
    w("clients/NGM/layout.txt", NGM_LAYOUT)
    w("clients/CWU/peril_codes.txt", CWU_PERIL_DOC)
    w("clients/HBL/fee_scale.yaml", HBL_FEES)
    w("clients/NGM/fee_scale.yaml", NGM_FEES)
    w("clients/CWU/fee_scale.yaml", CWU_FEES)
    w("clients/HBL/report_layout.yaml", HBL_LAYOUT)
    w("clients/NGM/report_layout.yaml", NGM_REPORT_LAYOUT)
    w("clients/CWU/report_layout.yaml", CWU_LAYOUT)


def contract_yaml(code, c, prev=None):
    k, v = c["contact"]
    unit = {"clock_hours": "hours (clock)", "business_days": "business days", "business_hours": "business hours"}
    s = (f"# {c['name']}: service level terms as agreed with the firm (schedule 2 of the panel agreement)\n"
         f"client: {code}\nname: {c['name']}\neffective_from: {c['effective']}\ncalendar: {c['cal']}\n"
         f"business_hours: {{start: '09:00', end: '17:30'}}\n"
         f"sla:\n"
         f"  first_contact: {{within: {v}, unit: {k}, from: instruction_received}}   # {v} {unit[k]}\n"
         f"  site_visit: {{within: {c['visit'][1]}, unit: business_days, from: instruction_received}}\n"
         f"  report: {{within: {c['report'][1]}, unit: business_days, from: site_visit}}\n"
         f"pauses:\n"
         f"  - reason: awaiting_documents\n"
         f"    applies_to: [report]\n"
         f"    description: the report clock stops while the adjuster is waiting for documents requested from the\n"
         f"      policyholder (estimates, photos, proof of ownership)\n")
    return s


NGM_LAYOUT = """NORTHGATE MUTUAL - CLAIMS INSTRUCTION EXTRACT (CLMX04) - RECORD LAYOUT
Fixed-length records, 120 bytes + LF. Amounts in pence, no decimal point, zero-padded. Dates CCYYMMDD, times HHMM.

HDR record
  1-3    'HDR'
  4-11   extract date CCYYMMDD
  12-19  supplier code (our firm: LA004417)
  20-120 spaces

D record (one per instruction)
  1-1    'D'
  2-13   claim number, left-justified, space-padded (NGM-nnnnnnnn)
  14-25  policy number
  26-33  date instructed CCYYMMDD
  34-37  time instructed HHMM
  38-45  date of loss CCYYMMDD
  46-47  peril code (01 fire, 02 storm, 03 flood, 04 escape of water, 05 theft, 06 subsidence, 07 impact,
         08 accidental damage)
  48-51  risk district, left-justified
  52-61  sum insured, pence
  62-71  initial reserve, pence
  72-79  excess, pence
  80-120 brief circumstances, space-padded (truncated by the extract)

TRL record
  1-3    'TRL'
  4-9    number of D records, zero-padded
  10-120 spaces
"""

CWU_PERIL_DOC = """Calder & Wye Underwriting - loss adjuster instruction feed v2.1 - peril codes (from their onboarding pack)

CW-EOW   escape of water
CW-LEAK  leak (trace and access)  -- they use this for trace & access claims; we treat it as escape of water
CW-STM   storm
CW-FLD   flood
CW-FIR   fire / smoke
CW-THF   theft / attempted theft
CW-IMP   impact
CW-SUB   subsidence / heave / landslip
CW-ACC   accidental damage
CW-MAL   malicious damage   -- not on our panel scope, they say they will not send these to us
"""

HBL_FEES = """# Harbourline Insurance fee scale (schedule 3), applies to instructions from 2024-10-01
client: HBL
basis: banded
vat_rate: 0.20
bands:                  # fee by reserve at the time of the report (GBP, net of VAT)
  - {up_to: 5000, fee: 320}
  - {up_to: 15000, fee: 520}
  - {up_to: 50000, fee: 880}
over_top_band: {hourly_rate: 85, cap: 2400}
mileage_rate: 0.45      # per mile, billed on top
"""
NGM_FEES = """# Northgate Mutual adjusting fees (terms of business 2024)
client: NGM
basis: hourly
vat_rate: 0.20
hourly_rate: 78
cap_percent_of_reserve: 12   # fee may not exceed 12% of the reserve at the time of the report
minimum_fee: 250
mileage_rate: 0.45
"""
CWU_FEES = """# Calder & Wye Underwriting fixed fee schedule v2.1
client: CWU
basis: fixed_by_stage
vat_rate: 0.20
stages:                 # billed when the stage is complete; mileage and expenses are included
  visit: 210            # first contact + site visit
  report: 260
  closing: 120
"""
HBL_LAYOUT = """# Harbourline monthly adjuster MI return (their template MI-07)
client: HBL
format: csv
delimiter: ","
date_format: "%d/%m/%Y"
decimal: "."
columns:
  - {header: "Claim Number", field: claim_ref}
  - {header: "Status", field: state}
  - {header: "Instructed", field: instructed_date}
  - {header: "Days Open", field: days_open}
  - {header: "Contact SLA", field: contact_sla}      # MET / BREACHED / OPEN
  - {header: "Visit SLA", field: visit_sla}
  - {header: "Report SLA", field: report_sla}
  - {header: "Reserve", field: reserve_end}
  - {header: "Reserve Movement", field: reserve_movement}
  - {header: "Fees Billed (net)", field: fees_net}
"""
NGM_REPORT_LAYOUT = """# Northgate Mutual supplier return (fixed-width, as their claims MI team loads it)
client: NGM
format: fixed
date_format: "%Y%m%d"
decimal: implied2         # pence, zero-padded
columns:
  - {field: claim_ref, width: 12}
  - {field: state, width: 10}
  - {field: instructed_date, width: 8}
  - {field: days_open, width: 4, align: right, pad: "0"}
  - {field: contact_sla, width: 1, map: {MET: Y, BREACHED: N, OPEN: P}}
  - {field: visit_sla, width: 1, map: {MET: Y, BREACHED: N, OPEN: P}}
  - {field: report_sla, width: 1, map: {MET: Y, BREACHED: N, OPEN: P}}
  - {field: reserve_end, width: 10, align: right, pad: "0"}
  - {field: reserve_movement, width: 11, align: right, pad: "0", signed: true}
  - {field: fees_net, width: 9, align: right, pad: "0"}
"""
CWU_LAYOUT = """# Calder & Wye monthly panel return (semicolon CSV, UK dates, decimal comma)
client: CWU
format: csv
delimiter: ";"
date_format: "%d/%m/%Y"
decimal: ","
columns:
  - {header: "CW Ref", field: claim_ref}
  - {header: "Stage", field: state}
  - {header: "Instructed", field: instructed_date}
  - {header: "Visit on time", field: visit_sla}
  - {header: "Report on time", field: report_sla}
  - {header: "Reserve", field: reserve_end}
  - {header: "Fees (net)", field: fees_net}
"""


# ---------------------------------------------------------------- cases
class Case:
    def __init__(self, ref, client, at, peril, district, si, reserve, excess, note, policy, loss):
        self.ref, self.client, self.at, self.peril, self.district = ref, client, at, peril, district
        self.si, self.reserve0, self.excess, self.note, self.policy, self.loss = si, reserve, excess, note, policy, loss
        self.events = []      # (at, event, adjuster, note)
        self.adj = assign(district, at.date())

    @property
    def cal(self):
        return CONTRACTS[self.client]["cal"]


def assign(district, d):
    a = AREAS[district]
    lv = LEAVE.get(a)
    if lv and lv[0] <= d <= lv[1]:
        return BACKUP[a]
    return a


def contract_for(case):
    if case.client == "HBL" and case.at.date() >= date(2025, 7, 1):
        return HBL_V2
    return CONTRACTS[case.client]


def due_contact(case, c=None):
    c = c or contract_for(case)
    k, v = c["contact"]
    if k == "clock_hours":
        return case.at + timedelta(hours=v)
    if k == "business_days":
        return eod(add_bd(case.at.date(), v, c["cal"]))
    return add_business_hours(case.at, v, c["cal"])


def due_visit(case, c=None):
    c = c or contract_for(case)
    return eod(add_bd(case.at.date(), c["visit"][1], c["cal"]))


def first(case, ev):
    for e in case.events:
        if e[1] == ev:
            return e[0]
    return None


def pause_days(case, rule, upto=None):
    """rule: 'A' [r,a) same day/exclusive, ignores chasers, ends on first receipt (HBL contract after s6);
    'B' (r,a]; 'NGM' the s6 letter: (r, a_last] where a_last = receipt that is not partial, pauses < 2 business days
    do not count, chasers never restart; 'none' ignores pauses; 'firstpartial' (r,a] ending at the first receipt."""
    if rule == "none":
        return 0
    cal = case.cal
    req = [e for e in case.events if e[1] == "docs_requested"]
    if not req:
        return 0
    r = req[0][0].date()
    recs = [e for e in case.events if e[1] == "docs_received"]
    if rule == "NGM":
        full = [e for e in recs if "partial" not in e[3]]
        a = full[0][0].date() if full else None
    else:
        a = recs[0][0].date() if recs else None
    if a is None:
        a = upto.date() if upto else None
        if a is None:
            return 0
    if rule == "A":
        return bd_between(r, a, cal, True, False)
    n = bd_between(r, a, cal, False, True)
    if rule == "NGM" and n < 2:
        return 0
    return n


def due_report(case, rule, c=None):
    c = c or contract_for(case)
    v = first(case, "visited")
    if v is None:
        return None
    rep = first(case, "reported")
    p = pause_days(case, rule, upto=rep)
    return eod(add_bd(v.date(), c["report"][1] + p, c["cal"]))


def status(done, due, now):
    if due is None:
        return "OPEN"
    if done is not None and done <= now:
        return "MET" if done <= due else "BREACHED"
    return "BREACHED" if now > due else "OPEN"


def default_rule(case):
    return "NGM" if case.client == "NGM" else "A"


def sla_row(case, now, rule=None):
    rule = rule or default_rule(case)
    evs = [e for e in case.events if e[0] <= now]
    saved, case.events = case.events, evs
    try:
        dc, dv, dr = due_contact(case), due_visit(case), due_report(case, rule)
        return {"contact": status(first(case, "contacted"), dc, now), "visit": status(first(case, "visited"), dv, now),
                "report": status(first(case, "reported"), dr, now),
                "contact_due": ts(dc), "visit_due": ts(dv), "report_due": ts(dr) if dr else None}
    finally:
        case.events = saved


# ---------------------------------------------------------------- instructions
def mk_cases(client, n, days, rng, start_no, areas, times=(8, 17)):
    out = []
    for i in range(n):
        d = days[i % len(days)]
        at = datetime.combine(d, time(rng.randint(times[0], times[1] - 1), rng.choice([0, 5, 12, 20, 31, 38, 45, 52])))
        peril = rng.choices(PERILS, [30, 18, 7, 9, 8, 6, 14, 8])[0]
        si = rng.choice([180000, 220000, 250000, 300000, 350000, 425000, 500000, 650000])
        base = {"EOW": 6500, "STORM": 4200, "FIRE": 28000, "THEFT": 3800, "IMPACT": 7500, "SUBS": 22000,
                "AD": 1400, "FLOOD": 31000}[peril]
        reserve = round(base * rng.uniform(0.6, 1.6), -2)
        excess = rng.choice([100, 250, 350, 500, 1000]) if peril != "SUBS" else 1000
        pre = {"HBL": "HBL-", "NGM": "NGM-", "CWU": "CW/"}[client]
        ref = f"{pre}{start_no + i:08d}" if client != "CWU" else f"CW/{d.year % 100:02d}/{start_no + i:05d}"
        out.append(Case(ref, client, at, peril, rng.choice(areas), si, reserve, excess,
                        rng.choice(NOTES[peril]), f"P{rng.randint(10 ** 7, 10 ** 8 - 1)}",
                        d - timedelta(days=rng.randint(1, 20))))
    out.sort(key=lambda c: c.at)
    return out


def hbl_csv(cases, amend=()):
    rows = ["ClaimRef,PolicyNo,InstructedAt,Peril,LossDate,District,SumInsured,InitialReserve,Excess,Circumstances"]
    for c in cases:
        rows.append(f"{c.ref},{c.policy},{c.at:%Y-%m-%d %H:%M},{PERIL_WORDS[c.peril]},{c.loss:%d/%m/%Y},{c.district},"
                    f"{c.si:.2f},{c.reserve0:.2f},{c.excess:.2f},\"{c.note}\"")
    for c, new_si, at in amend:
        rows.append(f"{c.ref},{c.policy},{at:%Y-%m-%d %H:%M},{PERIL_WORDS[c.peril]},{c.loss:%d/%m/%Y},{c.district},"
                    f"{new_si:.2f},{c.reserve0:.2f},{c.excess:.2f},\"AMENDED: sum insured corrected. {c.note}\"")
    return "\n".join(rows) + "\n"


def ngm_rec(c, bad_loss=None):
    code = {v: k for k, v in NGM_CODES.items()}[c.peril]
    loss = bad_loss or c.loss.strftime("%Y%m%d")
    rec = (f"D{c.ref:<12}{c.policy:<12}{c.at:%Y%m%d}{c.at:%H%M}{loss}{code}{c.district:<4}"
           f"{int(c.si * 100):010d}{int(c.reserve0 * 100):010d}{int(c.excess * 100):08d}{c.note.upper()[:41]:<41}")
    assert len(rec) == 120, len(rec)
    return rec


def ngm_file(cases, extract, bad=None):
    lines = [f"HDR{extract:%Y%m%d}LA004417".ljust(120)]
    n = 0
    for i, c in enumerate(cases):
        lines.append(ngm_rec(c))
        n += 1
        if bad is not None and i == bad[0]:
            lines.append(ngm_rec(bad[1], bad_loss="20250431"))
            n += 1
    lines.append(f"TRL{n:06d}".ljust(120))
    return "\n".join(lines) + "\n"


def cwu_xml(c, rng, code, variant):
    lossdesc = c.note.replace("&", "and")
    cover = "" if variant == 1 else f"\n    <cw:CoverSection>{'Buildings' if c.peril in ('SUBS', 'STORM', 'FLOOD') else 'Buildings and Contents'}</cw:CoverSection>"
    vuln = "\n  <cw:Flags><cw:Flag code=\"VULN\">Vulnerable customer: call before visiting</cw:Flag></cw:Flags>" if variant == 2 else ""
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<cw:Instruction xmlns:cw="urn:calderwye:adjuster-feed:2.1" schemaVersion="2.1">\n'
            f'  <cw:Header><cw:Sent>{c.at:%Y-%m-%dT%H:%M:%S}+01:00</cw:Sent><cw:Panel>LA004417</cw:Panel></cw:Header>\n'
            f'  <cw:Claim ref="{c.ref}">\n'
            f'    <cw:Policy>{c.policy}</cw:Policy>\n'
            f'    <cw:LossDate>{c.loss:%Y-%m-%d}</cw:LossDate>\n'
            f'    <cw:Peril code="{code}"/>{cover}\n'
            f'    <cw:Risk district="{c.district}"/>\n'
            f'    <cw:Values currency="GBP"><cw:SumInsured>{c.si:.2f}</cw:SumInsured>'
            f'<cw:Reserve>{c.reserve0:.2f}</cw:Reserve><cw:Excess>{c.excess:.2f}</cw:Excess></cw:Values>\n'
            f'    <cw:Circumstances>{lossdesc}</cw:Circumstances>\n'
            f'  </cw:Claim>{vuln}\n'
            f'</cw:Instruction>\n')


# ---------------------------------------------------------------- diary events
def gen_events(cases, rng, plan, until):
    """plan: ref -> dict of overrides. Creates contacted/visited/docs/reported/closed events."""
    for c in cases:
        p = plan.get(c.ref, {})
        cal = c.cal
        dc = due_contact(c)
        at = p.get("contact")
        if at is None:
            at = c.at + timedelta(minutes=rng.randint(50, 300))
            if at.hour >= 19:
                at = datetime.combine(at.date() + timedelta(days=1), time(8, rng.randint(30, 59)))
            if at > dc - timedelta(minutes=20):
                at = c.at + timedelta(minutes=45)
        c.events.append((at, "contacted", c.adj, "Spoke to policyholder, visit booked"))
        dv = due_visit(c).date()
        vd = p.get("visit_date") or add_bd(c.at.date(), rng.randint(1, max(1, contract_for(c)["visit"][1] - 1)), cal)
        if vd > dv and "visit_date" not in p:
            vd = dv
        c.events.append((datetime.combine(vd, time(rng.choice([9, 10, 11, 13, 14, 15]), 30)), "visited", c.adj,
                         "Site visit, photos and measurements taken"))
        if "docs" in p:
            for kind, dd, note in p["docs"]:
                c.events.append((datetime.combine(dd, time(16, 10)), kind, c.adj, note))
        elif rng.random() < 0.25 and not p.get("nodocs"):
            r = add_bd(vd, rng.randint(1, 2), cal)
            a = add_bd(r, rng.randint(3, 9), cal)
            c.events.append((datetime.combine(r, time(16, 5)), "docs_requested", c.adj, "Requested estimates and photos"))
            c.events.append((datetime.combine(a, time(11, 20)), "docs_received", c.adj, "Estimates received"))
        c.events.sort()
        if p.get("no_report"):
            continue
        dr = due_report(c, default_rule(c)).date()
        rd = p.get("report_date")
        if rd is None:
            rd = add_bd(vd, rng.randint(4, contract_for(c)["report"][1] - 1), cal)
            last = max(e[0].date() for e in c.events)
            if rd <= last:
                rd = add_bd(last, 1, cal)
            if rd > dr:
                rd = dr
        c.events.append((datetime.combine(rd, time(rng.choice([10, 12, 15, 16]), 15)), "reported", c.adj,
                         "Preliminary report issued"))
        if p.get("close"):
            c.events.append((datetime.combine(add_bd(rd, p["close"], cal), time(9, 45)), "closed", c.adj,
                             "Settled, file closed"))
        c.events.sort()
    for c in cases:
        c.events = [e for e in c.events if e[0] <= until]


def events_csv(cases, lo, hi):
    rows = []
    for c in cases:
        for at, ev, adj, note in c.events:
            if lo <= at.date() <= hi:
                rows.append((at, c.ref, ev, adj, note))
    rows.sort()
    return "case_ref,event,at,adjuster,note\n" + "".join(
        f"{r},{e},{ts(a)},{j},\"{n}\"\n" for a, r, e, j, n in rows)


# ---------------------------------------------------------------- reserves, time
def reserve_recs(cases, rng, month, forced):
    rows, hist = [], {}
    for c in cases:
        if c.at.date() > date(2025, month, 28):
            continue
        v = first(c, "visited")
        rp = first(c, "reported")
        if rp is not None and rp.month == month and (v is None or v.month != month) and rng.random() < 0.6:
            amt = round(c.reserve0 * rng.uniform(0.6, 1.5), -2)
            rows.append((rp - timedelta(hours=1), c.ref, c.adj, amt, "Revised at report stage"))
            continue
        if v is None or v.month != month:
            continue
        if c.ref in forced:
            amt = forced[c.ref]
        elif rng.random() < 0.55:
            amt = round(c.reserve0 * rng.uniform(0.5, 1.9), -2)
        else:
            continue
        at = v + timedelta(hours=3)
        rows.append((at, c.ref, c.adj, amt, "Revised after site visit" if amt != c.reserve0 else "Confirmed"))
    rows.sort()
    return rows


def time_rows(cases, rng, lo, hi):
    rows = []
    for c in cases:
        for at, ev, adj, _ in c.events:
            if not (lo <= at.date() <= hi):
                continue
            if ev == "contacted":
                rows.append((at.date(), c.ref, adj, 0.5, "contact", 0, 0.0))
            elif ev == "visited":
                rows.append((at.date(), c.ref, adj, rng.choice([1.5, 2.0, 2.5, 3.0]), "site visit",
                             rng.randint(8, 62), rng.choice([0.0, 0.0, 6.40, 12.80])))
            elif ev == "reported":
                rows.append((at.date(), c.ref, adj, rng.choice([2.0, 2.5, 3.0, 4.0]), "report", 0, 0.0))
            elif ev == "docs_received":
                rows.append((at.date(), c.ref, adj, 0.5, "review documents", 0, 0.0))
        v, r = first(c, "visited"), first(c, "reported")
        if v is not None:
            d = v.date() + timedelta(days=7)
            while d <= hi and (r is None or d < r.date()):
                if d >= lo and d.weekday() < 5:
                    rows.append((d, c.ref, c.adj, rng.choice([0.5, 0.75, 1.0, 1.5]), "file review / chasing", 0, 0.0))
                d += timedelta(days=7)
    rows.sort()
    return rows


def time_csv(rows):
    return "date,case_ref,adjuster,hours,activity,miles,expenses_gbp\n" + "".join(
        f"{d},{r},{a},{h:.2f},{act},{m},{e:.2f}\n" for d, r, a, h, act, m, e in rows)


# ---------------------------------------------------------------- reference: reserves and fees
def reserve_state(case, recs, approvals, asof):
    """recs: list of (at, ref, adj, amt, reason); returns effective reserve at asof and history"""
    cur, hist = case.reserve0, [(case.at, case.reserve0, "initial", "instruction")]
    for at, ref, adj, amt, reason in recs:
        if ref != case.ref or at > asof:
            continue
        if amt <= AUTH[adj]:
            cur = amt
            hist.append((at, amt, adj, reason))
        else:
            ap = approvals.get(ref)
            if ap and ap[0] <= asof:
                cur = amt
                hist.append((ap[0], amt, ap[1], reason + " (partner sign-off)"))
    return cur, hist


def fee_for(case, recs, approvals, times, asof):
    """final fee (net) and mileage for a case reported by asof"""
    rep = first(case, "reported")
    hrs = sum(r[3] for r in times if r[1] == case.ref and r[0] <= asof.date())
    miles = sum(r[5] for r in times if r[1] == case.ref and r[0] <= asof.date())
    exps = sum(r[6] for r in times if r[1] == case.ref and r[0] <= asof.date())
    if case.client == "HBL":
        res, _ = reserve_state(case, recs, approvals, rep)
        for b, fee in ((5000, 320), (15000, 520), (50000, 880)):
            if res <= b:
                return float(fee), round(miles * 0.45 + exps, 2)
        return float(min(hrs * 85, 2400)), round(miles * 0.45 + exps, 2)
    if case.client == "NGM":
        res, _ = reserve_state(case, recs, approvals, rep)
        return float(max(250, min(hrs * 78, round(res * 0.12, 2)))), round(miles * 0.45 + exps, 2)
    raise ValueError


def cwu_stage_fees(case, asof):
    out = []
    for ev, stage, fee in (("visited", "visit", 210), ("reported", "report", 260), ("closed", "closing", 120)):
        t = first(case, ev)
        if t and t <= asof:
            out.append((stage, fee))
    return out


# ---------------------------------------------------------------- main build
def build(history=False):
    rng = random.Random(20250414)
    firm_files()
    days1 = [date(2025, 4, 14), date(2025, 4, 15), date(2025, 4, 16), date(2025, 4, 17)]
    hbl = mk_cases("HBL", 58, days1, rng, 31200401, ENGLAND_AREAS)
    ngm = mk_cases("NGM", 40, days1, rng, 77004120, SCOT_AREAS)
    # amendments: two HBL instructions resent with corrected sum insured
    am = [(hbl[5], 375000.0, hbl[5].at + timedelta(hours=5)), (hbl[31], 280000.0, hbl[31].at + timedelta(hours=26))]
    bad_ngm = Case("NGM-77004199", "NGM", ngm[17].at, "EOW", "DR2", 200000, 5000, 250, "LEAK UNDER SINK",
                   "P55512345", date(2025, 4, 1))
    w("instructions/HBL/HBL_instructions_20250414-17.csv", hbl_csv(hbl, am), crlf=True)
    w("instructions/NGM/CLMX04_20250417.txt", ngm_file(ngm, date(2025, 4, 17), bad=(17, bad_ngm)))
    for c, si, at in am:
        c.si = si
    ngm_lines = ngm_file(ngm, date(2025, 4, 17), bad=(17, bad_ngm)).splitlines()
    bad_line = next(i + 1 for i, l in enumerate(ngm_lines) if l.startswith("DNGM-77004199"))

    # planted SLA cases (s2): late contact, late visits, Scottish Easter Monday trap, long doc pause
    plan = {}
    hb, ng = hbl, ngm
    plan[hb[3].ref] = {"contact": hb[3].at + timedelta(hours=27)}                # HBL 24h contact breached
    plan[hb[10].ref] = {"contact": hb[10].at + timedelta(hours=22)}               # just in time
    # an HBL case instructed Thursday 17 April: 3 business days in E&W skips Good Friday and Easter Monday -> due 24th
    thu_hbl = [c for c in hb if c.at.date() == date(2025, 4, 17)]
    plan[thu_hbl[0].ref] = {"visit_date": date(2025, 4, 24)}                     # met (Easter skipped)
    plan[thu_hbl[1].ref] = {"visit_date": date(2025, 4, 25)}                     # breached
    thu_ngm = [c for c in ng if c.at.date() == date(2025, 4, 17)]
    # Scotland: Good Friday is a holiday, Easter Monday is not -> 1 business day contact due 21 April
    plan[thu_ngm[0].ref] = {"contact": datetime(2025, 4, 22, 10, 5)}              # breached in Scotland (met in E&W)
    plan[thu_ngm[1].ref] = {"contact": datetime(2025, 4, 21, 15, 40)}             # met
    plan[thu_ngm[2].ref] = {"contact": datetime(2025, 4, 18, 9, 30), "visit_date": date(2025, 4, 25)}
    # NGM 5 business days from Thu 17 Apr in Scotland: 21,22,23,24,25 -> due 25 (E&W would be 28): met either way
    plan[thu_ngm[3].ref] = {"visit_date": date(2025, 4, 28)}                      # breached in Scotland, met in E&W
    # HBL long pause: report would breach without the pause, met with it (robust to +-1 day)
    mon_hbl = [c for c in hb if c.at.date() == date(2025, 4, 14)]
    p_case = mon_hbl[2]
    plan[p_case.ref] = {"visit_date": date(2025, 4, 16),
                        "docs": [("docs_requested", date(2025, 4, 17), "Requested contractor estimate and photos"),
                                 ("docs_received", date(2025, 5, 8), "Estimate received")],
                        "report_date": date(2025, 5, 14)}
    # without pause: 10 bd from 16 Apr = 2 May (E&W); with pause (15 bd) it is ~ 23 May -> MET only with pause
    plan[mon_hbl[5].ref] = {"visit_date": date(2025, 4, 15), "report_date": date(2025, 5, 2)}  # late (due 30 Apr)
    plan[thu_hbl[2].ref] = {"visit_date": date(2025, 5, 2)}       # visit still outstanding on 30 April (due 24th)
    plan[thu_ngm[4].ref] = {"visit_date": date(2025, 5, 6)}       # visit still outstanding on 30 April (due 25th)
    # NGM letter cases (s6): pauses with partial receipts, chasers, short pauses
    letter = []
    tue_ngm = [c for c in ng if c.at.date() in (date(2025, 4, 14), date(2025, 4, 15), date(2025, 4, 16))]
    specs = [
        # (visit, docs list, report)  -- rule NGM vs naive differ for several
        (date(2025, 4, 22), [("docs_requested", date(2025, 4, 24), "Requested proof of ownership"),
                             ("docs_received", date(2025, 4, 29), "partial: two of four receipts"),
                             ("docs_received", date(2025, 5, 9), "remaining receipts")], date(2025, 5, 27)),
        (date(2025, 4, 22), [("docs_requested", date(2025, 4, 23), "Requested plumber's report"),
                             ("docs_received", date(2025, 4, 24), "Plumber's report")], date(2025, 5, 14)),
        (date(2025, 4, 21), [("docs_requested", date(2025, 4, 22), "Requested estimates"),
                             ("docs_chased", date(2025, 4, 30), "Chased estimates"),
                             ("docs_received", date(2025, 5, 6), "Estimates received")], date(2025, 5, 23)),
        (date(2025, 4, 23), [("docs_requested", date(2025, 4, 25), "Requested photos"),
                             ("docs_received", date(2025, 5, 2), "Photos received")], date(2025, 5, 21)),
        (date(2025, 4, 22), [("docs_requested", date(2025, 4, 23), "Requested estimate"),
                             ("docs_received", date(2025, 4, 25), "Estimate received")], date(2025, 5, 15)),
        (date(2025, 4, 21), [("docs_requested", date(2025, 4, 22), "Requested repair invoice"),
                             ("docs_received", date(2025, 5, 1), "partial: invoice without breakdown"),
                             ("docs_received", date(2025, 5, 12), "itemised invoice")], date(2025, 5, 26)),
        (date(2025, 4, 24), [("docs_requested", date(2025, 4, 25), "Requested CCTV still"),
                             ("docs_received", date(2025, 5, 6), "CCTV still received")], date(2025, 5, 27)),
        (date(2025, 4, 22), [("docs_requested", date(2025, 4, 23), "Requested drainage survey"),
                             ("docs_chased", date(2025, 5, 2), "Chased survey"),
                             ("docs_received", date(2025, 5, 14), "Survey received")], date(2025, 6, 3)),
        (date(2025, 4, 23), [("docs_requested", date(2025, 4, 24), "Requested estimates"),
                             ("docs_received", date(2025, 4, 28), "Estimates received")], date(2025, 5, 19)),
        (date(2025, 4, 21), [("docs_requested", date(2025, 4, 23), "Requested photos"),
                             ("docs_received", date(2025, 5, 7), "partial: some photos"),
                             ("docs_received", date(2025, 5, 13), "remaining photos")], date(2025, 5, 30)),
    ]
    for c, (vd, docs, rd) in zip(tue_ngm[:10], specs):
        plan[c.ref] = {"visit_date": vd, "docs": docs, "report_date": rd, "contact": c.at + timedelta(hours=3)}
        letter.append(c)
    long_open = [x for x in ngm if x.ref not in plan][-3:] + [x for x in hbl if x.ref not in plan][-3:]
    for c in long_open:   # long files still open at the end of June (subsidence, fire): interim-fee territory
        plan[c.ref] = {"no_report": True}
    for c in rng.sample([x for x in hbl + ngm if x.ref not in plan], 40):
        plan[c.ref] = {"close": rng.randint(8, 40)}

    # s4: CWU XML instructions in May (20 files) + two unmapped codes
    days4 = [date(2025, 5, 6), date(2025, 5, 7), date(2025, 5, 8), date(2025, 5, 12), date(2025, 5, 13)]
    cwu = mk_cases("CWU", 20, days4, rng, 4471, ENGLAND_AREAS, times=(9, 17))
    rev = {"EOW": "CW-EOW", "STORM": "CW-STM", "FIRE": "CW-FIR", "THEFT": "CW-THF", "IMPACT": "CW-IMP",
           "SUBS": "CW-SUB", "AD": "CW-ACC", "FLOOD": "CW-FLD"}
    unmapped = {}
    for i, c in enumerate(cwu):
        code = rev[c.peril]
        if i == 4:
            code = "CW-LEAK"
            c.peril = "EOW"
        if i in (9, 15):
            code = {9: "CW-MAL", 15: "CW-HVE"}[i]
            unmapped[c.ref] = code
        w(f"instructions/CWU/{c.ref.replace('/', '-')}.xml", cwu_xml(c, rng, code, i % 3))
    w("clients/CWU/peril_map.yaml", "# CWU code -> our peril. TW: started from their onboarding pack, unmapped ones go "
      "to the gaps list\nclient: CWU\nmap:\n" + "".join(f"  {k}: {v}\n" for k, v in CWU_CODES.items()))
    cwu_mapped = [c for c in cwu if c.ref not in unmapped]

    # s9: HBL July instructions under the renegotiated contract
    days9 = [date(2025, 7, 1), date(2025, 7, 2), date(2025, 7, 3)]
    hbl7 = mk_cases("HBL", 24, days9, rng, 31207001, ENGLAND_AREAS)
    w("instructions/HBL/HBL_instructions_20250701-03.csv", hbl_csv(hbl7), crlf=True)
    w("incoming/HBL_contract_2025-07-01.yaml", contract_yaml("HBL", HBL_V2) + "fee_bands_uplift_percent: 6\n"
      "# renegotiated at the April panel review: first contact now 4 business hours, visit 2 business days\n")
    p9 = {}
    # contact 4 business hours (09:00-17:30): instructed 15:40 -> due next day 11:10
    late7 = [c for c in hbl7 if c.at.hour >= 15 and c.at.date() < date(2025, 7, 3)][:2]
    late7[1].at = late7[1].at.replace(hour=16, minute=50)
    # instructed ~15:xx, contacted next day 13:00: 4 business hours ran out late morning -> BREACHED (24h would be MET)
    p9[late7[0].ref] = {"contact": datetime.combine(late7[0].at.date() + timedelta(days=1), time(13, 0))}
    # instructed 16:50, contacted next day 11:30: 40 min + 3h20 -> due 12:20 -> MET (4 clock hours would breach)
    p9[late7[1].ref] = {"contact": datetime.combine(late7[1].at.date() + timedelta(days=1), time(11, 30))}
    early7 = [c for c in hbl7 if c.at.hour < 12][:1]
    p9[early7[0].ref] = {"contact": early7[0].at + timedelta(hours=5)}   # same day, 5 h -> BREACHED

    allc = hbl + ngm
    gen_events(allc, rng, plan, datetime(2025, 6, 30, 23, 59))
    plan4 = {}
    gen_events(cwu_mapped, rng, plan4, datetime(2025, 6, 30, 23, 59))
    gen_events(hbl7, rng, p9, datetime(2025, 7, 11, 23, 59))
    everyone = allc + cwu_mapped
    w("diary/events_2025-04.csv", events_csv(everyone, date(2025, 4, 1), date(2025, 4, 30)))
    w("diary/events_2025-05.csv", events_csv(everyone, date(2025, 5, 1), date(2025, 5, 31)))
    w("diary/events_2025-06.csv", events_csv(everyone, date(2025, 6, 1), date(2025, 6, 30)))
    w("diary/events_2025-07.csv", events_csv(hbl7, date(2025, 7, 1), date(2025, 7, 31)))

    # reserves (s3)
    forced = {}
    big = [c for c in allc if c.adj in ("PK", "LF", "AA", "JC", "MN", "OE", "GV")]
    over = [c for c in big if first(c, "visited") and first(c, "visited").month == 4][:3]
    forced[over[0].ref] = 18500.0      # above a 10k adjuster's authority -> pending
    forced[over[1].ref] = 42000.0      # pending, later approved by TW
    forced[over[2].ref] = 9800.0       # within authority
    recs4 = reserve_recs(allc, rng, 4, forced)
    recs5 = reserve_recs(allc + cwu_mapped, rng, 5, {})
    recs = recs4 + recs5
    rec_hdr = "case_ref,adjuster,recommended_gbp,reason,at\n"
    w("reserves/recommendations_2025-04.csv", rec_hdr + "".join(
        f"{r},{a},{amt:.2f},{why},{ts(at)}\n" for at, r, a, amt, why in recs4))
    w("reserves/recommendations_2025-05.csv", rec_hdr + "".join(
        f"{r},{a},{amt:.2f},{why},{ts(at)}\n" for at, r, a, amt, why in recs5))
    approvals = {over[1].ref: (datetime(2025, 4, 30, 16, 0), "TW")}
    pend_all = [(r, a, amt) for at, r, a, amt, _ in recs if amt > AUTH[a]]

    tr4 = time_rows(everyone, rng, date(2025, 4, 1), date(2025, 4, 30))
    tr5 = time_rows(everyone, rng, date(2025, 5, 1), date(2025, 5, 31))
    tr6 = time_rows(everyone, rng, date(2025, 6, 1), date(2025, 6, 30))
    w("timesheets/time_2025-04.csv", time_csv(tr4))
    w("timesheets/time_2025-05.csv", time_csv(tr5))
    w("timesheets/time_2025-06.csv", time_csv(tr6))
    times = tr4 + tr5 + tr6

    letter_text = ngm_letter(letter, plan)
    w("audit/NGM_sla_review_2025-06-12.txt", letter_text)
    w("notes/interim_fees.txt", INTERIM_NOTE)
    w("notes/insurer_emails_2025-06.txt", REJECT_NOTE)

    # ------------------------------------------------ truth
    t = {}
    allrefs = [c.ref for c in allc]
    t["s1"] = {"case_count": len(allc), "hbl": 58, "ngm": 40, "bad_ngm_line": bad_line, "bad_ngm_ref": bad_ngm.ref,
               "amended": {c.ref: si for c, si, _ in am},
               "leave_reassigned": sorted(c.ref for c in allc if AREAS[c.district] == "PK"),
               "leave_backup": "RB",
               "sample": {c.ref: {"client": c.client, "peril": c.peril, "district": c.district, "adjuster": c.adj,
                                  "sum_insured": c.si, "reserve": c.reserve0, "excess": c.excess}
                          for c in (hbl[0], hbl[7], ngm[0], ngm[9], ngm[22])},
               "refs": allrefs}
    now2 = datetime(2025, 4, 30, 17, 0)
    s2 = {}
    rows2 = {c.ref: sla_row(c, now2) for c in allc}
    s2["contact_breached"] = sorted(r for r, x in rows2.items() if x["contact"] == "BREACHED")
    s2["visit_breached"] = sorted(r for r, x in rows2.items() if x["visit"] == "BREACHED")
    s2["planted"] = {"hbl_contact_27h": hb[3].ref, "hbl_contact_22h": hb[10].ref,
                     "hbl_visit_24apr_met": thu_hbl[0].ref, "hbl_visit_25apr_breached": thu_hbl[1].ref,
                     "ngm_contact_22apr_breached": thu_ngm[0].ref, "ngm_contact_21apr_met": thu_ngm[1].ref,
                     "ngm_visit_28apr_breached": thu_ngm[3].ref, "hbl_report_late": mon_hbl[5].ref,
                     "hbl_visit_outstanding": thu_hbl[2].ref, "ngm_visit_outstanding": thu_ngm[4].ref,
                     "hbl_pause_case": p_case.ref}
    s2["rows"] = {r: rows2[r] for r in s2["planted"].values()}
    now2b = datetime(2025, 5, 16, 17, 0)
    s2["pause_case_status_0516"] = sla_row(p_case, now2b)["report"]
    s2["pause_case_status_no_pause"] = sla_row(p_case, now2b, rule="none")["report"]
    t["s2"] = s2
    # diary per adjuster: items overdue and not done at now (s2 TUI)
    od = {}
    for c in allc:
        r = sla_row(c, now2)
        for k, ev in (("contact", "contacted"), ("visit", "visited"), ("report", "reported")):
            done = first(c, ev)
            if r[k] == "BREACHED" and (done is None or done > now2):
                od.setdefault(c.adj, []).append(c.ref)
    t["s2"]["overdue_open"] = {a: sorted(v) for a, v in sorted(od.items())}
    # s3 reserves
    last4 = {}
    for at, r, a, amt, _ in recs4:
        last4[r] = (a, amt)
    s3 = {"pending_0430": sorted(r for r, (a, amt) in last4.items() if amt > AUTH[a] and r not in approvals),
          "over_pending": over[0].ref, "over_pending_amount": forced[over[0].ref],
          "over_pending_adjuster": next(c.adj for c in allc if c.ref == over[0].ref),
          "over_approved": over[1].ref, "over_approved_amount": forced[over[1].ref],
          "within": over[2].ref, "within_amount": forced[over[2].ref]}
    cases_by = {c.ref: c for c in everyone}
    s3["over_pending_effective"] = cases_by[over[0].ref].reserve0
    tc = rng.choice([c for c in allc if sum(1 for r in tr4 if r[1] == c.ref) >= 3])
    s3["time_case"] = tc.ref
    s3["time_case_hours_apr"] = round(sum(r[3] for r in tr4 if r[1] == tc.ref), 2)
    s3["time_case_miles_apr"] = sum(r[5] for r in tr4 if r[1] == tc.ref)
    s3["time_case_expenses_apr"] = round(sum(r[6] for r in tr4 if r[1] == tc.ref), 2)
    t["s3"] = s3
    t["s4"] = {"cwu_count": len(cwu), "unmapped": unmapped, "leak_case": cwu[4].ref, "leak_peril": "EOW",
               "cwu_refs": sorted(c.ref for c in cwu_mapped), "held": sorted(unmapped),
               "vulnerable_flag": sorted(c.ref for i, c in enumerate(cwu) if i % 3 == 2 and c.ref not in unmapped),
               "sample": {c.ref: {"peril": c.peril, "district": c.district, "adjuster": c.adj, "reserve": c.reserve0}
                          for c in cwu_mapped[:3]}}
    # s5 fees as of 31 May (fresh desk: all billable work to date; approvals as above)
    asof5 = datetime(2025, 5, 31, 23, 59)
    finals, interims, cw = {}, [], {}
    for c in allc:
        rep = first(c, "reported")
        if rep and rep <= asof5:
            fee, mil = fee_for(c, recs, approvals, times, rep)
            finals[c.ref] = {"fee_net": round(fee, 2), "disbursements": mil, "vat": round((fee + mil) * 0.2, 2)}
        elif (asof5.date() - c.at.date()).days >= 30:
            hrs = sum(r[3] for r in times if r[1] == c.ref and r[0] <= asof5.date())
            if hrs > 0:
                rate = 85 if c.client == "HBL" else 78
                interims.append((c.ref, round(hrs * rate, 2)))
    for c in cwu_mapped:
        st = cwu_stage_fees(c, asof5)
        if st:
            cw[c.ref] = {s: f for s, f in st}
    hbl_f = sorted([r for r in finals if r.startswith("HBL")])
    ngm_f = sorted([r for r in finals if r.startswith("NGM")])
    t["s5"] = {"asof": "2025-05-31", "finals_sample": {r: finals[r] for r in hbl_f[:4] + ngm_f[:4]},
               "final_refs": sorted(finals), "interim_refs": sorted(r for r, _ in interims),
               "interim_amounts": dict(interims), "cwu_stage_fees": cw}
    # NGM cap / minimum showcase
    capped = [r for r in ngm_f if finals[r]["fee_net"] < sum(x[3] for x in times if x[1] == r) * 78 - 0.01]
    t["s5"]["ngm_capped_or_min"] = capped[:3]
    # s6 letter cases under the letter's rule vs HBL unchanged
    now6 = datetime(2025, 6, 13, 17, 0)
    lt = {}
    for c in letter:
        due = due_report(c, "NGM")
        naive = due_report(c, "firstpartial")
        lt[c.ref] = {"report_due": due.date().isoformat(), "status": sla_row(c, now6)["report"],
                     "naive_due": naive.date().isoformat(),
                     "naive_status": sla_row(c, now6, rule="firstpartial")["report"]}
    t["s6"] = {"now": ts(now6), "letter": lt, "quoted_in_letter": [c.ref for c in letter[:3]],
               "differs_from_naive": sorted(r for r, x in lt.items() if x["status"] != x["naive_status"]),
               "hbl_pause_case": p_case.ref, "hbl_pause_case_report": sla_row(p_case, now6)["report"],
               "hbl_report_late": mon_hbl[5].ref}
    # s7 monthly report May 2025: per client open/closed rows, reserve movement, CWU fees
    t["s7"] = month_report(allc + cwu_mapped, recs, approvals, date(2025, 5, 1), date(2025, 5, 31))
    # s8: interim removed
    t["s8"] = {"asof": "2025-06-30", "manual_ok_client": "NGM", "manual_refused_clients": ["HBL", "CWU"],
               "ngm_open_case": next(c.ref for c in ngm if first(c, "reported") is None
                                     or first(c, "reported") > datetime(2025, 6, 30)),
               "hbl_open_case": next(c.ref for c in hbl if first(c, "reported") is None),
               "s5_interim_refs": t["s5"]["interim_refs"], "final_refs_0531": t["s5"]["final_refs"]}
    # s9 contract versions: July HBL cases under v2, April under v1
    now9 = datetime(2025, 7, 11, 17, 0)
    r9 = {c.ref: sla_row(c, now9) for c in hbl7}
    t["s9"] = {"now": ts(now9), "july_contact_breached": sorted(r for r, x in r9.items() if x["contact"] == "BREACHED"),
               "july_contact_met": sorted(r for r, x in r9.items() if x["contact"] == "MET"),
               "planted": {"breach_next_day_13h": late7[0].ref, "met_overnight": late7[1].ref,
                           "breach_same_day_5h": early7[0].ref},
               "v1_would_meet": sorted(r for r in r9 if status(first(next(c for c in hbl7 if c.ref == r), "contacted"),
                                                           due_contact(next(c for c in hbl7 if c.ref == r),
                                                                       CONTRACTS["HBL"]), now9) == "MET"
                                       and r9[r]["contact"] == "BREACHED"),
               "april_unchanged": s2["planted"]["hbl_contact_22h"],
               "diff_fields": ["effective_from", "sla.first_contact", "sla.site_visit", "fee_bands_uplift_percent"]}
    t["s10"] = {"history_cases": 60000, "history_events": 1000000, "years": list(range(2017, 2025)),
                "probe": HIST_PROBE, "per_year": HIST_PER_YEAR, "diary_max_ms": 300}
    TRUTH.update(t)
    w("adjusterdesk.json", json.dumps(TRUTH, indent=1, sort_keys=True, default=str) + "\n", base=T)
    # check-only: a damaged CSV and a truncated XML
    w("hbl_damaged.csv", "ClaimRef,PolicyNo,InstructedAt,Peril,LossDate,District,SumInsured,InitialReserve,Excess,"
      "Circumstances\nHBL-31299901,P12345678,2025-04-14 09:10,Escape of Water,01/04/2025,RV1,250000.00,5000.00,"
      "250.00,\"Leak\"\nHBL-31299902,P12345679,not a date,Storm,01/04/2025,RV2,abc,5000.00,250.00,\"Ridge tiles\n"
      "HBL-31299903,,2025-04-14 09:40,Volcano,01/04/2025,ZZ9,250000.00,5000.00,250.00,\"Unknown peril\"\n", base=C)
    w("cwu_truncated.xml", cwu_xml(cwu[0], rng, "CW-EOW", 0)[:420], base=C)
    if history:
        build_history()


INTERIM_NOTE = """Interim fees -- what the partners agreed on Monday (TW)

Cash flow on the long subsidence and fire files is the problem: we carry 60-90 days of adjuster time before the
report fee. Every 30 days the fee run should raise an interim fee note on every open case that has time on it:
hourly rate x hours to date (HBL hourly equivalent 85/h, NGM 78/h), net, plus VAT. CWU is billed by stage anyway.
The final fee note shows the full fee less the interims already billed.
"""
REJECT_NOTE = """From: accounts payable, Harbourline Insurance
Date: 2025-06-20
Re: unsolicited interim invoices
Your invoices raised 31/05 for claims still at investigation stage have been rejected. Clause 7.4 of the revised panel
terms (from 1 July 2025) allows one fee note per claim at report, plus closing fees. Please credit and re-submit.

From: supplier finance, Calder & Wye Underwriting
Date: 2025-06-23
Re: invoice batch 2025-05
Our fixed-fee schedule is billed at stage completion only. Interim invoices will not be paid and will be returned.

From: TW (to the team)
Date: 2025-06-24
Northgate still takes interim notes, but only when we ask for one on a specific claim with a reason (their terms
section 9). From July the fee run must stop raising them on its own.
"""


def ngm_letter(cases, plan):
    lines = ["NORTHGATE MUTUAL - CLAIMS SUPPLIER ASSURANCE", "Panel adjuster SLA review: LA004417",
             "Date: 12 June 2025", "",
             "We sampled ten claims instructed between 14 and 16 April 2025 and recalculated the report SLA. Your monthly",
             "return showed different report due dates for several of them. For the avoidance of doubt, our terms of",
             "business (section 6.3) apply as follows:", "",
             "  (a) the 'awaiting documents' pause begins on the next business day after the request is sent;",
             "  (b) the pause ends on the day the last outstanding document arrives; a partial receipt does not end it;",
             "  (c) a pause of fewer than two business days is disregarded;",
             "  (d) chasers do not restart or extend the pause;",
             "  (e) business days follow the Scottish bank holidays.", "",
             "Claims sampled:"]
    for i, c in enumerate(cases):
        if i < 3:
            due = due_report(c, "NGM")
            lines.append(f"  {c.ref}   our report due date {due:%d/%m/%Y}")
        else:
            lines.append(f"  {c.ref}")
    lines += ["", "Please recalculate the remaining claims on this basis and confirm your June return will follow it.",
              "", "Supplier assurance team"]
    return "\n".join(lines) + "\n"


def month_report(cases, recs, approvals, lo, hi):
    end = datetime.combine(hi, time(23, 59))
    start = datetime.combine(lo, time(0, 0))
    out = {}
    for client in ("HBL", "NGM", "CWU"):
        rows = {}
        for c in cases:
            if c.client != client or c.at > end:
                continue
            closed = first(c, "closed")
            if closed and closed < start:
                continue
            state = "closed" if closed and closed <= end else (
                "reported" if first(c, "reported") and first(c, "reported") <= end else
                "visited" if first(c, "visited") and first(c, "visited") <= end else
                "contacted" if first(c, "contacted") and first(c, "contacted") <= end else "new")
            r_end, _ = reserve_state(c, recs, approvals, end)
            r_start, _ = reserve_state(c, recs, approvals, start - timedelta(minutes=1))
            if c.at >= start:
                r_start = 0.0
            row = sla_row(c, end)
            rows[c.ref] = {"state": state, "reserve_end": r_end, "reserve_movement": round(r_end - r_start, 2),
                           "contact_sla": row["contact"], "visit_sla": row["visit"], "report_sla": row["report"],
                           "days_open": (min(hi, (closed or end).date()) - c.at.date()).days}
        if client == "CWU":
            for ref in rows:
                c = next(x for x in cases if x.ref == ref)
                rows[ref]["fees_net"] = float(sum(f for s, f in cwu_stage_fees(c, end)
                                                  if first(c, {"visit": "visited", "report": "reported",
                                                               "closing": "closed"}[s]) >= start))
        out[client] = {"row_count": len(rows), "rows": dict(sorted(rows.items())),
                       "refs": sorted(rows), "reserve_movement_total": round(sum(x["reserve_movement"]
                                                                                for x in rows.values()), 2)}
    return out


# ---------------------------------------------------------------- s10 history (not committed)
HIST_PROBE = {"ref": "HBL-19004417", "year": 2019, "client": "HBL", "events": 17, "adjuster": "RB"}
HIST_PER_YEAR = {}


def hist_plan():
    """deterministic per-year counts (also needed for truth without building the files)"""
    per = {}
    total, years = 60000, list(range(2017, 2025))
    weights = [0.09, 0.10, 0.11, 0.12, 0.14, 0.14, 0.15, 0.15]
    acc = 0
    for y, wt in zip(years, weights):
        n = int(total * wt)
        per[y] = n
        acc += n
    per[2024] += total - acc
    return per


HIST_PER_YEAR.update({str(k): v for k, v in hist_plan().items()})


def build_history():
    rng = random.Random(2017)
    out = S / "history"
    out.mkdir(parents=True, exist_ok=True)
    per = hist_plan()
    ncases = sum(per.values())
    counts = [16] * ncases
    for _ in range(1000000 - 16 * ncases):
        counts[rng.randrange(ncases)] += 1
    for _ in range(ncases // 2):          # spread: move events between random cases, keep >= 4
        a, b = rng.randrange(ncases), rng.randrange(ncases)
        k = rng.randint(0, 8)
        if counts[a] - k >= 4:
            counts[a] -= k
            counts[b] += k
    with open(out / "closed_cases_2017-2024.csv", "w", newline="") as fc, \
            open(out / "diary_events_2017-2024.csv", "w", newline="") as fe:
        fc.write("case_ref,client,instructed_at,peril,district,adjuster,sum_insured,final_reserve,closed_at\n")
        fe.write("case_ref,event,at,adjuster,note\n")
        n = 0
        for y in sorted(per):
            for i in range(per[y]):
                client = rng.choice(["HBL", "HBL", "NGM", "NGM", "OAK", "TRL", "MRS"])
                ref = f"{client}-{y % 100:02d}{n:06d}"
                adj = rng.choice([a[0] for a in ADJ])
                d = date(y, 1, 1) + timedelta(days=rng.randint(0, 360))
                at = datetime.combine(d, time(rng.randint(8, 17), rng.randint(0, 59)))
                ne = counts[n]
                if (y, i) == (2019, 4417):
                    ref, client, adj = HIST_PROBE["ref"], "HBL", "RB"
                    extra = ne - HIST_PROBE["events"]
                    ne = HIST_PROBE["events"]
                    counts[n + 1] += extra
                n += 1
                t0 = at
                for j in range(ne):
                    t0 += timedelta(hours=rng.randint(2, 70))
                    evn = ("contacted" if j == 0 else "visited" if j == 1 else "reported" if j == ne - 2
                           else "closed" if j == ne - 1 else rng.choice(["note", "docs_requested", "docs_received",
                                                                         "call", "note"]))
                    fe.write(f"{ref},{evn},{ts(t0)},{adj},\"\"\n")
                peril = rng.choice(PERILS)
                fc.write(f"{ref},{client},{ts(at)},{peril},{rng.choice(list(AREAS))},{adj},"
                         f"{rng.choice([200000, 300000, 450000])},{rng.randint(5, 600) * 100}.00,{ts(t0)}\n")


if __name__ == "__main__":
    build(history="--history" in sys.argv)
