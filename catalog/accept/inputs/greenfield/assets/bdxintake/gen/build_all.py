#!/usr/bin/env python3
"""bdxintake asset generator (stdlib only, deterministic, seed 3030).

Kwame's delegated-authority desk: 30 coverholders, their binders and reporting terms, his own risk-bordereau standard
(v1, later v2), monthly risk and claims bordereaux in CSV and real .xlsx (written with zipfile; merged header rows,
totals rows, notes), receipt logs, partner response files, a coverholder whose date format flips, the new binding
authority wording, and a three-year history. Coverholders, insureds, binders and claims are fictional; insureds are
businesses, no people. The module's validator is the reference engine for truth/bdxintake.json.
Run from the assets folder: python3 -I gen/build_all.py [--no-bulk]
"""
import csv
import io
import json
import os
import random
import sys
import zipfile
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
C2 = Decimal("0.01")
CCY = {"GBP", "EUR", "USD"}


def q2(x):
    return Decimal(x).quantize(C2, rounding=ROUND_HALF_UP)


# ------------------------------------------------------------------------------------------- partners
PREFIX = ["Albion", "Harbour", "Pennine", "Severn", "Thameside", "Cairn", "Wessex", "Lowther", "Marlow", "Bramley",
          "Kittiwake", "Fenwick", "Ashdown", "Tamar", "Cheviot", "Holloway", "Eskdale", "Brockley", "Wyvern", "Ribble",
          "Mercia", "Hartland", "Dunmore", "Sefton", "Corrie", "Greystone", "Medway", "Quantock", "Arden", "Tyne"]
SUFFIX = ["Underwriting Agency Ltd", "MGA Ltd", "Specialty Underwriting Ltd", "Insurance Services Ltd",
          "Commercial Underwriters Ltd"]
CLASSES = ["Property - SME", "Property - Let", "Liability - Trades", "Contractors All Risks", "Cargo"]
BIZ = ["Bakery", "Joinery", "Dental Practice", "Garage", "Print Works", "Florist", "Kitchens", "Scaffolding",
       "Fabrications", "Logistics", "Café", "Electrical", "Plumbing", "Veterinary Clinic", "Hardware", "Brewery",
       "Upholstery", "Signs", "Removals", "Pharmacy", "Tiles", "Glazing", "Opticians", "Hire", "Textiles"]
PLACE = ["Sandgate", "Riverside", "Old Mill", "Station Road", "Kirkgate", "Harbour", "Market Street", "Westfield",
         "Abbey", "Priory", "Castle", "Bridge End", "Hillside", "Meadow", "Quayside", "Chapel Lane", "Orchard"]


def partners():
    rng = random.Random(3030)
    out = []
    for i in range(30):
        pid = "C%02d" % (i + 1)
        name = "%s %s" % (PREFIX[i], SUFFIX[i % len(SUFFIX)])
        terms = rng.choice([15, 20, 30])
        cls = CLASSES[i % len(CLASSES)]
        ccy = "EUR" if i % 7 == 3 else ("USD" if i % 11 == 5 else "GBP")
        out.append(dict(id=pid, name=name, terms=terms, cls=cls, ccy=ccy,
                        umr={y: "B0999%s%02d%d" % ("DA", i + 1, y) for y in (2023, 2024, 2025, 2026)},
                        comm=Decimal(rng.choice(["22.5", "25", "27.5", "30"]))))
    return out


# ------------------------------------------------------------------------------------------- the standard
STD_V1 = ["UMR", "CertificateRef", "TransactionType", "InsuredName", "RiskPostcodeDistrict", "RiskCountry",
          "ClassOfBusiness", "InceptionDate", "ExpiryDate", "Currency", "SumInsured", "GrossPremium",
          "CommissionPct", "Commission", "NetPremium", "ReportingMonth"]


def risk_rows(rng, p, year, month, n, start_seq):
    rows = []
    for k in range(n):
        seq = start_seq + k
        inc = date(year, month, rng.randint(1, 28))
        exp = inc.replace(year=inc.year + 1) - timedelta(days=1)
        tt = rng.choices(["New", "Renewal", "MTA", "Cancellation"], [5, 4, 1, 0.5])[0]
        gross = q2(Decimal(rng.randint(250, 18000)) + Decimal(rng.randint(0, 99)) / 100)
        if tt == "MTA":
            gross = q2(gross / 6)
        if tt == "Cancellation":
            gross = -q2(gross / 3)
        comm = q2(gross * p["comm"] / 100)
        rows.append(dict(UMR=p["umr"][year], CertificateRef="%s-%d-%05d" % (p["id"], year, seq), TransactionType=tt,
                         InsuredName="%s %s Ltd" % (rng.choice(PLACE), rng.choice(BIZ)),
                         RiskPostcodeDistrict=rng.choice(["LS6", "M14", "BS3", "NG7", "CF24", "EH6", "G12", "BT9",
                                                          "NE1", "SO14", "PL4", "YO10"]),
                         RiskCountry="GB", ClassOfBusiness=p["cls"], InceptionDate=inc, ExpiryDate=exp,
                         Currency=p["ccy"], SumInsured=q2(Decimal(rng.randint(50, 4000)) * 1000), GrossPremium=gross,
                         CommissionPct=p["comm"], Commission=comm, NetPremium=gross - comm,
                         ReportingMonth="%04d-%02d" % (year, month)))
    return rows


# ------------------------------------------------------------------------------------------- the validator
def validate(rows, p, year, rules="s3", autocorrect=True):
    """rows: dicts in the standard (dates as date or None). Returns per-row results."""
    res = []
    for i, r in enumerate(rows, 1):
        errs, fixed = [], []
        for f in ("CertificateRef", "InsuredName", "InceptionDate", "ExpiryDate", "Currency", "GrossPremium",
                  "CommissionPct", "NetPremium"):
            if r.get(f) in (None, ""):
                errs.append("missing " + f)
        if r.get("InceptionDate") and r.get("ExpiryDate") and r["ExpiryDate"] <= r["InceptionDate"]:
            errs.append("expiry not after inception")
        if r.get("GrossPremium") not in (None, "") and r["GrossPremium"] < 0 and r.get("TransactionType") != "Cancellation":
            errs.append("negative premium on " + str(r.get("TransactionType")))
        if rules in ("s3", "s8"):
            if r.get("InceptionDate") and not (date(year, 1, 1) <= r["InceptionDate"] <= date(year, 12, 31)):
                errs.append("inception outside binding authority period")
            if r.get("Currency") and r["Currency"] not in CCY:
                errs.append("unknown currency " + r["Currency"])
            if r.get("GrossPremium") not in (None, "") and r.get("CommissionPct") not in (None, "") and \
                    r.get("NetPremium") not in (None, ""):
                exp_c = q2(r["GrossPremium"] * r["CommissionPct"] / 100)
                c = r.get("Commission")
                if c not in (None, "") and abs(c - exp_c) > Decimal("0.01"):
                    errs.append("commission does not match percent")
                exp_n = r["GrossPremium"] - exp_c
                d = abs(r["NetPremium"] - exp_n)
                if d > Decimal("0.01"):
                    if autocorrect and rules == "s3" and d <= abs(r["GrossPremium"]) / 100:
                        fixed.append("net premium corrected from %s to %s" % (r["NetPremium"], exp_n))
                    else:
                        errs.append("net premium does not equal gross less commission")
        res.append(dict(row=i, cert=r.get("CertificateRef"), errors=errs, corrected=fixed))
    return res


def summary(res):
    return {"rows": len(res), "valid": sum(1 for x in res if not x["errors"]),
            "rejected": sum(1 for x in res if x["errors"]), "corrected": sum(1 for x in res if x["corrected"] and not x["errors"]),
            "rejected_certs": sorted(x["cert"] or "row %d" % x["row"] for x in res if x["errors"])}


# ------------------------------------------------------------------------------------------- writers
def fmt(v, datefmt):
    if isinstance(v, date):
        return v.strftime(datefmt)
    if isinstance(v, Decimal):
        return str(v)
    return "" if v is None else str(v)


def write_csv(path, header, rows, delim=",", crlf=True, enc="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding=enc) as f:
        w = csv.writer(f, delimiter=delim, lineterminator="\r\n" if crlf else "\n")
        w.writerow(header)
        for r in rows:
            w.writerow(r)


def col(n):
    s = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def excel_serial(d):
    return (d - date(1899, 12, 30)).days


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def write_xlsx(path, cells, merges=(), sheet="Bordereau"):
    """cells: list of rows; each cell None, str, int/float/Decimal, or ('date', date) or ('text', str)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows_xml = []
    for ri, row in enumerate(cells, 1):
        cx = []
        for ci, v in enumerate(row):
            ref = "%s%d" % (col(ci), ri)
            if v is None or v == "":
                continue
            if isinstance(v, tuple) and v[0] == "date":
                cx.append('<c r="%s" s="1"><v>%d</v></c>' % (ref, excel_serial(v[1])))
            elif isinstance(v, (int, float, Decimal)) and not isinstance(v, bool):
                cx.append('<c r="%s" s="2"><v>%s</v></c>' % (ref, v))
            else:
                t = v[1] if isinstance(v, tuple) else v
                cx.append('<c r="%s" t="inlineStr"><is><t>%s</t></is></c>' % (ref, esc(str(t))))
        rows_xml.append('<row r="%d">%s</row>' % (ri, "".join(cx)))
    mx = ""
    if merges:
        mx = '<mergeCells count="%d">%s</mergeCells>' % (len(merges), "".join('<mergeCell ref="%s"/>' % m for m in merges))
    sheet_xml = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                 '<sheetData>%s</sheetData>%s</worksheet>' % ("".join(rows_xml), mx))
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="%s" sheetId="1" r:id="rId1"/></sheets></workbook>' % esc(sheet),
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00"/></numFmts><fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="14" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs></styleSheet>',
        "xl/worksheets/sheet1.xml": sheet_xml,
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            zi = zipfile.ZipInfo(name, date_time=(2025, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)


# ------------------------------------------------------------------------------------------- partner layouts
LAYOUT = {  # partner -> (header names in their order, date format)
    "C03": (["Binder UMR", "Certificate No", "Trans Type", "Insured", "Postcode District", "Country", "Class",
             "Inception", "Expiry", "Ccy", "Sum Insured", "Gross Premium", "Comm %", "Commission", "Net Premium",
             "Bdx Month"], "%Y-%m-%d"),
    "C11": (["UMR", "Cert Ref", "Type", "Insured Name", "Postcode", "Risk Country", "Class of Business", "Inception Date",
             "Expiry Date", "Currency", "TSI", "Gross Written Premium", "Brokerage %", "Brokerage", "Net to Insurer",
             "Month"], "%d-%b-%Y"),
    "C17": (["umr", "certificate_reference", "transaction", "insured_name", "postcode_district", "country", "class",
             "inception", "expiry", "currency", "sum_insured", "gross", "commission_rate", "commission", "net",
             "reporting_month"], "%Y-%m-%d"),
}


def to_layout(r, datefmt):
    return [fmt(r[f], datefmt) for f in STD_V1]


def plant(rows, rng, kinds, p):
    """Put known errors into rows; returns {cert: kind}."""
    out = {}
    idx = rng.sample(range(len(rows)), len(kinds))
    for i, kind in zip(idx, kinds):
        r = rows[i]
        if kind == "missing_insured":
            r["InsuredName"] = ""
        elif kind == "expiry_before":
            r["ExpiryDate"] = r["InceptionDate"] - timedelta(days=1)
        elif kind == "negative_new":
            r["TransactionType"] = "New"
            r["GrossPremium"] = -abs(r["GrossPremium"])
            r["Commission"] = q2(r["GrossPremium"] * r["CommissionPct"] / 100)
            r["NetPremium"] = r["GrossPremium"] - r["Commission"]
        elif kind == "net_small":   # off by less than 1 % of gross: auto-correctable in s3
            r["NetPremium"] = r["NetPremium"] + q2(max(Decimal("0.05"), abs(r["GrossPremium"]) * Decimal("0.004")))
        elif kind == "net_big":
            r["NetPremium"] = r["NetPremium"] + q2(abs(r["GrossPremium"]) * Decimal("0.03") + 1)
        elif kind == "outside_ba":
            r["InceptionDate"] = date(2024, 12, 20)
            r["ExpiryDate"] = date(2025, 12, 19)
        elif kind == "bad_ccy":
            r["Currency"] = "STG"
        out[r["CertificateRef"]] = kind
    return out


def main():
    bulk = "--no-bulk" not in sys.argv
    rng = random.Random(3030)
    P = partners()
    PB = {p["id"]: p for p in P}
    truth = {}
    write_csv(os.path.join(S, "partners/coverholders.csv"),
              ["coverholder", "name", "binder_umr_2025", "binder_umr_2026", "binding_authority_start", "binding_authority_end",
               "class", "currency", "bdx_due_days_after_month_end", "commission_pct"],
              [[p["id"], p["name"], p["umr"][2025], p["umr"][2026], "2025-01-01", "2025-12-31", p["cls"], p["ccy"],
                p["terms"], p["comm"]] for p in P], crlf=False)
    with open(os.path.join(S, "standard/risk_bordereau_standard_v1.md"), "w") as f:
        f.write(STANDARD_V1)
    # ---------------- s1: three CSVs for May 2025
    s1 = {}
    may = {}
    for pid, n, kinds in (("C03", 64, ["missing_insured", "expiry_before"]), ("C11", 41, ["negative_new"]),
                          ("C17", 88, ["expiry_before", "missing_insured", "missing_insured"])):
        p = PB[pid]
        rows = risk_rows(rng, p, 2025, 5, n, 1000)
        planted = plant(rows, rng, kinds, p)
        may[pid] = rows
        hdr, df = LAYOUT[pid]
        write_csv(os.path.join(S, "bdx/2025-05/%s_risk_2025-05.csv" % pid), hdr, [to_layout(r, df) for r in rows],
                  delim=";" if pid == "C11" else ",", enc="utf-8-sig" if pid == "C17" else "utf-8")
        s1[pid] = dict(summary(validate(rows, p, 2025, rules="s1")), planted=planted)
    truth["s1"] = s1
    # ---------------- s2: three awful xlsx files for May 2025
    s2 = {}
    # C05: two header rows (group header merged), real dates, amounts as numbers
    p = PB["C05"]
    rows = risk_rows(rng, p, 2025, 5, 57, 2000)
    top = ["Policy", None, None, "Insured", None, None, None, "Period", None, "Premium", None, None, None, None, None, None]
    sub = ["Binder", "Cert", "Type", "Name", "PC district", "Country", "Class", "From", "To", "CCY", "TSI", "Gross",
           "Comm %", "Comm", "Net", "Month"]
    data = [[r["UMR"], r["CertificateRef"], r["TransactionType"], r["InsuredName"], r["RiskPostcodeDistrict"],
             r["RiskCountry"], r["ClassOfBusiness"], ("date", r["InceptionDate"]), ("date", r["ExpiryDate"]),
             r["Currency"], r["SumInsured"], r["GrossPremium"], r["CommissionPct"], r["Commission"], r["NetPremium"],
             r["ReportingMonth"]] for r in rows]
    write_xlsx(os.path.join(S, "bdx/2025-05/C05_Risk Bdx May 25.xlsx"), [top, sub] + data,
               merges=["A1:C1", "D1:G1", "H1:I1", "J1:P1"])
    s2["C05"] = summary(validate(rows, p, 2025, rules="s1"))
    # C21: header, data, blank, TOTAL row, two trailing note lines
    p = PB["C21"]
    rows = risk_rows(rng, p, 2025, 5, 33, 3000)
    plant(rows, rng, ["missing_insured"], p)
    hdr = ["UMR", "Certificate", "Transaction", "Insured", "District", "Country", "Class", "Inception", "Expiry", "Currency",
           "Sum Insured", "Gross", "Commission %", "Commission", "Net", "Reporting Month"]
    data = [[r["UMR"], r["CertificateRef"], r["TransactionType"], r["InsuredName"] or None, r["RiskPostcodeDistrict"],
             r["RiskCountry"], r["ClassOfBusiness"], ("date", r["InceptionDate"]), ("date", r["ExpiryDate"]),
             r["Currency"], r["SumInsured"], r["GrossPremium"], r["CommissionPct"], r["Commission"], r["NetPremium"],
             r["ReportingMonth"]] for r in rows]
    tot = [None] * 10 + ["TOTAL", sum(r["GrossPremium"] for r in rows), None, sum(r["Commission"] for r in rows),
                         sum(r["NetPremium"] for r in rows), None]
    notes = [["Notes: 2 risks bound under referral, see email 03/06."], ["Prepared by bordereaux team, %s." % p["name"]]]
    write_xlsx(os.path.join(S, "bdx/2025-05/C21_May2025_bordereau.xlsx"), [hdr] + data + [[]] + [tot] + [[]] + notes)
    s2["C21"] = summary(validate(rows, p, 2025, rules="s1"))
    s2["C21"]["gross_total"] = str(sum(r["GrossPremium"] for r in rows))
    # C26: title block, header on row 6, dates as text dd/mm/yyyy with every day > 12, amounts as text "1,234.56"
    p = PB["C26"]
    rows = risk_rows(rng, p, 2025, 5, 45, 4000)
    for r in rows:
        r["InceptionDate"] = r["InceptionDate"].replace(day=max(13, r["InceptionDate"].day))
        r["ExpiryDate"] = r["InceptionDate"].replace(year=2026) - timedelta(days=1)
    title = [[p["name"]], ["Risk bordereau - May 2025"], ["Binder: %s" % p["umr"][2025]],
             ["Run date: 04/06/2025"], []]
    hdr = ["Binder Ref", "Cert. Number", "Trans.", "Insured", "Post Dist.", "Ctry", "Class", "Incept", "Expiry", "Cur",
           "Sum Insured", "Gross Prem", "Comm%", "Comm", "Net Prem", "Bdx"]
    data = [[r["UMR"], r["CertificateRef"], r["TransactionType"], r["InsuredName"], r["RiskPostcodeDistrict"],
             r["RiskCountry"], r["ClassOfBusiness"], ("text", r["InceptionDate"].strftime("%d/%m/%Y")),
             ("text", r["ExpiryDate"].strftime("%d/%m/%Y")), r["Currency"], ("text", "{:,.2f}".format(r["SumInsured"])),
             ("text", "{:,.2f}".format(r["GrossPremium"])), r["CommissionPct"], ("text", "{:,.2f}".format(r["Commission"])),
             ("text", "{:,.2f}".format(r["NetPremium"])), "May-25"] for r in rows]
    write_xlsx(os.path.join(S, "bdx/2025-05/C26 bdx 05-2025 FINAL v2.xlsx"), title + [hdr] + data,
               merges=["A1:F1", "A2:F2"])
    s2["C26"] = summary(validate(rows, p, 2025, rules="s1"))
    s2["C26"]["gross_total"] = str(sum(r["GrossPremium"] for r in rows))
    truth["s2"] = s2
    # ---------------- s3: field rules on a June file per s1 partner (+ auto-correction)
    s3 = {}
    june = {}
    for pid, kinds in (("C03", ["net_small", "net_small", "net_big", "outside_ba", "bad_ccy"]),
                       ("C11", ["net_small", "outside_ba"]), ("C17", ["net_big", "net_small", "bad_ccy", "expiry_before"])):
        p = PB[pid]
        rows = risk_rows(rng, p, 2025, 6, 50 + len(kinds) * 3, 1500)
        planted = plant(rows, rng, kinds, p)
        hdr, df = LAYOUT[pid]
        write_csv(os.path.join(S, "bdx/2025-06/%s_risk_2025-06.csv" % pid), hdr, [to_layout(r, df) for r in rows],
                  delim=";" if pid == "C11" else ",", enc="utf-8-sig" if pid == "C17" else "utf-8")
        res = validate(rows, p, 2025, rules="s3")
        june[pid] = (rows, res)
        s3[pid] = dict(summary(res), planted=planted,
                       corrected_certs=sorted(x["cert"] for x in res if x["corrected"] and not x["errors"]))
    truth["s3"] = s3
    # ---------------- s4: June files for every partner + receipt log; status board
    recv = []
    s4 = {"missing": [], "late": [], "on_time": []}
    brng = random.Random(3030 + 4)
    for p in P:
        if p["id"] in ("C03", "C11", "C17"):
            got = date(2025, 7, brng.randint(3, 10))
            recv.append([p["id"], "bdx/2025-06/%s_risk_2025-06.csv" % p["id"], got.isoformat(), "risk"])
            s4["on_time"].append(p["id"])
            continue
        due = date(2025, 6, 30) + timedelta(days=p["terms"])
        fate = brng.choices(["on_time", "late", "missing"], [7, 2, 1])[0]
        if p["id"] in ("C09", "C24"):
            fate = "missing"
        if p["id"] in ("C14", "C29"):
            fate = "late"
        if fate == "missing":
            s4["missing"].append(p["id"])
            continue
        got = due - timedelta(days=brng.randint(0, 9)) if fate == "on_time" else due + timedelta(days=brng.randint(1, 12))
        rows = risk_rows(brng, p, 2025, 6, brng.randint(18, 70), 1500)
        name = "bdx/2025-06/%s_risk_2025-06.csv" % p["id"]
        write_csv(os.path.join(S, name), STD_V1, [to_layout(r, "%Y-%m-%d") for r in rows])
        recv.append([p["id"], name, got.isoformat(), "risk"])
        s4[fate].append(p["id"])
    write_csv(os.path.join(S, "bdx/2025-06/_received.csv"), ["coverholder", "file", "received", "kind"], recv, crlf=False)
    for k in s4:
        s4[k] = sorted(s4[k])
    s4["as_of"] = "2025-08-15"
    truth["s4"] = s4
    # ---------------- s5: rejection pack for C03 June and its response file
    rows, res = june["C03"]
    rej = [x for x in res if x["errors"]]
    resp = []
    expl = {}
    for i, x in enumerate(rej):
        if i == 0:
            continue   # no answer yet
        r = rows[x["row"] - 1]
        if any("net premium" in e for e in x["errors"]):
            resp.append([x["cert"], "corrected", "NetPremium", str(r["GrossPremium"] - q2(r["GrossPremium"] * r["CommissionPct"] / 100)), ""])
        elif any("currency" in e for e in x["errors"]):
            resp.append([x["cert"], "corrected", "Currency", "GBP", ""])
        else:
            resp.append([x["cert"], "explained", "", "", "renewal backdated at insured's request, agreed with underwriter 18/12/2024"])
            expl[x["cert"]] = True
    write_csv(os.path.join(S, "responses/C03_response_2025-07-21.csv"), ["CertificateRef", "Action", "Field", "NewValue", "Comment"],
              resp, crlf=False)
    truth["s5"] = {"rejected": sorted(x["cert"] for x in rej), "unanswered": [rej[0]["cert"]],
                   "explained": sorted(expl), "open_after_response": 1 + len(expl),
                   "as_of": "2025-08-05", "unanswered_age_days": (date(2025, 8, 5) - date(2025, 7, 9)).days}
    # ---------------- s6: C14 June (month-first) and July (day-first)
    p = PB["C14"]
    s6 = {}
    for mon, df, label in ((6, "%m/%d/%Y", "June"), (7, "%d/%m/%Y", "July")):
        rows = risk_rows(rng, p, 2025, mon, 40, 5000 + mon * 100)
        for k, r in enumerate(rows[:14]):
            d = (k % 12) + 1
            r["InceptionDate"] = date(2025, mon, d)
            r["ExpiryDate"] = date(2026, mon, d) - timedelta(days=1)
        write_csv(os.path.join(S, "bdx/2025-%02d/C14_risk_2025-%02d.csv" % (mon, mon)), STD_V1,
                  [to_layout(r, df) for r in rows])
        amb = [r["CertificateRef"] for r in rows if r["InceptionDate"].day <= 12 or r["ExpiryDate"].day <= 12]
        s6[label] = {"rows": len(rows), "ambiguous_rows": len(amb), "first_cert": rows[0]["CertificateRef"],
                     "first_inception": rows[0]["InceptionDate"].isoformat()}
    truth["s6"] = s6
    # ---------------- s7: claims bordereaux (May, June) for C03 and C17 linked to risks
    s7 = {}
    for pid in ("C03", "C17"):
        p = PB[pid]
        risks = [r for r in may[pid] if r["InsuredName"] and r["ExpiryDate"] > r["InceptionDate"]
                 and r["TransactionType"] in ("New", "Renewal")]
        certs = [r["CertificateRef"] for r in may[pid]]
        inc = {r["CertificateRef"]: r["InceptionDate"] for r in risks}
        claims = []
        crng = random.Random(3030 + 70 + int(pid[1:]))
        for k in range(12):
            cert = crng.choice(sorted(inc)) if k != 7 else "%s-2025-09999" % pid
            paid_may = q2(Decimal(crng.randint(0, 4000)))
            os_may = q2(Decimal(crng.randint(500, 25000)))
            paid_jun = paid_may + q2(Decimal(crng.randint(0, 3000)))
            os_jun = max(Decimal(0), os_may - (paid_jun - paid_may) + q2(Decimal(crng.randint(-500, 2500))))
            start = inc.get(cert, date(2025, 5, 1))
            loss = start + timedelta(days=crng.randint(0, (date(2025, 5, 31) - start).days))
            claims.append(dict(ref="CL-%s-%04d" % (pid, 100 + k), cert=cert, loss=loss,
                               cause=crng.choice(["Escape of water", "Fire", "Theft", "Storm", "Accidental damage", "Third-party injury"]),
                               pm=paid_may, om=os_may, pj=paid_jun, oj=os_jun))
        for mon, kp, ko in ((5, "pm", "om"), (6, "pj", "oj")):
            write_csv(os.path.join(S, "claims/2025-%02d/%s_claims_2025-%02d.csv" % (mon, pid, mon)),
                      ["UMR", "ClaimRef", "CertificateRef", "DateOfLoss", "Cause", "Currency", "PaidToDate", "Outstanding",
                       "ReportingMonth"],
                      [[p["umr"][2025], c["ref"], c["cert"], c["loss"].isoformat(), c["cause"], p["ccy"], c[kp], c[ko],
                        "2025-%02d" % mon] for c in claims], crlf=False)
        s7[pid] = {"unmatched": sorted(c["ref"] for c in claims if c["cert"] not in certs),
                   "paid_in_june": str(sum(c["pj"] - c["pm"] for c in claims)),
                   "outstanding_june": str(sum(c["oj"] for c in claims)),
                   "incurred_movement": str(sum((c["pj"] + c["oj"]) - (c["pm"] + c["om"]) for c in claims))}
    truth["s7"] = s7
    # ---------------- s8: auto-correction removed (contract change); the C03 June file again
    rows, _ = june["C03"]
    r8 = validate(rows, PB["C03"], 2025, rules="s8")
    truth["s8"] = {"C03": summary(r8), "previously_corrected": truth["s3"]["C03"]["corrected_certs"]}
    # ---------------- s9: three years x 30 partners (generated, uncommitted)
    s9 = {}
    if bulk:
        hr = random.Random(3030 + 9)
        cnt = 0
        big = 0
        nrows = 0
        gross08 = Decimal(0)
        for y in (2023, 2024):
            for m in range(1, 13):
                for p in P:
                    rows = risk_rows(hr, p, y, m, hr.randint(20, 160), m * 1000)
                    write_csv(os.path.join(S, "history/%d-%02d/%s_risk_%d-%02d.csv" % (y, m, p["id"], y, m)), STD_V1,
                              [to_layout(r, "%Y-%m-%d") for r in rows], crlf=False)
                    if p["id"] == "C08" and y == 2024 and 4 <= m <= 6:
                        big += sum(1 for r in rows if r["GrossPremium"] > 10000)
                    if p["id"] == "C08" and y == 2024:
                        gross08 += sum(r["GrossPremium"] for r in rows)
                    cnt += 1
                    nrows += len(rows)
        s9 = {"files": cnt, "rows": nrows, "C08_2024Q2_over_10000": big, "C08_2024_gross": str(gross08)}
    else:
        s9 = json.load(open(os.path.join(T, "bdxintake.json")))["s9"]
    truth["s9"] = s9
    # ---------------- s10: standard v2 and three partners' files in it
    with open(os.path.join(S, "standard/risk_bordereau_standard_v2.md"), "w") as f:
        f.write(STANDARD_V2)
    s10 = {}
    for pid in ("C03", "C11", "C17"):
        p = PB[pid]
        rows = risk_rows(rng, p, 2025, 9, 35, 7000)
        plant(rows, rng, ["missing_insured"], p)
        v2h = ["UMR", "CertificateRef", "TransactionType", "InsuredLegalName", "InsuredTradingName", "RiskPostcodeDistrict",
               "RiskCountryISO", "ClassOfBusiness", "PeriodStart", "PeriodEnd", "PremiumCurrency", "SumInsured",
               "GrossPremium", "CommissionRate", "CommissionAmount", "NetPremiumToCapacity", "ReportingPeriod"]
        out = []
        for r in rows:
            out.append([r["UMR"], r["CertificateRef"], r["TransactionType"], r["InsuredName"],
                        r["InsuredName"].replace(" Ltd", "") if r["InsuredName"] else "", r["RiskPostcodeDistrict"], "GBR",
                        r["ClassOfBusiness"], r["InceptionDate"].isoformat(), r["ExpiryDate"].isoformat(), r["Currency"],
                        r["SumInsured"], r["GrossPremium"], str(q2(r["CommissionPct"] / 100 * 10000) / 10000),
                        r["Commission"], r["NetPremium"], "2025-09"])
        write_csv(os.path.join(S, "bdx/2025-09/%s_risk_2025-09_v2.csv" % pid), v2h, out, crlf=False)
        s10[pid] = summary(validate(rows, p, 2025, rules="s8"))
    truth["s10"] = s10
    # ---------------- notes and check inputs
    for name, text in NOTES.items():
        os.makedirs(os.path.join(S, "notes"), exist_ok=True)
        with open(os.path.join(S, "notes", name), "w") as f:
            f.write(text)
    os.makedirs(CI, exist_ok=True)
    with open(os.path.join(CI, "C03_truncated.csv"), "w") as f:
        f.write(",".join(LAYOUT["C03"][0]) + "\nB0999DA032025,C03-2025-09001,New,\"Unclosed quote Ltd,GB\n")
    with open(os.path.join(CI, "not_a_workbook.xlsx"), "wb") as f:
        f.write(b"PK\x03\x04 this is not really a workbook")
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "bdxintake.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True, default=str)
        f.write("\n")


STANDARD_V1 = """# Risk bordereau standard v1 (Kwame's desk, 2025)

Our own field list, one row per certificate transaction. Partners map their columns to these names in a profile.

| Field | Type | Mandatory | Notes |
|---|---|---|---|
| UMR | text | yes | binder unique market reference |
| CertificateRef | text | yes | unique per coverholder and year |
| TransactionType | New / Renewal / MTA / Cancellation | yes | |
| InsuredName | text | yes | a business name |
| RiskPostcodeDistrict | text | no | outward code only (e.g. LS6) |
| RiskCountry | ISO 3166 alpha-2 | yes | |
| ClassOfBusiness | text | yes | |
| InceptionDate | date | yes | |
| ExpiryDate | date | yes | after inception |
| Currency | ISO 4217 | yes | |
| SumInsured | money | no | |
| GrossPremium | money | yes | negative only on Cancellation |
| CommissionPct | percent | yes | e.g. 27.5 |
| Commission | money | no | gross x pct, to the penny |
| NetPremium | money | yes | gross less commission |
| ReportingMonth | yyyy-mm | yes | |
"""

STANDARD_V2 = """# Risk bordereau standard v2 (from September 2025 files)

Changes from v1:
- InsuredName split into InsuredLegalName (mandatory) and InsuredTradingName (optional).
- RiskCountry renamed RiskCountryISO and now ISO 3166 alpha-3 (GBR).
- InceptionDate / ExpiryDate renamed PeriodStart / PeriodEnd (ISO dates only).
- Currency renamed PremiumCurrency.
- CommissionPct replaced by CommissionRate as a fraction (0.275, not 27.5); Commission renamed CommissionAmount.
- NetPremium renamed NetPremiumToCapacity.
- ReportingMonth renamed ReportingPeriod.
Partners may send either version until the 2026 binders; every rule applies to both.
"""

NOTES = {
    "growth_2025.txt": """Desk note, January 2025 (Kwame)

We went from 12 coverholders to 30 in eighteen months. Month-end means chasing late files and re-keying corrections
by hand, and when underwriting asks what a binder wrote in a quarter two years ago it takes a day. The partners' files
won't change: we map them, validate them against our standard, and chase what fails.
""",
    "field_rules_2025.txt": """Field rules agreed with underwriting (June 2025)

- Inception must fall inside the binding authority period of that year's binder (1 Jan to 31 Dec 2025).
- Currency must be a real ISO 4217 code we write in (GBP, EUR, USD).
- Commission = gross x commission % to the penny; Net = gross - commission (0.01 tolerance).
""",
    "binding_authority_2026_wording.txt": """Extract - 2026 binding authority agreements, Schedule 4 (Bordereaux), clause 4.6
(issued to all coverholders, effective for bordereaux from 1 January 2026; the desk applies it from the October 2025 run)

"Any correction to bordereau data shall be made by the Coverholder and resubmitted. The Managing Agent shall not
amend, recalculate or otherwise correct data received from the Coverholder, save that it may reject the affected
entries. A record of entries previously amended by the Managing Agent shall be retained."
""",
}

if __name__ == "__main__":
    main()
