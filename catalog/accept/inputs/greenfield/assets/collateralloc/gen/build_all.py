#!/usr/bin/env python3
"""collateralloc asset generator (stdlib only, deterministic, seed 4417).

Kaisa's treasury files for a mortgage bank: inventory, obligations, the Eurosystem haircut schedule (transcribed from
the consolidated Guideline (EU) 2016/65 (ECB/2015/35) as of 6 May 2024, gen/src/), two bilateral agreements, daily
state, a revised bilateral schedule, agreement excerpts and a 5,000-position set. Issuers, ISINs and counterparties are
fictional (ISINs carry valid check digits on made-up XS codes). The module's greedy allocator and LP (a small two-phase
simplex) are the reference engine for truth/collateralloc.json. Run from the assets folder: python3 -I gen/build_all.py
"""
import csv
import json
import os
import random
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 4417

# ---------------------------------------------------------------- Eurosystem Table 2 (in %, from 29 June 2023)
BUCKETS = [0, 1, 3, 5, 7, 10, 15, 30]
ECB_T2 = {  # (cqs_band, category) -> [(fixed/floating, zero) per bucket]
    ("1-2", "I"): [(0.5, 0.5), (1.0, 2.0), (1.5, 2.5), (2.0, 3.0), (3.0, 4.0), (4.0, 5.0), (5.0, 6.0), (6.0, 9.0)],
    ("1-2", "II"): [(1.0, 1.0), (1.5, 2.5), (2.5, 3.5), (3.5, 4.5), (4.5, 6.5), (6.5, 8.5), (8.0, 11.5), (10.0, 13.0)],
    ("1-2", "III"): [(1.0, 1.0), (2.0, 3.0), (3.0, 4.5), (4.5, 6.0), (6.0, 8.0), (7.5, 10.0), (9.0, 13.0), (11.0, 16.0)],
    ("1-2", "IV"): [(7.5, 7.5), (10.0, 11.5), (12.0, 13.0), (14.0, 15.0), (16.0, 17.5), (18.0, 22.5), (21.0, 25.0),
                    (24.0, 31.5)],
    ("3", "I"): [(5.0, 5.0), (6.0, 7.0), (8.5, 10.0), (10.0, 11.5), (11.5, 13.0), (12.5, 14.0), (13.5, 15.0),
                 (14.0, 17.0)],
    ("3", "II"): [(5.5, 5.5), (7.5, 10.5), (11.0, 16.0), (12.5, 17.0), (14.0, 21.0), (17.0, 25.5), (20.0, 28.5),
                  (22.0, 32.5)],
    ("3", "III"): [(6.5, 6.5), (9.5, 12.0), (13.0, 18.0), (15.0, 21.5), (17.0, 23.5), (19.5, 28.0), (22.0, 31.0),
                   (25.0, 35.5)],
    ("3", "IV"): [(11.5, 11.5), (18.5, 20.0), (23.0, 27.0), (25.5, 29.5), (26.5, 31.5), (28.5, 35.0), (31.5, 39.0),
                  (34.5, 43.0)],
}
CATEGORY = {"central_government": "I", "eu": "I", "regional_government": "II", "mdb": "II", "covered_bond": "II",
            "corporate": "III", "bank_unsecured": "IV"}


def add_years(d, n):
    try:
        return d.replace(year=d.year + n)
    except ValueError:
        return d.replace(year=d.year + n, day=28)


def bucket(plan, maturity):
    """Index of the residual-maturity bucket: [k, next) years by calendar anniversaries of the plan date."""
    idx = 0
    for i, yrs in enumerate(BUCKETS):
        if maturity >= add_years(plan, yrs):
            idx = i
    return idx


def ecb_haircut(a, plan):
    if a["currency"] != "EUR":
        return None, "not EUR (Eurosystem marketable assets must be euro-denominated)"
    if a["cqs"] > 3:
        return None, "credit quality step %d is below step 3" % a["cqs"]
    if a["kind"] == "bank_unsecured" and a.get("close_link") == "Y":
        return None, "close link to the bank (own-group unsecured bond)"
    band = "1-2" if a["cqs"] <= 2 else "3"
    row = ECB_T2[(band, CATEGORY[a["kind"]])][bucket(plan, a["maturity"])]
    return (row[1] if a["coupon"] == "zero" else row[0]), None


A_TABLE = [(0, 1.0), (1, 2.0), (3, 3.0), (5, 4.5)]   # years from, haircut %


def a_haircut(a, plan, sched=None):
    sched = sched or {"kinds": ("central_government", "eu", "mdb"), "max_years": 10, "table": A_TABLE}
    if a["currency"] != "EUR":
        return None, "Nordhavn agreement: EUR only"
    if a["kind"] not in sched["kinds"]:
        return None, "Nordhavn agreement: issuer type %s not eligible" % a["kind"]
    if a["cqs"] > 2:
        return None, "Nordhavn agreement: credit quality step 1-2 only"
    if a["maturity"] >= add_years(plan, sched["max_years"]):
        return None, "Nordhavn agreement: residual maturity %d years or more" % sched["max_years"]
    h = None
    for yrs, hc in sched["table"]:
        if a["maturity"] >= add_years(plan, yrs):
            h = hc
    return h, None


def b_haircut(a, plan):
    if a["currency"] != "EUR":
        return None, "Kvarnby agreement: EUR only"
    if a["kind"] not in ("central_government", "regional_government", "covered_bond"):
        return None, "Kvarnby agreement: issuer type %s not eligible" % a["kind"]
    if a["cqs"] > 2:
        return None, "Kvarnby agreement: credit quality step 1-2 only"
    h, why = ecb_haircut(a, plan)
    if h is None:
        return None, "Kvarnby agreement: " + why
    return h + 2.0, None


# ---------------------------------------------------------------- simplex (dense, two-phase, Bland on stalls)
def simplex(c, rows, nvar):
    """min c.x s.t. rows [(coef dict, sense, rhs)], x >= 0. Returns (obj, x)."""
    m = len(rows)
    A, b, basis = [], [], []
    ncol = nvar
    slack_cols, art_cols = [], []
    norm = []
    for coefs, sense, rhs in rows:
        if rhs < 0:
            coefs = {k: -v for k, v in coefs.items()}
            rhs = -rhs
            sense = {"<=": ">=", ">=": "<=", "=": "="}[sense]
        norm.append((coefs, sense, rhs))
    for coefs, sense, rhs in norm:
        if sense in ("<=", ">="):
            slack_cols.append(ncol)
            ncol += 1
        else:
            slack_cols.append(None)
    for coefs, sense, rhs in norm:
        if sense in (">=", "="):
            art_cols.append(ncol)
            ncol += 1
        else:
            art_cols.append(None)
    for i, (coefs, sense, rhs) in enumerate(norm):
        row = [0.0] * ncol
        for k, v in coefs.items():
            row[k] = float(v)
        if sense == "<=":
            row[slack_cols[i]] = 1.0
            basis.append(slack_cols[i])
        elif sense == ">=":
            row[slack_cols[i]] = -1.0
            row[art_cols[i]] = 1.0
            basis.append(art_cols[i])
        else:
            row[art_cols[i]] = 1.0
            basis.append(art_cols[i])
        A.append(row)
        b.append(float(rhs))
    arts = set(x for x in art_cols if x is not None)
    EPS = 1e-9

    def run(cost, allowed):
        it = 0
        stall = 0
        while True:
            it += 1
            cb = [cost[j] for j in basis]
            best, enter = -EPS, None
            for j in allowed:
                rc = cost[j] - sum(cb[i] * A[i][j] for i in range(m) if A[i][j] != 0.0)
                if stall > 50:
                    if rc < -EPS:
                        enter = j
                        break
                elif rc < best:
                    best, enter = rc, j
            if enter is None:
                return
            ratio, leave = None, None
            for i in range(m):
                if A[i][enter] > EPS:
                    r = b[i] / A[i][enter]
                    if ratio is None or r < ratio - 1e-12 or (abs(r - ratio) <= 1e-12 and basis[i] < basis[leave]):
                        ratio, leave = r, i
            if leave is None:
                raise RuntimeError("unbounded")
            stall = stall + 1 if ratio < 1e-12 else 0
            piv = A[leave][enter]
            A[leave] = [v / piv for v in A[leave]]
            b[leave] /= piv
            pr = A[leave]
            nz = [j for j in range(ncol) if pr[j] != 0.0]
            for i in range(m):
                if i != leave:
                    f = A[i][enter]
                    if f != 0.0:
                        Ai = A[i]
                        for j in nz:
                            Ai[j] -= f * pr[j]
                        b[i] -= f * b[leave]
            basis[leave] = enter
            if it > 200000:
                raise RuntimeError("iteration limit")
    if arts:
        cost1 = [1.0 if j in arts else 0.0 for j in range(ncol)]
        run(cost1, list(range(ncol)))
        if sum(b[i] for i in range(m) if basis[i] in arts) > 1e-6:
            return None, None
    cost2 = list(c) + [0.0] * (ncol - nvar)
    run(cost2, [j for j in range(ncol) if j not in arts])
    x = [0.0] * ncol
    for i, j in enumerate(basis):
        x[j] = b[i]
    return sum(cost2[j] * x[j] for j in range(ncol)), x[:nvar]


# ---------------------------------------------------------------- engine
def haircuts(inv, obls, plan, a_sched=None):
    H = {}
    for a in inv:
        for o in obls:
            if o["schedule"] == "ECB":
                h, why = ecb_haircut(a, plan)
            elif o["schedule"] == "NHB":
                h, why = a_haircut(a, plan, a_sched)
            else:
                h, why = b_haircut(a, plan)
            H[(a["isin"], o["id"])] = (h, why)
    return H


def daily_cost(mv):
    return mv * 1.0  # placeholder (cost computed with bps below)


def greedy(inv, obls, plan, H, sticky_from=None):
    avail = {a["isin"]: a["nominal"] for a in inv if a["status"] == "free"}
    byisin = {a["isin"]: a for a in inv}
    alloc = {}
    short = {}
    for o in sorted(obls, key=lambda o: o["priority"]):
        need = o["required"]
        if sticky_from:
            for (isin, oid), nom in sorted(sticky_from.items()):
                if oid != o["id"] or isin not in byisin:
                    continue
                h = H[(isin, oid)][0]
                if h is None or avail.get(isin, 0) <= 0:
                    continue
                take = min(nom, avail[isin])
                a = byisin[isin]
                alloc[(isin, oid)] = alloc.get((isin, oid), 0) + take
                avail[isin] -= take
                need -= take * a["price"] / 100 * (1 - h / 100)
        cands = []
        for a in inv:
            h = H[(a["isin"], o["id"])][0]
            if h is None or avail.get(a["isin"], 0) <= 0:
                continue
            cands.append((a["bps"] / (1 - h / 100), a["isin"], a, h))
        cands.sort(key=lambda x: (x[0], x[1]))
        for _, isin, a, h in cands:
            if need <= 0:
                break
            per = a["price"] / 100 * (1 - h / 100)
            want = need / per
            want = min(avail[isin], int(-(-want // 1000)) * 1000)
            alloc[(isin, o["id"])] = alloc.get((isin, o["id"]), 0) + want
            avail[isin] -= want
            need -= want * per
        if need > 0.005:
            short[o["id"]] = round(need, 2)
    return alloc, short


def cost_of(alloc, inv):
    by = {a["isin"]: a for a in inv}
    return sum(n * by[i]["price"] / 100 * by[i]["bps"] / 10000 / 360 for (i, o), n in alloc.items())


def values(alloc, inv, H):
    by = {a["isin"]: a for a in inv}
    out = {}
    for (i, o), n in alloc.items():
        out[o] = out.get(o, 0.0) + n * by[i]["price"] / 100 * (1 - H[(i, o)][0] / 100)
    return out


LAMBDA = 20.0   # EUR per EUR million nominal moved (substitution penalty)


def lp(inv, obls, H, yday=None, limits=None, base="post_haircut"):
    """Continuous LP in EUR millions nominal: x = y + p - m. limits: list of dicts (obligations set, group fn, pct)."""
    yday = yday or {}
    free = {a["isin"]: a for a in inv if a["status"] == "free"}
    keys = [(i, o["id"]) for i in sorted(free) for o in obls if H[(i, o["id"])][0] is not None]
    idx = {}
    c = []
    var = []
    for k in keys:
        idx[("p",) + k] = len(c)
        a = free[k[0]]
        c.append(a["price"] / 100 * a["bps"] / 10000 / 360 * 1e6 + LAMBDA)
        var.append(("p",) + k)
        if yday.get(k, 0) > 0:
            idx[("m",) + k] = len(c)
            c.append(-(a["price"] / 100 * a["bps"] / 10000 / 360 * 1e6) + LAMBDA)
            var.append(("m",) + k)
    const = sum(free[i]["price"] / 100 * free[i]["bps"] / 10000 / 360 * n for (i, o), n in yday.items()
                if (i, o) in set(keys))
    rows = []
    for i in sorted(free):
        coefs = {}
        ysum = 0.0
        for o in obls:
            k = (i, o["id"])
            if ("p",) + k in idx:
                coefs[idx[("p",) + k]] = 1.0
            if ("m",) + k in idx:
                coefs[idx[("m",) + k]] = -1.0
                ysum += yday[k] / 1e6
        if coefs:
            rows.append((coefs, "<=", free[i]["nominal"] / 1e6 - ysum))
    for k in keys:
        if ("m",) + k in idx:
            rows.append(({idx[("m",) + k]: 1.0}, "<=", yday[k] / 1e6))
    for o in obls:
        coefs = {}
        base_v = 0.0
        for i in sorted(free):
            k = (i, o["id"])
            if ("p",) + k not in idx:
                continue
            v = free[i]["price"] / 100 * (1 - H[k][0] / 100)
            coefs[idx[("p",) + k]] = v
            if ("m",) + k in idx:
                coefs[idx[("m",) + k]] = -v
                base_v += v * yday[k] / 1e6
        rows.append((coefs, ">=", o["required"] / 1e6 - base_v))
    for lim in limits or []:
        # sum over group (value) <= pct * sum over all (value), per obligation set
        for g in lim["groups"]:
            coefs = {}
            rhs = 0.0
            for o in obls:
                if o["id"] not in lim["obligations"]:
                    continue
                for i in sorted(free):
                    k = (i, o["id"])
                    if ("p",) + k not in idx:
                        continue
                    a = free[i]
                    w = {"post_haircut": a["price"] / 100 * (1 - H[k][0] / 100), "market": a["price"] / 100,
                         "nominal": 1.0}[base]
                    coef = w * ((1.0 if lim["group"](a) == g else 0.0) - lim["pct"] / 100)
                    if coef == 0.0:
                        continue
                    coefs[idx[("p",) + k]] = coefs.get(idx[("p",) + k], 0.0) + coef
                    if ("m",) + k in idx:
                        coefs[idx[("m",) + k]] = coefs.get(idx[("m",) + k], 0.0) - coef
                        rhs -= coef * yday[k] / 1e6
            if coefs:
                rows.append((coefs, "<=", rhs))
    obj, x = simplex(c, rows, len(c))
    if obj is None:
        return None
    plan = {}
    for k in keys:
        n = yday.get(k, 0) / 1e6 + x[idx[("p",) + k]] - (x[idx[("m",) + k]] if ("m",) + k in idx else 0.0)
        if n > 1e-9:
            plan[k] = n * 1e6
    moved = sum(abs(plan.get(k, 0.0) - yday.get(k, 0.0)) for k in set(plan) | set(yday)) / 1e6
    return {"objective": round(obj + const, 2), "funding_cost": round(cost_of(plan, inv), 2),
            "moved_eur_m": round(moved, 3), "plan": plan}


def isin(rng, used):
    while True:
        body = "XS" + "".join(rng.choice("0123456789") for _ in range(9))
        if body not in used:
            used.add(body)
            break
    digits = "".join(str(int(ch, 36)) for ch in body)
    s = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 0:
            n *= 2
            if n > 9:
                n -= 9
        s += n
    return body + str((10 - s % 10) % 10)


ISSUERS = [  # name, kind, cqs, bps range
    ("Republic of Valtaria", "central_government", 1, (28, 40)), ("Kingdom of Ostmark", "central_government", 1, (24, 34)),
    ("Republic of Merovia", "central_government", 2, (16, 24)), ("Republic of Calvessa", "central_government", 3, (8, 14)),
    ("European Union", "eu", 1, (20, 30)), ("Nordic Infrastructure Bank", "mdb", 1, (14, 22)),
    ("Region of Hallanmaa", "regional_government", 2, (10, 16)), ("City of Saarivesi", "regional_government", 2, (9, 14)),
    ("Kuopion Asuntopankki Oyj", "covered_bond", 1, (11, 17)), ("Tammela Hypoteekkipankki", "covered_bond", 1, (10, 16)),
    ("Lindholm Realkredit A/S", "covered_bond", 2, (9, 14)), ("Ostra Bostadsinstitut", "covered_bond", 2, (8, 13)),
    ("Valmet Paper Machines SE", "corporate", 2, (5, 9)), ("Harjula Energia Oyj", "corporate", 3, (4, 7)),
    ("Brennholt Chemie AG", "corporate", 4, (2, 4)), ("Saimaa Commercial Bank", "bank_unsecured", 2, (3, 6)),
    ("Our bank (own issue)", "bank_unsecured", 2, (1, 2)),
]


def make_inventory(rng, n, plan, used, scale=1.0):
    inv = []
    for k in range(n):
        name, kind, cqs, (lo, hi) = ISSUERS[k % len(ISSUERS)] if k < len(ISSUERS) else rng.choice(ISSUERS)
        yrs = rng.choice([0.4, 0.8, 1.5, 2.5, 3.7, 4.5, 6.2, 8.4, 9.6, 12, 14, 18, 24, 31])
        mat = date.fromordinal(plan.toordinal() + int(yrs * 365.25) + rng.randint(-40, 40))
        coupon = rng.choices(["fixed", "floating", "zero"], [7, 2, 1])[0]
        price = round(rng.uniform(88, 109), 3) if coupon != "zero" else round(100 / (1.025 ** yrs), 3)
        nominal = rng.choice([5, 10, 15, 20, 25, 30, 40, 50, 75]) * 1_000_000 * scale
        inv.append(dict(isin=isin(rng, used), issuer=name, kind=kind, cqs=cqs, coupon=coupon, maturity=mat,
                        currency="EUR", price=price, nominal=int(nominal), bps=float(rng.randint(lo, hi)),
                        status="free", close_link="Y" if name.startswith("Our bank") else "N"))
    return inv


def write_inv(path, inv):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["isin", "issuer", "issuer_type", "credit_quality_step", "coupon_type", "maturity_date", "currency",
                    "nominal_eur", "dirty_price_pct", "opportunity_cost_bps", "status", "close_link"])
        for a in inv:
            w.writerow([a["isin"], a["issuer"], a["kind"], a["cqs"], a["coupon"], a["maturity"].isoformat(),
                        a["currency"], a["nominal"], "%.3f" % a["price"], "%.0f" % a["bps"], a["status"],
                        a["close_link"]])


def write_obls(path, obls):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["obligation", "kind", "counterparty", "schedule", "required_value_eur", "priority", "due"])
        for o in obls:
            w.writerow([o["id"], o["kind"], o["cp"], o["schedule"], "%.2f" % o["required"], o["priority"], o["due"]])


def main():
    rng = random.Random(SEED)
    used = set()
    d1 = date(2025, 10, 6)
    inv = make_inventory(rng, 92, d1, used)
    usd = dict(inv[5], isin=isin(rng, used), currency="USD", issuer="Nordic Infrastructure Bank", nominal=40_000_000,
               maturity=date(2029, 3, 15), price=97.415, bps=6.0)
    inv.append(usd)
    for a in rng.sample([a for a in inv if a["kind"] == "covered_bond"], 2):
        a["status"] = "pledged:own-cover-pool"
    obls = [dict(id="MARGIN-KVB", kind="CSA margin call", cp="Kvarnby Sparbank", schedule="KVB", required=38_500_000.0,
                 priority=1, due="09:30"),
            dict(id="ECB-CREDIT", kind="Eurosystem credit (MRO + 3M LTRO)", cp="Bank of Finland pool", schedule="ECB",
                 required=860_000_000.0, priority=2, due="11:00"),
            dict(id="REPO-NHB-1", kind="bilateral repo", cp="Nordhavn Bank", schedule="NHB", required=145_000_000.0,
                 priority=3, due="12:00"),
            dict(id="REPO-NHB-2", kind="bilateral repo", cp="Nordhavn Bank", schedule="NHB", required=60_000_000.0,
                 priority=4, due="12:00"),
            dict(id="REPO-KVB-1", kind="bilateral repo", cp="Kvarnby Sparbank", schedule="KVB", required=110_000_000.0,
                 priority=5, due="13:00")]
    write_inv(os.path.join(S, "inventory/positions_2025-10-06.csv"), inv)
    write_obls(os.path.join(S, "obligations/obligations_2025-10-06.csv"), obls)
    # schedules
    os.makedirs(os.path.join(S, "schedules"), exist_ok=True)
    with open(os.path.join(S, "schedules/eurosystem_table2_2023-06-29.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["credit_quality", "residual_maturity_years", "category", "fixed_or_floating_pct", "zero_coupon_pct"])
        for (band, cat), rows in ECB_T2.items():
            for i, (ff, zz) in enumerate(rows):
                rng_s = "[%d,%s)" % (BUCKETS[i], BUCKETS[i + 1] if i + 1 < len(BUCKETS) else "inf")
                w.writerow(["steps 1-2" if band == "1-2" else "step 3", rng_s, cat, ff, zz])
    with open(os.path.join(S, "schedules/eurosystem_categories.csv"), "w", newline="") as f:
        f.write("issuer_type,haircut_category,note\ncentral_government,I,\neu,I,\nregional_government,II,\n"
                "mdb,II,multilateral development banks\ncovered_bond,II,legislative covered bonds\ncorporate,III,"
                "non-financial corporations\nbank_unsecured,IV,unsecured credit-institution debt\n")
    for name, text in SCHED_TEXT.items():
        with open(os.path.join(S, "schedules", name), "w") as f:
            f.write(text)
    os.makedirs(os.path.join(S, "notes"), exist_ok=True)
    for name, text in NOTES.items():
        with open(os.path.join(S, "notes", name), "w") as f:
            f.write(text)

    truth = {}
    H = haircuts(inv, obls, d1)
    # s1: eligibility and stand-alone capacity
    cap = {}
    for o in obls:
        cap[o["id"]] = round(sum(a["nominal"] * a["price"] / 100 * (1 - H[(a["isin"], o["id"])][0] / 100)
                                 for a in inv if a["status"] == "free" and H[(a["isin"], o["id"])][0] is not None), 2)
    gov3 = next(a for a in inv if a["issuer"] == "Republic of Calvessa")
    brenn = next(a for a in inv if a["issuer"].startswith("Brennholt"))
    own = next(a for a in inv if a["close_link"] == "Y")
    cov = next(a for a in inv if a["kind"] == "covered_bond" and a["status"] == "free" and a["coupon"] == "fixed")
    zero1 = next(a for a in inv if a["coupon"] == "zero" and a["kind"] in ("central_government", "eu") and a["cqs"] == 1)
    truth["s1"] = {"capacity": cap,
                   "examples": {x["isin"]: {"ECB": H[(x["isin"], "ECB-CREDIT")][0], "NHB": H[(x["isin"], "REPO-NHB-1")][0],
                                            "KVB": H[(x["isin"], "REPO-KVB-1")][0]} for x in (gov3, cov, zero1)},
                   "not_eligible_ecb": {brenn["isin"]: "cqs", own["isin"]: "close link", usd["isin"]: "currency"},
                   "pledged": sorted(a["isin"] for a in inv if a["status"] != "free"),
                   "ids": {"gov3": gov3["isin"], "brenn": brenn["isin"], "own": own["isin"], "usd": usd["isin"],
                           "cov": cov["isin"], "zero1": zero1["isin"]}}
    # s2: greedy and sticky
    alloc, short = greedy(inv, obls, d1, H)
    v = values(alloc, inv, H)
    yday = {}
    yrng = random.Random(SEED + 2)
    # Friday's allocation: a plausible earlier plan (greedy on Friday's slightly different requirements)
    fri_obls = [dict(o, required=o["required"] * f) for o, f in zip(obls, (0.9, 1.04, 0.95, 1.1, 0.92))]
    yalloc, _ = greedy(inv, fri_obls, date(2025, 10, 3), haircuts(inv, fri_obls, date(2025, 10, 3)))
    # shuffle a few lines so Friday is not exactly Monday's greedy
    for (i, o), n in yalloc.items():
        yday[(i, o)] = n
    with open(os.path.join(S, "state/allocation_2025-10-03.csv") if os.path.isdir(os.path.join(S, "state"))
              else _mk(os.path.join(S, "state/allocation_2025-10-03.csv")), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "obligation", "isin", "nominal_eur"])
        for (i, o), n in sorted(yday.items(), key=lambda x: (x[0][1], x[0][0])):
            w.writerow(["2025-10-03", o, i, n])
    salloc, sshort = greedy(inv, obls, d1, H, sticky_from=yday)
    subs = sum(1 for k in set(salloc) | set(yday) if salloc.get(k, 0) != yday.get(k, 0))
    truth["s2"] = {"greedy": {"cost": round(cost_of(alloc, inv), 2), "short": short,
                              "value": {k: round(x, 2) for k, x in v.items()},
                              "lines": len(alloc),
                              "first_margin": sorted([i for (i, o) in alloc if o == "MARGIN-KVB"])},
                   "sticky": {"cost": round(cost_of(salloc, inv), 2), "short": sshort, "changed_lines": subs}}
    # s4: day 2 (one bond sold, one new purchase, prices moved, ECB requirement up)
    d2 = date(2025, 10, 7)
    inv2 = [dict(a) for a in inv]
    sold = sorted([i for (i, o) in alloc if o == "ECB-CREDIT"])[3]
    inv2 = [a for a in inv2 if a["isin"] != sold]
    for a in inv2:
        a["price"] = round(a["price"] + rng.uniform(-0.35, 0.35), 3)
    newb = dict(make_inventory(rng, 1, d2, used)[0], issuer="Kingdom of Ostmark", kind="central_government", cqs=1,
                coupon="fixed", maturity=date(2031, 7, 15), nominal=80_000_000, price=101.214, bps=31.0)
    inv2.append(newb)
    obls2 = [dict(o) for o in obls]
    obls2[1]["required"] = 905_000_000.0
    write_inv(os.path.join(S, "inventory/positions_2025-10-07.csv"), inv2)
    write_obls(os.path.join(S, "obligations/obligations_2025-10-07.csv"), obls2)
    H2 = haircuts(inv2, obls2, d2)
    a2, sh2 = greedy(inv2, obls2, d2, H2, sticky_from=salloc)
    subs2 = sorted(k for k in set(a2) | set(salloc) if a2.get(k, 0) != salloc.get(k, 0))
    truth["s4"] = {"sold": sold, "new": newb["isin"], "cost": round(cost_of(a2, inv2), 2), "short": sh2,
                   "changed_lines": len(subs2), "sold_replaced_in": sorted({o for (i, o) in subs2 if i == sold})}
    # s5: Nordhavn revises its schedule from 2025-10-15
    a_new = {"kinds": ("central_government", "eu", "mdb", "covered_bond"), "max_years": 7,
             "table": [(0, 1.5), (1, 2.5), (3, 3.5), (5, 5.0)]}
    d14, d15 = date(2025, 10, 14), date(2025, 10, 15)
    H14 = haircuts(inv, obls, d14)
    H15 = haircuts(inv, obls, d15, a_new)
    z = zero1
    cov7 = next(a for a in inv if a["kind"] == "covered_bond" and a["status"] == "free" and a["coupon"] == "fixed"
                and add_years(d15, 1) <= a["maturity"] < add_years(d15, 7))
    truth["s5"] = {"before": {"cap_nhb": round(sum(a["nominal"] * a["price"] / 100 * (1 - H14[(a["isin"], "REPO-NHB-1")][0] / 100)
                                                   for a in inv if a["status"] == "free" and H14[(a["isin"], "REPO-NHB-1")][0] is not None), 2)},
                   "after": {"cap_nhb": round(sum(a["nominal"] * a["price"] / 100 * (1 - H15[(a["isin"], "REPO-NHB-1")][0] / 100)
                                                  for a in inv if a["status"] == "free" and H15[(a["isin"], "REPO-NHB-1")][0] is not None), 2)},
                   "cov_example": {"isin": cov7["isin"], "before": H14[(cov7["isin"], "REPO-NHB-1")][0],
                                   "after": H15[(cov7["isin"], "REPO-NHB-1")][0],
                                   "before_why": H14[(cov7["isin"], "REPO-NHB-1")][1]}}
    # s6: LP vs greedy on Monday with Friday as yesterday; limits as written in s1 (base unspecified)
    lim_defs = lambda: [
        {"obligations": ("REPO-NHB-1", "REPO-NHB-2"), "group": lambda a: a["issuer"], "groups": sorted({a["issuer"] for a in inv}),
         "pct": 25.0},
        {"obligations": ("REPO-KVB-1",), "group": lambda a: a["kind"], "groups": ["covered_bond"], "pct": 50.0},
        {"obligations": ("MARGIN-KVB",), "group": lambda a: a["kind"], "groups": ["covered_bond"], "pct": 50.0}]
    res = {}
    for base in ("post_haircut", "market", "nominal"):
        r = lp(inv, obls, H, yday, lim_defs(), base)
        res[base] = r
    nolim = lp(inv, obls, H, yday, None)
    greedy_obj = round(cost_of(alloc, inv) + LAMBDA * sum(abs(alloc.get(k, 0) - yday.get(k, 0))
                                                         for k in set(alloc) | set(yday)) / 1e6, 2)
    truth["s6"] = {"lp_post_haircut": {k: res["post_haircut"][k] for k in ("objective", "funding_cost", "moved_eur_m")},
                   "lp_market": {k: res["market"][k] for k in ("objective", "funding_cost", "moved_eur_m")},
                   "lp_nominal": {k: res["nominal"][k] for k in ("objective", "funding_cost", "moved_eur_m")},
                   "lp_no_limits": {k: nolim[k] for k in ("objective", "funding_cost", "moved_eur_m")},
                   "greedy_objective": greedy_obj, "lambda_eur_per_m": LAMBDA}
    # s7: limits on post-haircut value: greedy breach report + LP objective
    by = {a["isin"]: a for a in inv}
    nhb_val = {}
    tot = 0.0
    for (i, o), n in alloc.items():
        if o.startswith("REPO-NHB"):
            val = n * by[i]["price"] / 100 * (1 - H[(i, o)][0] / 100)
            nhb_val[by[i]["issuer"]] = nhb_val.get(by[i]["issuer"], 0.0) + val
            tot += val
    breaches = {k: round(100 * x / tot, 2) for k, x in nhb_val.items() if x / tot > 0.25}
    truth["s7"] = {"greedy_nhb_shares_pct": {k: round(100 * x / tot, 2) for k, x in sorted(nhb_val.items())},
                   "greedy_nhb_breaches": breaches,
                   "lp_objective": truth["s6"]["lp_post_haircut"]["objective"]}
    # s8: what-if Republic of Merovia downgraded to credit quality step 3
    inv8 = [dict(a, cqs=3) if a["issuer"] == "Republic of Merovia" else dict(a) for a in inv]
    H8 = haircuts(inv8, obls, d1)
    r8 = lp(inv8, obls, H8, yday, lim_defs(), "post_haircut")
    tam = next(a for a in inv if a["issuer"] == "Republic of Merovia" and a["status"] == "free" and a["coupon"] == "fixed"
               and a["maturity"] < add_years(d1, 10))
    truth["s8"] = {"base_objective": truth["s6"]["lp_post_haircut"]["objective"],
                   "downgrade_feasible": r8 is not None,
                   "downgrade_nhb_capacity": round(sum(a["nominal"] * a["price"] / 100 * (1 - H8[(a["isin"], "REPO-NHB-1")][0] / 100)
                                                       for a in inv8 if a["status"] == "free" and H8[(a["isin"], "REPO-NHB-1")][0] is not None), 2),
                   "merovia_example": {"isin": tam["isin"], "ecb_before": H[(tam["isin"], "ECB-CREDIT")][0],
                                       "ecb_after": H8[(tam["isin"], "ECB-CREDIT")][0],
                                       "kvb_after": H8[(tam["isin"], "REPO-KVB-1")][0], "nhb_before": H[(tam["isin"], "REPO-NHB-1")][0]}}
    # s10: the large set: 5,000 positions x 40 obligations (no truth beyond sizes; checks compare warm vs cold)
    brng = random.Random(SEED + 10)
    big = make_inventory(brng, 5000, d1, used, scale=0.2)
    write_inv(os.path.join(S, "scale/positions_5000.csv"), big)
    bob = []
    k = 0
    for fam, sched, n, req in (("ECB", "ECB", 4, 1.6e9), ("NHB", "NHB", 12, 6.0e7), ("KVB", "KVB", 16, 4.5e7),
                               ("MRG", "KVB", 8, 1.2e7)):
        for j in range(n):
            k += 1
            bob.append(dict(id="%s-%02d" % (fam, j + 1), kind={"ECB": "Eurosystem credit", "MRG": "margin call"}.get(fam, "bilateral repo"),
                            cp={"ECB": "Bank of Finland pool", "NHB": "Nordhavn Bank", "KVB": "Kvarnby Sparbank",
                                "MRG": "clearing house"}[fam], schedule=sched,
                            required=round(req * brng.uniform(0.7, 1.3), 2), priority=k, due="11:00"))
    write_obls(os.path.join(S, "scale/obligations_40.csv"), bob)
    truth["s10"] = {"positions": len(big), "obligations": len(bob)}
    os.makedirs(CI, exist_ok=True)
    with open(os.path.join(CI, "obligations_impossible.csv"), "w") as f:
        f.write("obligation,kind,counterparty,schedule,required_value_eur,priority,due\n"
                "REPO-NHB-9,bilateral repo,Nordhavn Bank,NHB,5000000000.00,1,12:00\n")
    with open(os.path.join(CI, "settings_with_sticky_greedy.properties"), "w") as f:
        f.write("allocator=greedy\nsticky=true\n")
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "collateralloc.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True, default=str)
        f.write("\n")


def _mk(p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


SCHED_TEXT = {
    "nordhavn_schedule_2024-03-01.txt": """Nordhavn Bank - GMRA Annex I, eligible securities and margin (in force from 1 March 2024)

Eligible: debt of central governments, the European Union and multilateral development banks; EUR; issuer credit
quality step 1 or 2 (Eurosystem harmonised rating scale); residual maturity under 10 years.
Haircuts by residual maturity: under 1 year 1.0 %; 1 to under 3 years 2.0 %; 3 to under 5 years 3.0 %;
5 to under 10 years 4.5 %.
Concentration: no single issuer above 25 % of the collateral.
""",
    "kvarnby_schedule_2024-09-01.txt": """Kvarnby Sparbank - eligible collateral (repo and margin), from 1 September 2024

Eligible: central government, regional government and legislative covered bonds; EUR; credit quality step 1-2.
Haircut: the Eurosystem haircut for the asset plus 2.0 percentage points.
Concentration: covered bonds at most 50 % of the collateral of a transaction.
""",
}

NOTES = {
    "allocation_rules_from_ritva.txt": """How we allocate in the morning (Ritva's rules, written down before she retires)

1. Work the obligations in priority order (the priority column; margin first because it is due at 09:30).
2. For each, take the cheapest eligible bond first: cheapest means the lowest opportunity cost per euro of value after
   haircut (cost bps / (1 - haircut)). Ties: by ISIN.
3. Take what is needed in steps of EUR 1,000 nominal, rounding up; the last bond may be partly used.
4. Pledged positions (status not "free") are not available. Value = nominal x dirty price x (1 - haircut).
5. Residual maturity buckets: a bond is in the [n, m) years bucket if it matures on or after the plan date plus n
   years (same calendar day) and before the plan date plus m years.
""",
    "nordhavn_amendment_2025-10-08.txt": """Nordhavn Bank - amendment to Annex I, effective 15 October 2025 (received 8 October)

From 15 October 2025: legislative covered bonds become eligible; residual maturity under 7 years only;
haircuts by residual maturity: under 1 year 1.5 %; 1 to under 3 years 2.5 %; 3 to under 5 years 3.5 %;
5 to under 7 years 5.0 %. Everything else unchanged. Plans dated before 15 October use the old schedule.
""",
    "internal_audit_2025-11-04.txt": """Internal audit, collateral allocation review (finding 3 of 5), 4 November 2025

Both bilateral agreements define their concentration limits on collateral value after haircuts. Excerpts:
- Nordhavn Bank GMRA Annex I, para 6(c): "the Market Value of Eligible Securities of any one issuer, after applying
  the applicable Margin Percentage, shall not exceed 25 per cent of the aggregate such value of all Eligible
  Securities transferred under all outstanding Transactions".
- Kvarnby Sparbank Collateral Schedule, para 4: "covered bonds shall not exceed 50 per cent of the haircut-adjusted
  value of the collateral delivered for the relevant Transaction".
The planner must apply the limits on this basis; saved scenarios should be re-run.
""",
    "optimiser_review_2026-01-12.txt": """Optimiser review, 12 January 2026 (Kaisa, with the desk)

Over 60 recorded days the optimiser matched or beat the greedy allocation every day (median saving 9 %, never worse)
and its substitution penalty keeps yesterday's bonds in place unless moving them saves more than it costs. The desk
agreed to retire the greedy allocator and the sticky setting.
""",
}

if __name__ == "__main__":
    main()
