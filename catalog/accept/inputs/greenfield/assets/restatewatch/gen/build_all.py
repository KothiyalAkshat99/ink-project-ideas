#!/usr/bin/env python3
"""restatewatch: derived files and truth from the committed SEC extracts (stdlib only, deterministic).

Inputs: samples/fsds/<quarter>.zip (2015q1..2024q4), made once by gen/fetch_filter.py from the SEC Financial Statement
Data Sets (public domain). This script writes the persona's other files (an archived copy of 2016q2 in the
pre-2024 num.txt layout, two model dependency files, notes, the reviewer's three alerts) and truth/restatewatch.json.
Run from the assets folder: python3 -I gen/build_all.py
"""
import collections
import json
import os
import zipfile
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
QS = ["%dq%d" % (y, q) for y in range(2015, 2025) for q in range(1, 5)]
WINDOW = ["2023q1", "2023q2", "2023q3", "2023q4", "2024q1", "2024q2", "2024q3", "2024q4"]


def read_q(q):
    z = zipfile.ZipFile(os.path.join(S, "fsds", q + ".zip"))
    out = {}
    for name in ("sub.txt", "num.txt", "tag.txt", "pre.txt"):
        L = z.read(name).decode("utf-8").split("\n")
        h = L[0].split("\t")
        out[name] = (h, [dict(zip(h, ln.split("\t"))) for ln in L[1:] if ln])
    return out, z


def load(qs):
    sub, facts = {}, collections.defaultdict(list)
    nrows = 0
    for q in qs:
        d, _ = read_q(q)
        for p in d["sub.txt"][1]:
            sub[p["adsh"]] = dict(cik=p["cik"], name=p["name"], form=p["form"], filed=p["filed"], period=p["period"], q=q)
        for p in d["num.txt"][1]:
            nrows += 1
            if p["value"] == "":
                continue
            s = sub[p["adsh"]]
            facts[(s["cik"], p["tag"], p["ddate"], p["qtrs"], p["uom"])].append(
                (s["filed"], p["adsh"], s["form"], Decimal(p["value"])))
    for k in facts:
        facts[k].sort()
    return sub, facts, nrows


def tz(v):
    if v != v.to_integral_value():
        return 0
    v = int(abs(v))
    if v == 0:
        return 0
    k = 0
    while v % 10 == 0:
        v //= 10
        k += 1
    return k


def classify(a, b, tol=None):
    """'rounding' if the rounder value (precision up to millions) is the other rounded; else 'restated'."""
    if tol is not None and abs(a - b) <= tol:
        return "tolerance"
    ka, kb = min(tz(a), 6), min(tz(b), 6)
    hi, lo = (a, b) if ka >= kb else (b, a)
    k = max(ka, kb)
    if k >= 3 and round(lo, -k) == hi:
        return "rounding"
    return "restated"


TOL = {"EarningsPerShareBasic": Decimal("0.005"), "EarningsPerShareDiluted": Decimal("0.005")}


def changes(facts, with_classes=False):
    out = []
    for key, obs in facts.items():
        prev = None
        for o in obs:
            if prev is not None and o[3] != prev[3]:
                c = classify(prev[3], o[3], TOL.get(key[1]) if with_classes else None) if with_classes else "changed"
                out.append((key, prev, o, c))
            prev = o
    out.sort(key=lambda x: (x[2][0], x[0]))
    return out


def fnum(v):
    return format(v.normalize(), "f") if v != v.to_integral_value() else str(int(v))


def main():
    truth = {}
    # ---------------- s1: one quarter
    sub1, facts1, n1 = load(["2024q3"])
    # pick facts for value lookups: 10-Q NetIncomeLoss qtrs 1, Assets qtrs 0, and an EPS
    picks = []
    for key in sorted(facts1):
        cik, tag, ddate, qtrs, uom = key
        obs = facts1[key]
        if tag in ("NetIncomeLoss", "Assets", "EarningsPerShareDiluted") and ddate == "20240630" and len(obs) == 1 \
                and sub1[obs[0][1]]["form"] == "10-Q":
            picks.append(key)
    sel = [next(k for k in picks if k[1] == "NetIncomeLoss" and k[3] == "1"), next(k for k in picks if k[1] == "Assets"),
           next(k for k in picks if k[1] == "EarningsPerShareDiluted" and k[3] == "1")]
    truth["s1"] = {"filings": len(sub1), "num_rows": n1, "lookups": {
        nm: {"cik": k[0], "name": sub1[facts1[k][0][1]]["name"], "tag": k[1], "ddate": k[2], "qtrs": k[3], "uom": k[4],
             "value": fnum(facts1[k][0][3]), "adsh": facts1[k][0][1]} for nm, k in zip(("net_income", "assets", "eps"), sel)},
        "companies": len({s["cik"] for s in sub1.values()})}
    # ---------------- s2/s3: the eight-quarter window
    sub7, facts7, n7 = load(WINDOW[:7])
    subw, factsw, nw = load(WINDOW)
    ch = changes(factsw)
    lineage = max((k for k in facts7 if len({o[3] for o in facts7[k]}) >= 2 and len(facts7[k]) >= 3),
                  key=lambda k: (len(facts7[k]), k))
    truth["s2"] = {"filings": len(sub7), "num_rows": n7, "keys": len(facts7),
                   "lineage_example": {"cik": lineage[0], "name": sub7[facts7[lineage][0][1]]["name"], "tag": lineage[1],
                                       "ddate": lineage[2], "qtrs": lineage[3],
                                       "filings": len(facts7[lineage]),
                                       "first_value": fnum(facts7[lineage][0][3]),
                                       "obs": [{"filed": o[0], "adsh": o[1], "form": o[2], "value": fnum(o[3])}
                                               for o in facts7[lineage]]}}
    by_amend = [c for c in ch if c[2][2].endswith("/A")]
    ex = []
    for c in by_amend + [c for c in ch if not c[2][2].endswith("/A")]:
        if classify(c[1][3], c[2][3]) == "restated" and c[0][1] in ("NetIncomeLoss", "Revenues", "OperatingIncomeLoss",
                                                                    "RevenueFromContractWithCustomerExcludingAssessedTax",
                                                                    "Assets", "StockholdersEquity", "GrossProfit"):
            ex.append(c)
        if len(ex) >= 3:
            break
    truth["s3"] = {"changes": len(ch), "by_amendment": len(by_amend),
                   "first": {"cik": ex[0][0][0], "tag": ex[0][0][1], "ddate": ex[0][0][2], "old": fnum(ex[0][1][3]),
                             "new": fnum(ex[0][2][3]), "old_adsh": ex[0][1][1], "new_adsh": ex[0][2][1]},
                   "examples": [{"cik": c[0][0], "name": subw[c[2][1]]["name"], "tag": c[0][1], "ddate": c[0][2],
                                 "qtrs": c[0][3], "old": fnum(c[1][3]), "old_adsh": c[1][1], "new": fnum(c[2][3]),
                                 "new_adsh": c[2][1], "new_form": c[2][2]} for c in ex]}
    # ---------------- s4: archived 2016q2 in the old layout + 2024q4
    d, z = read_q("2016q2")
    old = os.path.join(S, "archive/2016q2_downloaded_2017-02.zip")
    os.makedirs(os.path.dirname(old), exist_ok=True)
    with zipfile.ZipFile(old, "w", zipfile.ZIP_DEFLATED) as zo:
        for name in ("sub.txt", "tag.txt", "pre.txt"):
            zi = zipfile.ZipInfo(name, date_time=(2017, 2, 14, 9, 30, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zo.writestr(zi, z.read(name), compresslevel=9)
        h, rows = d["num.txt"]
        cols = ["adsh", "tag", "version", "coreg", "ddate", "qtrs", "uom", "value", "footnote"]
        txt = "\t".join(cols) + "\n" + "".join("\t".join(r.get(c, "") for c in cols) + "\n" for r in rows
                                                 if r["segments"] == "")
        zi = zipfile.ZipInfo("num.txt", date_time=(2017, 2, 14, 9, 30, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zo.writestr(zi, txt, compresslevel=9)
    sub4, facts4, n4 = load(["2016q2"])
    k4 = sorted(k for k in facts4 if k[1] == "Revenues" and k[3] == "1" and k[2] == "20160331")[0]
    truth["s4"] = {"old_num_rows": n4, "lookup": {"cik": k4[0], "tag": k4[1], "ddate": k4[2], "qtrs": k4[3],
                                                  "value": fnum(facts4[k4][0][3]), "name": sub4[facts4[k4][0][1]]["name"]}}
    # ---------------- s5: dependency files
    last = {"value_screen": "20240215", "quality_factor": "20240801"}
    changed_after = collections.defaultdict(list)
    for c in ch:
        changed_after[c[0][:3]].append(c)
    # choose facts: some changed after each model's last run, some not
    cand = sorted({c[0][:3] for c in ch if c[0][1] in ("NetIncomeLoss", "Revenues", "OperatingIncomeLoss", "Assets",
                                                       "StockholdersEquity", "NetCashProvidedByUsedInOperatingActivities")})
    stable = sorted({k[:3] for k in factsw if k[1] in ("NetIncomeLoss", "Assets") and len({o[3] for o in factsw[k]}) == 1
                     and len(factsw[k]) >= 2})
    models = {}
    for mi, (mname, lr) in enumerate(sorted(last.items())):
        facts = cand[mi * 7: mi * 7 + 5] + stable[mi * 5: mi * 5 + 4]
        models[mname] = {"last_run": lr, "facts": facts}
    for mname, m in models.items():
        path = os.path.join(S, "models/%s.yaml" % mname)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("# %s - facts this model reads (company CIK, concept, period end)\nmodel: %s\nowner: research\n"
                    "last_run: %s-%s-%s\nfacts:\n" % (mname, mname, m["last_run"][:4], m["last_run"][4:6], m["last_run"][6:]))
            for cik, tag, dd in m["facts"]:
                f.write("  - {cik: %s, concept: %s, period: %s-%s-%s}\n" % (cik, tag, dd[:4], dd[4:6], dd[6:]))
    t5 = {}
    for mname, m in models.items():
        hit = sorted({(c[0][0], c[0][1], c[0][2]) for f3 in m["facts"] for c in changed_after.get(tuple(f3), [])
                      if c[2][0] > m["last_run"]})
        t5[mname] = {"changed": [list(x) for x in hit], "unchanged": [list(x) for x in m["facts"] if tuple(x) not in set(hit)]}
    truth["s5"] = t5
    # ---------------- s6: rounding-only class; the reviewer's three alerts
    chc = changes(factsw, with_classes=True)
    rnd = [c for c in chc if c[3] == "rounding"]
    rev = [rnd[0], rnd[len(rnd) // 2], rnd[-1]]
    with open(os.path.join(S, "notes/reviewer_false_alerts_2025-03.md") if os.path.isdir(os.path.join(S, "notes"))
              else _mk(os.path.join(S, "notes/reviewer_false_alerts_2025-03.md")), "w") as f:
        f.write("# Three alerts that were not restatements (from the team's reviewer, March 2025)\n\n"
                "Each went to a model owner as a restatement. In each, one filing reports the figure rounded (to "
                "thousands or millions) and the other reports it exactly, or rounded differently. Nothing was restated.\n\n"
                "| company (CIK) | concept | period end | earlier filing | value | later filing | value |\n|---|---|---|---|---|---|---|\n")
        for c in rev:
            f.write("| %s (%s) | %s | %s | %s | %s | %s | %s |\n" % (subw[c[2][1]]["name"], c[0][0], c[0][1], c[0][2], c[1][1],
                                                                fnum(c[1][3]), c[2][1], fnum(c[2][3])))
        f.write("\nPlease: a tolerance per concept (EPS moves of half a cent are rounding) and a 'rounding only' class in "
                "reports, kept out of model alerts.\n")
    cnt = collections.Counter(c[3] for c in chc)
    truth["s6"] = {"restated": cnt["restated"], "rounding": cnt["rounding"], "tolerance": cnt["tolerance"],
                   "reviewer": [{"cik": c[0][0], "tag": c[0][1], "ddate": c[0][2], "old_adsh": c[1][1],
                                 "new_adsh": c[2][1]} for c in rev],
                   "restated_examples": truth["s3"]["examples"]}
    # ---------------- s9: all forty quarters
    suba, factsa, na = load(QS)
    cha = changes(factsa, with_classes=True)
    cnta = collections.Counter(c[3] for c in cha)
    truth["s9"] = {"filings": len(suba), "num_rows": na, "restated": cnta["restated"], "rounding": cnta["rounding"],
                   "tolerance": cnta["tolerance"], "companies": len({s["cik"] for s in suba.values()})}
    # ---------------- notes
    for name, text in NOTES.items():
        p = _mk(os.path.join(S, "notes", name))
        with open(p, "w") as f:
            f.write(text)
    os.makedirs(CI, exist_ok=True)
    with zipfile.ZipFile(os.path.join(CI, "broken_quarter.zip"), "w") as zo:
        for name, body in (("sub.txt", "adsh\tcik\tname\tform\n0000000000-24-000001\t1\tTRUNCATED"),
                           ("num.txt", "adsh\ttag\tversion\tddate\n0000000000-24-000001\tAssets\tus-gaap/2024\t2024")):
            zo.writestr(zipfile.ZipInfo(name, date_time=(2025, 1, 1, 0, 0, 0)), body)
    with open(os.path.join(CI, "config_with_dump.toml"), "w") as f:
        f.write('[load]\ndump_per_company_csv = true\ndump_dir = "dumps"\n')
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "restatewatch.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True)
        f.write("\n")


def _mk(p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


NOTES = {
    "backtest_incident_2024-05.txt": """What happened (May 2024)

The value screen's backtest changed overnight. An amended 10-K had revised a prior-period figure for one of the
holdings; the vendor feed picked it up silently, and nobody could say which models read that figure or since when.
We keep our own history of the SEC's Financial Statement Data Sets from now on (one zip per quarter, pre-filtered to
the 120 companies the research models cover).
""",
    "fsds_layout_change.txt": """Layout note (data engineering)

Our archive/2016q2 copy was downloaded in February 2017. The SEC has since republished every quarter in the current
layout: num.txt gained a `segments` column (dimensional facts, e.g. revenue by business segment) between `uom` and
`coreg`, and `coreg` moved after it. Old copy columns:  adsh tag version coreg ddate qtrs uom value footnote
Current columns:  adsh tag version ddate qtrs uom segments coreg value footnote
Our extracts keep only rows with no segment and no co-registrant.
""",
    "dump_folder_2025-06.txt": """Analysts' note, June 2025

The per-company CSV dump after every load: after ten years of quarters the dump folder holds 4,800 files and the
notebooks keep picking up stale ones from earlier loads. Everyone queries the database now. Please replace the dump
with an on-demand export (one company or a list, a date range) and stop writing the folder.
""",
    "query_requests_2025-07.md": """# Queries the analysts run every week (July 2025)

1. latest_value: the latest reported value of a concept for a company and period end.
2. restated_since: every fact restated after a date, with both accessions, for a list of companies.
3. concept_history: one concept for one company, every period end and every filing that reported it.
They want these by name with parameters, CSV or Parquet out, and a history of who ran what.
""",
    "other_teams_2025-10.txt": """From the head of research, October 2025

The fixed-income credit team and the risk team want the dependency watch for their own models, called from their own
Python code. Please make the dependency-file and alert logic a small library with the CLI on top, without changing what
the CLI prints today.
""",
}

if __name__ == "__main__":
    main()
