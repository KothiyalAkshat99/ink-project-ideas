#!/usr/bin/env python3
"""recipediff asset generator (seeded, stdlib only). Run from the assets folder: python3 -I gen/make_all.py [--no-big]
Writes Kwame's observatory/ folder: a synthetic HES-APC-style episode extract, mid-2025 population by district and
ESP2013 band, the ESP2013 weights, the team's recipe format note and recipe versions v14-v17 + juniors' drafts; truth/
holds the answers of an independent reference implementation of the recipe semantics."""
import csv, io, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples", "observatory")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 1415

# European Standard Population 2013 (Eurostat, "Revision of the European Standard Population", 2013), 5-year bands
ESP = [("0-4", 5000), ("5-9", 5500), ("10-14", 5500), ("15-19", 5500), ("20-24", 6000), ("25-29", 6000),
       ("30-34", 6500), ("35-39", 7000), ("40-44", 7000), ("45-49", 7000), ("50-54", 7000), ("55-59", 6500),
       ("60-64", 6000), ("65-69", 5500), ("70-74", 5000), ("75-79", 4000), ("80-84", 2500), ("85-89", 1500),
       ("90+", 1000)]
BANDS = [b for b, _ in ESP]
W = dict(ESP)
DISTRICTS = [("E07999901", "Hallowford", 1.00, 0.012), ("E07999902", "Blackmere", 1.12, 0.105),
             ("E07999903", "Steadley", 0.93, 0.010), ("E07999904", "Orringham", 1.05, 0.015)]
EMERG = ["21", "22", "23", "24", "25", "2A", "2B", "2C", "2D", "28"]
OTHER = ["11", "11", "11", "12", "13", "31", "81", "82"]
PROVIDERS = {"E07999901": "RX1", "E07999902": "RX2", "E07999903": "RX1", "E07999904": "RX3"}
DIAG = ["J189", "J440", "I500", "N390", "R074", "K297", "S7200", "E119", "J181", "R101", "I489", "L031", "A099"]


def band_of(age):
    if age >= 90:
        return "90+"
    lo = (age // 5) * 5
    return "%d-%d" % (lo, lo + 4)


def w(path, text, nl="\n"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=nl) as f:
        f.write(text)


def emerg_rate(age):
    for top, r in ((4, 0.095), (14, 0.031), (44, 0.052), (64, 0.081), (74, 0.152), (84, 0.251), (200, 0.402)):
        if age <= top:
            return r


def population(rng):
    pop = {}
    for code, name, mult, miss in DISTRICTS:
        size = rng.randrange(98000, 142000)
        shape = [0.055, 0.058, 0.057, 0.056, 0.060, 0.064, 0.066, 0.064, 0.061, 0.066, 0.070, 0.068, 0.061, 0.053,
                 0.050, 0.035, 0.025, 0.015, 0.010]
        for b, s in zip(BANDS, shape):
            pop[(code, b)] = int(size * s * (0.94 + rng.random() * 0.12))
    return pop


def episodes(rng, pop, n_scale=1.0, q="2025Q2", start_key=410000000000):
    """returns list of dict rows (HES APC-like)"""
    rows = []
    key = start_key
    month_days = {"2025Q2": [("2025-04", 30), ("2025-05", 31), ("2025-06", 30)]}
    months = month_days.get(q) or [("2025-%02d" % m, 28) for m in range(1, 13)]
    pid = 7000000
    spell_no = {p: 100000 for p in set(PROVIDERS.values())}
    for code, name, mult, miss in DISTRICTS:
        prov = PROVIDERS[code]
        for b in BANDS:
            n = pop[(code, b)]
            lo = 90 if b == "90+" else int(b.split("-")[0])
            hi = 99 if b == "90+" else int(b.split("-")[1])
            ages = list(range(lo, hi + 1))
            exp_em = n * emerg_rate(lo) * mult * n_scale * (0.25 if q == "2025Q2" else 1.0)
            n_em = int(exp_em + rng.random())
            n_el = int(exp_em * 0.9 + rng.random())
            for kind, cnt in (("E", n_em), ("O", n_el)):
                for _ in range(cnt):
                    pid += rng.randrange(1, 4)
                    age = rng.choice(ages)
                    ym, nd = rng.choice(months)
                    day = "%s-%02d" % (ym, rng.randrange(1, nd + 1))
                    meth = rng.choice(EMERG[:5] + EMERG) if kind == "E" else rng.choice(OTHER)
                    spell_no[prov] += 1
                    sp = "%s%07d" % (prov, spell_no[prov])
                    neps = 1 if rng.random() < 0.72 else (2 if rng.random() < 0.8 else 3)
                    sex = rng.choice(["1", "2"]) if rng.random() > 0.004 else rng.choice(["0", "9"])
                    dist = code if rng.random() > miss else ""
                    if age == 0:
                        sage = str(rng.choice([7001, 7002, 7003, 7004, 7005, 7006, 7007, 0]))
                    else:
                        sage = str(age)
                    if rng.random() < 0.0015:
                        sage = ""
                    for e in range(1, neps + 1):
                        key += rng.randrange(1, 9)
                        rows.append({"EPIKEY": str(key), "PSEUDO_ID": "P%d" % pid, "PROCODE3": prov, "PROVSPNO": sp,
                                     "EPIORDER": str(e), "ADMIDATE": day, "EPISTART": day, "ADMIMETH": meth,
                                     "STARTAGE": sage, "SEX": sex, "RESLADST_ONS": dist if e == 1 else (code if rng.random() > 0.3 else dist),
                                     "DIAG_4_01": rng.choice(DIAG)})
                    # feed resubmission: duplicated first episode with a new EPIKEY
                    if rng.random() < 0.006:
                        key += rng.randrange(1, 9)
                        r = dict(rows[-neps]); r["EPIKEY"] = str(key)
                        rows.append(r)
                    # the same patient seen earlier in the quarter with a known district (impute source)
                    if dist == "" and rng.random() < 0.9:
                        key += rng.randrange(1, 9)
                        spell_no[prov] += 1
                        rows.append({"EPIKEY": str(key), "PSEUDO_ID": "P%d" % pid, "PROCODE3": prov,
                                     "PROVSPNO": "%s%07d" % (prov, spell_no[prov]), "EPIORDER": "1",
                                     "ADMIDATE": months[0][0] + "-01", "EPISTART": months[0][0] + "-01",
                                     "ADMIMETH": rng.choice(OTHER[:5]), "STARTAGE": sage, "SEX": sex,
                                     "RESLADST_ONS": code, "DIAG_4_01": rng.choice(DIAG)})
    rng.shuffle(rows)
    return rows


COLS = ["EPIKEY", "PSEUDO_ID", "PROCODE3", "PROVSPNO", "EPIORDER", "ADMIDATE", "EPISTART", "ADMIMETH", "STARTAGE",
        "SEX", "RESLADST_ONS", "DIAG_4_01"]


def write_csv(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(cols)
        for r in rows:
            wr.writerow([r[c] for c in cols])


# ------------------------------------------------------------------ reference semantics (FORMAT.md)
def age_num(s):
    if s == "":
        return None
    v = int(s)
    return 0 if 7001 <= v <= 7007 else v


def cond(r, where):
    col, op, val = where
    x = r.get(col, "")
    if op == "in":
        return x in val
    if col in ("STARTAGE", "EPIORDER", "age"):
        x = age_num(x) if col == "STARTAGE" else (int(x) if x != "" else None)
        if x is None:
            return False
    return {"==": x == val, "!=": x != val, "<": x < val, "<=": x <= val, ">": x > val, ">=": x >= val}[op]


def run(recipe, rows, pop):
    """returns stages: [(name, op, kind, value)], value = set of EPIKEYs (row stages) or dict (aggregate stages)"""
    cur = [dict(r) for r in rows]
    out = []
    agg = None
    for st in recipe:
        name, op = st["name"], st["op"]
        if op == "filter":
            cur = [r for r in cur if cond(r, st["where"])]
        elif op == "recode_age_band":
            for r in cur:
                a = age_num(r["STARTAGE"])
                r["age_band"] = band_of(a) if a is not None else ""
        elif op == "impute":
            if st["method"] == "drop":
                cur = [r for r in cur if r["RESLADST_ONS"] != ""]
            else:  # from_same_patient: most recent other episode (EPISTART, then EPIKEY) with a value, in the FULL extract
                best = {}
                for r in rows:
                    if r["RESLADST_ONS"]:
                        k = (r["EPISTART"], int(r["EPIKEY"]))
                        if r["PSEUDO_ID"] not in best or k > best[r["PSEUDO_ID"]][0]:
                            best[r["PSEUDO_ID"]] = (k, r["RESLADST_ONS"])
                for r in cur:
                    if r["RESLADST_ONS"] == "" and r["PSEUDO_ID"] in best:
                        r["RESLADST_ONS"] = best[r["PSEUDO_ID"]][1]
                        r["_imputed"] = "1"
        elif op == "dedupe":
            keyf = st["key"]
            order = st.get("order_by", [])
            cur.sort(key=lambda r: tuple(int(r[c]) for c in order) + (int(r["EPIKEY"]),))
            seen, nxt = set(), []
            for r in cur:
                k = tuple(r[c] for c in keyf)
                if k not in seen:
                    seen.add(k); nxt.append(r)
            cur = nxt
        elif op == "aggregate":
            agg = {}
            for r in cur:
                k = (r["RESLADST_ONS"], r["age_band"])
                agg.setdefault(k, []).append(r["EPIKEY"])
            out.append((name, op, "agg", {"%s|%s" % k: len(v) for k, v in agg.items()}, {"%s|%s" % k: sorted(v) for k, v in agg.items()}))
            continue
        elif op == "join_population":
            agg = {k: v for k, v in agg.items() if (k[0], k[1]) in pop}
            out.append((name, op, "agg", {"%s|%s" % k: len(v) for k, v in agg.items()}, None))
            continue
        elif op == "standardise":
            bands = st["bands"]
            res = {}
            for code, *_ in DISTRICTS:
                num = 0.0
                tot = 0
                for b in bands:
                    c = len(agg.get((code, b), []))
                    tot += c
                    num += c / pop[(code, b)] * W[b]
                res[code] = {"admissions": tot, "dsr": round(num / sum(W[b] for b in bands) * 100000, 6)}
            dropped = sorted(e for k, v in agg.items() if k[1] not in bands for e in v)
            out.append((name, op, "rates", res, dropped))
            agg = res
            continue
        elif op == "suppress":
            res = {k: (dict(v) if v["admissions"] >= st["below"] else {"admissions": None, "dsr": None}) for k, v in agg.items()}
            out.append((name, op, "rates", res, None))
            continue
        out.append((name, op, "rows", {r["EPIKEY"] for r in cur}, None))
    return out


def base_steps(age_op="<"):
    return [
        {"name": "first_episodes", "op": "filter", "where": ("EPIORDER", "==", 1)},
        {"name": "emergency_only", "op": "filter", "where": ("ADMIMETH", "in", EMERG)},
        {"name": "known_age", "op": "filter", "where": ("STARTAGE", ">=", 0)},
        {"name": "under_75", "op": "filter", "where": ("STARTAGE", age_op, 75)},
        {"name": "age_band", "op": "recode_age_band"},
        {"name": "impute_district", "op": "impute", "method": "from_same_patient"},
        {"name": "dedupe_spells", "op": "dedupe", "key": ["PROCODE3", "PROVSPNO"], "order_by": ["EPIORDER"]},
        {"name": "count", "op": "aggregate"},
        {"name": "join_population", "op": "join_population"},
        {"name": "standardise", "op": "standardise", "bands": BANDS[:15]},
        {"name": "suppress_small", "op": "suppress", "below": 10}]


def v15_steps():
    s = base_steps()
    s[1] = dict(s[1], name="emergency_admissions")
    s[5] = {"name": "impute_district", "op": "impute", "method": "drop"}
    return s


def v16_steps():
    s = base_steps()
    ded = {"name": "first_episode_per_spell", "op": "dedupe", "key": ["PROCODE3", "PROVSPNO"], "order_by": ["EPIORDER"]}
    s = [ded] + [x for x in s if x["name"] not in ("first_episodes", "dedupe_spells")]
    return s


RECIPE_HEAD = """# Emergency admissions, persons aged under 75, directly age-standardised rate per 100,000 (ESP2013)
# Indicator EA-U75 -- quarterly publication. Recipe format: see recipes/FORMAT.md
recipe: ea_u75_dsr
version: {v}
author: {author}
changed: "{changed}"
inputs:
  episodes: extracts/episodes_2025q2.csv
  population: reference/pop_mid2025_districts.csv
  standard: reference/esp2013.csv
steps:
"""


def yaml_step(st):
    op = st["op"]
    if op == "filter":
        c, o, v = st["where"]
        if o == "in":
            vv = "[" + ", ".join("'%s'" % x for x in v) + "]"
        else:
            vv = str(v)
        return "  - name: %s\n    op: filter\n    where: \"%s %s %s\"\n" % (st["name"], c, o, vv)
    if op == "recode_age_band":
        return "  - name: %s\n    op: recode\n    column: STARTAGE\n    to: age_band\n    bands: esp2013    # 7001-7007 (under one year) count as age 0\n" % st["name"]
    if op == "impute":
        return "  - name: %s\n    op: impute\n    column: RESLADST_ONS\n    method: %s\n" % (st["name"], st["method"])
    if op == "dedupe":
        return "  - name: %s\n    op: dedupe\n    key: [%s]\n    order_by: [%s]\n    keep: first\n" % (
            st["name"], ", ".join(st["key"]), ", ".join(st["order_by"]))
    if op == "aggregate":
        return "  - name: %s\n    op: aggregate\n    by: [RESLADST_ONS, age_band]\n    count: admissions\n" % st["name"]
    if op == "join_population":
        return "  - name: %s\n    op: join\n    with: population\n    on: {RESLADST_ONS: district_code, age_band: age_band}\n" % st["name"]
    if op == "standardise":
        return ("  - name: %s\n    op: standardise\n    by: RESLADST_ONS\n    standard: standard\n    rate_per: 100000\n"
                "    bands: [%s]\n" % (st["name"], ", ".join(st["bands"])))
    if op == "suppress":
        return "  - name: %s\n    op: suppress\n    column: admissions\n    below: %d\n" % (st["name"], st["below"])


def recipe_text(v, author, changed, steps, extra=""):
    return RECIPE_HEAD.format(v=v, author=author, changed=changed) + "".join(yaml_step(s) for s in steps) + extra


FORMAT_MD = """# Recipe format (observatory analysis team) -- v3, agreed March 2025

A recipe is a YAML file: `recipe`, `version`, `author`, `changed`, `inputs` (named CSV files relative to the
observatory folder) and `steps`, run top to bottom. Every step has a unique `name` (the stage name used in reviews)
and an `op`. The table flowing through the steps is the `episodes` input.

| op | keys | meaning |
|---|---|---|
| filter | where | keep rows where the condition holds. `COL OP VALUE` with OP one of == != < <= > >= in; `in` takes a list. ADMIMETH, PROCODE3, SEX and RESLADST_ONS are codes (text, '2A' is a valid ADMIMETH); EPIORDER and STARTAGE compare as numbers; a blank never passes a numeric comparison. STARTAGE 7001-7007 (age under one year, HES coding) is age 0. |
| recode | column, to, bands | new column `to` from `column`; `bands: esp2013` = the 19 ESP2013 five-year bands 0-4 ... 85-89, 90+ (labels as in reference/esp2013.csv) |
| impute | column, method | `from_same_patient`: a blank value takes the value of the same PSEUDO_ID's most recent other episode in the whole extract (latest EPISTART, then highest EPIKEY) that has one; rows still blank stay blank. `drop`: rows with a blank value are removed. |
| dedupe | key, order_by, keep | one row per key; rows sorted by order_by (numeric) then EPIKEY; keep: first |
| aggregate | by, count | one row per group; `count` = number of rows; the EPIKEYs of each group are its lineage |
| join | with, on | inner join to another input (columns mapped as given); groups without a partner are dropped |
| standardise | by, standard, rate_per, bands | directly standardised rate per group: sum over `bands` of (count / population) x weight, divided by the sum of the weights of `bands`, x rate_per. Groups' counts in bands not listed do not enter the rate. |
| suppress | column, below | rows whose `column` is below the number are published as suppressed (value and rate blank) |

Ordering rules (from the publication checklist):
1. No `impute` after an `aggregate` (imputation works on episodes, never on counts).
2. `suppress` comes after `standardise` (suppression is a publication step; standardising suppressed counts is wrong).
3. A step may only use columns that exist at that point (inputs' columns, or ones made by an earlier `recode`).
"""


def main():
    big = "--no-big" not in sys.argv
    rng = random.Random(SEED)
    pop = population(rng)
    rows = episodes(rng, pop)
    write_csv(os.path.join(S, "extracts", "episodes_2025q2.csv"), rows, COLS)
    # population + ESP
    pl = ["district_code,district_name,age_band,population"]
    for code, name, *_ in DISTRICTS:
        for b in BANDS:
            pl.append("%s,%s,%s,%d" % (code, name, b, pop[(code, b)]))
    w(os.path.join(S, "reference", "pop_mid2025_districts.csv"), "\n".join(pl) + "\n")
    w(os.path.join(S, "reference", "esp2013.csv"), "age_band,esp2013_weight\n" + "".join("%s,%d\n" % e for e in ESP))
    w(os.path.join(S, "recipes", "FORMAT.md"), FORMAT_MD)
    w(os.path.join(S, "recipes", "admissions_v14.yaml"), recipe_text(14, "K. Asante", "2025-03-04 published Q4 2024/25", base_steps()))
    w(os.path.join(S, "recipes", "admissions_v15.yaml"), recipe_text(15, "J. Bright", "2025-07-21 tidy-up: clearer step names, simpler district cleaning", v15_steps()))
    w(os.path.join(S, "recipes", "admissions_v16.yaml"), recipe_text(16, "R. Kaur", "2025-08-02 one dedupe step instead of two", v16_steps()))
    w(os.path.join(S, "recipes", "admissions_v17.yaml"), recipe_text(17, "J. Bright", "2025-08-19 indicator definition: aged 75 and under (per the new spec)", base_steps("<=")))
    # juniors' drafts (order rule breaches; names do not reveal the problem)
    b1 = base_steps()
    b1 = b1[:5] + b1[6:8] + [b1[5]] + b1[8:]          # impute after aggregate
    b2 = base_steps()
    b2 = b2[:9] + [b2[10], b2[9]]                     # suppress before standardise
    b3 = base_steps()
    b3 = b3[:3] + [{"name": "under_75", "op": "filter", "where": ("age_band", "!=", "75-79")}] + b3[4:]
    # (the band filter above uses age_band before the recode step below makes it)
    w(os.path.join(S, "recipes", "drafts", "admissions_v18_jb.yaml"), recipe_text(18, "J. Bright", "2025-09-02 draft", b1))
    w(os.path.join(S, "recipes", "drafts", "admissions_v18_rk.yaml"), recipe_text(18, "R. Kaur", "2025-09-03 draft", b2))
    w(os.path.join(S, "recipes", "drafts", "admissions_v18_tm.yaml"), recipe_text(18, "T. Mensah", "2025-09-04 draft", b3))
    # ---- truth
    res = {}
    for v, st in ((14, base_steps()), (15, v15_steps()), (16, v16_steps()), (17, base_steps("<="))):
        res[v] = run(st, rows, pop)
    tr = {"versions": {}}
    for v, stages in res.items():
        tr["versions"][str(v)] = {
            "stages": [[n, op, (len(val) if kind == "rows" else (sum(val.values()) if kind == "agg" else None))] for n, op, kind, val, _ in stages],
            "rates": {k: x for k, x in stages[-2][3].items()},
            "published": stages[-1][3]}
    names = {c: n for c, n, *_ in DISTRICTS}
    flat = {}
    for v in ("14", "15", "16", "17"):
        for code, x in tr["versions"][v]["rates"].items():
            flat["v%s_%s_dsr" % (v, names[code])] = x["dsr"]
            flat["v%s_%s_admissions" % (v, names[code])] = x["admissions"]
        for n, op, c in tr["versions"][v]["stages"]:
            if c is not None:
                flat["v%s_rows_%s" % (v, n)] = c
    # v14 -> v15: first divergence = impute_district; rows removed there
    s14 = {n: val for n, op, k, val, _ in res[14]}
    s15 = {n: val for n, op, k, val, _ in res[15]}
    dropped = sorted(s14["impute_district"] - s15["impute_district"], key=int)
    blk = names["E07999902"]
    flat["d1415_dropped_rows"] = len(dropped)
    flat["d1415_blackmere_change_pct"] = round((tr["versions"]["15"]["rates"]["E07999902"]["dsr"] / tr["versions"]["14"]["rates"]["E07999902"]["dsr"] - 1) * 100, 3)
    by_d = {}
    rowsk = {r["EPIKEY"]: r for r in rows}
    best = {}
    for r in rows:
        if r["RESLADST_ONS"]:
            k = (r["EPISTART"], int(r["EPIKEY"]))
            if r["PSEUDO_ID"] not in best or k > best[r["PSEUDO_ID"]][0]:
                best[r["PSEUDO_ID"]] = (k, r["RESLADST_ONS"])
    for e in dropped:
        d = best.get(rowsk[e]["PSEUDO_ID"], (None, "none"))[1]
        by_d[d] = by_d.get(d, 0) + 1
    flat["d1415_dropped_blackmere"] = by_d.get("E07999902", 0)
    # dropped rows that matter for the final table (also pass dedupe): count reaching 'count'
    s14c = set(e for v in res[14][7][4].values() for e in v)
    s15c = set(e for v in res[15][7][4].values() for e in v)
    flat["d1415_dropped_at_count"] = len(s14c - s15c)
    # v14 -> v16: same published rates, different path
    flat["v14_v16_same_rates"] = int(tr["versions"]["14"]["rates"] == tr["versions"]["16"]["rates"])
    # v14 -> v17: boundary rows = STARTAGE == 75
    s17 = {n: val for n, op, k, val, _ in res[17]}
    entered = sorted(s17["under_75"] - s14["under_75"], key=int)
    flat["d1417_entered_rows"] = len(entered)
    flat["d1417_all_age_75"] = int(all(age_num(rowsk[e]["STARTAGE"]) == 75 for e in entered))
    st17 = [x for x in res[17] if x[0] == "standardise"][0]
    flat["d1417_dropped_at_standardise"] = len(st17[4])
    flat["v14_v17_same_rates"] = int(tr["versions"]["14"]["rates"] == tr["versions"]["17"]["rates"])
    tr["d1415_dropped_epikeys"] = dropped
    # lineage examples (s2): an imputed episode that reaches the count stage, and a feed duplicate removed by dedupe
    lin = res[14][7][4]
    where_e = {e: g for g, es in lin.items() for e in es}
    imputed = sorted((e for e in where_e if rowsk[e]["RESLADST_ONS"] == "" and where_e[e].startswith("E07999902")), key=int)
    flat["lineage_imputed_epikey"] = int(imputed[0])
    flat["lineage_imputed_band"] = where_e[imputed[0]].split("|")[1]
    s14d = {n: val for n, op, k, val, _ in res[14]}
    dup = sorted(s14d["impute_district"] - s14d["dedupe_spells"], key=int)
    flat["lineage_duplicate_epikey"] = int(dup[0])
    tr["d1417_entered_epikeys"] = entered
    flat["first_dropped_epikey"] = int(dropped[0])
    flat["first_entered_epikey"] = int(entered[0])
    # tiny reference dataset for s8 (check input) + its truth
    trng = random.Random(SEED + 8)
    tiny = episodes(trng, {k: max(1, v // 400) for k, v in pop.items()}, n_scale=1.0, start_key=990000000000)
    write_csv(os.path.join(CI, "tiny", "extracts", "episodes_2025q2.csv"), tiny, COLS)
    tpop = {k: max(1, v // 400) for k, v in pop.items()}
    pl = ["district_code,district_name,age_band,population"] + ["%s,%s,%s,%d" % (c, n, b, tpop[(c, b)]) for c, n, *_ in DISTRICTS for b in BANDS]
    w(os.path.join(CI, "tiny", "reference", "pop_mid2025_districts.csv"), "\n".join(pl) + "\n")
    w(os.path.join(CI, "tiny", "reference", "esp2013.csv"), "age_band,esp2013_weight\n" + "".join("%s,%d\n" % e for e in ESP))
    w(os.path.join(CI, "tiny", "recipes", "admissions_v14.yaml"), recipe_text(14, "K. Asante", "2025-03-04 published Q4 2024/25", base_steps()))
    tres = run(base_steps(), tiny, tpop)
    for code, x in tres[-2][3].items():
        flat["tiny_%s_dsr" % names[code]] = x["dsr"]
        flat["tiny_%s_admissions" % names[code]] = x["admissions"]
    tr["flat"] = flat
    # big year extract (s9, staging only)
    if big:
        brng = random.Random(SEED + 9)
        bpop = {k: v * 4 for k, v in pop.items()}
        brows = episodes(brng, bpop, n_scale=1.0, q="2025", start_key=500000000000)
        write_csv(os.path.join(S, "extracts", "episodes_2025_full.csv"), brows, COLS)
        bres = run(base_steps(), brows, bpop)
        pl = ["district_code,district_name,age_band,population"] + ["%s,%s,%s,%d" % (c, n, b, bpop[(c, b)]) for c, n, *_ in DISTRICTS for b in BANDS]
        w(os.path.join(S, "reference", "pop_mid2025_districts_x4.csv"), "\n".join(pl) + "\n")
        for code, x in bres[-2][3].items():
            flat["big_%s_dsr" % names[code]] = x["dsr"]
        flat["big_rows"] = len(brows)
        w(os.path.join(S, "recipes", "admissions_v14_fullyear.yaml"),
          recipe_text(14, "K. Asante", "2025-10-01 full-year run of v14 (consortium population)", base_steps()).replace(
              "extracts/episodes_2025q2.csv", "extracts/episodes_2025_full.csv").replace(
              "reference/pop_mid2025_districts.csv", "reference/pop_mid2025_districts_x4.csv"))
    os.makedirs(T, exist_ok=True)
    json.dump(tr, open(os.path.join(T, "truth.json"), "w"), indent=1, sort_keys=True)
    json.dump(flat, open(os.path.join(T, "checks.json"), "w"), indent=1, sort_keys=True)
    w(os.path.join(ROOT, ".gitignore"), "samples/observatory/extracts/episodes_2025_full.csv\n")


if __name__ == "__main__":
    main()
