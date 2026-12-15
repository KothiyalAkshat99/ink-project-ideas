#!/usr/bin/env python3
"""Build every ratebook fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic:   python3 -I gen/build_all.py
Everything is fictional: the mutual insurer, its small-business package (BOP) program, class codes (own scheme, not
ISO's), territories, agencies and policies. The rating rules are written in the persona's rate manual excerpts.
"""
import sys
sys.dont_write_bytecode = True
import csv, io, json, math, random
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
TRUTH = {}
D = Decimal


def w(rel, text, base=S, crlf=False):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))


def r2(x):
    return D(x).quantize(D("0.01"), ROUND_HALF_UP)


def r0(x):
    return D(x).quantize(D("1"), ROUND_HALF_UP)


def r3(x):
    return D(x).quantize(D("0.001"), ROUND_HALF_UP)


def csvtext(rows):
    b = io.StringIO()
    csv.writer(b, lineterminator="\n").writerows(rows)
    return b.getvalue()


# ----------------------------------------------------------------------------------------------- the 2025 tables
CLASSES = [  # code, description, group, property rate /1000 building, liability rate /1000 sales
    ("OF-110", "Offices - professional", "Office", "1.62", "0.41"), ("OF-120", "Offices - medical (no surgery)", "Office", "1.74", "0.88"),
    ("RT-201", "Retail - clothing and shoes", "Retail", "2.35", "0.62"), ("RT-215", "Retail - hardware", "Retail", "2.88", "0.95"),
    ("RT-230", "Retail - florist", "Retail", "2.41", "0.71"), ("RT-245", "Retail - convenience store, no fuel", "Retail", "3.12", "1.18"),
    ("RS-301", "Restaurant - no cooking (cafe)", "Restaurant", "3.05", "1.36"), ("RS-310", "Restaurant - limited cooking", "Restaurant", "4.18", "1.94"),
    ("RS-320", "Restaurant - full cooking, no fryer", "Restaurant", "4.92", "2.31"), ("CN-401", "Contractor - electrical", "Contractor", "2.05", "3.42"),
    ("CN-415", "Contractor - plumbing", "Contractor", "2.11", "3.87"), ("CN-430", "Contractor - painting interior", "Contractor", "1.98", "2.66"),
    ("WH-501", "Wholesale - dry goods", "Wholesale", "2.62", "0.58"), ("WH-520", "Wholesale - food, no refrigeration", "Wholesale", "2.95", "0.77"),
]
MINPREM = {"Office": 500, "Retail": 650, "Restaurant": 1000, "Contractor": 900, "Wholesale": 750}
STATES = {"IL": 8, "IN": 6, "WI": 7}
DED = [(500, "1.000"), (1000, "0.950"), (2500, "0.880"), (5000, "0.820")]
PC = [(1, "0.900"), (2, "0.920"), (3, "0.950"), (4, "0.980"), (5, "1.000"), (6, "1.050"), (7, "1.100"), (8, "1.200"), (9, "1.320"), (10, "1.450")]
ILF = [(300000, "0.800"), (500000, "0.900"), (1000000, "1.000"), (2000000, "1.180")]
TIERS = {"A": "1.000", "B": "1.020", "C": "1.035"}


def territory_table(seed, state, n):
    rng = random.Random(seed)
    return {f"{state}-{k + 1:02d}": (r3(D(rng.uniform(0.82, 1.38))), r3(D(rng.uniform(0.85, 1.30)))) for k in range(n)}


class Tables:
    def __init__(self):
        self.base = {c[0]: (D(c[3]), D(c[4])) for c in CLASSES}
        self.group = {c[0]: c[2] for c in CLASSES}
        self.terr = {}
        for st, n in STATES.items():
            self.terr.update(territory_table(f"terr-{st}-2025", st, n))
        self.ded = {k: D(v) for k, v in DED}
        self.pc = {k: D(v) for k, v in PC}
        self.ilf = {k: D(v) for k, v in ILF}
        self.minp = dict(MINPREM)

    def copy(self):
        t = Tables.__new__(Tables)
        t.base, t.group, t.terr, t.ded, t.pc, t.ilf, t.minp = (dict(self.base), dict(self.group), dict(self.terr), dict(self.ded),
                                                                 dict(self.pc), dict(self.ilf), dict(self.minp))
        return t


def ilf_factor(t, limit, rule):
    if limit in t.ilf:
        return t.ilf[limit]
    rows = sorted(t.ilf)
    lo = max(r for r in rows if r < limit)
    hi = min(r for r in rows if r > limit)
    f1, f2 = t.ilf[lo], t.ilf[hi]
    if rule == "log":
        x = D(math.log(limit / lo) / math.log(hi / lo))
    else:
        x = D(limit - lo) / D(hi - lo)
    return r3(f1 + (f2 - f1) * x)


def rate(t, p, commission=False, ilf_rule="log", worksheet=False):
    prate, lrate = t.base[p["class"]]
    tf, tl = t.terr[p["terr"]]
    prop = r2(D(p["bldg"]) / 1000 * prate * tf * t.ded[p["ded"]] * t.pc[p["pc"]])
    ilf = ilf_factor(t, p["liab_limit"], ilf_rule)
    liab = r2(D(p["sales"]) / 1000 * lrate * tl * ilf)
    total = r0(prop + liab)
    if commission:
        total = r0(total * D(TIERS[p["tier"]]))
    minp = D(t.minp[t.group[p["class"]]])
    final = max(total, minp)
    if worksheet:
        return {"property": str(prop), "liability": str(liab), "ilf": str(ilf), "before_minimum": str(total), "minimum": str(minp),
                "premium": str(final)}
    return final, total, minp


def cap(target_before_min, minp, prior, order):
    lo, hi = r0(prior * D("0.85")), r0(prior * D("1.15"))
    if order == "cap_then_min":
        return max(min(max(target_before_min, lo), hi), minp)
    t = max(target_before_min, minp)
    return min(max(t, lo), hi)


# ----------------------------------------------------------------------------------------------- writers
def write_tables(t, folder, eff, which=("base", "territory", "deductible", "protection", "ilf", "minimum"), states=("IL",)):
    if "base" in which:
        w(f"{folder}/base_rates_{eff}.csv", csvtext([["class_code", "description", "class_group", "property_rate_per_1000_bldg",
                                                     "liability_rate_per_1000_sales"]] +
                                                   [[c[0], c[1], c[2], f"{t.base[c[0]][0]:.2f}", f"{t.base[c[0]][1]:.2f}"] for c in CLASSES]))
    if "territory" in which:
        w(f"{folder}/territory_factors_{eff}.csv", csvtext([["territory", "property_factor", "liability_factor"]] +
                                                           [[k, f"{v[0]:.3f}", f"{v[1]:.3f}"] for k, v in sorted(t.terr.items()) if k[:2] in states]))
    if "deductible" in which:
        w(f"{folder}/deductible_factors_{eff}.csv", csvtext([["deductible", "factor"]] + [[k, f"{v:.3f}"] for k, v in sorted(t.ded.items())]))
    if "protection" in which:
        w(f"{folder}/protection_class_{eff}.csv", csvtext([["protection_class", "factor"]] + [[k, f"{v:.3f}"] for k, v in sorted(t.pc.items())]))
    if "ilf" in which:
        w(f"{folder}/increased_limits_{eff}.csv", csvtext([["liability_limit", "factor"]] + [[k, f"{v:.3f}"] for k, v in sorted(t.ilf.items())]))
    if "minimum" in which:
        w(f"{folder}/minimum_premium_{eff}.csv", csvtext([["class_group", "minimum_premium"]] + [[k, v] for k, v in t.minp.items()]))


BOOK_HDR = ["policy", "state", "territory", "class_code", "bldg_limit", "annual_sales", "liab_limit", "deductible", "prot_class",
            "agency", "agency_tier", "renewal_date", "prior_premium"]


def make_book(n, seed, t0, limits, states=("IL",), start_no=100000):
    rng = random.Random(seed)
    out = []
    agencies = [(f"AG{a:04d}", rng.choice("AABBC")) for a in range(1, 141)]
    for k in range(n):
        st = rng.choice(states)
        cls = rng.choice(CLASSES)
        p = {"policy": f"BOP{st}{start_no + k:07d}", "state": st, "terr": f"{st}-{rng.randrange(1, STATES[st] + 1):02d}", "class": cls[0],
             "bldg": rng.choice([0, 0, 1]) and rng.randrange(50, 2400) * 1000, "sales": rng.randrange(80, 6000) * 1000,
             "liab_limit": rng.choice(limits), "ded": rng.choice([500, 1000, 1000, 2500, 5000]), "pc": rng.choice([2, 3, 4, 4, 5, 5, 6, 7, 8, 9]),
             "agency": None, "tier": None, "renewal": date(2026, 1 + rng.randrange(12), 1 + rng.randrange(28))}
        ag = rng.choice(agencies)
        p["agency"], p["tier"] = ag
        if p["bldg"] == 0 and cls[2] in ("Office", "Retail"):
            p["bldg"] = rng.randrange(60, 900) * 1000      # most offices/shops own or insure their building contents
        target, _, _ = rate(t0, p, ilf_rule="log")
        p["prior"] = r0(target * D(rng.uniform(0.78, 1.25)))
        out.append(p)
    return out


def write_book(rel, book):
    rows = [BOOK_HDR] + [[p["policy"], p["state"], p["terr"], p["class"], p["bldg"], p["sales"], p["liab_limit"], p["ded"], p["pc"],
                          p["agency"], p["tier"], p["renewal"].isoformat(), str(p["prior"])] for p in book]
    w(rel, csvtext(rows))


# ----------------------------------------------------------------------------------------------- build
def main():
    t25 = Tables()
    write_tables(t25, "tables/2025-01-01", "2025-01-01")
    # s2: July versions (IL territories re-based, restaurant base rates up)
    t2507 = t25.copy()
    rng = random.Random(2507)
    for k in sorted(t2507.terr):
        if k.startswith("IL"):
            a, b = t2507.terr[k]
            t2507.terr[k] = (r3(a * D(rng.choice(["0.96", "1.00", "1.04", "1.07"]))), b)
    for c in CLASSES:
        if c[2] == "Restaurant":
            pr, lr = t2507.base[c[0]]
            t2507.base[c[0]] = (r2(pr * D("1.08")), r2(lr * D("1.05")))
    write_tables(t2507, "tables/2025-07-01", "2025-07-01", which=("base", "territory"))
    # s3: proposal effective 2026-01-01
    t26 = t2507.copy()
    for c in CLASSES:
        pr, lr = t26.base[c[0]]
        f = {"Contractor": "1.06", "Office": "0.97", "Wholesale": "1.02"}.get(c[2], "1.00")
        t26.base[c[0]] = (r2(pr * D(f)), r2(lr * D(f)))
    t26.ded[10000] = D("0.760")
    write_tables(t26, "proposals/2026-01-01", "2026-01-01", which=("base", "deductible"))

    # ---- s1 probes: single policies with a worksheet
    probes = [
        {"policy": "Q-25-0412", "state": "IL", "terr": "IL-03", "class": "RS-310", "bldg": 640000, "sales": 1850000, "liab_limit": 1000000,
         "ded": 1000, "pc": 4, "tier": "B"},
        {"policy": "Q-25-0413", "state": "IL", "terr": "IL-07", "class": "OF-110", "bldg": 0, "sales": 420000, "liab_limit": 500000,
         "ded": 500, "pc": 3, "tier": "A"},
        {"policy": "Q-25-0419", "state": "IL", "terr": "IL-01", "class": "CN-415", "bldg": 210000, "sales": 2600000, "liab_limit": 2000000,
         "ded": 2500, "pc": 6, "tier": "C"},
    ]
    w("quotes/quote_requests_2025-06.csv", csvtext([["quote", "state", "territory", "class_code", "bldg_limit", "annual_sales", "liab_limit",
                                                     "deductible", "prot_class", "agency_tier", "quote_date"]] +
                                                   [[p["policy"], p["state"], p["terr"], p["class"], p["bldg"], p["sales"], p["liab_limit"],
                                                     p["ded"], p["pc"], p["tier"], "2025-06-30"] for p in probes]))
    TRUTH["s1"] = {p["policy"]: rate(t25, p, worksheet=True) for p in probes}
    # minimum premium probe: OF-110 small
    TRUTH["s1"]["min_probe_note"] = "Q-25-0413 is lifted to the Office minimum"
    TRUTH["s1_with_commission"] = {p["policy"]: str(rate(t25, p, True)[0]) for p in probes}
    # ---- s2 effective dating
    TRUTH["s2"] = {"Q-25-0412_on_2025-06-30": rate(t25, probes[0], worksheet=True)["premium"],
                   "Q-25-0412_on_2025-07-01": rate(t2507, probes[0], worksheet=True)["premium"],
                   "Q-25-0419_on_2025-07-01": rate(t2507, probes[2], worksheet=True)["premium"]}
    # ---- s3 book + impact study; commission factor planted
    book = make_book(50000, 3, t2507, [300000, 500000, 1000000, 2000000])
    write_book("book/inforce_2025-09-30.csv", book)

    def study(tcur, tnew, bk, commission, ilf_rule="log"):
        cur = sum(rate(tcur, p, commission, ilf_rule)[0] for p in bk)
        new = sum(rate(tnew, p, commission, ilf_rule)[0] for p in bk)
        buckets = {"< -10%": 0, "-10% to -5%": 0, "-5% to 0%": 0, "0%": 0, "0% to 5%": 0, "5% to 10%": 0, ">= 10%": 0}
        for p in bk:
            a, b = rate(tcur, p, commission, ilf_rule)[0], rate(tnew, p, commission, ilf_rule)[0]
            ch = (b - a) / a * 100
            k = ("< -10%" if ch < -10 else "-10% to -5%" if ch < -5 else "-5% to 0%" if ch < 0 else "0%" if ch == 0 else
                 "0% to 5%" if ch < 5 else "5% to 10%" if ch < 10 else ">= 10%")
            buckets[k] += 1
        return {"current_total": str(cur), "proposed_total": str(new), "change_pct": str(r2((new - cur) / cur * 100)), "buckets": buckets}

    s3 = study(t2507, t26, book, commission=False)
    s3c = study(t2507, t26, book, commission=True)
    by_tier = {}
    for tier in "ABC":
        bk = [p for p in book if p["tier"] == tier]
        by_tier[tier] = {"policies": len(bk), "current_total_with_commission": str(sum(rate(t2507, p, True)[0] for p in bk))}
    TRUTH["s3"] = {"without_commission": s3, "with_commission": s3c, "by_tier": by_tier,
                   "probe_with_commission": {p["policy"]: str(rate(t2507, p, True)[0]) for p in probes}}
    w("notes/agency_commission_request.txt", """From: VP Sales (forwarded by my manager), 14 August 2025

Agencies on tier B and C contracts get a higher commission, and the sales team wants that loaded into the premium
we quote them, not paid out of our margin. Tier A 1.000, tier B 1.020, tier C 1.035, applied to the premium
before the minimum premium check. Please carry it in the rating tables and show the impact study by tier.
""")
    # ---- s4 interpolation (new limit options + the reviewer's letter)
    book4 = make_book(6000, 4, t2507, [300000, 500000, 750000, 1000000, 1500000, 2000000], start_no=300000)
    write_book("book/new_limit_options_2025-10.csv", book4)
    mids = [p for p in book4 if p["liab_limit"] in (750000, 1500000)]
    probe4 = ([p for p in mids if p["liab_limit"] == 750000 and p["tier"] == "A"][:1] +
              [p for p in mids if p["liab_limit"] == 1500000 and p["tier"] == "A" and p["bldg"]][:1] +
              [p for p in mids if p["liab_limit"] == 1500000 and p["tier"] == "C"][:1])
    TRUTH["s5"] = {"ilf_750k": str(ilf_factor(t2507, 750000, "log")), "ilf_1500k": str(ilf_factor(t2507, 1500000, "log")),
                   "ilf_750k_linear": str(ilf_factor(t2507, 750000, "linear")), "ilf_1500k_linear": str(ilf_factor(t2507, 1500000, "linear")),
                   "probes": {p["policy"]: rate(t2507, p, True, "log", worksheet=True) for p in probe4},
                   "probes_without_commission": {p["policy"]: str(rate(t2507, p, False, "log")[0]) for p in probe4},
                   "probes_linear": {p["policy"]: str(rate(t2507, p, True, "linear")[0]) for p in probe4},
                   "mid_limit_policies": len(mids),
                   "book_total_with_commission": str(sum(rate(t2507, p, True, "log")[0] for p in book4))}
    w("filing/DOI_objection_2025-10-21.txt", """State Department of Insurance - filing review, objection letter (excerpt)
Filing: BOP rate and rule revision, new liability limit options 750,000 and 1,500,000

Objection 2. The quotes attached to the filing for limits of 750,000 and 1,500,000 use increased limits factors that
do not follow the company's own filed Rule 4.C. Please confirm the factors are computed as filed and resubmit the
exhibit of sample premiums.
""")
    w("manual/rule_4C_increased_limits.txt", """BOP Manual - Rule 4.C Increased Limits (as filed 2019, unchanged)

A. Liability limits shown in the Increased Limits table are rated with the table factor.
B. For a limit between two limits in the table, the factor is interpolated on the logarithm of the limit:
     factor = f_low + (f_high - f_low) * ln(limit / limit_low) / ln(limit_high / limit_low)
   rounded to three decimals.
C. Limits above the highest limit in the table are referred to the underwriting department.
""")
    # ---- s5 capping and transition
    renew = [p for p in book if p["renewal"] >= date(2026, 1, 1)]
    capped_up = capped_down = 0
    tot_target = tot_capped = D(0)
    agree, year2 = [], []
    for p in renew:
        final, before, minp = rate(t26, p, True)
        a = cap(before, minp, p["prior"], "cap_then_min")
        b = cap(before, minp, p["prior"], "min_then_cap")
        tot_target += final
        tot_capped += a
        if a > final:
            capped_up += 1
        elif a < final:
            capped_down += 1
        if a == b:
            agree.append((p, a, final))
    rng5 = random.Random(55)
    probes5 = [x for x in agree if x[1] != x[2]]
    rng5.shuffle(probes5)
    probes5 = probes5[:4]
    for p, a, final in probes5:
        # 2027 renewal: same exposures, tables unchanged: moves another step toward target
        _, before, minp = rate(t26, p, True)
        f0, b0, m0 = rate(t26, p, False)
        a0 = cap(b0, m0, p["prior"], "cap_then_min")
        year2.append({"policy": p["policy"], "prior": str(p["prior"]), "target": str(final), "capped_2026": str(a),
                      "capped_2027": str(cap(before, minp, a, "cap_then_min")),
                      "without_commission": {"target": str(f0), "capped_2026": str(a0), "capped_2027": str(cap(b0, m0, a0, "cap_then_min"))}})
    TRUTH["s4"] = {"renewals": len(renew), "capped_up": capped_up, "capped_down": capped_down, "total_target": str(tot_target),
                   "total_capped": str(tot_capped), "probes": year2,
                   "order_sensitive_count": len(renew) - len(agree)}
    # ---- s7 legacy workbook export (2024 rates): wide layout
    t24 = t25.copy()
    rng7 = random.Random(24)
    for c in CLASSES:
        pr, lr = t24.base[c[0]]
        t24.base[c[0]] = (r2(pr * D(rng7.choice(["0.95", "0.97", "0.98"]))), r2(lr * D(rng7.choice(["0.96", "0.98"]))))
    for k in list(t24.terr):
        a, b = t24.terr[k]
        t24.terr[k] = (r3(a * D("0.98")), b)
    rows = [["Class", "Description", "Group", "Prop Rate", "Liab Rate"] + [f"{k} prop" for k in sorted(t24.terr) if k.startswith("IL")]]
    # the old workbook repeated the territory factors on every class row (wide); the importer must not take them per class
    for c in CLASSES:
        rows.append([c[0], c[1], c[2], f"{t24.base[c[0]][0]:.2f}", f"{t24.base[c[0]][1]:.2f}"] +
                    [f"{t24.terr[k][0]:.3f}" for k in sorted(t24.terr) if k.startswith("IL")])
    w("legacy/rating_workbook_2024/BOP_rates_2024.csv", csvtext(rows), crlf=True)
    w("legacy/rating_workbook_2024/BOP_liab_terr_2024.csv",
      csvtext([["Territory", "Liab Factor"]] + [[k, f"{t24.terr[k][1]:.3f}"] for k in sorted(t24.terr) if k.startswith("IL")]), crlf=True)
    w("legacy/rating_workbook_2024/BOP_other_2024.csv", csvtext(
        [["Table", "Key", "Factor"]] + [["Deductible", k, f"{v:.3f}"] for k, v in sorted(t24.ded.items())] +
        [["Protection", k, f"{v:.3f}"] for k, v in sorted(t24.pc.items())] + [["ILF", f"{k:,}", f"{v:.3f}"] for k, v in sorted(t24.ilf.items())] +
        [["Minimum", k, v] for k, v in t24.minp.items()]), crlf=True)
    w("legacy/rating_workbook_2024/README.txt", "Exported from the old rating workbook (sheet 'Rates 2024', effective 2024-01-01 to 2024-12-31).\n"
      "Amounts as shown in the sheet. Limit keys use thousands separators as in the sheet.\n")
    TRUTH["s7"] = {"with_commission": {p["policy"]: rate(t24, p, True, worksheet=True)["premium"] for p in probes},
                   "without_commission": {p["policy"]: rate(t24, p, False, worksheet=True)["premium"] for p in probes},
                   "base_rates": {c[0]: [f"{t24.base[c[0]][0]:.2f}", f"{t24.base[c[0]][1]:.2f}"] for c in CLASSES}}
    # ---- s8 removal of commission
    TRUTH["s8"] = {"probe_without_commission_2025-07": {p["policy"]: str(rate(t2507, p, False)[0]) for p in probes},
                   "impact_without_commission": s3, "book4_total_without_commission": str(sum(rate(t2507, p, False, "log")[0] for p in book4))}
    w("filing/compliance_memo_commission_2025-11.txt", """Compliance memo, 18 November 2025

The agency tier load (1.000 / 1.020 / 1.035) is not part of any filed rate or rule. Charging insureds a premium that
depends on which agency they use is unfiled rating and must stop with the January renewals. Commission is a
distribution cost; it is handled in the agency contracts, not in the rate. Please remove it from rating and tell us
which rate files used it.
""")
    # ---- s9 order of capping and minimum premium (second review letter, with the affected policies)
    sens = []
    for p in renew:
        final, before, minp = rate(t26, p, False)
        a = cap(before, minp, p["prior"], "cap_then_min")
        b = cap(before, minp, p["prior"], "min_then_cap")
        if a != b:
            sens.append({"policy": p["policy"], "filed_order_premium": str(a), "other_order_premium": str(b), "minimum": str(minp)})
    w("filing/DOI_objection_2025-12-09.txt", f"""State Department of Insurance - filing review, second objection letter (excerpt)
Filing: BOP 2026 rate revision with renewal capping (Rule 11)

Objection 1. Rule 11 as filed says: "The renewal premium is limited to the expiring premium plus or minus 15%. The
minimum premium of Rule 3 applies to the premium after this limitation." The capping exhibit shows renewals where the
premium after capping is below the minimum premium. Please correct and resubmit the capping exhibit for all
{len(renew):,} renewals.
""")
    TRUTH["s9"] = {"order_sensitive": sens[:12], "order_sensitive_count": len(sens),
                   "total_capped_filed_order": str(sum(cap(*rate(t26, p, False)[1:], p["prior"], "cap_then_min") for p in renew))}
    # ---- s10 multi-state + filing export
    t26m = t26.copy()
    write_tables(t26m, "tables_multistate/2026-01-01", "2026-01-01", which=("territory",), states=("IL", "IN", "WI"))
    w("tables_multistate/README.txt", "Territory factors for IL, IN and WI from 2026-01-01. Territory codes carry the state prefix.\n"
      "IN and WI were rated with the IL territory table until now (a known shortcut, see the 2024 audit).\n")
    book10 = make_book(9000, 10, t2507, [300000, 500000, 1000000, 2000000], states=("IL", "IN", "WI"), start_no=500000)
    write_book("book/inforce_multistate_2025-12-31.csv", book10)
    pin = [p for p in book10 if p["state"] == "IN"][:2] + [p for p in book10 if p["state"] == "WI"][:1]
    base_changes = [{"table": "base_rates", "key": c[0], "old": f"{t2507.base[c[0]][0]:.2f}/{t2507.base[c[0]][1]:.2f}",
                     "new": f"{t26.base[c[0]][0]:.2f}/{t26.base[c[0]][1]:.2f}"} for c in CLASSES if t26.base[c[0]] != t2507.base[c[0]]]
    new_terr = [{"table": "territory", "key": k, "old": "", "new": f"{v[0]:.3f}/{v[1]:.3f}"} for k, v in sorted(t26m.terr.items()) if k[:2] != "IL"]
    TRUTH["s10"] = {"probes": {p["policy"]: str(rate(t26m, p, False)[0]) for p in pin},
                    "probes_with_il_table": {p["policy"]: str(rate(t26m, {**p, "terr": "IL-" + p["terr"][3:]}, False)[0]) for p in pin},
                    "changed_rows_2025-07-01_to_2026-01-01": base_changes + [{"table": "deductible", "key": "10000", "old": "", "new": "0.760"}] + new_terr,
                    "changed_classes": [c["key"] for c in base_changes], "new_territories": [c["key"] for c in new_terr],
                    "changed_row_count": len(base_changes) + 1 + len(new_terr)}
    # ---- notes
    w("manual/bop_rating_steps_2025.txt", """BOP rating steps (my summary of the 2025 manual, Rules 2-6)

1. Property premium = building limit / 1,000 x property base rate (class) x territory property factor
   x deductible factor x protection class factor.  Round to the cent.
2. Liability premium = annual sales / 1,000 x liability base rate (class) x territory liability factor
   x increased limits factor (liability limit).  Round to the cent.
3. Policy premium = property + liability, rounded to whole dollars (half up).
4. Minimum premium by class group (Rule 3) applies to the policy premium.
5. Tables are versioned by effective date. New business is rated with the tables in effect on the quote date,
   renewals with the tables in effect on the renewal date.
A policy without a building (contents-only offices) has property premium 0.
""")
    # check-only: a book with a class code that has no base rate and a limit above the table
    bad = csvtext([BOOK_HDR, ["BOPIL9000001", "IL", "IL-02", "RT-299", 300000, 900000, 1000000, 1000, 5, "AG0007", "A", "2026-02-01", "1200"],
                   ["BOPIL9000002", "IL", "IL-04", "OF-110", 250000, 400000, 5000000, 500, 4, "AG0008", "B", "2026-03-01", "900"],
                   ["BOPIL9000003", "IL", "IL-09", "WH-501", 800000, 2000000, 1000000, 1000, 5, "AG0009", "A", "2026-03-01", "2100"]])
    w("book_with_errors.csv", bad, base=C)
    # check-only: an actuary proposal with three mistakes (a duplicated class row, a class with a missing rate, a
    # deductible factor typed with a comma); the compile step must name all three before any rating starts
    rows = [["class_code", "description", "class_group", "property_rate_per_1000_bldg", "liability_rate_per_1000_sales"]]
    for c in CLASSES:
        rows.append([c[0], c[1], c[2], f"{t26.base[c[0]][0]:.2f}", "" if c[0] == "WH-520" else f"{t26.base[c[0]][1]:.2f}"])
    rows.insert(5, list(rows[4]))
    w("proposal_with_errors/base_rates_2026-04-01.csv", csvtext(rows), base=C)
    w("proposal_with_errors/deductible_factors_2026-04-01.csv",
      csvtext([["deductible", "factor"]] + [[k, f"{v:.3f}".replace(".", ",") if k == 2500 else f"{v:.3f}"] for k, v in sorted(t26.ded.items())]), base=C)
    # s8: a table folder that still carries the agency tier factor (as sales asked for it in August 2025)
    w("tables_with_agency_tier/agency_tier_factors_2025-10-01.csv",
      csvtext([["agency_tier", "factor"], ["A", "1.000"], ["B", "1.020"], ["C", "1.035"]]), base=C)
    TRUTH["s6"] = {"errors": {"duplicate_class": rows[4][0], "missing_rate_class": "WH-520", "bad_deductible_key": "2500"}}
    T.mkdir(parents=True, exist_ok=True)
    (T / "ratebook.json").write_text(json.dumps(TRUTH, indent=1, sort_keys=True, default=str) + "\n")


if __name__ == "__main__":
    main()
