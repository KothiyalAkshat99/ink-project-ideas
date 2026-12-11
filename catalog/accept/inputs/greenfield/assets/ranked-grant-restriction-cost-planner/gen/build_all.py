#!/usr/bin/env python3
"""Build every restricta fixture (samples/) and truth file (truth/). Python 3 stdlib + PyYAML (to read back the award
terms it writes).

python3 -I gen/build_all.py
Award terms are hand-authored YAML (gen/awards.py); the Xero GL export, the old Excel allocation export, opening
balances, receipts, Grace's Q3 allocation plan, approvals, a credit note, a proposal and the funder's report template
(.xlsx written with zipfile) are generated with seed 2026. Truth comes from gen/alloc.py (Decimal).
"""
import sys
sys.dont_write_bytecode = True
import csv, datetime, io, json, random, shutil, zipfile
from decimal import Decimal as D
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import alloc as AL      # noqa: E402
import awards as AW     # noqa: E402

S, T = ROOT / "samples", ROOT / "truth"
MAL, TB, WASH = "KF-MAL-2025-014", "HT-TB-2024-007", "AF-WASH-2026-002"
SUPPLIERS = {"6300": ["Lakeview Pharmaceuticals Ltd", "Medisupply EA Ltd"], "6310": ["Nyanza Lab Supplies", "Kibos Diagnostics Ltd"],
             "6320": ["Riverside Stationers", "Kondele Office Mart"], "6200": ["Kisumu Shuttle Services", "Dunga Taxi Co-op"],
             "6210": ["Lake Basin Hotel", "Field team per diem"], "6510": ["Total Kisumu Ring Road", "Mamboleo Motors"],
             "6600": ["Optima Scientific Ltd"], "6900": ["Acacia Gardens Restaurant"]}
FIELDS = ["JournalNumber", "Date", "AccountCode", "AccountName", "Source", "Reference", "Contact", "Description", "Debit", "Credit",
          "TrackingCategory1", "TrackingOption1"]


def money(x):
    return "%.2f" % x


def main():
    for d in ("awards", "gl", "ledger", "excel", "receipts", "plans", "proposals", "templates", "notes"):
        shutil.rmtree(S / d, ignore_errors=True)
        (S / d).mkdir(parents=True)
    rng = random.Random(2026)
    (S / "awards" / (MAL + ".yaml")).write_text(AW.MAL)
    (S / "awards" / (TB + ".yaml")).write_text(AW.TB)
    (S / "awards" / (WASH + ".yaml")).write_text(AW.WASH)
    aw = {a: yaml.safe_load(t) for a, t in ((MAL, AW.MAL), (TB, AW.TB), (WASH, AW.WASH))}
    # ---------------- GL Q3 2026
    rows = []
    def add(day, acc, source, ref, contact, desc, amount, opt, credit=False):
        rows.append({"Date": day, "AccountCode": acc, "AccountName": AW.ACCOUNTS[acc][0], "Source": source, "Reference": ref,
                     "Contact": contact, "Description": desc, "Debit": "" if credit else money(amount), "Credit": money(amount) if credit else "",
                     "TrackingCategory1": "Project", "TrackingOption1": opt})
    plan = []   # (key, award, line, percent, note)
    keys = {}
    def key():
        return len(rows) - 1
    for m in (7, 8, 9):
        last = {7: 31, 8: 31, 9: 30}[m]
        pay = datetime.date(2026, m, 25 if m != 8 else 26)
        ds = pay.strftime("%d/%m/%Y")
        for proj, aid, prg, fld in (("Malaria", MAL, 9850.00, 14820.00), ("TB", TB, 7420.00, 6950.00), ("WASH", WASH, 4600.00, 3980.00), ("Core", None, 6200.00, 0)):
            prg2 = round(prg + rng.randint(0, 40) * 7.5 - 120 + rng.randint(0, 99) / 100, 2)
            add(ds, "6100", "Payroll", "PAY-2026-%02d-PRG" % m, "Payroll", "%s programme salaries %s 2026" % (proj, pay.strftime("%B")), prg2, proj)
            if aid:
                plan.append((key(), aid, "PER", 100, ""))
            if fld:
                fld2 = round(fld + rng.randint(0, 30) * 10 - 150 + rng.randint(0, 99) / 100, 2)
                add(ds, "6110", "Payroll", "PAY-2026-%02d-FLD" % m, "Payroll", "%s field staff salaries %s 2026" % (proj, pay.strftime("%B")), fld2, proj)
                keys[("fld", proj, m)] = key()
                if aid:
                    plan.append((key(), aid, "PER", 100, ""))
            on = round((prg2 + (fld2 if fld else 0)) * 0.13, 2)
            add(ds, "6120", "Payroll", "PAY-2026-%02d-ONC" % m, "Payroll", "%s NSSF, SHIF and pension %s 2026" % (proj, pay.strftime("%B")), on, proj)
            keys[("onc", proj, m)] = key()
            if aid and aid != WASH:
                plan.append((key(), aid, "FRG", 100, ""))
        # supplies, travel, fuel bills per project
        for proj, aid in (("Malaria", MAL), ("TB", TB), ("WASH", WASH)):
            for k in range(rng.randint(4, 6)):
                acc = rng.choice(["6300", "6310", "6320", "6200", "6210", "6510"] if proj != "WASH" else ["6300", "6320", "6200", "6210"])
                day = datetime.date(2026, m, rng.randint(1, last))
                amt = round(rng.uniform(120, 2400), 2)
                src = "Spend Money" if acc in ("6200", "6510") else "Bill"
                ref = ("INV-%d" % rng.randint(4100, 6900)) if src == "Bill" else ("SPD-%d" % rng.randint(800, 999))
                add(day.strftime("%d/%m/%Y"), acc, src, ref, rng.choice(SUPPLIERS[acc]), "%s - %s" % (AW.ACCOUNTS[acc][0], proj), amt, proj)
                line = {"supplies": "SUP", "travel": "TRV", "vehicle": "VEH"}[AW.ACCOUNTS[acc][1]]
                plan.append((key(), aid, line, 100, ""))
        # shared costs
        add("01/%02d/2026" % m, "6500", "Bill", "LFL-2026-%02d" % m, "Lakeside Fleet Leasing Ltd", "Land Cruiser KDK 412X lease %s" % datetime.date(2026, m, 1).strftime("%B"), 2469.13, "Shared")
        keys[("lease", m)] = key()
        if m < 9:
            plan += [(key(), MAL, "VEH", 60, "lease split"), (key(), TB, "VEH", 40, "lease split")]
        else:
            plan += [(key(), MAL, "VEH", 60, "TB closed; 40% stays on core")]
        add("05/%02d/2026" % m, "6400", "Bill", "RNT-2026-%02d" % m, "Milimani Court Properties", "Office rent %s" % datetime.date(2026, m, 1).strftime("%B"), 3150.00, "Shared")
        plan += [(key(), MAL, "OCC", 40, "rent split"), (key(), WASH, "OCC", 30, "rent split"), (key(), "CORE", "-", 30, "rent split")]
        ut = {7: 287.55, 8: 301.17, 9: 279.86}[m]
        add("12/%02d/2026" % m, "6410", "Bill", "KPLC-%02d" % m, "Kenya Power (prepaid)", "Electricity and water %s" % datetime.date(2026, m, 1).strftime("%B"), ut, "Shared")
        keys[("util", m)] = key()
        plan += [(key(), MAL, "OCC", 40, "utilities split"), (key(), WASH, "OCC", 30, "utilities split"), (key(), "CORE", "-", 30, "utilities split")]
        add("28/%02d/2026" % m, "6800", "Spend Money", "BNK-%02d" % m, "Equity Bank", "Bank charges", round(rng.uniform(30, 60), 2), "Core")
    # specials
    add("09/08/2026", "6310", "Bill", "INV-5502", "Kibos Diagnostics Ltd", "GeneXpert cartridges - TB", 2380.40, "TB")
    keys["tb_0908"] = key(); plan.append((key(), TB, "SUP", 100, ""))
    add("31/08/2026", "6210", "Spend Money", "SPD-951", "Field team per diem", "Sputum transport per diem, last day of award - TB", 412.00, "TB")
    keys["tb_3108"] = key(); plan.append((key(), TB, "TRV", 100, ""))
    add("03/09/2026", "6310", "Bill", "INV-5547", "Nyanza Lab Supplies", "Sputum containers (delivered after close) - TB", 655.25, "TB")
    keys["tb_0309"] = key(); plan.append((key(), TB, "SUP", 100, "invoice dated after end"))
    add("14/09/2026", "6150", "Spend Money", "SPD-967", "Acacia Gardens Restaurant", "Field team lunch after training - Malaria", 312.40, "Malaria")
    keys["welfare"] = key(); plan.append((key(), MAL, "PER", 100, "Excel maps welfare to PER"))
    add("19/09/2026", "6900", "Bill", "INV-6102", "Acacia Gardens Restaurant", "Donor visit dinner - Malaria", 640.00, "Malaria")
    keys["ent"] = key(); plan.append((key(), MAL, "TRV", 100, ""))
    add("11/08/2026", "6600", "Bill", "INV-5509", "Optima Scientific Ltd", "Binocular microscope (2) - Malaria", 4380.00, "Malaria")
    keys["eqp"] = key(); plan.append((key(), MAL, "EQP", 100, ""))
    add("16/09/2026", "6310", "Bill", "INV-5521", "Kibos Diagnostics Ltd", "RDT kits, 120 boxes - Malaria", 6240.00, "Malaria")
    keys["big_mal"] = key(); plan.append((key(), MAL, "SUP", 100, "above threshold"))
    add("22/09/2026", "6300", "Bill", "INV-5530", "Medisupply EA Ltd", "Chlorine tablets and jerrycans - WASH", 3125.60, "WASH")
    keys["big_wash"] = key(); plan.append((key(), WASH, "SUP", 100, "above WASH threshold"))
    add("29/09/2026", "6320", "Bill", "INV-5536", "Riverside Stationers", "Data collection forms - shared", 1150.00, "Shared")
    keys["proposal"] = key()
    # order by date then insertion; journal numbers
    order = sorted(range(len(rows)), key=lambda i: (AL.date_of(rows[i]["Date"]), i))
    jn = {}
    for n, i in enumerate(order):
        jn[i] = str(20400 + n * 3 + rng.randint(0, 2))
        rows[i]["JournalNumber"] = jn[i]
    gl_rows = [rows[i] for i in order]
    with open(S / "gl/gl-2026Q3.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\r\n")
        w.writeheader()
        w.writerows(gl_rows)
    gl = {r["JournalNumber"]: r for r in gl_rows}
    J = {k: jn[v] for k, v in keys.items()}
    plan_rows = [{"gl_journal": jn[k], "award": a, "line": l, "percent": p, "note": n} for k, a, l, p, n in plan]
    plan_rows.sort(key=lambda r: (int(r["gl_journal"]), 0))
    with open(S / "plans/q3_allocation_plan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["gl_journal", "award", "line", "percent", "note"], lineterminator="\r\n")
        w.writeheader()
        w.writerows(plan_rows)
    # October: credit note
    cn = {"JournalNumber": "20791", "Date": "07/10/2026", "AccountCode": "6310", "AccountName": AW.ACCOUNTS["6310"][0], "Source": "Bill Credit Note",
          "Reference": "CN-0193", "Contact": "Kibos Diagnostics Ltd", "Description": "Credit note against INV-5521: 12 boxes damaged in transit",
          "Debit": "", "Credit": "624.00", "TrackingCategory1": "Project", "TrackingOption1": "Malaria"}
    with open(S / "gl/gl-2026-10-credit-notes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\r\n")
        w.writeheader()
        w.writerow(cn)
    # opening balances and the old Excel export
    opening = {}
    ob = {MAL: {"PER": 118420.55, "FRG": 17302.11, "TRV": 11890.40, "SUP": 24117.93, "VEH": 13660.00, "OCC": 7540.20, "EQP": 6120.00, "IDC": 18755.09},
          TB: {"PER": 112045.00, "FRG": 16480.06, "TRV": 15220.75, "SUP": 33880.12, "VEH": 9820.00, "IDC": 14903.39}}
    with open(S / "ledger/opening_2026-06-30.csv", "w", newline="") as f:
        f.write("award,line,spent_to_date\r\n")
        for a, ls in ob.items():
            for l, v in ls.items():
                opening[(a, l)] = D(money(v))
                f.write("%s,%s,%s\r\n" % (a, l, money(v)))
    # Excel export: detailed rows summing to the opening, with one duplicated travel row in MAL
    xrows = []
    for (a, l), v in opening.items():
        n = rng.randint(3, 6)
        parts = AL.split(v, [D(100) / n] * (n - 1) + [D(100) - D(100) / n * (n - 1)])
        for k, pv in enumerate(parts):
            xrows.append((a, l, "FY2026-%s-%s-%02d" % (a.split("-")[1], l, k + 1), pv))
    dup = next(r for r in xrows if r[0] == MAL and r[1] == "TRV")
    xrows.append(dup)
    with open(S / "excel/FY2026_allocations_export.csv", "w", newline="", encoding="utf-8-sig") as f:
        f.write("Award,Budget line,Workbook ref,Amount USD\r\n")
        for a, l, ref, v in xrows:
            f.write('%s,%s,%s,"{:,.2f}"\r\n'.format(v) % (a, l, ref))
    # receipts: every Bill / Spend Money row except the proposal's
    rec = set()
    with open(S / "receipts/receipts_2026Q3.csv", "w", newline="") as f:
        f.write("gl_journal,receipt_no,scan_file\r\n")
        for r in gl_rows:
            if r["Source"] in ("Bill", "Spend Money") and r["JournalNumber"] != J["proposal"]:
                rec.add(r["JournalNumber"])
                f.write("%s,R-%s,scans/2026Q3/%s.pdf\r\n" % (r["JournalNumber"], r["Reference"], r["Reference"]))
    # proposal (s8)
    (S / "proposals/P-0412.yaml").write_text(
        "# Proposal from the programme manager (Achieng), 30 Sep 2026: charge the shared data forms to two grants.\n"
        "proposal: P-0412\ngl_journal: \"%s\"\nallocations:\n  - {award: %s, line: SUP, percent: 70}\n  - {award: %s, line: SUP, percent: 40}\n" % (J["proposal"], MAL, WASH))
    # approvals (s9)
    big = [(J["big_mal"], MAL), (J["big_wash"], WASH)]
    ledger5 = AL.Ledger(aw, AW.ACCOUNTS, gl, opening)
    apply_plan(ledger5, plan_rows)
    drafts = [(al["gl"], al["award"]) for al in ledger5.allocs if al["status"] == "draft"]
    approve = [p for p in drafts if p != (J["big_wash"], WASH)]   # the WASH chlorine bill waits for a quote check
    with open(S / "plans/approvals_2026-10-09.csv", "w", newline="") as f:
        f.write("gl_journal,award,approved_by,approved_on\r\n")
        for g, a in approve:
            f.write("%s,%s,F. Otieno (Finance Director),09/10/2026\r\n" % (g, a))
    (S / "notes/split_rounding.txt").write_text(
        "Rounding rule for split costs (agreed with the auditors, FY2025 management letter point 4)\n\n"
        "Each share = GL amount x percent, rounded DOWN to the cent. The cents left over go one at a time to the shares\n"
        "that lost the most in rounding; on a tie, to the share listed first. The shares of one GL line always add up to\n"
        "the GL amount x total percent, rounded half up; a 100 % split adds up to the GL amount exactly.\n")
    (S / "notes/xero_export_howto.txt").write_text(
        "Xero: Accounting > Reports > General Ledger Exporter, accounts 6000-6999, CSV, dates dd/MM/yyyy (org locale\n"
        "en-KE). Amounts in USD (base currency). One journal line per row; JournalNumber is unique per row in this\n"
        "export because the bank side is filtered out.\n")
    write_template(S / "templates/kestrel_financial_report_template.xlsx")
    # ---------------- truth
    t = {"J": {(k if isinstance(k, str) else "_".join(map(str, k))): v for k, v in J.items()}}
    t["s1"] = {a: {l: money(aw_line(aw, a, l) - opening.get((a, l), D(0))) for l in [x["line"] for x in aw[a]["budget_lines"]]} for a in (MAL, TB)}
    t["s1_gl"] = {"rows": len(gl_rows), "total_debit": money(sum(D(r["Debit"] or 0) for r in gl_rows)),
                  "by_account": {acc: money(sum(D(r["Debit"] or 0) for r in gl_rows if r["AccountCode"] == acc)) for acc in sorted(AW.ACCOUNTS)}}
    xl = {}
    for a, l, _, v in xrows:
        xl[(a, l)] = xl.get((a, l), D(0)) + v
    t["s1_excel_diff"] = {"%s %s" % k: money(v - opening[k]) for k, v in xl.items() if v != opening[k]}
    fld = J[("fld", "Malaria", 9)]
    onc = J[("onc", "Malaria", 9)]
    t["s2"] = {"fld": fld, "fld_amount": gl[fld]["Debit"], "onc": onc, "onc_amount": gl[onc]["Debit"],
               "PER_remaining_after": money(aw_line(aw, MAL, "PER") - opening[(MAL, "PER")] - D(gl[fld]["Debit"])),
               "FRG_remaining_after": money(aw_line(aw, MAL, "FRG") - opening[(MAL, "FRG")] - D(gl[onc]["Debit"])),
               "welfare": J["welfare"], "welfare_clause": "C4.2"}
    t["s3"] = {"refused": J["tb_0309"], "refused_payroll": J[("fld", "TB", 9)], "accepted_3108": J["tb_3108"], "accepted_0908": J["tb_0908"], "clause": "A3.2"}
    l7 = J[("lease", 7)]
    sh = AL.split(D(gl[l7]["Debit"]), [60, 40])
    sh9 = AL.split(D(gl[J[("lease", 9)]]["Debit"]), [60])
    ut = AL.split(D(gl[J[("util", 7)]]["Debit"]), [40, 30, 30])
    t["s4"] = {"lease7": l7, "lease7_shares": [money(x) for x in sh], "lease9": J[("lease", 9)], "lease9_share": money(sh9[0]),
               "util7": J[("util", 7)], "util7_shares": [money(x) for x in ut]}
    # s5: full plan, then the finance director's approvals
    def bal(led, a):
        return {l: {k: money(v) for k, v in vals.items()} for l, vals in led.balances(a).items()}
    t["s5_pre"] = {a: bal(ledger5, a) for a in (MAL, TB, WASH)}
    t["s5_refused"] = sorted(set((r[0], r[1], r[3]) for r in ledger5.refused))
    t["s5_drafts"] = drafts
    t["s5_counts"] = {"allocations": len(ledger5.allocs), "refused": len(ledger5.refused), "drafts": len(drafts)}
    ledgerB = AL.Ledger(aw, AW.ACCOUNTS, gl, opening)
    apply_plan(ledgerB, plan_rows)
    t["s5_approved_now"] = ledgerB.approve(set(approve))
    t["s5"] = {a: bal(ledgerB, a) for a in (MAL, TB, WASH)}
    for a_ in (MAL, TB, WASH):
        for l_, v_ in t["s5"][a_].items():
            assert D(v_["remaining"]) >= 500, (a_, l_, v_)
    t["s5_drafts_left"] = [(al["gl"], al["award"]) for al in ledgerB.allocs if al["status"] == "draft"]
    # s6 what-if on the approved ledger: MAL excludes occupancy
    occ = [al for al in ledgerB.allocs if al["award"] == MAL and al["line"] == "OCC"]
    t["s6"] = {"changed": sorted(al["gl"] for al in occ), "direct": money(sum(al["direct"] for al in occ)), "idc": money(sum(al["idc"] for al in occ)),
               "after": bal_ex(ledgerB, MAL, occ), "count": len(occ)}
    # s7 credit note on the approved RDT bill
    ledgerC = AL.Ledger(aw, AW.ACCOUNTS, gl, opening)
    apply_plan(ledgerC, plan_rows)
    ledgerC.approve(set(approve))
    orig = next(al for al in ledgerC.allocs if al["gl"] == J["big_mal"])
    assert orig["status"] == "approved"
    gl7 = dict(gl)
    gl7["20791"] = cn
    ledgerC.gl = gl7
    corr = ledgerC.add("20791", MAL, "SUP", -D("624.00"), cn, corrects=orig["id"], status=orig["status"])
    t["s7"] = {"original": J["big_mal"], "credit": "20791", "MAL": bal(ledgerC, MAL), "idc_reversal": money(corr["idc"]),
               "SUP_before": t["s5"][MAL]["SUP"], "IDC_before": t["s5"][MAL]["IDC"]}
    # s8 proposal
    t["s8"] = {"gl": J["proposal"], "total_percent": 110, "receipt_missing": True}
    # s9 report = ledger C (plan + approvals + credit note)
    rep = bal(ledgerC, MAL)
    t["s9"] = {"MAL": rep, "drafts_left": [(al["gl"], al["award"]) for al in ledgerC.allocs if al["status"] == "draft"],
               "mal_allocs": len([al for al in ledgerC.allocs if al["award"] == MAL and al["status"] == "approved"]),
               "this_period_total": money(sum(D(v["approved"]) for v in rep.values())),
               "budget_total": money(sum(D(v["budget"]) for v in rep.values())),
               "prior_total": money(sum(D(v["opening"]) for v in rep.values())),
               "cumulative_total": money(sum(D(v["approved"]) + D(v["opening"]) for v in rep.values())),
               "remaining_total": money(sum(D(v["remaining"]) for v in rep.values()))}
    t["s10"] = {"rows": len(ledgerC.allocs), "direct_total": money(sum(al["direct"] for al in ledgerC.allocs)),
                "idc_total": money(sum(al["idc"] for al in ledgerC.allocs)), "drafts": len(t["s9"]["drafts_left"]),
                "mal_rows": len([al for al in ledgerC.allocs if al["award"] == MAL])}
    T.mkdir(parents=True, exist_ok=True)
    (T / "restricta.json").write_text(json.dumps(t, indent=1, sort_keys=True, default=str) + "\n")
    print("ok")


def aw_line(aw, a, l):
    return D(money(next(x["budget"] for x in aw[a]["budget_lines"] if x["line"] == l)))


def apply_plan(led, plan_rows):
    real = []
    for p in plan_rows:
        real.append(p)
    groups = {}
    for p in real:
        groups.setdefault(p["gl_journal"], []).append(p)
    for j, ps in groups.items():
        row = led.gl[j]
        amt = D(row["Debit"] or 0) - D(row["Credit"] or 0)
        shares = AL.split(amt, [p["percent"] for p in ps])
        for p, sh in zip(ps, shares):
            if p["award"] == "CORE":
                continue
            why = led.check(row, p["award"], p["line"])
            if why:
                led.refused.append((j, p["award"], p["line"], ",".join(why)))
                continue
            led.add(j, p["award"], p["line"], sh, row)


def bal_ex(led, a, occ):
    ids = {al["id"] for al in occ}
    b = led.balances(a, exclude=lambda al: al["id"] in ids)
    return {"OCC_approved": money(b["OCC"]["approved"]), "IDC_approved": money(b["IDC"]["approved"]), "IDC_draft": money(b["IDC"]["draft"])}


def write_template(path):
    """A minimal, valid .xlsx (inline strings, one style sheet) in the funder's layout."""
    lines = ["Personnel", "Fringe benefits", "Travel", "Supplies", "Vehicle", "Occupancy", "Equipment", "Indirect costs (10% MTDC)"]
    cells = {"A1": "KESTREL FOUNDATION - GRANT FINANCIAL REPORT", "A2": "Enter values, not formulas: the Foundation's grants system reads cell values only.",
             "A4": "Award number", "A5": "Grantee", "A6": "Reporting period from", "C6": "to", "A7": "Report currency", "B7": "USD",
             "A9": "Budget line", "B9": "Approved budget", "C9": "Expenditure prior periods", "D9": "Expenditure this period",
             "E9": "Cumulative expenditure", "F9": "Remaining balance", "G9": "% of budget spent", "A18": "TOTAL",
             "A21": "Certified by (name, title)", "A22": "Date"}
    for k, ln in enumerate(lines):
        cells["A%d" % (10 + k)] = ln
    def sheet(cells):
        rows = {}
        for ref, v in cells.items():
            col = "".join(c for c in ref if c.isalpha())
            r = int("".join(c for c in ref if c.isdigit()))
            rows.setdefault(r, []).append((col, ref, v))
        out = []
        for r in sorted(rows):
            cs = "".join('<c r="%s" t="inlineStr"%s><is><t>%s</t></is></c>' % (ref, ' s="1"' if r in (1, 9, 18) else "", v.replace("&", "&amp;"))
                         for col, ref, v in sorted(rows[r], key=lambda x: (len(x[0]), x[0])))
            out.append('<row r="%d">%s</row>' % (r, cs))
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                '<cols><col min="1" max="1" width="34" customWidth="1"/><col min="2" max="7" width="18" customWidth="1"/></cols>'
                '<sheetData>%s</sheetData></worksheet>' % "".join(out))
    gl_head = {"A1": "Journal", "B1": "Date", "C1": "Account", "D1": "Description", "E1": "Budget line", "F1": "Amount USD", "G1": "Indirect USD", "H1": "Allocation ID"}
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>',
        "docProps/core.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>Grant financial report template</dc:title><dc:creator>Kestrel Foundation grants office</dc:creator>'
            '<dcterms:created xsi:type="dcterms:W3CDTF">2025-05-02T09:00:00Z</dcterms:created></cp:coreProperties>',
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Financial Report" sheetId="1" r:id="rId1"/>'
            '<sheet name="GL Detail" sheetId="2" r:id="rId2"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
            '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
            '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
            '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
            '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
            '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>',
        "xl/worksheets/sheet1.xml": sheet(cells),
        "xl/worksheets/sheet2.xml": sheet(gl_head),
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            zi = zipfile.ZipInfo(name, date_time=(2025, 5, 2, 9, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)


if __name__ == "__main__":
    main()
