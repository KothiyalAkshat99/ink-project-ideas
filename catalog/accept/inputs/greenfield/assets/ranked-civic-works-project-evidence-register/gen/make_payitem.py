#!/usr/bin/env python3
"""payitem assets: a fictional county resurfacing + culvert contract (CR-2026-114), the inspectors' daily work
reports (DWR CSV exports), old pay-estimate workbook exports, change orders, subcontractor approvals and the full
2026 tablet export (three contracts). Seeded, stdlib only, deterministic.

    python3 -I gen/make_payitem.py            # from assets/ranked-civic-works-project-evidence-register/

Writes samples/ (placed into the project), check_inputs/ (fed to the product by checks only) and truth/ (computed by
the reference section at the bottom, which re-reads the WRITTEN files, never the generator's internal numbers).
"""
import csv
import datetime as dt
import io
import json
import random
import shutil
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S, T, CI = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
SEED = 114
CONTRACT = "CR-2026-114"
PRIME = "Kessler & Raab Paving, Inc."
SUBS = {"TOL": "Tolan Excavating LLC", "LW": "Linewright Markings LLC", "RG": "Ridgeline Guardrail Co.",
        "GA": "Greenacre Seeding & Erosion"}
INSPECTORS = {"DO": "D. Okafor", "RS": "R. Szymanski", "JW": "J. Whitlock"}
CENT = D("0.01")

# code, description, unit, bid qty, unit price, section, crew(contractor key), inspector, window (month-day), final factor
ITEMS = [
    ("202E23000", "Pavement Removed, Asphalt", "SY", "4,860", "9.85", "Roadway", "P", "DO", ("04-06", "05-15"), 0.99),
    ("202E30010", "Guardrail Removed for Reuse or Disposal", "LF", "2,450", "3.40", "Guardrail", "RG", "JW", ("08-03", "08-21"), 0.755),
    ("202E35100", "Pipe Removed, 24\" and Under", "LF", "310", "22.00", "Drainage", "TOL", "RS", ("04-13", "05-08"), 1.0),
    ("203E10000", "Excavation", "CY", "6,820", "24.50", "Roadway", "TOL", "RS", ("04-06", "06-12"), 1.30),
    ("204E10000", "Subgrade Compaction", "SY", "21,540", "2.10", "Roadway", "TOL", "RS", ("04-20", "06-19"), 1.0),
    ("251E01000", "Partial Depth Pavement Repair (441)", "SY", "4,780", "48.50", "Roadway", "P", "DO", ("04-13", "05-29"), 1.04),
    ("254E01000", "Pavement Planing, Asphalt Concrete", "SY", "104,470", "2.35", "Roadway", "P", "DO", ("04-20", "06-26"), 0.995),
    ("301E46000", "Asphalt Concrete Base, PG64-22, (449)", "CY", "3,410", "165.00", "Roadway", "P", "DO", ("05-04", "06-26"), 1.01),
    ("304E20000", "Aggregate Base", "CY", "4,120", "58.00", "Roadway", "TOL", "RS", ("04-27", "06-19"), 0.98),
    ("407E10000", "Non-Tracking Tack Coat", "GAL", "14,800", "3.10", "Roadway", "P", "DO", ("04-27", "08-28"), 1.0),
    ("441E10000", "Asphalt Concrete Intermediate Course, Type 2, (448)", "TON", "10,060", "84.75", "Roadway", "P", "DO", ("04-27", "07-17"), 1.0),
    ("441E50300", "Asphalt Concrete Surface Course, Type 1, (448), PG64-22", "TON", "7,180", "92.40", "Roadway", "P", "DO", ("06-15", "08-28"), 1.0),
    ("605E11110", "6\" Shallow Pipe Underdrains", "LF", "8,240", "14.50", "Drainage", "TOL", "RS", ("05-11", "07-10"), 1.0),
    ("609E12000", "Curb, Type 6", "LF", "340", "38.00", "Roadway", "TOL", "RS", ("06-22", "07-02"), 1.0),
    ("608E52000", "Curb Ramp", "EA", "6", "2,850.00", "Roadway", "TOL", "RS", ("06-22", "07-10"), 1.0),
    ("611E04400", "18\" Conduit, Type B", "LF", "286", "96.00", "Drainage", "TOL", "RS", ("04-13", "05-22"), 1.0),
    ("611E05900", "24\" Conduit, Type B", "LF", "164", "128.00", "Drainage", "TOL", "RS", ("04-20", "05-22"), 1.0),
    ("611E17700", "Precast Reinforced Concrete Box Section, 10' x 6'", "LF", "72", "3,850.00", "Drainage", "TOL", "RS", ("06-01", "07-17"), 1.0),
    ("611E98150", "Catch Basin, No. 3A", "EA", "9", "3,450.00", "Drainage", "TOL", "RS", ("04-20", "05-29"), 1.0),
    ("611E99574", "Manhole Adjusted to Grade", "EA", "14", "780.00", "Drainage", "TOL", "RS", ("07-06", "07-31"), 1.0),
    ("601E32200", "Rock Channel Protection, Type C with Filter", "CY", "96", "92.00", "Drainage", "TOL", "RS", ("06-08", "07-17"), 1.41),
    ("602E20000", "Concrete Masonry (Headwalls)", "CY", "18", "1,150.00", "Drainage", "TOL", "RS", ("06-15", "07-17"), 1.0),
    ("503E11100", "Cofferdams and Excavation Bracing", "LS", "1", "18,500.00", "Drainage", "TOL", "RS", ("06-01", "07-17"), 1.0),
    ("606E15050", "Guardrail, Type MGS", "LF", "2,600", "31.50", "Guardrail", "RG", "JW", ("08-10", "09-18"), 0.75),
    ("606E26550", "Anchor Assembly, MGS Type E", "EA", "8", "1,980.00", "Guardrail", "RG", "JW", ("08-17", "09-18"), 1.0),
    ("606E26150", "Anchor Assembly, MGS Type T", "EA", "8", "2,640.00", "Guardrail", "RG", "JW", ("08-17", "09-18"), 1.0),
    ("617E10000", "Compacted Aggregate (Berm)", "CY", "2,640", "68.00", "Roadway", "P", "DO", ("07-20", "09-04"), 1.0),
    ("614E11000", "Maintaining Traffic", "LS", "1", "286,000.00", "Traffic Control", "P", "DO", ("04-06", "10-30"), 1.0),
    ("614E12460", "Work Zone Center Line, Class I, 642 Paint", "MILE", "7.42", "540.00", "Traffic Control", "LW", "JW", ("04-27", "07-31"), 1.0),
    ("642E00100", "Edge Line, 4\", Type 1", "MILE", "14.84", "1,180.00", "Pavement Marking", "LW", "JW", ("07-27", "09-11"), 1.0),
    ("642E00300", "Center Line, Type 1", "MILE", "7.42", "1,420.00", "Pavement Marking", "LW", "JW", ("07-27", "09-11"), 1.0),
    ("644E00500", "Stop Line", "LF", "180", "7.80", "Pavement Marking", "LW", "JW", ("09-08", "09-18"), 1.0),
    ("621E00100", "Raised Pavement Marker, Removed and Replaced", "EA", "412", "26.50", "Pavement Marking", "LW", "JW", ("09-14", "09-25"), 1.0),
    ("630E80100", "Sign, Flat Sheet", "SF", "148", "24.00", "Traffic Control", "LW", "JW", ("09-21", "10-02"), 1.0),
    ("659E00100", "Topsoil", "CY", "520", "42.00", "Roadside", "GA", "JW", ("09-14", "10-16"), 1.0),
    ("659E10000", "Seeding and Mulching", "SY", "9,800", "1.15", "Roadside", "GA", "JW", ("09-21", "10-23"), 1.0),
    ("659E20000", "Commercial Fertilizer", "TON", "1.4", "980.00", "Roadside", "GA", "JW", ("09-21", "10-23"), 1.0),
    ("832E30000", "Erosion Control", "EACH", "15,000", "1.00", "Roadside", "TOL", "RS", ("04-06", "10-23"), 0.86),
    ("690E21000", "Field Office, Type B", "MONTH", "7", "1,650.00", "Incidentals", "P", "DO", ("04-30", "10-30"), 1.0),
    ("623E10000", "Construction Layout Stakes", "LS", "1", "42,000.00", "Incidentals", "P", "DO", ("04-06", "09-25"), 1.0),
    ("624E10000", "Mobilization", "LS", "1", None, "Incidentals", "P", "DO", ("04-06", "04-06"), 1.0),
]
# added by change order CO-1 (not on the bid tab): installed after its approval
CO_ITEMS = [
    ("611E10320", "30\" Conduit, Type B", "LF", "64", "156.00", "Drainage", "TOL", "RS", ("06-08", "06-19"), 1.0),
]
DP = {"TON": 2, "GAL": 0, "SY": 0, "CY": 1, "LF": 0, "EA": 0, "MILE": 2, "SF": 0, "LS": 2, "EACH": 0, "MONTH": 0}
MOBILIZATION = D("268500.00")   # lump sum bid for mobilization
HOLIDAYS = {dt.date(2026, 5, 25), dt.date(2026, 7, 3), dt.date(2026, 9, 7)}


def q(x, unit):
    return D(x).quantize(D(1).scaleb(-DP[unit]), rounding=ROUND_HALF_UP)


def num(s):
    return D(str(s).replace(",", "").replace("$", "").strip())


def fmt_qty(x, unit, commas=True):
    unit = unit.upper()
    s = f"{x:,.{DP[unit]}f}" if commas else f"{x:.{DP[unit]}f}"
    return s


def money(x):
    return f"${x:,.2f}"


def workdays(a, b):
    d = a
    while d <= b:
        if d.weekday() < 5 and d not in HOLIDAYS:
            yield d
        d += dt.timedelta(days=1)


def mdy(d, pad=False):
    return f"{d.month:02d}/{d.day:02d}/{d.year}" if pad else f"{d.month}/{d.day}/{d.year}"


def wcsv(path, rows, crlf=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\r\n" if crlf else "\n").writerows(rows)
    path.write_bytes(buf.getvalue().encode("utf-8"))


# ----------------------------------------------------------------------------------------------------------------
# generation
# ----------------------------------------------------------------------------------------------------------------
def build_bid(rng):
    items = []
    for code, desc, unit, qty, price, sec, crew, insp, win, fac in ITEMS + CO_ITEMS:
        items.append(dict(code=code, desc=desc, unit=unit, qty=num(qty), price=None if price is None else num(price),
                          section=sec, crew=crew, insp=insp, win=win, fac=fac, co=(code, desc) in [(c[0], c[1]) for c in CO_ITEMS]))
    mob = [i for i in items if i["code"] == "624E10000"][0]
    mob["price"] = MOBILIZATION
    return items


def write_bidtab(items):
    rows = [["Proposal", f"{CONTRACT}", "Harmar County Engineer - CR 114 (Old State Road) Resurfacing and Culvert "
             "Replacement, SLM 0.00 to 7.42", "", "", "", ""],
            ["Bidder", PRIME, "", "", "", "", ""],
            ["Letting Date", "02/18/2026", "", "", "", "", ""],
            [],
            ["Line", "Item", "Description", "Unit", "Quantity", "Unit Price", "Extension"]]
    printed_total = D(0)
    typo = {}
    for n, it in enumerate([i for i in items if not i["co"]], 1):
        ext = (it["qty"] * it["price"]).quantize(CENT, ROUND_HALF_UP)
        pext = ext
        if it["code"] == "611E05900":          # bidder's transposition in the extension: unit price governs
            pext = D("20029.00")
            typo = dict(line=f"{n * 10:04d}", code=it["code"], printed=str(pext), correct=str(ext))
        printed_total += pext
        unit = "Ton" if it["code"] == "659E20000" else it["unit"]
        qs = fmt_qty(it["qty"], it["unit"]) if it["unit"] != "LS" else "1"
        rows.append([f"{n * 10:04d}", it["code"], it["desc"], unit, qs, money(it["price"]), money(pext)])
    rows.append([])
    rows.append(["", "", "TOTAL BID", "", "", "", money(printed_total)])
    wcsv(S / "s1" / "contract" / f"bidtab_{CONTRACT}.csv", rows)
    return typo, printed_total


def write_provisions():
    (S / "s1" / "contract").mkdir(parents=True, exist_ok=True)
    (S / "s1" / "contract" / "special_provisions_excerpt.txt").write_text("""\
HARMAR COUNTY ENGINEER - PROPOSAL CR-2026-114
CR 114 (Old State Road) Resurfacing and Culvert Replacement, SLM 0.00 to 7.42
Excerpt of the special provisions that bear on measurement and payment (typed by the RE's office)

SP-1 ESTIMATES. Partial payment estimates are prepared from the inspectors' daily work reports. Estimate No. 1
covers work performed 04/01/2026 to 04/15/2026, Estimate No. 2 covers 04/16/2026 to 04/30/2026, and from May on one
estimate covers each calendar month. Work is counted in the estimate period of the date it was performed, not the date
the report was filed.

SP-2 AMOUNTS. The amount for each pay item on an estimate is the quantity multiplied by the contract unit price,
rounded to the nearest cent (half a cent rounds up). Estimate totals are the sum of the rounded item amounts. Where
the extension shown on the bid differs from quantity x unit price, the unit price governs.

SP-3 RETAINAGE. Eight percent (8%) of the amount earned on each estimate is retained until the value of work
completed reaches fifty percent (50%) of the current contract amount. On the estimate during which work completed
passes fifty percent, retain eight percent only of the part earned below the fifty percent mark. No retainage is
deducted after that. All retainage held is released on the final estimate.

SP-4 AMOUNT DUE. Amount due on an estimate = value of work completed to date - retainage held to date - total of
all earlier payments as actually paid. Overpayments on an earlier estimate are recovered this way on the next one.

SP-5 SIGNIFICANT CHANGE. A pay item whose quantity to date exceeds 125 percent of its current contract quantity
(the bid quantity as revised by approved change orders) is a significant change; it must be reported to the County
Engineer before the estimate is paid.

SP-6 CHANGE ORDERS. A change order changes contract quantities or adds items from its approval date. Estimates
paid before that date are not revised. Pending change orders have no effect on any estimate.

SP-7 LUMP SUM ITEMS. Lump sum items are paid by the fraction of the item completed, as reported on the daily work
reports (for example 0.25 LS).

SP-8 SUBCONTRACTED WORK. Work on an item may only be paid to the prime or to a subcontractor approved for that item
(see the approved subcontractor list). Quantities are credited to the party whose crew performed the work.
""")


def gen_dwrs(rng, items, contract, insp_names, contractor_names, start, end, report_prefix, ticket_base):
    """Return a list of DWR dicts: no, date, inspector, contractor, weather, lines[(code, desc, loc, qty, unit, tickets)]."""
    by_key = {}
    rain = set()
    days = list(workdays(start, end))
    for d in days:
        if rng.random() < 0.06 or d in (dt.date(2026, 5, 6), dt.date(2026, 4, 14)):
            rain.add(d)
    ticket = [ticket_base]
    for it in items:
        a = dt.date(2026, int(it["win"][0][:2]), int(it["win"][0][3:]))
        b = dt.date(2026, int(it["win"][1][:2]), int(it["win"][1][3:]))
        wd = [d for d in workdays(a, b) if d not in rain] or [a]
        total = q(it["qty"] * D(str(it["fac"])), it["unit"])
        if it["unit"] in ("LS",):
            # paid in fractions at month ends
            months = sorted({(d.year, d.month) for d in wd})
            fr = [D(1) / len(months)] * len(months)
            parts = [q(f, "LS") for f in fr]
            parts[-1] = D(1) - sum(parts[:-1])
            picks = [max(d for d in wd if (d.year, d.month) == m) for m in months]
            for d, p in zip(picks, parts):
                by_key.setdefault((d, it["insp"], it["crew"]), []).append((it, p))
            continue
        if it["unit"] == "MONTH":
            months = sorted({(d.year, d.month) for d in wd})[: int(total)]
            for m in months:
                d = max(x for x in wd if (x.year, x.month) == m)
                by_key.setdefault((d, it["insp"], it["crew"]), []).append((it, D(1)))
            continue
        n = max(1, min(len(wd), int(rng.uniform(0.45, 0.8) * len(wd))))
        if it["unit"] == "EA":
            n = min(n, int(total)) or 1
        chosen = sorted(rng.sample(wd, n))
        w = [rng.uniform(0.6, 1.4) for _ in chosen]
        sw = sum(w)
        parts = [q(total * D(str(x / sw)), it["unit"]) for x in w]
        if it["unit"] == "EA":
            parts = [D(1)] * n
            parts[-1] = total - (n - 1)
        parts[-1] = total - sum(parts[:-1])
        for d, p in zip(chosen, parts):
            if p > 0:
                by_key.setdefault((d, it["insp"], it["crew"]), []).append((it, p))
    out = []
    no = 0
    for (d, ins, crew) in sorted(by_key, key=lambda k: (k[0], k[1], k[2])):
        no += 1
        lines = []
        for it, p in by_key[(d, ins, crew)]:
            sta = rng.randrange(0, 380) * 100 + 1000
            loc = f"STA {sta // 100}+{sta % 100:02d} to {(sta + rng.randrange(200, 1800)) // 100}+00 " + rng.choice(["LT", "RT", "CL", "LT/RT"])
            tk = ""
            if it["unit"] == "TON" and it["code"].startswith(("441", "301")):
                loads = max(1, int(p / D("21.5")))
                tk = f"T{ticket[0]}-T{ticket[0] + loads - 1}"
                ticket[0] += loads
            lines.append([it["code"], it["desc"], loc, p, it["unit"], tk])
        out.append(dict(no=f"{report_prefix}-{no:04d}", date=d, inspector=insp_names[ins], ins=ins,
                        contractor=contractor_names[crew], crew=crew, contract=contract,
                        weather=f"{rng.choice(['Clear', 'Cloudy', 'Partly cloudy', 'Overcast', 'Light wind'])}, {rng.randrange(48, 88)}F",
                        lines=lines))
    for d in sorted(rain):
        no += 1
        out.append(dict(no=f"{report_prefix}-{no:04d}", date=d, inspector=insp_names["DO"], ins="DO",
                        contractor=contractor_names["P"], crew="P", contract=contract,
                        weather=f"Rain, {rng.randrange(44, 70)}F", lines=[], remark="No work - rain"))
    out.sort(key=lambda r: (r["date"], r["no"]))
    # renumber in date order so report numbers rise with time
    for i, r in enumerate(out, 1):
        r["no"] = f"{report_prefix}-{i:04d}"
    return out


def dwr_rows(r, pad_dates=False):
    rows = [["Daily Work Report", "", "", "", "", ""],
            ["Contract", r["contract"], "", "", "", ""],
            ["Report No", r["no"], "", "", "", ""],
            ["Date", mdy(r["date"], pad_dates), "", "", "", ""],
            ["Inspector", r["inspector"], "", "", "", ""],
            ["Contractor", r["contractor"], "", "", "", ""],
            ["Weather", r["weather"], "", "", "", ""],
            ["Remarks", r.get("remark", ""), "", "", "", ""],
            ["", "", "", "", "", ""],
            ["Item", "Description", "Location", "Quantity", "Unit", "Tickets"]]
    for code, desc, loc, p, unit, tk in r["lines"]:
        rows.append([code, desc, loc, fmt_qty(p, unit), unit, tk])
    return rows


def dwr_name(r):
    return f"DWR_{r['no']}_{r['date'].isoformat()}_{r['ins']}.csv"


def main():
    rng = random.Random(SEED)
    for p in (S, T, CI):
        if p.exists():
            shutil.rmtree(p)
    items = build_bid(rng)
    typo, printed_total = write_bidtab(items)
    write_provisions()
    names = {"P": PRIME, **SUBS}
    season = gen_dwrs(rng, items, CONTRACT, INSPECTORS, names, dt.date(2026, 4, 6), dt.date(2026, 10, 30), "114",
                      88121)
    by_no = {r["no"]: r for r in season}

    # ---- planted cases (edit the season before writing) ------------------------------------------------------
    def first(pred):
        return next(r for r in season if pred(r))

    # s3: one paving crew worked Saturday 30 May (overtime); its report carries the Saturday date
    r_sat = [r for r in season if r["date"] == dt.date(2026, 5, 29) and r["ins"] == "DO" and r["lines"]][0]
    r_sat["date"] = dt.date(2026, 5, 30)
    r_sat["remark"] = "Saturday work - overtime approved by RE"
    season.sort(key=lambda r: (r["date"], r["no"]))
    for i, r in enumerate(season, 1):
        r["no"] = f"114-{i:04d}"
    # s2: a line written with unit "Ton" (tablet free text); thousands separators come from fmt_qty
    r_ton = first(lambda r: r["date"].month == 5 and any(l[0] == "441E10000" for l in r["lines"]))
    for l in r_ton["lines"]:
        if l[0] == "441E10000":
            l[4] = "Ton"
    # s2: the April double-entry in the old workbook concerns this report
    r_dbl = first(lambda r: r["date"] >= dt.date(2026, 4, 20) and r["date"] <= dt.date(2026, 4, 30)
                  and any(l[0] == "441E10000" for l in r["lines"]))
    # s6: June: tack coat overrun (> 125 % of 14,800 GAL) and a line on an item not in the contract
    june = [r for r in season if r["date"].month == 6 and r["crew"] == "P" and r["lines"]]
    extra_tack = D(0)
    r_unk = june[5]
    r_unk["lines"].append(["253E01000", "Pavement Repair", "STA 41+20 to 41+80 RT", D("64"), "SY", ""])
    # s7: July: the prime also reports edge line (a short section its own crew painted); Tolan reports an anchor
    july_p = [r for r in season if r["date"].month == 7 and r["crew"] == "P" and r["lines"]]
    r_prime_el = july_p[-1]
    r_prime_el["lines"].append(["642E00100", "Edge Line, 4\", Type 1", "STA 10+00 to 121+00 LT/RT", D("2.10"), "MILE", ""])
    lw_el = [r for r in season if r["crew"] == "LW" and any(l[0] == "642E00100" for l in r["lines"])]
    # take the prime's 2.10 mi off the sub's last edge-line report so the item still totals 14.84
    for l in lw_el[-1]["lines"]:
        if l[0] == "642E00100":
            l[3] = l[3] - D("2.10")
    tol_july = [r for r in season if r["date"].month == 7 and r["crew"] == "TOL" and r["lines"]]
    r_tol_anchor = tol_july[3]
    r_tol_anchor["lines"].append(["606E26550", "Anchor Assembly, MGS Type E", "STA 88+40 RT", D("1"), "EA", ""])
    # s8: August: two inspectors report the same surface-course truck tickets with different tons
    aug_sc = [r for r in season if r["date"].month == 8 and any(l[0] == "441E50300" for l in r["lines"])]
    r_conf_a = aug_sc[4]
    la = next(l for l in r_conf_a["lines"] if l[0] == "441E50300")
    conf_tons_b = q(la[3] * D("0.9655"), "TON")
    r_conf_b = dict(no=None, date=r_conf_a["date"], inspector=INSPECTORS["JW"], ins="JW", contractor=PRIME, crew="P",
                    contract=CONTRACT, weather=r_conf_a["weather"],
                    lines=[["441E50300", la[1], la[2], conf_tons_b, "TON", la[5]]],
                    remark="Covering for D. Okafor PM shift")
    season.append(r_conf_b)
    # a second, partial overlap: same date, 6 tickets in common
    r_conf_c = aug_sc[9]
    lc = next(l for l in r_conf_c["lines"] if l[0] == "441E50300")
    t0, t1 = [int(x[1:]) for x in lc[5].split("-")]
    sub_t = f"T{t1 - 5}-T{t1}"
    conf_tons_d = D("131.06")
    r_conf_d = dict(no=None, date=r_conf_c["date"], inspector=INSPECTORS["RS"], ins="RS", contractor=PRIME, crew="P",
                    contract=CONTRACT, weather=r_conf_c["weather"],
                    lines=[["441E50300", lc[1], lc[2], conf_tons_d, "TON", sub_t]], remark="Plant check, last loads")
    season.append(r_conf_d)
    season.sort(key=lambda r: (r["date"], r["no"] or "~"))
    for i, r in enumerate(season, 1):
        r["no"] = f"114-{i:04d}"

    # ---- write DWR folders by month (s2: Apr+May, s6: Jun, s7: Jul, s8: Aug) ---------------------------------------
    month_dir = {4: "s2", 5: "s2", 6: "s6", 7: "s7", 8: "s8"}
    for r in season:
        m = r["date"].month
        if m in month_dir:
            wcsv(S / month_dir[m] / "dwr" / f"2026-{m:02d}" / dwr_name(r), dwr_rows(r, pad_dates=(r["ins"] == "RS")))
    # s2 traps: the same DWR exported twice; a DWR of another contract filed in May; a no-work rain day exists
    shutil.copy(S / "s2" / "dwr" / "2026-04" / dwr_name(r_dbl), S / "s2" / "dwr" / "2026-04" / dwr_name(r_dbl).replace(".csv", " (1).csv"))
    other = dict(no="087-0231", date=dt.date(2026, 5, 13), inspector=INSPECTORS["RS"], ins="RS",
                 contractor="Tolan Excavating LLC", crew="TOL", contract="CR-2026-087", weather="Clear, 66F",
                 lines=[["611E04400", "18\" Conduit, Type B", "STA 3+10 to 3+62 RT", D("52"), "LF", ""]])
    wcsv(S / "s2" / "dwr" / "2026-05" / "DWR_087-0231_2026-05-13_RS.csv", dwr_rows(other, True))

    # ---- old workbook estimate exports (s3) ---------------------------------------------------------------------
    write_old_estimates(items, season, r_dbl)
    # ---- s5 change orders ---------------------------------------------------------------------------------------
    write_cos()
    # ---- s6 draft estimate #4 from the office assistant -----------------------------------------------------------
    write_draft4(items, season)
    # ---- s7 approved subcontractors ------------------------------------------------------------------------------
    write_subs()
    # ---- s9 the full tablet export: every 2026 DWR of the three contracts the inspectors cover ----------------------
    write_season_export(rng, items, season)
    # ---- check_inputs: a DWR with a broken quantity, an old estimate rebuild request -------------------------------
    bad = dict(season[40]); bad["lines"] = [list(l) for l in season[40]["lines"]] or [["203E10000", "Excavation", "STA 20+00", D("10"), "CY", ""]]
    rows = dwr_rows(bad)
    rows[-1][3] = "12..5"
    wcsv(CI / "dwr_bad_quantity" / dwr_name(bad), rows)
    # a CO log row adding an item that is not on the bid tab and has no unit price
    wcsv(CI / "co_missing_price" / "CO_log.csv",
         [["CO No.", "Status", "Approved", "Item", "Description", "Unit", "Qty Change", "Unit Price", "Reason"],
          ["CO-5", "Approved", "07/30/2026", "611E12000", "36\" Conduit, Type B", "LF", "22", "", "Typed without the price"]])
    # a June report the inspector filed late (after Estimate 4 was paid)
    late = dict(no="114-0336", date=dt.date(2026, 6, 29), inspector=INSPECTORS["RS"], ins="RS",
                contractor=SUBS["TOL"], crew="TOL", contract=CONTRACT, weather="Clear, 81F",
                remark="Filed late - tablet sync failed", lines=[["605E11110", "6\" Shallow Pipe Underdrains",
                "STA 301+00 to 305+40 RT", D("440"), "LF", ""]])
    wcsv(CI / "late_june" / dwr_name(late), dwr_rows(late, True))
    reference(items, typo, printed_total, r_dbl, r_unk, r_prime_el, r_tol_anchor, (r_conf_a, r_conf_b),
              (r_conf_c, r_conf_d), r_ton, extra_tack)


def write_old_estimates(items, season, r_dbl):
    """Estimate 1 and 2 as exported from the old Excel workbook (Estimate 2 counts r_dbl's intermediate course twice)."""
    periods = {1: (dt.date(2026, 4, 1), dt.date(2026, 4, 15)), 2: (dt.date(2026, 4, 16), dt.date(2026, 4, 30))}
    paid_prev = D(0)
    todate = {}
    earned_prev = D(0)
    for e in (1, 2):
        a, b = periods[e]
        qty = {}
        for r in season:
            if a <= r["date"] <= b:
                for l in r["lines"]:
                    qty[l[0]] = qty.get(l[0], D(0)) + l[3]
        if e == 2:
            dbl = next(l for l in r_dbl["lines"] if l[0] == "441E10000")
            qty["441E10000"] += dbl[3]
        rows = [["Estimate No.", str(e), "", "", "", "", "", ""],
                ["Contract", CONTRACT, "", "", "", "", "", ""],
                ["Period", f"{mdy(a, True)} - {mdy(b, True)}", "", "", "", "", "", ""],
                [],
                ["Item", "Description", "Unit", "Unit Price", "Qty This Est.", "Qty To Date", "Amount This Est.", "Amount To Date"]]
        earned = D(0)
        for it in items:
            if it["code"] not in qty and it["code"] not in todate:
                continue
            tq = qty.get(it["code"], D(0))
            todate[it["code"]] = todate.get(it["code"], D(0)) + tq
            amt = (tq * it["price"]).quantize(CENT, ROUND_HALF_UP)
            amt_td = (todate[it["code"]] * it["price"]).quantize(CENT, ROUND_HALF_UP)
            earned += amt
            rows.append([it["code"], it["desc"], it["unit"], money(it["price"]), fmt_qty(tq, it["unit"]),
                         fmt_qty(todate[it["code"]], it["unit"]), money(amt), money(amt_td)])
        earned_td = earned_prev + earned
        ret = (earned * D("0.08")).quantize(CENT, ROUND_HALF_UP)
        net = earned - ret
        rows += [[], ["", "Value of Work This Estimate", "", "", "", "", money(earned), ""],
                 ["", "Value of Work To Date", "", "", "", "", money(earned_td), ""],
                 ["", "Less Retainage (8%)", "", "", "", "", money(ret), ""],
                 ["", "Net Payment", "", "", "", "", money(net), ""],
                 ["", "Paid", f"{mdy(b + dt.timedelta(days=12), True)}", "", "", "", "", ""]]
        wcsv(S / "s3" / "estimates" / f"Estimate_{e:02d}_workbook_export.csv", rows)
        earned_prev = earned_td


def write_cos():
    rows = [["CO No.", "Status", "Approved", "Item", "Description", "Unit", "Qty Change", "Unit Price", "Reason"],
            ["CO-1", "Approved", "06/03/2026", "611E10320", "30\" Conduit, Type B", "LF", "64", "$156.00",
             "Existing 24\" culvert at STA 52+10 found collapsed during excavation; replaced with 30\""],
            ["CO-1", "Approved", "06/03/2026", "601E32200", "Rock Channel Protection, Type C with Filter", "CY", "40", "",
             "Outlet scour at STA 52+10"],
            ["CO-2", "Approved", "06/10/2026", "606E15050", "Guardrail, Type MGS", "LF", "-650", "",
             "Guardrail run at STA 96+00 to 102+50 deleted; slope flattened instead"],
            ["CO-2", "Approved", "06/10/2026", "202E30010", "Guardrail Removed for Reuse or Disposal", "LF", "-600", "",
             "As above"],
            ["CO-3", "Pending", "", "254E01000", "Pavement Planing, Asphalt Concrete", "SY", "4,200", "",
             "Extend planing into the Church St intersection (requested by township, not yet approved)"],
            ["CO-4", "Approved", "07/22/2026", "690E21000", "Field Office, Type B", "MONTH", "1", "",
             "Time extension for culvert work, one more month of field office"]]
    wcsv(S / "s5" / "change_orders" / "CO_log.csv", rows)
    (S / "s5" / "change_orders" / "README.txt").write_text(
        "CO_log.csv is typed from the signed change order PDFs (the PDFs stay on the county share).\n"
        "One row per item changed. Qty Change is added to the contract quantity. Unit Price is only filled for new items.\n")


def write_draft4(items, season):
    a, b = dt.date(2026, 6, 1), dt.date(2026, 6, 30)
    qty = {}
    for r in season:
        if a <= r["date"] <= b:
            for l in r["lines"]:
                qty[l[0]] = qty.get(l[0], D(0)) + l[3]
    qty.pop("253E01000", None)
    qty["659E10000"] = D("1200")          # typed in by hand: no DWR behind it
    qty["441E50300"] = qty["441E50300"] + D("62.00")   # rounded up by hand from the plant's report
    rows = [["DRAFT Estimate No. 4 (June 2026) - prepared by office, not yet checked"],
            ["Item", "Qty This Est.", "Note"]]
    for it in items:
        if it["code"] in qty:
            note = "per phone call w/ G. Raab" if it["code"] == "659E10000" else ""
            if it["code"] == "441E50300":
                note = "plant summary"
            rows.append([it["code"], fmt_qty(qty[it["code"]], it["unit"]), note])
    wcsv(S / "s6" / "estimates" / "Draft_Estimate_04_June.csv", rows)


def write_subs():
    rows = [["Subcontractor", "Approved Items", "Approval Date", "DBE"],
            ["Tolan Excavating LLC", "202E35100;203E10000;204E10000;304E20000;605E11110;608E52000;609E12000;611*;601E32200;602E20000;503E11100;832E30000", "03/20/2026", "No"],
            ["Linewright Markings LLC", "614E12460;642*;644*;621E00100;630E80100", "03/20/2026", "Yes"],
            ["Ridgeline Guardrail Co.", "202E30010;606*", "04/02/2026", "No"],
            ["Greenacre Seeding & Erosion", "659*", "04/02/2026", "Yes"]]
    wcsv(S / "s7" / "contract" / "approved_subcontractors.csv", rows)


def write_season_export(rng, items, season):
    out = S / "s9" / "dwr_export_2026"
    for r in season:
        wcsv(out / dwr_name(r), dwr_rows(r, pad_dates=(r["ins"] == "RS")))
    # two more contracts the same inspectors cover (fictional items reuse the item list's shape)
    others = []
    for cn, pref, base, scale in (("CR-2026-087", "087", 51000, 0.45), ("CR-2026-131", "131", 73000, 0.35),
                                  ("CR-2026-152", "152", 64000, 0.6), ("CR-2026-166", "166", 30500, 0.5),
                                  ("CR-2026-175", "175", 41200, 0.4)):
        r2 = random.Random(SEED + int(pref))
        its = []
        for it in items:
            if r2.random() < 0.8 and it["unit"] not in ("LS", "MONTH") and not it["co"]:
                j = dict(it)
                j["qty"] = q(it["qty"] * D(str(scale)), it["unit"]) or D(1)
                its.append(j)
        rs = gen_dwrs(r2, its, cn, INSPECTORS, {"P": "Hollis Brothers Construction", "TOL": "Tolan Excavating LLC",
                      "LW": "Linewright Markings LLC", "RG": "Ridgeline Guardrail Co.", "GA": "Greenacre Seeding & Erosion"},
                      dt.date(2026, 4, 6), dt.date(2026, 10, 30), pref, base)
        others += rs
    need = 2000 - len(season)
    # keep the export at 2,000 files: daily reports of the other two contracts, earliest first
    others.sort(key=lambda r: (r["date"], r["contract"], r["no"]))
    for r in others[:need]:
        wcsv(out / dwr_name(r), dwr_rows(r, pad_dates=(r["ins"] == "RS")))


# ----------------------------------------------------------------------------------------------------------------
# reference: re-reads the written files and computes the truth
# ----------------------------------------------------------------------------------------------------------------
def read_csv(p):
    return list(csv.reader(io.StringIO(p.read_bytes().decode("utf-8"))))


def read_bid(p):
    rows = read_csv(p)
    i = next(k for k, r in enumerate(rows) if r and r[0] == "Line")
    items = {}
    order = []
    printed_total = None
    for r in rows[i + 1:]:
        if not r or not any(r):
            continue
        if r[2] == "TOTAL BID":
            printed_total = num(r[6])
            continue
        unit = r[3].upper()
        items[r[1]] = dict(code=r[1], line=r[0], desc=r[2], unit=unit, qty=num(r[4]), price=num(r[5]),
                           printed=num(r[6]))
        order.append(r[1])
    return items, order, printed_total


def read_dwr(p):
    rows = read_csv(p)
    h = {r[0]: r[1] for r in rows[:9] if r and len(r) > 1}
    m, d, y = [int(x) for x in h["Date"].split("/")]
    lines = []
    hdr = next(k for k, r in enumerate(rows) if r and r[0] == "Item")
    for r in rows[hdr + 1:]:
        if r and r[0]:
            lines.append(dict(code=r[0], loc=r[2], qty=num(r[3]), unit=r[4].upper(), tickets=r[5]))
    return dict(file=p.name, contract=h["Contract"], no=h["Report No"], date=dt.date(y, m, d),
                inspector=h["Inspector"], contractor=h["Contractor"], remark=h.get("Remarks", ""), lines=lines)


def load_dwrs(folders):
    seen, dups, wrong, reps = {}, [], [], []
    for f in folders:
        for p in sorted(f.glob("*.csv")):
            r = read_dwr(p)
            if r["contract"] != CONTRACT:
                wrong.append(dict(file=p.name, contract=r["contract"]))
                continue
            if r["no"] in seen:
                dups.append(dict(file=p.name, report=r["no"], first=seen[r["no"]]))
                continue
            seen[r["no"]] = p.name
            reps.append(r)
    return reps, dups, wrong


def amt(qty, price):
    return (qty * price).quantize(CENT, ROUND_HALF_UP)


def tickets(s):
    out = set()
    for part in filter(None, s.replace(";", ",").split(",")):
        if "-" in part:
            a, b = part.split("-")
            out |= {f"T{x}" for x in range(int(a.strip()[1:]), int(b.strip()[1:]) + 1)}
        else:
            out.add(part.strip())
    return out


def reference(gitems, typo, printed_total_gen, r_dbl, r_unk, r_prime_el, r_tol_anchor, conf1, conf2, r_ton, extra_tack):
    T.mkdir(parents=True, exist_ok=True)
    bid, order, printed_total = read_bid(S / "s1" / "contract" / f"bidtab_{CONTRACT}.csv")
    total = sum(amt(i["qty"], i["price"]) for i in bid.values())
    mism = [dict(line=i["line"], item=c, printed=str(i["printed"]), computed=str(amt(i["qty"], i["price"])))
            for c, i in bid.items() if i["printed"] != amt(i["qty"], i["price"])]
    sections = {}
    for g in [g for g in gitems if not g["co"]]:
        sections[g["section"]] = sections.get(g["section"], D(0)) + amt(bid[g["code"]]["qty"], bid[g["code"]]["price"])
    s1 = dict(items=len(bid), total=str(total), printed_total=str(printed_total), difference=str(printed_total - total),
              extension_mismatches=mism, sections={k: str(v) for k, v in sections.items()},
              lump_sum=[c for c, i in bid.items() if i["unit"] == "LS"],
              largest_item=max(bid, key=lambda c: amt(bid[c]["qty"], bid[c]["price"])),
              mobilization=str(bid["624E10000"]["price"]))
    wcsv(T / "s1_bid_items.csv", [["item", "unit", "quantity", "unit_price", "extension"]] +
         [[c, bid[c]["unit"], str(bid[c]["qty"]), str(bid[c]["price"]), str(amt(bid[c]["qty"], bid[c]["price"]))] for c in order], crlf=False)

    # s2
    reps, dups, wrong = load_dwrs([S / "s2" / "dwr" / "2026-04", S / "s2" / "dwr" / "2026-05"])
    inst = {}
    for r in reps:
        for l in r["lines"]:
            inst[l["code"]] = inst.get(l["code"], D(0)) + l["qty"]
    nowork = sorted(r["date"].isoformat() for r in reps if not r["lines"])
    s2 = dict(reports=len(reps), files=len(list((S / "s2" / "dwr" / "2026-04").glob("*.csv"))) + len(list((S / "s2" / "dwr" / "2026-05").glob("*.csv"))),
              duplicates=dups, wrong_contract=wrong, no_work_days=nowork,
              installed={c: str(v) for c, v in sorted(inst.items())},
              ton_unit_report=r_ton["no"],
              pct_of_bid={c: str((v / bid[c]["qty"] * 100).quantize(D("0.1"), ROUND_HALF_UP)) for c, v in sorted(inst.items())})
    wcsv(T / "s2_installed_to_date.csv", [["item", "unit", "installed"]] +
         [[c, bid[c]["unit"], str(v)] for c, v in sorted(inst.items())], crlf=False)

    # s3: estimates 1-3 rebuilt from DWRs, compared with the workbook
    periods = {1: (dt.date(2026, 4, 1), dt.date(2026, 4, 15)), 2: (dt.date(2026, 4, 16), dt.date(2026, 4, 30)),
               3: (dt.date(2026, 5, 1), dt.date(2026, 5, 31)), 4: (dt.date(2026, 6, 1), dt.date(2026, 6, 30)),
               5: (dt.date(2026, 7, 1), dt.date(2026, 7, 31)), 6: (dt.date(2026, 8, 1), dt.date(2026, 8, 31)),
               7: (dt.date(2026, 9, 1), dt.date(2026, 9, 30)), 8: (dt.date(2026, 10, 1), dt.date(2026, 10, 31))}
    paid = {}
    for e in (1, 2):
        rows = read_csv(S / "s3" / "estimates" / f"Estimate_{e:02d}_workbook_export.csv")
        paid[e] = num(next(r for r in rows if len(r) > 1 and r[1] == "Net Payment")[6])
        wb = {r[0]: num(r[4]) for r in rows if r and len(r) > 4 and r[0][:3].isdigit()}
        paid[f"wb{e}"] = wb

    def est(e, reps_all, contract_qty, price, decisions=None):
        a, b = periods[e]
        this, td = {}, {}
        for r in reps_all:
            for l in r["lines"]:
                if l["code"] not in price:
                    continue
                if r["date"] <= b:
                    td[l["code"]] = td.get(l["code"], D(0)) + l["qty"]
                    if r["date"] >= a:
                        this[l["code"]] = this.get(l["code"], D(0)) + l["qty"]
        return this, td

    full_reps, _, _ = load_dwrs([S / "s9" / "dwr_export_2026"])
    est_out = {}
    ret_held = D(0)
    paid_sum = D(0)
    prev_td_value = D(0)
    contract_amount = total
    price = {c: i["price"] for c, i in bid.items()}
    for e in (1, 2, 3):
        this, td = est(e, full_reps, None, price)
        value_this = sum(amt(v, price[c]) for c, v in this.items())
        value_td = sum(amt(v, price[c]) for c, v in td.items())
        half = contract_amount / 2
        if value_td <= half:
            ret = (value_this * D("0.08")).quantize(CENT, ROUND_HALF_UP)
        elif prev_td_value < half:
            ret = ((half - prev_td_value) * D("0.08")).quantize(CENT, ROUND_HALF_UP)
        else:
            ret = D(0)
        ret_held += ret
        prev_paid = sum(paid[k] for k in (1, 2) if k < e)
        due = value_td - ret_held - prev_paid
        est_out[e] = dict(period=[periods[e][0].isoformat(), periods[e][1].isoformat()],
                          value_this=str(value_this), value_to_date=str(value_td), retainage_this=str(ret),
                          retainage_to_date=str(ret_held), paid_previously=str(prev_paid), amount_due=str(due),
                          pct_complete=str((value_td / contract_amount * 100).quantize(D("0.01"), ROUND_HALF_UP)),
                          qty_this={c: str(v) for c, v in sorted(this.items())},
                          qty_to_date={c: str(v) for c, v in sorted(td.items())})
        prev_td_value = value_td
    wb2 = paid["wb2"]
    disc = []
    for c, v in wb2.items():
        mine = D(est_out[2]["qty_this"].get(c, "0"))
        if v != mine:
            disc.append(dict(item=c, workbook=str(v), from_reports=str(mine), difference=str(v - mine)))
    sat = [r["no"] for r in full_reps if r["date"] == dt.date(2026, 5, 30)]
    s3 = dict(saturday_reports=sat, estimates=est_out, workbook_paid={str(k): str(paid[k]) for k in (1, 2)}, estimate2_discrepancies=disc,
              double_counted_report=r_dbl["no"])
    wcsv(T / "s3_estimate3_lines.csv", [["item", "qty_this", "qty_to_date", "amount_this", "amount_to_date"]] +
         [[c, est_out[3]["qty_this"].get(c, "0"), v, str(amt(D(est_out[3]["qty_this"].get(c, "0")), price[c])),
           str(amt(D(v), price[c]))] for c, v in sorted(est_out[3]["qty_to_date"].items())], crlf=False)

    # s5: change orders
    cos = read_csv(S / "s5" / "change_orders" / "CO_log.csv")[1:]
    cq = {c: i["qty"] for c, i in bid.items()}
    cprice = dict(price)
    hist = [dict(after="bid", amount=str(total))]
    approved = {}
    for r in cos:
        if r[1] != "Approved":
            continue
        approved.setdefault(r[0], (r[2], []))[1].append(r)
    camount = total
    for co, (date, rs) in sorted(approved.items(), key=lambda kv: dt.datetime.strptime(kv[1][0], "%m/%d/%Y")):
        for r in rs:
            code, dq = r[3], num(r[6])
            if code not in cq:
                cq[code] = D(0)
                cprice[code] = num(r[7])
            before = amt(cq[code], cprice[code])
            cq[code] += dq
            camount += amt(cq[code], cprice[code]) - before
        hist.append(dict(after=co, approved=date, amount=str(camount)))
    s5 = dict(contract_amount_history=hist, current_amount=str(camount), pending=["CO-3"],
              current_qty={c: str(v) for c, v in sorted(cq.items()) if c not in bid or v != bid[c]["qty"]},
              new_items=[c for c in cq if c not in bid], amount_after_co2=hist[2]["amount"])

    # s6: June estimate #4 checks against the draft
    def contract_state(asof):
        q2 = {c: i["qty"] for c, i in bid.items()}
        p2 = dict(price)
        for co, (date, rs) in approved.items():
            if dt.datetime.strptime(date, "%m/%d/%Y").date() <= asof:
                for r in rs:
                    if r[3] not in q2:
                        q2[r[3]] = D(0); p2[r[3]] = num(r[7])
                    q2[r[3]] += num(r[6])
        return q2, p2
    q4, p4 = contract_state(periods[4][1])
    this4, td4 = est(4, full_reps, None, p4)
    draft = {r[0]: num(r[1]) for r in read_csv(S / "s6" / "estimates" / "Draft_Estimate_04_June.csv")[2:] if r and r[0]}
    no_ev = sorted(c for c in draft if c not in this4)
    differs = sorted(c for c in draft if c in this4 and draft[c] != this4[c])
    over125 = sorted(c for c, v in td4.items() if c in q4 and v > q4[c] * D("1.25"))
    unknown = sorted({(r["no"], l["code"]) for r in full_reps for l in r["lines"] if l["code"] not in p4
                      and r["date"] <= periods[4][1]})
    # retainage across estimates 1..8 with CO amounts per estimate date
    ret_rows = []
    ret_held = D(0); prev_td = D(0); paid_total = paid[1] + paid[2]
    est_paid = {1: paid[1], 2: paid[2]}
    for e in range(1, 9):
        qq, pp = contract_state(periods[e][1])
        camt = sum(amt(qq[c], pp[c]) for c in qq)
        this, td = est(e, full_reps, None, pp)
        if e >= 6:
            # resolution of the August ticket conflicts: the reference keeps the first inspector's report (s8 rule)
            pass
        ret_rows.append((e, camt, this, td))
    s6 = dict(no_evidence=no_ev, draft_differs=differs, draft_differs_detail={c: dict(draft=str(draft[c]),
              reports=str(this4[c])) for c in differs}, over_125=over125,
              over_125_detail={c: dict(to_date=str(td4[c]), contract_qty=str(q4[c]),
                                       pct=str((td4[c] / q4[c] * 100).quantize(D("0.1"), ROUND_HALF_UP))) for c in over125},
              unknown_items=[dict(report=a, item=b) for a, b in unknown], extra_tack=str(extra_tack),
              unknown_report=r_unk["no"])

    # s7: per-contractor credit + unapproved work
    subs = {r[0]: r[1].split(";") for r in read_csv(S / "s7" / "contract" / "approved_subcontractors.csv")[1:]}

    def approved_for(ctr, code):
        if ctr == PRIME:
            return True
        pats = subs.get(ctr, [])
        return any(code == p or (p.endswith("*") and code.startswith(p[:-1])) for p in pats)
    jul = [r for r in full_reps if r["date"] <= periods[5][1]]
    per = {}
    unappr = []
    for r in jul:
        for l in r["lines"]:
            per.setdefault(l["code"], {}).setdefault(r["contractor"], D(0))
            per[l["code"]][r["contractor"]] += l["qty"]
            if not approved_for(r["contractor"], l["code"]):
                unappr.append(dict(report=r["no"], date=r["date"].isoformat(), contractor=r["contractor"], item=l["code"],
                                   qty=str(l["qty"])))
    lw_july = {}
    for r in full_reps:
        if r["contractor"] == SUBS["LW"] and r["date"].month == 7:
            for l in r["lines"]:
                lw_july[l["code"]] = lw_july.get(l["code"], D(0)) + l["qty"]
    s7 = dict(linewright_july={c: str(v) for c, v in sorted(lw_july.items())},
              linewright_july_amount=str(sum(amt(v, price[c]) for c, v in lw_july.items())),
              edge_line_by_contractor={k: str(v) for k, v in per.get("642E00100", {}).items()},
              unapproved=unappr, prime_edge_line_report=r_prime_el["no"], tolan_anchor_report=r_tol_anchor["no"])

    # s8: ticket conflicts in August
    aug = [r for r in full_reps if r["date"].month == 8]
    by_t = {}
    for r in aug:
        for l in r["lines"]:
            for t in tickets(l["tickets"]):
                by_t.setdefault(t, []).append((r["no"], l["code"], str(l["qty"])))
    conflicts = {}
    for t, uses in by_t.items():
        if len(uses) > 1:
            key = tuple(sorted(u[0] for u in uses))
            conflicts.setdefault(key, []).append(t)
    conf_list = [dict(reports=list(k), tickets=len(v), first=min(v, key=lambda x: int(x[1:])),
                      last=max(v, key=lambda x: int(x[1:]))) for k, v in sorted(conflicts.items())]
    # resolution used by the specs: for each conflict keep the report of the inspector who was on the paver (D. Okafor)
    keep_drop = []
    for k in conflicts:
        rs = [next(r for r in aug if r["no"] == n) for n in k]
        keep = next(r for r in rs if r["inspector"] == INSPECTORS["DO"])
        drop = [r for r in rs if r is not keep]
        keep_drop.append(dict(keep=keep["no"], drop=[r["no"] for r in drop]))
    dropped = {n for kd in keep_drop for n in kd["drop"]}
    sc_aug_all = sum(l["qty"] for r in aug for l in r["lines"] if l["code"] == "441E50300")
    sc_aug_res = sum(l["qty"] for r in aug if r["no"] not in dropped for l in r["lines"] if l["code"] == "441E50300")
    sc_td_res = sum(l["qty"] for r in full_reps if r["no"] not in dropped and r["date"] <= periods[6][1]
                    for l in r["lines"] if l["code"] == "441E50300")
    s8 = dict(conflicts=conf_list, resolution=keep_drop, surface_aug_unresolved=str(sc_aug_all),
              surface_aug_resolved=str(sc_aug_res), surface_to_date_resolved=str(sc_td_res))

    # s9: the export folder
    allfiles = sorted((S / "s9" / "dwr_export_2026").glob("*.csv"))
    by_contract = {}
    for p in allfiles:
        r = read_dwr(p)
        by_contract[r["contract"]] = by_contract.get(r["contract"], 0) + 1
    season_inst = {}
    for r in full_reps:
        if r["no"] in dropped:
            continue
        for l in r["lines"]:
            season_inst[l["code"]] = season_inst.get(l["code"], D(0)) + l["qty"]
    s9 = dict(files=len(allfiles), by_contract=by_contract, this_contract_reports=len(full_reps),
              installed_season={c: str(v) for c, v in sorted(season_inst.items())})
    wcsv(T / "s9_installed_season.csv", [["item", "installed"]] + [[c, str(v)] for c, v in sorted(season_inst.items())], crlf=False)

    # s10: final estimate 8 (all conflicts resolved as above), retainage released
    ret_held = D(0); prev_td = D(0); paid_prev = paid[1] + paid[2]
    finals = {}
    for e in range(1, 9):
        qq, pp = contract_state(periods[e][1])
        camt = sum(amt(qq[c], pp[c]) for c in qq)
        a, b = periods[e]
        td = {}
        for r in full_reps:
            if r["no"] in dropped or r["date"] > b:
                continue
            for l in r["lines"]:
                if l["code"] in pp:
                    td[l["code"]] = td.get(l["code"], D(0)) + l["qty"]
        vtd = sum(amt(v, pp[c]) for c, v in td.items())
        vthis = vtd - prev_td
        half = camt / 2
        if vtd <= half:
            ret = (vthis * D("0.08")).quantize(CENT, ROUND_HALF_UP)
        elif prev_td < half:
            ret = ((half - prev_td) * D("0.08")).quantize(CENT, ROUND_HALF_UP)
        else:
            ret = D(0)
        ret_held += ret
        finals[e] = dict(contract_amount=str(camt), value_to_date=str(vtd), retainage_this=str(ret),
                         retainage_held=str(ret_held), pct=str((vtd / camt * 100).quantize(D("0.01"), ROUND_HALF_UP)))
        prev_td = vtd
        final_td = td
    s10 = dict(final_amount_due=str(D(finals[8]["value_to_date"]) - D(finals[7]["value_to_date"])
                                    + D(finals[7]["retainage_held"])), estimates=finals, retainage_released=finals[8]["retainage_held"],
               final_value=finals[8]["value_to_date"], final_contract_amount=finals[8]["contract_amount"],
               paid_items=len(final_td),
               final_qty={c: str(v) for c, v in sorted(final_td.items())},
               evidence_reports_per_item={c: sum(1 for r in full_reps if r["no"] not in dropped and
                                                 any(l["code"] == c for l in r["lines"])) for c in sorted(final_td)})
    # estimate 4 in s6 (crossing 50 %?) from the same ladder, so s6 checks retainage too
    s6["estimate4"] = finals[4]
    s6["estimate4_paid_previously"] = str(paid[1] + paid[2] + D(est_out[3]["amount_due"]))
    s6["estimate4_amount_due"] = str(D(finals[4]["value_to_date"]) - D(finals[4]["retainage_held"])
                                     - D(s6["estimate4_paid_previously"]))
    s6["estimate4_value_this"] = str(D(finals[4]["value_to_date"]) - D(finals[3]["value_to_date"]))
    s6["estimate4_retainage_crosses_half"] = D(finals[3]["pct"]) < 50 <= D(finals[4]["pct"])
    wcsv(T / "s10_final_quantities.csv", [["item", "final_qty", "reports"]] +
         [[c, str(v), str(s10["evidence_reports_per_item"][c])] for c, v in sorted(final_td.items())], crlf=False)
    # s4: what the item window shows (bid tab + s2 reports)
    def search(term):
        t = term.lower()
        return sorted(c for c, i in bid.items() if t in c.lower() or t in i["desc"].lower())
    det = {}
    for c in ("611E98150", "441E10000"):
        rs = [r for r in reps if any(l["code"] == c for l in r["lines"])]
        det[c] = dict(reports=len(rs), to_date=str(sum(l["qty"] for r in rs for l in r["lines"] if l["code"] == c)),
                      report_numbers=sorted(r["no"] for r in rs))
    s4 = dict(search={t: search(t) for t in ("441", "conduit", "guardrail", "606E")}, item_detail=det,
              items_total=len(bid))
    for n, d in ((1, s1), (2, s2), (4, s4), (3, s3), (5, s5), (6, s6), (7, s7), (8, s8), (9, s9), (10, s10)):
        (T / f"s{n}.json").write_text(json.dumps(d, indent=1, default=str) + "\n")


if __name__ == "__main__":
    main()
