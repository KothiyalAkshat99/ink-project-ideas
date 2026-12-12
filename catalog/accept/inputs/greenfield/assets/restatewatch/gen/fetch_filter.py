#!/usr/bin/env python3
"""Run ONCE (2026-12-12) to make samples/fsds/<quarter>.zip from the SEC's full quarterly zips. Not part of the normal
build: it needs the 3.6 GB of SEC downloads (gen/source_zips_sha256.txt lists them; fetch with
  curl -A "<your client name and a contact address>" -o <q>.zip https://www.sec.gov/files/dera/data/financial-statement-data-sets/<q>.zip
for 2015q1..2024q4, about one request per second).
Selection: filers with a 10-K or 10-Q in at least 39 of the 40 quarters and SEC filer status large accelerated (afs 1-LAF);
the 40 with the most 10-K/A or 10-Q/A filings, plus 80 more drawn with seed 41. Kept per quarter: their 10-K, 10-Q,
10-K/A and 10-Q/A submissions (sub.txt rows unchanged), num.txt rows for 43 common tags with no segments and no
co-registrant, tag.txt rows for the tags used, pre.txt rows for kept filings and tags, the SEC readme.
Usage: python3 -I gen/fetch_filter.py <dir with SEC zips> <out dir>
"""
import collections
import zipfile, io, csv, sys, os, json, random


def select(SRC):
    pres = collections.defaultdict(set); amend = collections.Counter(); afs = {}
    for fn in sorted(os.listdir(SRC)):
        if not fn.endswith(".zip"): continue
        z = zipfile.ZipFile(os.path.join(SRC, fn))
        with z.open("sub.txt") as f:
            for x in csv.DictReader(io.TextIOWrapper(f, "utf-8", errors="replace"), delimiter="\t"):
                if x["form"] in ("10-K", "10-Q"): pres[x["cik"]].add(fn)
                if x["form"] in ("10-K/A", "10-Q/A"): amend[x["cik"]] += 1
                afs[x["cik"]] = x["afs"]
    lg = [c for c in pres if len(pres[c]) >= 39 and afs[c] == "1-LAF"]
    return {"lg": lg, "amend": dict(amend)}

SRC, OUT = sys.argv[1], sys.argv[2]
c = select(SRC)
rng = random.Random(41)
lg = sorted(c["lg"])
withamd = sorted([k for k in lg if c["amend"].get(k)], key=lambda k: (-c["amend"][k], k))[:40]
rest = sorted(set(lg) - set(withamd))
pick = sorted(withamd + rng.sample(rest, 80))
TAGS = """Revenues RevenueFromContractWithCustomerExcludingAssessedTax SalesRevenueNet CostOfRevenue CostOfGoodsAndServicesSold GrossProfit
OperatingExpenses OperatingIncomeLoss NetIncomeLoss ProfitLoss EarningsPerShareBasic EarningsPerShareDiluted
WeightedAverageNumberOfSharesOutstandingBasic WeightedAverageNumberOfDilutedSharesOutstanding Assets Liabilities AssetsCurrent
LiabilitiesCurrent LiabilitiesAndStockholdersEquity StockholdersEquity CashAndCashEquivalentsAtCarryingValue
CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents LongTermDebtNoncurrent NetCashProvidedByUsedInOperatingActivities
NetCashProvidedByUsedInInvestingActivities NetCashProvidedByUsedInFinancingActivities ResearchAndDevelopmentExpense
SellingGeneralAndAdministrativeExpense IncomeTaxExpenseBenefit
IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest InterestExpense
DepreciationDepletionAndAmortization PaymentsToAcquirePropertyPlantAndEquipment InventoryNet AccountsReceivableNetCurrent Goodwill
PropertyPlantAndEquipmentNet RetainedEarningsAccumulatedDeficit ShareBasedCompensation PaymentsOfDividends
PaymentsForRepurchaseOfCommonStock AccountsPayableCurrent ComprehensiveIncomeNetOfTax EntityCommonStockSharesOutstanding""".split()
TAGS = set(TAGS)
os.makedirs(OUT, exist_ok=True)
json.dump(pick, open(os.path.join(OUT, "_ciks.json"), "w"))
tot = 0
for fn in sorted(os.listdir(SRC)):
    if not fn.endswith(".zip"): continue
    q = fn[:-4]
    z = zipfile.ZipFile(os.path.join(SRC, fn))
    outz = {}
    with z.open("sub.txt") as f:
        lines = io.TextIOWrapper(f, "utf-8", errors="replace").read().split("\n")
    hdr = lines[0].split("\t"); ia, ic, iform = hdr.index("adsh"), hdr.index("cik"), hdr.index("form")
    keep = set(); subl = [lines[0]]
    for ln in lines[1:]:
        if not ln: continue
        p = ln.split("\t")
        if p[ic] in set(pick) and p[iform] in ("10-K", "10-Q", "10-K/A", "10-Q/A"):
            keep.add(p[ia]); subl.append(ln)
    numl = []; usedtags = set()
    with z.open("num.txt") as f:
        it = io.TextIOWrapper(f, "utf-8", errors="replace")
        h = next(it).rstrip("\n"); numl.append(h); hn = h.split("\t")
        ja, jt, jv, js, jc = hn.index("adsh"), hn.index("tag"), hn.index("version"), hn.index("segments"), hn.index("coreg")
        for ln in it:
            p = ln.rstrip("\n").split("\t")
            if p[ja] in keep and p[jt] in TAGS and p[js] == "" and p[jc] == "":
                numl.append(ln.rstrip("\n")); usedtags.add((p[jt], p[jv]))
    tagl = []
    with z.open("tag.txt") as f:
        it = io.TextIOWrapper(f, "utf-8", errors="replace")
        h = next(it).rstrip("\n"); tagl.append(h); ht = h.split("\t")
        for ln in it:
            p = ln.rstrip("\n").split("\t")
            if (p[0], p[1]) in usedtags: tagl.append(ln.rstrip("\n"))
    prel = []
    with z.open("pre.txt") as f:
        it = io.TextIOWrapper(f, "utf-8", errors="replace")
        h = next(it).rstrip("\n"); prel.append(h); hp = h.split("\t")
        ka, kt = hp.index("adsh"), hp.index("tag")
        for ln in it:
            p = ln.rstrip("\n").split("\t")
            if p[ka] in keep and p[kt] in TAGS: prel.append(ln.rstrip("\n"))
    op = os.path.join(OUT, q + ".zip")
    with zipfile.ZipFile(op, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zo:
        for name, ls in (("sub.txt", subl), ("num.txt", numl), ("tag.txt", tagl), ("pre.txt", prel)):
            zi = zipfile.ZipInfo(name, date_time=(2025, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            zo.writestr(zi, "\n".join(ls) + "\n", compresslevel=9)
        zi = zipfile.ZipInfo("readme.htm", date_time=(2025, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
        zo.writestr(zi, z.read("readme.htm") if "readme.htm" in z.namelist() else b"", compresslevel=9)
    sz = os.path.getsize(op); tot += sz
    print(q, len(subl) - 1, len(numl) - 1, len(prel) - 1, sz, flush=True)
print("total", tot)
