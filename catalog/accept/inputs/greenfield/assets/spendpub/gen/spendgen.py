"""spendpub asset generator: Rhodri's ledger extracts, supplier register seeds, card extracts, the councils'
publication notes, the open-data complaint, the migration map, plus check_inputs/ (scripts) and truth/.
Deterministic: random.Random seeds only, no clock, no network. Run from the assets folder:
    python3 -I gen/spendgen.py
The second half is a small reference model of the rules the card states (profiles, threshold, register types with
dates, review holds, netting, card lines, ID migration, the quarterly checks) used only to write truth/.
Real council spend files (Open Government Licence) were used only for column shapes and value ranges; no real rows."""
import calendar
import csv
import io
import json
import os
import random
import shutil
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM, TRU, CHK = (os.path.join(ROOT, x) for x in ("samples", "truth", "check_inputs"))
Q = Decimal("0.01")


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def csv_text(header, rows, delim=",", crlf=True):
    b = io.StringIO()
    wr = csv.writer(b, delimiter=delim, lineterminator="\r\n" if crlf else "\n")
    wr.writerow(header)
    for r in rows:
        wr.writerow(r)
    return b.getvalue()


def money(x):
    return Decimal(x).quantize(Q, ROUND_HALF_UP)


FIRST = ["Daniel", "Aisha", "Tomasz", "Grace", "Ifeoma", "Callum", "Priya", "Rhian", "Mateo", "Hannah", "Kwame",
         "Siobhan", "Yusuf", "Elin", "Bartosz", "Leah", "Owain", "Nadia", "Rory", "Mei", "Joel", "Farah", "Aled", "Zofia"]
LAST = ["Okafor", "Lindqvist", "Pryce", "Haddad", "Kowalczyk", "Ferreira", "Mensah", "Varga", "Whitcombe", "Brennan",
        "Iqbal", "Tiernan", "Rossiter", "Nakashima", "Delacroix", "Ekwueme", "Abernethy", "Castellano", "Strand", "Moreau"]
TRADES = ["Plumbing", "Joinery", "Electrical", "Gardening", "Window Cleaning", "Interpreting", "Photography",
          "Tree Surgery", "Locksmiths", "Decorating"]
CO_A = ["Valeside", "Northmoor", "Kestrel", "Brookfield", "Harbourline", "Lantern", "Ashgrove", "Meridian", "Copperleaf",
        "Westgate", "Granite", "Bluebell", "Ironbridge", "Riverside", "Summit", "Oakhurst", "Quayside", "Fenwick"]
CO_B = ["Facilities", "Highways", "Waste Services", "IT Solutions", "Consulting", "Print", "Fleet", "Catering",
        "Grounds Maintenance", "Legal", "Security", "Cleaning", "Construction", "Recruitment", "Energy", "Software"]
CO_S = ["Ltd", "Limited", "PLC", "LLP", "Ltd", "Ltd"]
CHARITIES = ["Valeside Community Transport", "Hollins Vale Citizens Advice", "Northmoor Food Bank", "Brookfield Youth Trust",
             "Ashgrove Carers Network", "Riverside Mental Health Association", "Marshby Volunteer Centre",
             "Fenwick Wildlife Trust"]
PUBLIC = ["Hollins Vale Parish Council", "Marshby Town Council", "County Pension Fund", "HM Revenue and Customs",
          "Valeside Combined Fire Authority", "Northmoor Academy Trust"]
CC_HOL = [("C1010", "Waste and Recycling"), ("C1020", "Street Cleansing"), ("C2010", "Housing Options"),
          ("C2030", "Temporary Accommodation"), ("C3010", "Planning Policy"), ("C3020", "Building Control"),
          ("C4010", "Leisure Centres"), ("C4020", "Parks and Open Spaces"), ("C5010", "ICT"),
          ("C5020", "Finance"), ("C5030", "Legal and Democratic"), ("C6010", "Revenues and Benefits")]
SUBJ = [("4001", "Repairs and Maintenance"), ("4010", "Grounds Maintenance"), ("4110", "Cleaning"),
        ("5001", "Equipment Purchase"), ("5010", "Software Licences"), ("5020", "Printing and Stationery"),
        ("5101", "Consultants Fees"), ("5110", "Legal Fees"), ("5201", "Contract Payments"),
        ("5301", "Grants to Voluntary Organisations"), ("5401", "Bed and Breakfast"), ("5501", "Vehicle Fuel"),
        ("5601", "Interpreters"), ("5701", "Refunds")]


# ------------------------------------------------------------------------------------------ suppliers
def make_suppliers(rng, ledger, start_no, n_co):
    sup = []  # dict(no, name, type, type_from, company_no, charity_no, status, status_from, later=[...])
    used = set()
    no = start_no
    for _ in range(n_co):
        while True:
            nm = f"{rng.choice(CO_A)} {rng.choice(CO_B)} {rng.choice(CO_S)}"
            if nm not in used:
                used.add(nm)
                break
        sup.append(dict(no=str(no), name=nm, type="COMPANY", type_from="2015-04-01",
                        company_no=f"{rng.randrange(10**7, 10**8):08d}", charity_no="", status="ACTIVE", status_from="2015-04-01"))
        no += rng.choice((3, 7, 11))
    for nm in CHARITIES:
        sup.append(dict(no=str(no), name=nm, type="CHARITY", type_from="2015-04-01", company_no="",
                        charity_no=str(rng.randrange(1_000_000, 1_199_999)), status="ACTIVE", status_from="2015-04-01"))
        no += 5
    for nm in PUBLIC:
        sup.append(dict(no=str(no), name=nm, type="PUBLIC_BODY", type_from="2015-04-01", company_no="", charity_no="",
                        status="ACTIVE", status_from="2015-04-01"))
        no += 5
    for k in range(18):
        fn, ln = rng.choice(FIRST), rng.choice(LAST)
        nm = f"{fn} {ln} {rng.choice(TRADES)}" if k % 2 else f"{fn[0]} {ln}"
        sup.append(dict(no=str(no), name=nm, type="SOLE_TRADER", type_from="2015-04-01", company_no="", charity_no="",
                        status="ACTIVE", status_from="2015-04-01"))
        no += 9
    for k in range(6):
        fn, ln = rng.choice(FIRST), rng.choice(LAST)
        sup.append(dict(no=str(no), name=f"{rng.choice(['Mr', 'Mrs', 'Ms', 'Dr'])} {fn[0]} {ln}", type="INDIVIDUAL",
                        type_from="2015-04-01", company_no="", charity_no="", status="ACTIVE", status_from="2015-04-01"))
        no += 13
    return sup, no


def reg_type(regs, ledger, no, on):
    """type and name in force on a date; None if not in the register"""
    best = None
    for r in regs:
        if r["ledger"] == ledger and r["no"] == no and r["type_from"] <= on.isoformat():
            if best is None or r["type_from"] >= best["type_from"]:   # later entries (decisions) win ties
                best = r
    return best


def reg_status(regs, ledger, no, on):
    best = None
    for r in regs:
        if r["ledger"] == ledger and r["no"] == no and r["status_from"] <= on.isoformat():
            if best is None or r["status_from"] > best["status_from"]:
                best = r
    return best["status"] if best else None


PERSONAL = ("SOLE_TRADER", "INDIVIDUAL")
TITLES = ("Mr ", "Mrs ", "Ms ", "Miss ", "Dr ", "Mx ")


def looks_personal(name):
    return name.startswith(TITLES) or " t/a " in name.lower()


# ------------------------------------------------------------------------------------------ ledgers
def month_lines(rng, ym, sups, n, ref0, small_share=0.65, cc=CC_HOL):
    y, m = map(int, ym.split("-"))
    last = calendar.monthrange(y, m)[1]
    lines = []
    ref = ref0
    for _ in range(n):
        s = rng.choice(sups)
        day = date(y, m, rng.randrange(1, last + 1))
        while day.weekday() >= 5:
            day -= timedelta(days=1)
        if rng.random() < small_share:
            net = money(rng.uniform(12, 499))
        else:
            net = money(rng.lognormvariate(7.4, 1.1) + 500)
        vat_rate = Decimal("0") if s["type"] in ("CHARITY", "PUBLIC_BODY", "INDIVIDUAL") or rng.random() < .2 else Decimal("0.2")
        vat = money(net * vat_rate)
        c = rng.choice(cc)
        sj = rng.choice(SUBJ)
        lines.append(dict(ref=str(ref), date=day, no=s["no"], lname=s["name"], cc=c[0], ccn=c[1], sj=sj[0], sjn=sj[1],
                          net=net, vat=vat, gross=net + vat, doc="INV", inv=f"INV-{rng.randrange(10000, 99999)}",
                          credit_for=""))
        ref += rng.choice((1, 2, 3))
    return lines, ref


HOL_HDR = ["TransRef", "PayDate", "SupplierNo", "SupplierName", "CostCentre", "CostCentreName", "Subjective",
           "SubjectiveName", "Net", "VAT", "Gross", "DocType", "InvoiceRef", "CreditFor"]


def hol_rows(lines):
    out = []
    for l in sorted(lines, key=lambda l: (l["date"], int(l["ref"]))):
        out.append([l["ref"], l["date"].isoformat(), l["no"], l["lname"], l["cc"], l["ccn"], l["sj"], l["sjn"],
                    f"{l['net']:.2f}", f"{l['vat']:.2f}", f"{l['gross']:.2f}", l["doc"], l["inv"], l["credit_for"]])
    return out


MAR_HDR = ["Doc No", "Paid", "Vendor", "Vendor Name", "Service", "Category", "Category Code", "Amount Net", "Tax",
           "Amount Gross", "Type", "Vendor Inv"]


def uk_money(d):
    return f"{d:,.2f}"


def mar_rows(lines):
    out = []
    for l in sorted(lines, key=lambda l: (l["date"], l["ref"])):
        out.append([l["ref"], l["date"].strftime("%d/%m/%Y"), l["no"], l["lname"], l["ccn"], l["sjn"], l["sj"],
                    uk_money(l["net"]), uk_money(l["vat"]), uk_money(l["gross"]),
                    "Credit" if l["doc"] == "CRN" else "Invoice", l["inv"]])
    return out


# ------------------------------------------------------------------------------------------ reference publication
HOL_PUB = ["Body Name", "Body", "Date", "Transaction Number", "Net Amount", "Supplier Name", "Supplier ID",
           "Expense Area", "Expense Type", "Expense Code"]
MAR_PUB = ["Organisation", "Payment Date", "Reference", "Amount excl VAT", "VAT", "Amount incl VAT", "Supplier",
           "Supplier Reference", "Service Area", "Expenditure Category"]
HOL_NAME, MAR_NAME = "Hollins Vale District Council", "Marshby District Council"
HOL_RED, MAR_RED = "REDACTED - PERSONAL DATA", "Redacted personal data"


def netted(lines, netting):
    """apply the s6 netting rule: same-month credit notes fold into their invoice"""
    if not netting:
        return [dict(l) for l in lines], []
    by_ref = {l["ref"]: dict(l) for l in lines}
    pairs = []
    out = []
    for l in lines:
        if l["doc"] == "CRN" and l["credit_for"] in by_ref:
            inv = by_ref[l["credit_for"]]
            inv["net"] += l["net"]
            inv["vat"] += l["vat"]
            inv["gross"] += l["gross"]
            pairs.append((l["credit_for"], l["ref"]))
    for l in lines:
        if l["doc"] == "CRN" and l["credit_for"] in by_ref:
            continue
        out.append(by_ref[l["ref"]] if l["ref"] in by_ref else l)
    return out, pairs


def publish(lines, council, regs, netting=False, pub_id=None, cards=None, mcc_col=False):
    """-> (rows, redaction log rows). Threshold: Hollins net > 500, Marshby gross > 500 (absolute value)."""
    lines, _ = netted(lines, netting)
    rows, log = [], []
    for l in lines:
        amt = l["net"] if council == "hollins" else l["gross"]
        if abs(amt) <= 500:
            continue
        ledger = "HOL" if council == "hollins" else "MAR"
        r = reg_type(regs, ledger, l["no"], l["date"])
        name = l["lname"]
        sid = pub_id(l) if pub_id else l["no"]
        if r and r["type"] in PERSONAL:
            log.append([l["ref"], l["no"], r["type"], f"register {r['type_from']}"])
            name, sid = (HOL_RED if council == "hollins" else MAR_RED), ""
        if council == "hollins":
            row = [HOL_NAME, "E07000999", l["date"].strftime("%d/%m/%Y"), l["ref"], f"{l['net']:.2f}", name, sid,
                   l["ccn"], l["sjn"], l["sj"]]
            if mcc_col:
                row.append("")
        else:
            row = [MAR_NAME, l["date"].isoformat(), l["ref"], f"{l['net']:.2f}", f"{l['vat']:.2f}", f"{l['gross']:.2f}",
                   name, sid, l["ccn"], l["sjn"]]
        rows.append(row)
    if cards:
        for c in cards:
            if c["net"] > 500:
                rows.append([HOL_NAME, "E07000999", c["date"].strftime("%d/%m/%Y"), c["ref"], f"{c['net']:.2f}",
                             c["merchant"], "", c["ccn"], "Purchase card", "5901", c["mccd"]])
    return rows, log


def holds(lines, ledger, regs, decided):
    q = {}
    for l in lines:
        if (ledger, l["no"]) in decided:
            continue
        r = reg_type(regs, ledger, l["no"], l["date"])
        if r is None:
            q[l["no"]] = (l["lname"], "not in register")
        elif r["type"] == "UNKNOWN":
            q[l["no"]] = (r["name"], "type unknown")
        elif r["type"] not in PERSONAL and looks_personal(r["name"]):
            q[l["no"]] = (r["name"], "name looks personal")
    return q


REG_HDR = ["ledger", "supplier_no", "name", "type", "type_from", "company_no", "charity_no", "status", "status_from"]


def reg_rows(regs):
    return [[r["ledger"], r["no"], r["name"], r["type"], r["type_from"], r.get("company_no", ""), r.get("charity_no", ""),
             r["status"], r["status_from"]] for r in regs]


def main():
    for p in (SAM, TRU, CHK):
        if os.path.exists(p):
            shutil.rmtree(p)
    rng = random.Random(3939)
    hol, _ = make_suppliers(rng, "HOL", 20011, 150)
    regs = [dict(r, ledger="HOL") for r in hol]
    # a sole trader who incorporated on 15 Nov 2025 (new name from that date)
    inc = next(r for r in regs if r["type"] == "SOLE_TRADER" and " " in r["name"] and len(r["name"].split()) >= 3)
    regs.append(dict(inc, type="COMPANY", type_from="2025-11-15", name=inc["name"].split()[1] + " " + " ".join(inc["name"].split()[2:]) + " Ltd",
                     company_no=f"{rng.randrange(10**7, 10**8):08d}"))
    # a supplier that becomes inactive in January 2026 (contract ended) for the checks pack
    inactive = next(r for r in regs if r["type"] == "COMPANY" and r["no"] not in (inc["no"],))
    regs.append(dict(inactive, status="INACTIVE", status_from="2026-01-01"))
    active_sups = [r for r in hol]
    facts = {"incorporated": {"no": inc["no"], "old": inc["name"], "new": regs[-2]["name"]}}

    # ---- months Oct 2025 .. Jan 2026 for Hollins (only registered, known suppliers; no same-month credit pairs)
    ref = 700100
    months = {}
    for ym, n in (("2025-10", 1500), ("2025-11", 1450)):
        lines, ref = month_lines(rng, ym, active_sups, n, ref)
        months[ym] = lines
    # make sure the incorporated supplier is paid before and after 15 Nov, over threshold
    for ym, day in (("2025-10", date(2025, 10, 8)), ("2025-11", date(2025, 11, 10)), ("2025-11", date(2025, 11, 20))):
        months[ym].append(dict(ref=str(ref), date=day, no=inc["no"], lname=inc["name"] if day < date(2025, 11, 15) else regs[-2]["name"], cc="C4020", ccn="Parks and Open Spaces",
                               sj="4010", sjn="Grounds Maintenance", net=money(1180 + day.day), vat=Decimal("0.00"),
                               gross=money(1180 + day.day), doc="INV", inv=f"INV-{ref}", credit_for=""))
        ref += 1
    # threshold edges in October
    edge = [s for s in hol if s["type"] == "COMPANY"][5]
    for amt in ("500.00", "500.01", "499.99"):
        months["2025-10"].append(dict(ref=str(ref), date=date(2025, 10, 14), no=edge["no"], lname=edge["name"], cc="C5010", ccn="ICT",
                                      sj="5010", sjn="Software Licences", net=Decimal(amt), vat=money(Decimal(amt) * Decimal("0.2")),
                                      gross=Decimal(amt) + money(Decimal(amt) * Decimal("0.2")), doc="INV", inv=f"INV-{ref}", credit_for=""))
        facts.setdefault("edges", {})[amt] = str(ref)
        ref += 1
    # a standalone credit note over the threshold (invoice in an earlier month) and one under
    for amt in ("-1250.00", "-180.00"):
        months["2025-11"].append(dict(ref=str(ref), date=date(2025, 11, 26), no=edge["no"], lname=edge["name"], cc="C5010", ccn="ICT",
                                      sj="5010", sjn="Software Licences", net=Decimal(amt), vat=Decimal("0.00"), gross=Decimal(amt),
                                      doc="CRN", inv=f"CN-{ref}", credit_for="699871"))
        facts.setdefault("credits_nov", {})[amt] = str(ref)
        ref += 1

    for ls in months.values():   # finance renamed the supplier in the ledger when it incorporated
        for l in ls:
            if l["no"] == inc["no"] and l["date"] >= date(2025, 11, 15):
                l["lname"] = regs[-2]["name"]
    for s_ in hol:
        if s_["no"] == inc["no"]:
            s_["name"] = regs[-2]["name"]
    w(f"{SAM}/ledger/hollins/ap-2025-10.csv", csv_text(HOL_HDR, hol_rows(months["2025-10"])))
    w(f"{SAM}/ledger/hollins/ap-2025-11.csv", csv_text(HOL_HDR, hol_rows(months["2025-11"])))
    # Rhodri's hand list (s1): suppliers redacted in October
    oct_personal = sorted({l["no"] for l in months["2025-10"] if reg_type(regs, "HOL", l["no"], l["date"])["type"] in PERSONAL})
    w(f"{SAM}/notes/redaction-list.txt", "# Suppliers whose names must never be published (checked by hand each month). Supplier numbers.\n"
      + "\n".join(oct_personal) + "\n")
    seed = [r for r in regs]
    w(f"{SAM}/register/suppliers.csv", csv_text(REG_HDR, reg_rows(seed)))

    pub_oct, log_oct = publish(months["2025-10"], "hollins", regs)
    pub_nov, log_nov = publish(months["2025-11"], "hollins", regs)
    w(f"{TRU}/s1_hollins_2025-10.csv", csv_text(HOL_PUB, pub_oct, crlf=False))
    w(f"{TRU}/s2_hollins_2025-11.csv", csv_text(HOL_PUB, pub_nov, crlf=False))
    w(f"{TRU}/s2_redactions_2025-11.txt", "\n".join(r[0] for r in log_nov) + "\n")
    facts["s1"] = {"rows": len(pub_oct), "net_total": f"{sum(Decimal(r[4]) for r in pub_oct):.2f}",
                   "redacted": sum(1 for r in pub_oct if r[5] == HOL_RED)}
    facts["s2"] = {"rows": len(pub_nov), "redacted": len(log_nov)}

    # ---- s3 December: new suppliers, UNKNOWN types, personal-looking company names
    dec, ref = month_lines(rng, "2025-12", active_sups, 1400, ref)
    newsup = []
    no = 39001
    for k in range(4):
        newsup.append(dict(no=str(no + k * 4), name=f"{rng.choice(CO_A)} {rng.choice(CO_B)} Ltd", reg=None))
    newsup.append(dict(no=str(no + 20), name=f"{FIRST[3]} {LAST[7]}", reg=None))
    newsup.append(dict(no=str(no + 24), name=f"{FIRST[9]} {LAST[2]} t/a Valeside Lettings", reg=None))
    unk = []
    for k in range(2):
        nm = f"{rng.choice(CO_A)} {rng.choice(['Associates', 'Partners', 'Supplies'])}"
        regs.append(dict(ledger="HOL", no=str(no + 40 + k * 3), name=nm, type="UNKNOWN", type_from="2025-12-01",
                         company_no="", charity_no="", status="ACTIVE", status_from="2025-12-01"))
        unk.append(regs[-1])
    pers = []
    for k, nm in enumerate((f"Mrs {FIRST[1][0]} {LAST[11]}", f"{FIRST[5]} {LAST[4]} t/a Northmoor Removals")):
        regs.append(dict(ledger="HOL", no=str(no + 60 + k * 3), name=nm, type="COMPANY", type_from="2025-12-01",
                         company_no=f"{rng.randrange(10**7, 10**8):08d}", charity_no="", status="ACTIVE", status_from="2025-12-01"))
        pers.append(regs[-1])
    for s in newsup + [dict(no=r["no"], name=r["name"]) for r in unk + pers]:
        for k in range(2):
            dec.append(dict(ref=str(ref), date=date(2025, 12, 3 + k * 7), no=s["no"], lname=s["name"], cc="C2030",
                            ccn="Temporary Accommodation", sj="5401", sjn="Bed and Breakfast", net=money(640 + 37 * k + int(s["no"]) % 50),
                            vat=Decimal("0.00"), gross=money(640 + 37 * k + int(s["no"]) % 50), doc="INV", inv=f"INV-{ref}", credit_for=""))
            ref += 1
    w(f"{SAM}/ledger/hollins/ap-2025-12.csv", csv_text(HOL_HDR, hol_rows(dec)))
    # the seed register gains the December entries (UNKNOWN and the two personal-looking companies) as finance keyed them
    w(f"{SAM}/register/suppliers-2025-12-additions.csv", csv_text(REG_HDR, reg_rows(unk + pers)))
    q = holds(dec, "HOL", regs, set())
    w(f"{TRU}/s3_queue_2025-12.txt", "\n".join(sorted(q)) + "\n")
    decisions = {}
    dtypes = ["COMPANY", "COMPANY", "COMPANY", "COMPANY", "INDIVIDUAL", "SOLE_TRADER", "COMPANY", "CHARITY", "INDIVIDUAL", "SOLE_TRADER"]
    order = [s["no"] for s in newsup] + [r["no"] for r in unk + pers]
    for no_, t in zip(order, dtypes):
        decisions[no_] = t
    names = {s["no"]: s["name"] for s in newsup}
    names.update({r["no"]: r["name"] for r in unk + pers})
    regs_dec = list(regs)
    for no_, t in decisions.items():
        regs_dec.append(dict(ledger="HOL", no=no_, name=names[no_], type=t, type_from="2025-12-01", company_no="", charity_no="",
                             status="ACTIVE", status_from="2025-12-01"))
    pub_dec, log_dec = publish(dec, "hollins", regs_dec)
    w(f"{TRU}/s3_hollins_2025-12.csv", csv_text(HOL_PUB, pub_dec, crlf=False))
    dec_lines = "\n".join(f"2026-01-06 decide hollins {n} {t} reviewed by Rhodri against Companies House / council records"
                          for n, t in decisions.items())
    w(f"{CHK}/scripts/s3_blocked.scr", """# December with new and doubtful suppliers: publishing must wait for review
2026-01-05 register register/suppliers-2025-12-additions.csv
2026-01-05 ledger hollins ledger/hollins/ap-2025-12.csv
2026-01-05 publish hollins 2025-12
""")
    w(f"{CHK}/scripts/s3_decided.scr", f"""# December after review decisions
2026-01-05 register register/suppliers-2025-12-additions.csv
2026-01-05 ledger hollins ledger/hollins/ap-2025-12.csv
2026-01-05 publish hollins 2025-12
{dec_lines}
2026-01-07 publish hollins 2025-12
""")
    # January: some December suppliers again + two brand new -> decisions reused
    jan, ref = month_lines(rng, "2026-01", active_sups, 1400, ref)
    again = order[:3] + order[6:8]
    jan_new = [dict(no="39101", name=f"{FIRST[12]} {LAST[14]}"), dict(no="39105", name="Copperleaf Lettings Ltd")]
    for s in [dict(no=n, name=names[n]) for n in again] + jan_new:
        jan.append(dict(ref=str(ref), date=date(2026, 1, 12), no=s["no"], lname=s["name"], cc="C2030", ccn="Temporary Accommodation",
                        sj="5401", sjn="Bed and Breakfast", net=money(720 + int(s["no"]) % 40), vat=Decimal("0.00"),
                        gross=money(720 + int(s["no"]) % 40), doc="INV", inv=f"INV-{ref}", credit_for=""))
        ref += 1
    # duplicates / split invoices / inactive supplier for the s9 checks pack (January part)
    dup_sup = [s for s in hol if s["type"] == "COMPANY"][20]
    plant = []
    for k, (d1, d2, amt, same_inv) in enumerate(((5, 19, "2340.00", True), (8, 15, "875.50", False))):
        inv = f"INV-D{k}"
        for dd in (d1, d2):
            plant.append(("dup", dict(ref=str(ref), date=date(2026, 1, dd), no=dup_sup["no"], lname=dup_sup["name"], cc="C5020", ccn="Finance",
                                      sj="5101", sjn="Consultants Fees", net=Decimal(amt), vat=money(Decimal(amt) * Decimal("0.2")),
                                      gross=Decimal(amt) + money(Decimal(amt) * Decimal("0.2")), doc="INV",
                                      inv=inv if same_inv else f"INV-D{k}{dd}", credit_for="")))
            ref += 1
    split_sup = [s for s in hol if s["type"] == "COMPANY"][31]
    for dd, amt in ((13, "480.00"), (14, "460.00"), (16, "395.00")):
        plant.append(("split", dict(ref=str(ref), date=date(2026, 1, dd), no=split_sup["no"], lname=split_sup["name"], cc="C4010",
                                    ccn="Leisure Centres", sj="5001", sjn="Equipment Purchase", net=Decimal(amt),
                                    vat=money(Decimal(amt) * Decimal("0.2")), gross=Decimal(amt) + money(Decimal(amt) * Decimal("0.2")),
                                    doc="INV", inv=f"INV-S{dd}", credit_for="")))
        ref += 1
    plant.append(("inactive", dict(ref=str(ref), date=date(2026, 1, 21), no=inactive["no"], lname=inactive["name"], cc="C1010",
                                   ccn="Waste and Recycling", sj="5201", sjn="Contract Payments", net=Decimal("3120.00"),
                                   vat=Decimal("624.00"), gross=Decimal("3744.00"), doc="INV", inv="INV-X1", credit_for="")))
    ref += 1
    # decoy: same supplier and amount 40 days apart is not a duplicate (Dec 1 vs Jan 10)
    jan += [p[1] for p in plant]
    # card extract for January (s5)
    cards = []
    merchants = [("Bluebell Office Supplies", "5943", "Stationery stores"), ("Valeside Hire Centre", "7394", "Equipment rental"),
                 ("Ironbridge Rail", "4112", "Passenger railways"), ("Kestrel Software Store", "5734", "Computer software stores"),
                 ("Riverside Hotel", "7011", "Hotels and motels"), ("Granite Fuel Stop", "5541", "Service stations")]
    cref = 1
    for k in range(80):
        mname, mcc, mccd = rng.choice(merchants)
        net = money(rng.uniform(8, 300)) if k % 6 else money(rng.uniform(520, 1900))
        c = rng.choice(CC_HOL)
        cards.append(dict(ref=f"PC{2601:04d}-{cref:03d}", date=date(2026, 1, rng.randrange(2, 30)), merchant=mname, mcc=mcc, mccd=mccd,
                          net=net, vat=money(net * Decimal("0.2")), ccn=c[1], holder=f"{rng.choice(FIRST)} {rng.choice(LAST)}"))
        cref += 1
    cards.sort(key=lambda c: (c["date"], c["ref"]))
    CARD_HDR = ["CardTxnId", "TxnDate", "Merchant", "MCC", "MCCDescription", "Net", "VAT", "Gross", "CostCentreName", "Cardholder"]
    w(f"{SAM}/cards/hollins-card-2026-01.csv", csv_text(CARD_HDR, [[c["ref"], c["date"].isoformat(), c["merchant"], c["mcc"], c["mccd"],
                                                                     f"{c['net']:.2f}", f"{c['vat']:.2f}", f"{c['net'] + c['vat']:.2f}",
                                                                     c["ccn"], c["holder"]] for c in cards]))
    w(f"{SAM}/ledger/hollins/ap-2026-01.csv", csv_text(HOL_HDR, hol_rows(jan)))
    jq = holds(jan, "HOL", regs_dec, set())
    w(f"{TRU}/s3_queue_2026-01_after_dec.txt", "\n".join(sorted(jq)) + "\n")
    w(f"{CHK}/scripts/s3_reuse.scr", f"""# December decided, then January: only the two new suppliers should need review
2026-01-05 register register/suppliers-2025-12-additions.csv
2026-01-05 ledger hollins ledger/hollins/ap-2025-12.csv
{dec_lines}
2026-01-07 publish hollins 2025-12
2026-02-04 ledger hollins ledger/hollins/ap-2026-01.csv
2026-02-04 publish hollins 2026-01
""")
    facts["s3"] = {"queue": {n: q[n][1] for n in sorted(q)}, "jan_queue": sorted(jq), "rows": len(pub_dec)}

    # ---- s4 Marshby (partner council), December
    mar, _ = make_suppliers(random.Random(4242), "MAR", 50003, 90)
    mregs = [dict(r, ledger="MAR") for r in mar]
    mlines, _ = month_lines(rng, "2025-12", mar, 1100, 880001, small_share=.6,
                            cc=[("M10", "Environmental Services"), ("M20", "Housing"), ("M30", "Planning"), ("M40", "Leisure"),
                                ("M50", "Corporate Services")])
    for l in mlines:
        l["ref"] = f"MDC{l['ref']}"
    # threshold basis is gross: one at net 450 / gross 540 (published) and one net 520 / gross 520 (published) and net 499 gross 499 (not)
    s0 = [s for s in mar if s["type"] == "COMPANY"][2]
    for k, (net, vat) in enumerate((("450.00", "90.00"), ("520.00", "0.00"), ("499.00", "0.00"), ("420.00", "80.00"))):
        mlines.append(dict(ref=f"MDC89{k:04d}", date=date(2025, 12, 9), no=s0["no"], lname=s0["name"], cc="M50", ccn="Corporate Services",
                           sj="5020", sjn="Printing and Stationery", net=Decimal(net), vat=Decimal(vat),
                           gross=Decimal(net) + Decimal(vat), doc="INV", inv=f"V{k}", credit_for=""))
    w(f"{SAM}/ledger/marshby/payments-dec-2025.csv", csv_text(MAR_HDR, mar_rows(mlines), delim=";"))
    w(f"{SAM}/register/marshby-suppliers.csv", csv_text(REG_HDR, reg_rows(mregs)))
    allregs = regs_dec + mregs
    pub_mar, log_mar = publish(mlines, "marshby", allregs)
    w(f"{TRU}/s4_marshby_2025-12.csv", csv_text(MAR_PUB, pub_mar, crlf=False))
    facts["s4"] = {"rows": len(pub_mar), "gross_edge": ["MDC890000", "MDC890001"], "not": ["MDC890002", "MDC890003"],
                   "redacted": len(log_mar)}

    # ---- s5 history + cards: publish October, then a corrected October extract
    oct_c = [dict(l) for l in months["2025-10"]]
    changed = []
    big = [l for l in oct_c if l["net"] > 900 and reg_type(regs, "HOL", l["no"], l["date"])["type"] == "COMPANY"]
    big[3]["net"] = big[3]["net"] + Decimal("100.00")
    big[3]["gross"] = big[3]["net"] + big[3]["vat"]
    changed.append(big[3]["ref"])
    big[7]["cc"], big[7]["ccn"] = "C5030", "Legal and Democratic"
    changed.append(big[7]["ref"])
    removed = big[11]["ref"]
    oct_c = [l for l in oct_c if l["ref"] != removed]
    added = dict(big[1], ref="700099", date=date(2025, 10, 30), inv="INV-LATE")
    oct_c.append(added)
    w(f"{SAM}/ledger/hollins/ap-2025-10-corrected.csv", csv_text(HOL_HDR, hol_rows(oct_c)))
    pub_oct2, _ = publish(oct_c, "hollins", regs)
    w(f"{TRU}/s5_hollins_2025-10_v2.csv", csv_text(HOL_PUB, pub_oct2, crlf=False))
    w(f"{CHK}/scripts/s5_correction.scr", """# October published, then finance sends a corrected October extract
2025-11-06 ledger hollins ledger/hollins/ap-2025-10.csv
2025-11-06 publish hollins 2025-10
2026-01-20 ledger hollins ledger/hollins/ap-2025-10-corrected.csv
2026-01-20 publish hollins 2025-10
""")
    w(f"{CHK}/scripts/s5_republish_same.scr", """# October published, then the same extract loaded and published again (nothing changed)
2025-11-06 ledger hollins ledger/hollins/ap-2025-10.csv
2025-11-06 publish hollins 2025-10
2025-11-20 ledger hollins ledger/hollins/ap-2025-10.csv
2025-11-20 publish hollins 2025-10
""")
    w(f"{SAM}/notes/correction-2025-10.txt", f"""From: Accounts payable (shared finance service)
To: Rhodri
Date: 19 January 2026

October needs correcting: one payment was keyed £100 short ({changed[0]}), one was coded to the wrong cost
centre ({changed[1]} is Legal and Democratic), {removed} was reversed (paid in error to the wrong supplier) and a late
batch payment (700099) was posted back into October. Corrected extract attached (ap-2025-10-corrected.csv).
""")
    pub_jan_cards, _ = publish(jan, "hollins", regs_dec, cards=cards, mcc_col=True)
    w(f"{TRU}/s5_hollins_2026-01_cards.csv", csv_text(HOL_PUB + ["Merchant Category"], pub_jan_cards, crlf=False))
    w(f"{CHK}/scripts/s5_cards.scr", f"""# January with the purchase-card extract in the same file
2026-01-05 register register/suppliers-2025-12-additions.csv
{dec_lines.replace('2026-01-06', '2026-01-05')}
2026-02-04 ledger hollins ledger/hollins/ap-2026-01.csv
2026-02-04 card hollins cards/hollins-card-2026-01.csv
2026-02-04 decide hollins 39101 INDIVIDUAL reviewed by Rhodri
2026-02-04 decide hollins 39105 COMPANY reviewed by Rhodri
2026-02-05 publish hollins 2026-01
""")
    # the reference above used regs_dec without 39101/39105 decisions: add them
    regs_jan = regs_dec + [dict(ledger="HOL", no="39101", name=jan_new[0]["name"], type="INDIVIDUAL", type_from="2026-01-01", company_no="",
                                charity_no="", status="ACTIVE", status_from="2026-01-01"),
                           dict(ledger="HOL", no="39105", name="Copperleaf Lettings Ltd", type="COMPANY", type_from="2026-01-01",
                                company_no="", charity_no="", status="ACTIVE", status_from="2026-01-01")]
    pub_jan_cards, _ = publish(jan, "hollins", regs_jan, cards=cards, mcc_col=True)
    w(f"{TRU}/s5_hollins_2026-01_cards.csv", csv_text(HOL_PUB + ["Merchant Category"], pub_jan_cards, crlf=False))
    facts["s5"] = {"changed": changed, "removed": removed, "added": "700099",
                   "card_rows": sum(1 for c in cards if c["net"] > 500), "jan_rows": len(pub_jan_cards)}

    # ---- s6 February with same-month credit notes; the complaint
    feb, ref = month_lines(rng, "2026-02", active_sups, 1400, ref)
    pairs = []
    cos = [s for s in hol if s["type"] == "COMPANY"]
    for k, (inv_amt, cr_amt) in enumerate((("5200.00", "-300.00"), ("620.00", "-200.00"), ("1800.00", "-450.00"),
                                          ("2400.00", "-2400.00"), ("980.00", "-120.00"))):
        s = cos[40 + k]
        iref = str(ref)
        feb.append(dict(ref=iref, date=date(2026, 2, 4 + k), no=s["no"], lname=s["name"], cc="C1020", ccn="Street Cleansing", sj="4001",
                        sjn="Repairs and Maintenance", net=Decimal(inv_amt), vat=Decimal("0.00"), gross=Decimal(inv_amt), doc="INV",
                        inv=f"INV-F{k}", credit_for=""))
        ref += 1
        feb.append(dict(ref=str(ref), date=date(2026, 2, 18 + k), no=s["no"], lname=s["name"], cc="C1020", ccn="Street Cleansing",
                        sj="4001", sjn="Repairs and Maintenance", net=Decimal(cr_amt), vat=Decimal("0.00"), gross=Decimal(cr_amt),
                        doc="CRN", inv=f"CN-F{k}", credit_for=iref))
        pairs.append((iref, str(ref), inv_amt, cr_amt))
        ref += 1
    w(f"{SAM}/ledger/hollins/ap-2026-02.csv", csv_text(HOL_HDR, hol_rows(feb)))
    pub_feb, _ = publish(feb, "hollins", regs_jan, netting=True)
    w(f"{TRU}/s6_hollins_2026-02.csv", csv_text(HOL_PUB, pub_feb, crlf=False))
    ledger_total = sum(l["net"] for l in feb)
    pub_total = sum(Decimal(r[4]) for r in pub_feb)
    facts["s6"] = {"pairs": pairs, "ledger_net_total": f"{ledger_total:.2f}", "published_net_total": f"{pub_total:.2f}",
                   "below_threshold_total": f"{ledger_total - pub_total:.2f}"}
    w(f"{SAM}/notes/complaint-2026-03.txt", f"""From: an open-data user (forwarded by the transparency inbox)
Date: 9 March 2026
Subject: February spend file does not add up

Your February file shows a payment of £5,200.00 to {cos[40]['name']} (transaction {pairs[0][0]}), but your own
supplier statement in the committee papers shows they were credited £300 the same month. Likewise
{cos[41]['name']} appears at £620.00 though a £200 credit took the net payment under £500. If credits under £500 are
left out while the invoices they reduce are left in, the file overstates what the council spent.

---
Rhodri's note after talking to the chief accountant (10 March): credit notes whose invoice is paid in the same month are
netted into that invoice: the net is published, under the invoice's transaction number and date, if it is over the
threshold; a fully credited invoice disappears. A credit note for an invoice from an earlier month stands alone and is
published if its absolute value is over the threshold. Every month needs a reconciliation: ledger total = published
total + total below the threshold, with the netted pairs listed.
""")

    # ---- s7 March: cards no longer in the spend file
    mar_l, ref = month_lines(rng, "2026-03", active_sups, 1400, ref)
    # checks-pack plants in March: the duplicate's second half 40 days apart decoy and another split group
    mar_plant = []
    mar_plant.append(("decoy", dict(ref=str(ref), date=date(2026, 3, 2), no=dup_sup["no"], lname=dup_sup["name"], cc="C5020", ccn="Finance",
                                    sj="5101", sjn="Consultants Fees", net=Decimal("2340.00"), vat=Decimal("468.00"), gross=Decimal("2808.00"),
                                    doc="INV", inv="INV-M1", credit_for="")))
    ref += 1
    split2 = cos[55]
    for dd, amt in ((9, "490.00"), (11, "250.00")):
        mar_plant.append(("split", dict(ref=str(ref), date=date(2026, 3, dd), no=split2["no"], lname=split2["name"], cc="C4020",
                                        ccn="Parks and Open Spaces", sj="4010", sjn="Grounds Maintenance", net=Decimal(amt),
                                        vat=Decimal("0.00"), gross=Decimal(amt), doc="INV", inv=f"INV-SM{dd}", credit_for="")))
        ref += 1
    mar_plant.append(("inactive", dict(ref=str(ref), date=date(2026, 3, 17), no=inactive["no"], lname=inactive["name"], cc="C1010",
                                       ccn="Waste and Recycling", sj="5201", sjn="Contract Payments", net=Decimal("640.00"),
                                       vat=Decimal("128.00"), gross=Decimal("768.00"), doc="INV", inv="INV-X2", credit_for="")))
    ref += 1
    mar_l += [p[1] for p in mar_plant]
    w(f"{SAM}/ledger/hollins/ap-2026-03.csv", csv_text(HOL_HDR, hol_rows(mar_l)))
    mcards = []
    for k in range(70):
        mname, mcc, mccd = rng.choice(merchants)
        net = money(rng.uniform(8, 300)) if k % 5 else money(rng.uniform(520, 1900))
        c = rng.choice(CC_HOL)
        mcards.append([f"PC2603-{k + 1:03d}", date(2026, 3, rng.randrange(2, 30)).isoformat(), mname, mcc, mccd, f"{net:.2f}",
                       f"{money(net * Decimal('0.2')):.2f}", f"{net + money(net * Decimal('0.2')):.2f}", c[1],
                       f"{rng.choice(FIRST)} {rng.choice(LAST)}"])
    w(f"{SAM}/cards/hollins-card-2026-03.csv", csv_text(CARD_HDR, sorted(mcards, key=lambda r: (r[1], r[0]))))
    pub_mar_h, _ = publish(mar_l, "hollins", regs_jan, netting=True)
    w(f"{TRU}/s7_hollins_2026-03.csv", csv_text(HOL_PUB, pub_mar_h, crlf=False))
    w(f"{SAM}/notes/card-guidance-2026-03.txt", """From: Head of Finance
Date: 24 March 2026
Subject: Purchase card data from April

The updated transparency guidance asks councils to publish procurement-card transactions as their own dataset, every
transaction whatever its value, with merchant category and with cardholder details withheld. The card provider's
programme-management system produces exactly that file each month and we will publish it from there from the March
data onwards. The monthly spend file goes back to payments from the ledger only: no card lines, no merchant category
column. Files already published stay as they are.
""")
    w(f"{CHK}/scripts/s7_march.scr", f"""# March: ledger only (the card provider publishes card data now)
2026-01-05 register register/suppliers-2025-12-additions.csv
{dec_lines.replace('2026-01-06', '2026-01-05')}
2026-02-04 decide hollins 39101 INDIVIDUAL reviewed by Rhodri
2026-02-04 decide hollins 39105 COMPANY reviewed by Rhodri
2026-04-06 ledger hollins ledger/hollins/ap-2026-03.csv
2026-04-06 publish hollins 2026-03
""")
    w(f"{CHK}/scripts/s7_march_with_card_file.scr", f"""# March, with someone importing the March card extract out of habit
2026-01-05 register register/suppliers-2025-12-additions.csv
{dec_lines.replace('2026-01-06', '2026-01-05')}
2026-02-04 decide hollins 39101 INDIVIDUAL reviewed by Rhodri
2026-02-04 decide hollins 39105 COMPANY reviewed by Rhodri
2026-04-06 ledger hollins ledger/hollins/ap-2026-03.csv
2026-04-06 card hollins cards/hollins-card-2026-03.csv
2026-04-06 publish hollins 2026-03
""")

    # ---- s8 April: the new finance system renumbers suppliers from 10001; some numbers collide with old ones
    cont = [s for s in hol if s["type"] in ("COMPANY", "CHARITY", "PUBLIC_BODY")][:60]
    idmap = []
    nn = 10001
    for s in cont:
        idmap.append([s["no"], str(nn), s["name"]])
        nn += 1
    # a new supplier whose new-system number equals an old number of a sole trader (collision)
    st_old = next(s for s in hol if s["type"] == "SOLE_TRADER" and int(s["no"]) > 20011)
    col_no = st_old["no"]
    newco = dict(no=col_no, name="Greenway Grounds Ltd")
    w(f"{SAM}/migration/supplier-id-map.csv", csv_text(["old_supplier_no", "new_supplier_no", "name"], idmap))
    w(f"{SAM}/register/suppliers-2026-04-additions.csv", csv_text(REG_HDR, [["HOL", col_no, "Greenway Grounds Ltd", "COMPANY", "2026-04-01",
                                                                               "15873311", "", "ACTIVE", "2026-04-01"]]))
    apr = []
    for k in range(900):
        s = cont[k % len(cont)] if k % 3 else rng.choice(cont)
        newno = next(m[1] for m in idmap if m[0] == s["no"])
        day = date(2026, 4, 1 + k % 29)
        while day.weekday() >= 5:
            day -= timedelta(days=1)
        net = money(rng.uniform(12, 499)) if rng.random() < .6 else money(rng.lognormvariate(7.4, 1.0) + 500)
        c, sj = rng.choice(CC_HOL), rng.choice(SUBJ)
        apr.append(dict(ref=f"P{260000 + k * 2}", date=day, no=newno, lname=s["name"], cc=c[0], ccn=c[1], sj=sj[0], sjn=sj[1],
                        net=net, vat=Decimal("0.00"), gross=net, doc="INV", inv=f"N{k}", credit_for="", old=s["no"]))
    for k in range(3):
        apr.append(dict(ref=f"P{269000 + k}", date=date(2026, 4, 8 + k * 7), no=col_no, lname="Greenway Grounds Ltd", cc="C4020",
                        ccn="Parks and Open Spaces", sj="4010", sjn="Grounds Maintenance", net=money(1450 + 80 * k), vat=Decimal("0.00"),
                        gross=money(1450 + 80 * k), doc="INV", inv=f"GG{k}", credit_for="", old=None))
    NEW_HDR = ["PaymentId", "PaymentDate", "VendorId", "VendorName", "CostCentre", "CostCentreName", "Account", "AccountName",
               "NetAmount", "TaxAmount", "GrossAmount", "DocumentType", "VendorInvoice", "CreditsPayment"]
    w(f"{SAM}/ledger/hollins/payments-2026-04-newsystem.csv",
      csv_text(NEW_HDR, [[l["ref"], l["date"].isoformat(), l["no"], l["lname"], l["cc"], l["ccn"], l["sj"], l["sjn"], f"{l['net']:.2f}",
                          f"{l['vat']:.2f}", f"{l['gross']:.2f}", "Invoice", l["inv"], ""] for l in sorted(apr, key=lambda l: (l["date"], l["ref"]))]))
    regs_apr = regs_jan + [dict(ledger="HOL", no=col_no, name="Greenway Grounds Ltd", type="COMPANY", type_from="2026-04-01", company_no="",
                                charity_no="", status="ACTIVE", status_from="2026-04-01")]
    # period scoping: from 2026-04-01 a new-system number maps to the old supplier (continuing) or is a new supplier.
    newmap = {m[1]: m[0] for m in idmap}

    def apr_view(l):
        v = dict(l)
        if l["old"]:
            v["no"] = l["old"]
        return v
    apr_v = [apr_view(l) for l in apr]

    def pub_id(l):
        return l["no"] if l.get("old") is not None or l["no"] in newmap.values() else ("N" + l["no"])

    rows_apr = []
    for l in apr:
        if abs(l["net"]) <= 500:
            continue
        if l["old"]:
            r = reg_type(regs_apr, "HOL", l["old"], l["date"])
            sid = l["old"]
        else:
            r = {"name": "Greenway Grounds Ltd", "type": "COMPANY"}
            sid = "N" + l["no"]
        name = r["name"]
        if r["type"] in PERSONAL:
            name, sid = HOL_RED, ""
        rows_apr.append([HOL_NAME, "E07000999", l["date"].strftime("%d/%m/%Y"), l["ref"], f"{l['net']:.2f}", name, sid, l["ccn"], l["sjn"], l["sj"]])
    w(f"{TRU}/s8_hollins_2026-04.csv", csv_text(HOL_PUB, rows_apr, crlf=False))
    w(f"{SAM}/notes/migration-2026-04.txt", f"""From: Finance systems (shared service)
Date: 2 May 2026
Subject: New finance system live 1 April: supplier numbers

The new system numbered suppliers from 10001. Continuing suppliers are in migration/supplier-id-map.csv (old number,
new number). New suppliers set up since 1 April only have new numbers, and some of those are numbers the old system
also used for a different supplier (for example {col_no}: in the old system a sole trader, in the new one Greenway
Grounds Ltd, set up 1 April, register additions attached). The April payments extract is in the new system's layout
(payments-2026-04-newsystem.csv).

Rhodri: published Supplier IDs must stay stable for the people who track suppliers over time. Continuing suppliers keep
the ID we have always published (their old number); suppliers new in the new system are published as N + new number.
Never let one published ID stand for two suppliers.
""")
    w(f"{CHK}/scripts/s8_april.scr", f"""# October published from the old system, then April in the new finance system
2025-11-06 ledger hollins ledger/hollins/ap-2025-10.csv
2025-11-06 publish hollins 2025-10
2026-01-05 register register/suppliers-2025-12-additions.csv
{dec_lines.replace('2026-01-06', '2026-01-05')}
2026-05-02 register register/suppliers-2026-04-additions.csv
2026-05-02 idmap migration/supplier-id-map.csv
2026-05-04 ledger hollins ledger/hollins/payments-2026-04-newsystem.csv
2026-05-04 publish hollins 2026-04
""")
    facts["s8"] = {"collision_no": col_no, "old_sole_trader": st_old["name"], "continuing_example": idmap[0],
                   "rows": len(rows_apr)}

    # ---- s9 quarterly checks pack Q4 of 2025-26 (Jan-Mar 2026)
    q_lines = jan + feb + mar_l
    dups, splits, inact = [], [], []
    by_sup = {}
    for l in q_lines:
        if l["doc"] == "INV":
            by_sup.setdefault(l["no"], []).append(l)
    for no_, ls in by_sup.items():
        ls.sort(key=lambda l: (l["date"], l["ref"]))
        for i, a in enumerate(ls):
            for b in ls[i + 1:]:
                if a["gross"] == b["gross"] and (a["inv"] == b["inv"] or (b["date"] - a["date"]).days <= 14):
                    dups.append((a["ref"], b["ref"]))
    by_key = {}
    for l in q_lines:
        if l["doc"] == "INV" and l["net"] <= 500:
            by_key.setdefault((l["no"], l["cc"], l["sj"]), []).append(l)
    for key, ls in sorted(by_key.items()):
        ls.sort(key=lambda l: (l["date"], l["ref"]))
        used = set()
        for i, a in enumerate(ls):
            if a["ref"] in used:
                continue
            grp = [b for b in ls[i:] if b["ref"] not in used and (b["date"] - a["date"]).days <= 3]
            if len(grp) >= 2 and sum(b["net"] for b in grp) > 500:
                splits.append([b["ref"] for b in grp])
                used |= {b["ref"] for b in grp}
    for l in q_lines:
        if reg_status(regs_jan, "HOL", l["no"], l["date"]) == "INACTIVE":
            inact.append(l["ref"])
    planted_dups = [p[1]["ref"] for p in plant if p[0] == "dup"]
    w(f"{TRU}/s9_duplicates.txt", "\n".join(x for p in dups for x in p) + "\n")
    w(f"{TRU}/s9_splits.txt", "\n".join(x for g in splits for x in g) + "\n")
    w(f"{TRU}/s9_inactive.txt", "\n".join(inact) + "\n")
    facts["s9"] = {"duplicates": dups, "split_groups": splits, "inactive": inact, "planted_dups": planted_dups,
                   "decoy": mar_plant[0][1]["ref"]}
    w(f"{SAM}/notes/checks-pack-request.txt", """From: Internal audit
Date: 7 April 2026
Subject: Quarterly checks on published spend

Each quarter, before the third month is published, please run three checks across the quarter's ledger extracts and
send us the results (one CSV, columns check,transaction,supplier_no,detail):
1. possible duplicate payments: same supplier and same gross amount, with the same invoice reference or paid within
   14 days of each other;
2. invoices split under the threshold: two or more invoices from one supplier with the same cost centre and expense
   code, each £500 net or less, paid within 3 days of the first, together over £500 net;
3. payments to suppliers marked INACTIVE in the register on the payment date.
""")
    w(f"{CHK}/scripts/s9_quarter.scr", f"""# Q4 2025-26: January to March loaded, checks run
2026-01-05 register register/suppliers-2025-12-additions.csv
{dec_lines.replace('2026-01-06', '2026-01-05')}
2026-02-04 decide hollins 39101 INDIVIDUAL reviewed by Rhodri
2026-02-04 decide hollins 39105 COMPANY reviewed by Rhodri
2026-04-06 ledger hollins ledger/hollins/ap-2026-01.csv
2026-04-06 ledger hollins ledger/hollins/ap-2026-02.csv
2026-04-06 ledger hollins ledger/hollins/ap-2026-03.csv
2026-04-07 checks hollins 2026-Q1
""")

    # ---- s10 May: staged pipeline, a hold mid-way
    may, ref = month_lines(rng, "2026-05", cont, 900, 0)
    for l in may:
        l["old"] = l["no"]
        l["no"] = next(m[1] for m in idmap if m[0] == l["no"])
        l["ref"] = f"P{270000 + int(l['ref'])}"
    may.append(dict(ref="P279900", date=date(2026, 5, 13), no="10777", lname="Hartley Mobility Aids", cc="C2010", ccn="Housing Options",
                    sj="5001", sjn="Equipment Purchase", net=Decimal("2380.00"), vat=Decimal("0.00"), gross=Decimal("2380.00"), doc="INV",
                    inv="HMA-1", credit_for="", old=None))
    w(f"{SAM}/ledger/hollins/payments-2026-05-newsystem.csv",
      csv_text(NEW_HDR, [[l["ref"], l["date"].isoformat(), l["no"], l["lname"], l["cc"], l["ccn"], l["sj"], l["sjn"], f"{l['net']:.2f}",
                          f"{l['vat']:.2f}", f"{l['gross']:.2f}", "Invoice", l["inv"], ""] for l in sorted(may, key=lambda l: (l["date"], l["ref"]))]))
    rows_may = []
    for l in may:
        if abs(l["net"]) <= 500:
            continue
        if l["old"]:
            r = reg_type(regs_apr, "HOL", l["old"], l["date"])
            sid, name = l["old"], r["name"]
        else:
            sid, name = "N10777", "Hartley Mobility Aids"
        rows_may.append([HOL_NAME, "E07000999", l["date"].strftime("%d/%m/%Y"), l["ref"], f"{l['net']:.2f}", name, sid, l["ccn"], l["sjn"], l["sj"]])
    w(f"{TRU}/s10_hollins_2026-05.csv", csv_text(HOL_PUB, rows_may, crlf=False))
    pre = f"""2026-01-05 register register/suppliers-2025-12-additions.csv
{dec_lines.replace('2026-01-06', '2026-01-05')}
2026-05-02 register register/suppliers-2026-04-additions.csv
2026-05-02 idmap migration/supplier-id-map.csv"""
    w(f"{CHK}/scripts/s10_hold_then_resume.scr", f"""# May: the run stops at review (a new supplier), the decision is made, the run resumes
{pre}
2026-06-03 ledger hollins ledger/hollins/payments-2026-05-newsystem.csv
2026-06-03 run hollins 2026-05
2026-06-04 decide hollins 10777 COMPANY Companies House 14422871
2026-06-04 resume hollins 2026-05
""")
    w(f"{CHK}/scripts/s10_hold_only.scr", f"""# May: the run stops at review
{pre}
2026-06-03 ledger hollins ledger/hollins/payments-2026-05-newsystem.csv
2026-06-03 run hollins 2026-05
""")
    w(f"{CHK}/scripts/s10_straight.scr", f"""# May: decision made before the run
{pre}
2026-06-03 ledger hollins ledger/hollins/payments-2026-05-newsystem.csv
2026-06-03 decide hollins 10777 COMPANY Companies House 14422871
2026-06-03 run hollins 2026-05
""")
    facts["s10"] = {"rows": len(rows_may)}

    # ---- the councils' "about this data" notes and the s1 script
    w(f"{SAM}/docs/hollins-publication-notes.md", """# Hollins Vale District Council: spending over £500 (about this data)

Published monthly under the Local Government Transparency Code. One CSV per month, UTF-8, comma-separated, header row:

| Column | Content |
|---|---|
| Body Name | Hollins Vale District Council |
| Body | E07000999 (our organisation code in the published files) |
| Date | payment date, dd/mm/yyyy |
| Transaction Number | the ledger's transaction reference |
| Net Amount | amount excluding recoverable VAT, two decimals, negative for credits |
| Supplier Name | the supplier's name from our records; personal data replaced by `REDACTED - PERSONAL DATA` |
| Supplier ID | our supplier number; blank when the name is redacted |
| Expense Area | cost centre name |
| Expense Type | subjective (account) name |
| Expense Code | subjective code |

Included: payments whose net amount is over £500 (a payment of exactly £500.00 is not included), and credits whose
net amount is over £500 in absolute value. File name `hollins-spend-YYYY-MM.csv`.
""")
    w(f"{SAM}/docs/marshby-publication-notes.md", """# Marshby District Council: payments to suppliers over £500 (about this data)

Monthly CSV, UTF-8, comma-separated, header row:

| Column | Content |
|---|---|
| Organisation | Marshby District Council |
| Payment Date | yyyy-mm-dd |
| Reference | the ledger's document number |
| Amount excl VAT | two decimals |
| VAT | two decimals |
| Amount incl VAT | two decimals |
| Supplier | supplier name; personal data shown as `Redacted personal data` |
| Supplier Reference | our vendor number; blank when redacted |
| Service Area | the ledger's service |
| Expenditure Category | the ledger's category |

Marshby applies the £500 threshold to the amount including VAT (over £500; exactly £500.00 is not included).
File name `marshby-spend-YYYY-MM.csv`.
""")
    w(f"{SAM}/docs/ledger-extracts.txt", """Ledger extracts (shared finance service)

Hollins Vale: ledger/hollins/ap-YYYY-MM.csv, the AP payments report, comma-separated, ISO dates. DocType INV or CRN;
CreditFor on a credit note is the TransRef of the invoice it credits (empty if unknown).
Marshby: ledger/marshby/payments-mon-YYYY.csv, the old Marshby payments report: semicolon-separated, dd/mm/yyyy dates,
amounts with thousands separators, Type Invoice or Credit.
Supplier register seed: register/suppliers.csv (finance's supplier master plus Rhodri's type column); additions arrive
as register/*-additions.csv. Types: COMPANY, CHARITY, PUBLIC_BODY, SOLE_TRADER, INDIVIDUAL, UNKNOWN; a type applies
from its type_from date; status ACTIVE or INACTIVE from status_from.
""")
    w(f"{SAM}/notes/review-rules.txt", """Rhodri's review rules (agreed with the information governance officer, December 2025)

Hold a supplier's payments for review before publication when:
1. the supplier is not in the register;
2. the register type is UNKNOWN;
3. the register type is not SOLE_TRADER or INDIVIDUAL but the name looks personal: it starts with a title (Mr, Mrs,
   Ms, Miss, Dr, Mx) or contains " t/a ".
A month with any held payment is not published. A review decision (the supplier's type, who decided, a note) is stored
and applies to every later month; it never has to be made twice.
""")
    w(f"{CHK}/scripts/s1_october.scr", """# October from the Hollins ledger
2025-11-06 ledger hollins ledger/hollins/ap-2025-10.csv
2025-11-06 publish hollins 2025-10
""")
    w(f"{CHK}/scripts/s2_november.scr", """# November from the Hollins ledger
2025-12-04 ledger hollins ledger/hollins/ap-2025-11.csv
2025-12-04 publish hollins 2025-11
""")
    w(f"{CHK}/scripts/s4_marshby.scr", """# Marshby's December
2026-01-08 register register/marshby-suppliers.csv
2026-01-08 ledger marshby ledger/marshby/payments-dec-2025.csv
2026-01-08 publish marshby 2025-12
""")
    w(f"{CHK}/scripts/s6_february.scr", f"""# February with same-month credit notes
2026-01-05 register register/suppliers-2025-12-additions.csv
{dec_lines.replace('2026-01-06', '2026-01-05')}
2026-02-04 decide hollins 39101 INDIVIDUAL reviewed by Rhodri
2026-02-04 decide hollins 39105 COMPANY reviewed by Rhodri
2026-03-04 ledger hollins ledger/hollins/ap-2026-02.csv
2026-03-04 publish hollins 2026-02
""")
    w(f"{TRU}/facts.json", json.dumps(facts, indent=1, sort_keys=True, default=str) + "\n")
    print(json.dumps({k: facts[k] for k in ("s1", "s2", "s4", "s5", "s6", "s8", "s10")}, default=str)[:1200])
    print("s3", facts["s3"])
    print("s9", {k: v for k, v in facts["s9"].items()})


if __name__ == "__main__":
    main()
