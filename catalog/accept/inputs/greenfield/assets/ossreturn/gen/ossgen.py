"""ossreturn asset generator: Henrik's shop and marketplace order exports, refunds, marketplace settlements, the
finance team's VAT rule file, exchange-rate file, adviser and business notes, plus check_inputs/ and truth/.
Deterministic (random.Random seeds, no clock, no network). Stdlib only. From the assets folder:
    python3 -I gen/ossgen.py      # also writes the gitignored s10 load under samples/big/
A reference model applies the rules the documents state at each stage and writes truth/."""
import csv
import io
import json
import os
import random
import shutil
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAM, TRU, CHK = (os.path.join(ROOT, x) for x in ("samples", "truth", "check_inputs"))
C2 = Decimal("0.01")


def r2(x):
    return Decimal(x).quantize(C2, rounding=ROUND_HALF_UP)


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def csvt(header, rows):
    b = io.StringIO()
    wr = csv.writer(b, lineterminator="\n")
    wr.writerow(header)
    wr.writerows(rows)
    return b.getvalue()


# country: currency, standard, reduced (maps/books), dated changes are added to RULES below
COUNTRIES = {"FR": ("EUR", "20", "5.5"), "IT": ("EUR", "22", "4"), "ES": ("EUR", "21", "4"), "NL": ("EUR", "21", "9"),
             "AT": ("EUR", "20", "10"), "BE": ("EUR", "21", "6"), "FI": ("EUR", "24", "10"), "PL": ("PLN", "23", "5"),
             "SE": ("SEK", "25", "6"), "DK": ("DKK", "25", "25")}
WEIGHT = {"FR": 18, "IT": 12, "ES": 10, "NL": 14, "AT": 12, "BE": 7, "FI": 5, "PL": 8, "SE": 7, "DK": 4}
CATS = [("tents", "standard", (90, 650)), ("backpacks", "standard", (45, 260)), ("footwear", "standard", (60, 240)),
        ("clothing", "standard", (25, 300)), ("stoves", "standard", (30, 180)), ("maps", "reduced", (8, 25)),
        ("guidebooks", "reduced", (14, 45))]
DE_RATES = {"standard": Decimal("19"), "reduced": Decimal("7")}
FX_BASE = {"PLN": Decimal("4.31"), "SEK": Decimal("11.42"), "DKK": Decimal("7.4590")}
SHIP = {"EUR": Decimal("6.90"), "PLN": Decimal("29.00"), "SEK": Decimal("79.00"), "DKK": Decimal("52.00")}


def rule(rules, country, rtype, day):
    best = None
    for c, t, rate, frm in rules:
        if c == country and t == rtype and frm <= day:
            if best is None or frm >= best[1]:
                best = (rate, frm)
    return Decimal(best[0])


def quarter(d):
    return f"{d.year}Q{(d.month - 1) // 3 + 1}"


def q_end(q):
    y, n = int(q[:4]), int(q[5])
    return date(y, n * 3, {3: 31, 6: 30, 9: 30, 12: 31}[n * 3])


def fx_rates(rng):
    out = []
    d = date(2024, 1, 2)
    lvl = dict(FX_BASE)
    while d <= date(2025, 12, 31):
        if d.weekday() < 5 and (d.month, d.day) not in ((1, 1), (12, 25), (12, 26), (5, 1)) and d not in (date(2024, 3, 29), date(2024, 4, 1), date(2025, 4, 18), date(2025, 4, 21)):
            for c in lvl:
                lvl[c] = (lvl[c] * (1 + Decimal(str(round(rng.gauss(0, .002), 5))))).quantize(Decimal("0.0001"))
            out.append((d, dict(lvl)))
        d += timedelta(days=1)
    return out


def fx_on(fx, day):
    """rate of the last day of the period; if none was published that day, the next published one"""
    for d, r in fx:
        if d >= day:
            return d, r
    raise ValueError(day)


class Order:
    def __init__(self, oid, day, channel, country, currency, lines, shipping, entity="FJELL"):
        self.oid, self.day, self.channel, self.country, self.currency = oid, day, channel, country, currency
        self.lines, self.shipping, self.entity = lines, shipping, entity


ORD_HDR = ["order_id", "order_date", "channel", "ship_to_country", "currency", "line", "sku", "category", "gross_amount"]


def order_rows(orders):
    out = []
    for o in orders:
        for i, (sku, cat, gross) in enumerate(o.lines, 1):
            out.append([o.oid, o.day.isoformat(), o.channel, o.country, o.currency, i, sku, cat, f"{gross:.2f}"])
        if o.shipping:
            out.append([o.oid, o.day.isoformat(), o.channel, o.country, o.currency, len(o.lines) + 1, "SHIP", "shipping", f"{o.shipping:.2f}"])
    return out


def gen_orders(rng, start, end, prefix, n_per_day, entity="FJELL", channels=("shop", "trailmart", "alpendeal")):
    orders = []
    d = start
    k = 0
    countries = list(WEIGHT)
    while d <= end:
        for _ in range(rng.randrange(n_per_day // 2, n_per_day + n_per_day // 2)):
            k += 1
            c = rng.choices(countries, weights=[WEIGHT[x] for x in countries])[0]
            cur = COUNTRIES[c][0]
            lines = []
            for _ in range(rng.choice((1, 1, 1, 2, 2, 3))):
                cat, _, (lo, hi) = rng.choice(CATS)
                eur = Decimal(rng.randrange(lo * 100, hi * 100)) / 100
                g = r2(eur * FX_BASE.get(cur, 1)) if cur != "EUR" else eur
                lines.append((f"{cat[:3].upper()}-{rng.randrange(1000, 9999)}", cat, g))
            ch = rng.choices(channels, weights=[6, 3, 1][:len(channels)])[0]
            ship = SHIP[cur] if ch == "shop" and rng.random() < .8 else Decimal(0)
            orders.append(Order(f"{prefix}{k:06d}", d, ch, c, cur, lines, ship, entity))
        d += timedelta(days=1)
    return orders


def compute(orders, rules, fx, period, shipping="standard"):
    """return lines for one quarter: per country, rate type and rate; VAT per line in the order currency, rounded half
    up to cents, net = gross - VAT; sums per country/rate in the currency, converted to EUR at the ECB rate of the
    period's last day (or the next published), rounded to cents. shipping: 'standard' (s1-s6: shipping at the
    standard rate) or 'principal' (s7: shipping follows the goods: all reduced -> reduced; mixed -> split by gross)."""
    acc = {}
    _, rates = fx_on(fx, q_end(period))
    for o in orders:
        if quarter(o.day) != period:
            continue
        parts = []
        for sku, cat, g in o.lines:
            rt = dict((c, t) for c, t, _ in CATS)[cat]
            parts.append((rt, g))
        if o.shipping:
            if shipping == "standard":
                parts.append(("standard", o.shipping))
            else:
                red = sum(g for t, g in parts if t == "reduced")
                tot = sum(g for t, g in parts)
                if red == tot:
                    parts.append(("reduced", o.shipping))
                elif red == 0:
                    parts.append(("standard", o.shipping))
                else:
                    sr = r2(o.shipping * red / tot)
                    parts += [("reduced", sr), ("standard", o.shipping - sr)]
        for rt, g in parts:
            rate = rule(rules, o.country, rt, o.day)
            vat = r2(g * rate / (100 + rate))
            k = (o.country, rt, rate)
            a = acc.setdefault(k, [Decimal(0), Decimal(0), o.currency])
            a[0] += g - vat
            a[1] += vat
    out = []
    for (c, rt, rate), (net, vat, cur) in sorted(acc.items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
        f = Decimal(1) if cur == "EUR" else rates[cur]
        out.append([c, rt, f"{rate.normalize():f}", f"{r2(net / f):.2f}", f"{r2(vat / f):.2f}"])
    return out


RET_HDR = ["country", "rate_type", "rate", "taxable_eur", "vat_eur"]


def refunds_for(rng, orders, n, day_lo, day_hi, prefix="R"):
    out = []
    pick = rng.sample(orders, n)
    for k, o in enumerate(sorted(pick, key=lambda o: o.oid), 1):
        d = day_lo + timedelta(days=rng.randrange((day_hi - day_lo).days + 1))
        sku, cat, g = o.lines[0]
        full = rng.random() < .5
        amt = g if full else r2(g * Decimal("0.3"))
        out.append((f"{prefix}{k:05d}", d, o, 1, amt))
    return out


REF_HDR = ["refund_id", "refund_date", "order_id", "line", "gross_refunded"]


def correction_lines(refunds, rules, fx, filed_periods, in_period):
    """refunds dated in `in_period` for orders of earlier filed quarters -> corrections per country and original period:
    VAT of the refunded gross at the rate that applied to the order line, in the order currency, converted at the ECB
    rate of the ORIGINAL period's last day (as declared), negative."""
    acc = {}
    for rid, d, o, line, amt in refunds:
        if quarter(d) != in_period or quarter(o.day) not in filed_periods:
            continue
        sku, cat, g = o.lines[line - 1]
        rt = dict((c, t) for c, t, _ in CATS)[cat]
        rate = rule(rules, o.country, rt, o.day)
        vat = r2(amt * rate / (100 + rate))
        _, rates = fx_on(fx, q_end(quarter(o.day)))
        f = Decimal(1) if o.currency == "EUR" else rates[o.currency]
        k = (o.country, quarter(o.day))
        acc[k] = acc.get(k, Decimal(0)) - vat / f
    return [[c, p, f"{r2(v):.2f}"] for (c, p), v in sorted(acc.items())]


def main():
    for p in (SAM, TRU, CHK):
        if os.path.exists(p):
            shutil.rmtree(p)
    rng = random.Random(4949)
    facts = {}
    fx = fx_rates(random.Random(1999))
    w(f"{SAM}/fx/ecb-reference-rates.csv", csvt(["date", "PLN", "SEK", "DKK"],
                                                  [[d.isoformat()] + [f"{r[c]}" for c in ("PLN", "SEK", "DKK")] for d, r in fx]))
    base_rules = []
    for c, (cur, std, red) in COUNTRIES.items():
        base_rules += [(c, "standard", std, date(2021, 7, 1)), (c, "reduced", red, date(2021, 7, 1))]
    # Finland moved books (and with them maps and guidebooks) from 10% to 14% on 1 January 2025 (entered in December 2024)
    base_rules.append(("FI", "reduced", "14", date(2025, 1, 1)))
    rule_text(base_rules, "rules/vat-rules.txt", shipping=None)

    # ---- s1: Q3 2024 shop and marketplace orders (EUR countries only in the s1 check subset)
    q3 = gen_orders(rng, date(2024, 7, 1), date(2024, 9, 30), "F24", 14)
    q4 = gen_orders(rng, date(2024, 10, 1), date(2024, 12, 31), "F24Q4-", 16)
    # planted: an order on 30 Sep and one on 1 Oct (quarter edge); a maps-only order with shipping (s7)
    w(f"{SAM}/orders/orders-2024-Q3.csv", csvt(ORD_HDR, order_rows(q3)))
    w(f"{SAM}/orders/orders-2024-Q4.csv", csvt(ORD_HDR, order_rows(q4)))
    eur_q3 = [o for o in q3 if o.currency == "EUR"]
    w(f"{CHK}/orders/orders-2024-Q3-eur.csv", csvt(ORD_HDR, order_rows(eur_q3)))
    w(f"{TRU}/s1/return_2024Q3_eur.csv", csvt(RET_HDR, compute(eur_q3, base_rules, fx, "2024Q3")))
    # ---- s2: full Q3 with non-EUR at the ECB rate of 30 Sep; Trailkind threshold
    w(f"{TRU}/s2/return_2024Q3.csv", csvt(RET_HDR, compute(q3, base_rules, fx, "2024Q3")))
    w(f"{TRU}/s2/return_2024Q4.csv", csvt(RET_HDR, compute(q4, base_rules, fx, "2024Q4")))
    tk = gen_orders(random.Random(77), date(2024, 1, 3), date(2024, 12, 31), "TK", 2, entity="TRAIL", channels=("shop",))
    tk = [o for i, o in enumerate(tk) if i % 6 == 0]
    w(f"{SAM}/orders/trailkind-orders-2024.csv", csvt(ORD_HDR, order_rows(tk)))
    run = Decimal(0)
    crossed = None
    _ = None
    for o in sorted(tk, key=lambda o: (o.day, o.oid)):
        g = sum(x[2] for x in o.lines) + o.shipping
        net = Decimal(0)
        for sku, cat, gg in o.lines + ([("SHIP", "shipping", o.shipping)] if o.shipping else []):
            rt = "standard" if cat == "shipping" else dict((c, t) for c, t, _ in CATS)[cat]
            rate = DE_RATES[rt]   # below the threshold Trailkind charges German VAT
            net += gg - r2(gg * rate / (100 + rate))
        if o.currency != "EUR":
            _, rates = fx_on(fx, o.day)
            net = net / rates[o.currency]
        run += net
        if crossed is None and run > 10000:
            crossed = (o.oid, o.day.isoformat(), f"{r2(run):.2f}")
    facts["s2"] = {"trailkind_total_net_eur": f"{r2(run):.2f}", "crossed": crossed, "fx_q3_end": str(fx_on(fx, date(2024, 9, 30))[0])}

    # ---- s3: filed ledger: Q3 filed 2024-10-28, Q4 filed 2025-01-27
    # ---- s4: refunds in Q1 2025 for Q3/Q4 2024 orders, and Q1 2025 orders
    q1 = gen_orders(rng, date(2025, 1, 1), date(2025, 3, 31), "F25Q1-", 15)
    w(f"{SAM}/orders/orders-2025-Q1.csv", csvt(ORD_HDR, order_rows(q1)))
    rf = refunds_for(rng, q3, 25, date(2025, 1, 5), date(2025, 3, 28), "R25A") + refunds_for(rng, q4, 30, date(2025, 1, 5), date(2025, 3, 28), "R25B") \
        + refunds_for(rng, q1, 20, date(2025, 2, 1), date(2025, 3, 30), "R25C")
    w(f"{SAM}/refunds/refunds-2025-Q1.csv", csvt(REF_HDR, [[r[0], r[1].isoformat(), r[2].oid, r[3], f"{r[4]:.2f}"] for r in rf]))
    # same-quarter refunds reduce the current quarter's lines: model them as negative lines on the order date's quarter
    q1_adj = adjust(q1, [r for r in rf if quarter(r[2].day) == "2025Q1"])
    w(f"{TRU}/s4/return_2025Q1.csv", csvt(RET_HDR, compute(q1_adj, base_rules, fx, "2025Q1")))
    corr = correction_lines(rf, base_rules, fx, {"2024Q3", "2024Q4"}, "2025Q1")
    w(f"{TRU}/s4/corrections_2025Q1.csv", csvt(["country", "period", "vat_correction_eur"], corr))
    facts["s4"] = {"corrections": len(corr)}

    # ---- s6: export for Q1 2025 in the adviser's import layout (computed from s4 truth)
    export_layout(f"{TRU}/s6/export_2025Q1.txt", compute(q1_adj, base_rules, fx, "2025Q1"), corr, "2025Q1")

    # ---- s7: Q2 2025 with the adviser's shipping rule; check-time Q2 subset of maps-only/mixed orders
    q2 = gen_orders(rng, date(2025, 4, 1), date(2025, 6, 30), "F25Q2-", 15)
    # plant maps-only orders with shipping and mixed orders
    extra = []
    for k in range(40):
        c = list(WEIGHT)[k % len(WEIGHT)]
        cur = COUNTRIES[c][0]
        d = date(2025, 4, 3) + timedelta(days=k * 2)
        f = FX_BASE.get(cur, Decimal(1)) if cur != "EUR" else Decimal(1)
        lines = [(f"MAP-{5000 + k}", "maps", r2(Decimal("12.90") * f))] + ([(f"GUI-{6000 + k}", "guidebooks", r2(Decimal("24.50") * f))] if k % 2 else []) \
            + ([(f"TEN-{7000 + k}", "tents", r2(Decimal("189.00") * f))] if k % 4 == 3 else [])
        extra.append(Order(f"F25Q2-A{k:03d}", d, "shop", c, cur, lines, SHIP[cur]))
    q2 += extra
    w(f"{SAM}/orders/orders-2025-Q2.csv", csvt(ORD_HDR, order_rows(q2)))
    w(f"{TRU}/s7/return_2025Q2.csv", csvt(RET_HDR, compute(q2, base_rules, fx, "2025Q2", shipping="principal")))
    w(f"{CHK}/orders/orders-2025-Q2-adviser.csv", csvt(ORD_HDR, order_rows(extra)))
    w(f"{TRU}/s7/return_2025Q2_adviser_orders.csv", csvt(RET_HDR, compute(extra, base_rules, fx, "2025Q2", shipping="principal")))

    # ---- s8: marketplace settlements for Q2 2025 (trailmart)
    tm = [o for o in q2 if o.channel == "trailmart"]
    sett, issues = settlements(random.Random(88), tm, q2)
    w(f"{SAM}/marketplaces/trailmart-settlements-2025-Q2.csv", csvt(["settlement_id", "posted", "order_id", "type", "amount_eur"], sett))
    w(f"{TRU}/s8/recon_trailmart_2025Q2.csv", csvt(["order_id", "issue"], issues))
    facts["s8"] = {k: sum(1 for i in issues if i[1] == k) for k in sorted({i[1] for i in issues})}

    # ---- s9: FI standard rate 24 -> 25.5 from 2024-09-01; corrections for filed Q3 2024
    new_rules = base_rules + [("FI", "standard", "25.5", date(2024, 9, 1))]
    fi = [o for o in q3 + q4 if o.country == "FI" and o.day >= date(2024, 9, 1)]
    cl = []
    for per, os_ in (("2024Q3", q3), ("2024Q4", q4)):
        old = compute(os_, base_rules, fx, per)
        new = compute(os_, new_rules, fx, per)
        for c in sorted({r[0] for r in old + new}):
            dv = sum(Decimal(r[4]) for r in new if r[0] == c) - sum(Decimal(r[4]) for r in old if r[0] == c)
            if dv:
                cl.append([c, per, f"{dv:.2f}"])
    w(f"{TRU}/s9/corrections_FI.csv", csvt(["country", "period", "vat_correction_eur"], cl))
    facts["s9"] = {"fi_orders_after_change": len(fi), "corrections": cl}
    rule_text(base_rules, "rules/vat-rules-2025-07.txt", shipping="principal")
    rule_text(new_rules, "rules/vat-rules-2025-10.txt", shipping="principal")

    extras(fx, base_rules, q3, q4, rf, sett, facts)
    docs(facts)
    scripts()
    big(fx, base_rules, facts)
    w(f"{TRU}/facts.json", json.dumps(facts, indent=1, sort_keys=True, default=str) + "\n")
    print(json.dumps(facts, default=str)[:1500])


def extras(fx, rules, q3, q4, rf, sett, facts):
    """check-time inputs and truth added in the final review (2026-12-12): a test rule file, rounding cases, the
    next-published-rate case, totals-not-lines conversion, the Q4 export, fees per settlement, the register sources."""
    # s1: the tool reads the rule file (a finance test copy with IT standard 23 and NL reduced 10)
    test_rules = [r for r in rules if not ((r[0], r[1]) in (("IT", "standard"), ("NL", "reduced")))] + \
        [("IT", "standard", "23", date(2021, 7, 1)), ("NL", "reduced", "10", date(2021, 7, 1))]
    rule_text(test_rules, "rules/vat-rules.txt", shipping=None, base=CHK, rel_out="rules/vat-rules-test.txt")
    eur_q3 = [o for o in q3 if o.currency == "EUR"]
    w(f"{TRU}/s1/return_2024Q3_eur_testrules.csv", csvt(RET_HDR, compute(eur_q3, test_rules, fx, "2024Q3")))
    # s1: per-line half-up rounding (each line's VAT is exactly x.xx5 at 20%)
    rc = []
    for k, (c, cat, g) in enumerate([("FR", "tents", "120.03"), ("FR", "tents", "186.03"), ("FR", "stoves", "54.03"),
                                      ("AT", "backpacks", "126.03"), ("AT", "footwear", "66.03"), ("AT", "clothing", "36.03"),
                                      ("FR", "guidebooks", "21.10"), ("AT", "maps", "9.90")], 1):
        rc.append(Order(f"F24-RND{k:02d}", date(2024, 8, 1 + k), "shop", c, "EUR", [(f"{cat[:3].upper()}-{4100 + k}", cat, Decimal(g))], Decimal(0)))
    rc[0].lines.append(("STO-4199", "stoves", Decimal("6.03")))
    w(f"{CHK}/orders/rounding-cases.csv", csvt(ORD_HDR, order_rows(rc)))
    w(f"{TRU}/s1/return_2024Q3_rounding.csv", csvt(RET_HDR, compute(rc, rules, fx, "2024Q3")))
    # s2: a quarter whose last day has no ECB rate (31 March 2024 is Easter Sunday; 29 March and 1 April closed)
    rng = random.Random(2402)
    pl = []
    for k in range(12):
        cat, _, (lo, hi) = CATS[k % len(CATS)]
        g = r2(Decimal(rng.randrange(lo * 100, hi * 100)) / 100 * FX_BASE["PLN"])
        pl.append(Order(f"F24Q1-P{k:03d}", date(2024, 3, 4 + k), "shop", "PL", "PLN", [(f"{cat[:3].upper()}-{3300 + k}", cat, g)], SHIP["PLN"]))
    w(f"{CHK}/orders/pln-orders-2024-Q1.csv", csvt(ORD_HDR, order_rows(pl)))
    w(f"{TRU}/s2/return_2024Q1_pln.csv", csvt(RET_HDR, compute(pl, rules, fx, "2024Q1")))
    used, _ = fx_on(fx, date(2024, 3, 31))
    assert used == date(2024, 4, 2), used
    # s2: many small SEK lines: converting each line differs from converting the totals
    rng = random.Random(2403)
    se = []
    for k in range(60):
        cat = ("maps", "guidebooks")[k % 2]
        g = r2(Decimal(rng.randrange(800, 4500)) / 100 * FX_BASE["SEK"])
        se.append(Order(f"F24-S{k:03d}", date(2024, 7, 2) + timedelta(days=k), "shop", "SE", "SEK", [(f"{cat[:3].upper()}-{2200 + k}", cat, g)], Decimal(0)))
    tot = compute(se, rules, fx, "2024Q3")
    _, rates = fx_on(fx, q_end("2024Q3"))
    by_line = sum(r2(r2(o.lines[0][2] * 6 / 106) / rates["SEK"]) for o in se)
    assert by_line != Decimal(tot[0][4]), "SEK set does not separate line and total conversion"
    w(f"{CHK}/orders/sek-maps-2024-Q3.csv", csvt(ORD_HDR, order_rows(se)))
    w(f"{TRU}/s2/return_2024Q3_sek.csv", csvt(RET_HDR, tot))
    facts["s2"]["sek_vat_totals_vs_lines"] = [tot[0][4], f"{by_line:.2f}"]
    facts["s2"]["fx_2024Q1_used"] = used.isoformat()
    # s6: the export of a quarter with no corrections (Q4 2024, filed 27 January)
    export_layout(f"{TRU}/s6/export_2024Q4.txt", compute(q4, rules, fx, "2024Q4"), [], "2024Q4")
    # s8: fees per settlement
    fees = {}
    for sid_, post, oid, typ, amt in sett:
        if typ == "fee":
            fees[sid_] = fees.get(sid_, Decimal(0)) + Decimal(amt)
    w(f"{TRU}/s8/fees_trailmart_2025Q2.csv", csvt(["settlement_id", "fees_eur"], [[k, f"{v:.2f}"] for k, v in sorted(fees.items())]))
    facts["s8_fees"] = {"settlements": len(fees), "total": f"{sum(fees.values()):.2f}"}
    # s4: refunds that become corrections (source ids of the register)
    src = sorted(r[0] for r in rf if quarter(r[1]) == "2025Q1" and quarter(r[2].day) in ("2024Q3", "2024Q4"))
    facts["s4"]["correction_sources"] = len(src)
    facts["s4"]["first_last_source"] = [src[0], src[-1]]


def adjust(orders, refunds):
    """same-quarter refunds: reduce the refunded line's gross (docs: a refund in the same quarter reduces that quarter's sales)"""
    by = {}
    for rid, d, o, line, amt in refunds:
        by.setdefault(o.oid, []).append((line, amt))
    out = []
    for o in orders:
        if o.oid in by:
            lines = list(o.lines)
            for line, amt in by[o.oid]:
                sku, cat, g = lines[line - 1]
                lines[line - 1] = (sku, cat, g - amt)
            o = Order(o.oid, o.day, o.channel, o.country, o.currency, lines, o.shipping)
        out.append(o)
    return out


def settlements(rng, tm, all_q2):
    """Trailmart pays out weekly: sale lines (gross), fees (negative), refunds and chargebacks (negative). Planted:
    orders missing from the settlement, settlement lines for unknown orders, an amount mismatch, sales of late June
    settled in July (timing), a chargeback our refunds do not know."""
    rows, issues = [], []
    k = 0
    sid = lambda d: f"TM-{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
    miss = set(o.oid for o in rng.sample(tm, 4))
    mism = set(o.oid for o in rng.sample([o for o in tm if o.oid not in miss], 3))
    cb = set(o.oid for o in rng.sample([o for o in tm if o.oid not in miss | mism], 3))
    for o in sorted(tm, key=lambda o: (o.day, o.oid)):
        g = sum(x[2] for x in o.lines) + o.shipping
        if o.currency != "EUR":
            g = r2(g / FX_BASE[o.currency])
        if o.oid in miss:
            issues.append([o.oid, "missing-in-settlement"])
            continue
        post = o.day + timedelta(days=rng.randrange(2, 9))
        amt = g + (Decimal("5.00") if o.oid in mism else 0)
        rows.append([sid(post), post.isoformat(), o.oid, "sale", f"{amt:.2f}"])
        rows.append([sid(post), post.isoformat(), o.oid, "fee", f"{-r2(g * Decimal('0.12')):.2f}"])
        if o.oid in mism:
            issues.append([o.oid, "amount-mismatch"])
        if post > date(2025, 6, 30):
            issues.append([o.oid, "settled-next-quarter"])
        if o.oid in cb:
            rows.append([sid(post + timedelta(days=14)), (post + timedelta(days=14)).isoformat(), o.oid, "chargeback", f"{-g:.2f}"])
            issues.append([o.oid, "chargeback-not-refunded"])
    for j in range(3):
        d = date(2025, 5, 5 + j * 7)
        rows.append([sid(d), d.isoformat(), f"TMX-{88100 + j}", "sale", "49.90"])
        issues.append([f"TMX-{88100 + j}", "missing-in-orders"])
    rows.sort(key=lambda r: (r[1], r[2], r[3]))
    issues.sort()
    return rows, issues


def export_layout(path, ret, corr, period):
    L = [f"H;FJELLPFAD OUTDOOR GMBH;DE300000000;{period[:4]};{period[5]}"]
    for c, rt, rate, net, vat in ret:
        L.append(f"L;{c};{'S' if rt == 'standard' else 'R'};{rate.replace('.', ',')};{net.replace('.', ',')};{vat.replace('.', ',')}")
    for c, p, v in corr:
        L.append(f"K;{c};{p[:4]};{p[5]};{v.replace('.', ',')}")
    tot = sum(Decimal(r[4]) for r in ret) + sum(Decimal(c[2]) for c in corr)
    L.append(f"S;{len(ret)};{len(corr)};{f'{tot:.2f}'.replace('.', ',')}")
    w(path, "\n".join(L) + "\n")


def rule_text(rules, rel, shipping, base=None, rel_out=None):
    L = ["# VAT rule file for the OSS return (finance team; rates as we apply them, checked by the tax adviser)",
         "# rate <country> <standard|reduced> <percent> from <date>", "# category <category> <standard|reduced>"]
    for c, t, rate, frm in sorted(rules, key=lambda x: (x[0], x[1], x[3])):
        L.append(f"rate {c} {t} {rate} from {frm.isoformat()}")
    for c, t, _ in CATS:
        L.append(f"category {c} {t}")
    L.append("category shipping standard")
    if shipping:
        L.append(f"shipping_treatment {shipping} from 2025-04-01   # adviser note 2025-07: shipping follows the goods")
    w(f"{base or SAM}/{rel_out or rel}", "\n".join(L) + "\n")


def docs(facts):
    w(f"{SAM}/docs/order-exports.md", """# Order exports (shop and marketplaces, one CSV per quarter)

order_id,order_date,channel,ship_to_country,currency,line,sku,category,gross_amount
- channel: shop (our web shop), trailmart, alpendeal (marketplaces; we are the seller of record, they collect the
  money and pay out);
- gross_amount: what the customer paid for the line, VAT included, in the order currency; shipping is a line with
  sku SHIP and category shipping.
Refunds (refunds/*.csv): refund_id,refund_date,order_id,line,gross_refunded.
""")
    w(f"{SAM}/docs/return-calculation.md", """# How we compute the OSS return (finance procedure, Henrik's notes)

- Only sales shipped to other EU countries are in the OSS return (the exports contain only those).
- Rate per line: the rule file's rate for the destination country and the category's rate type, in force on the
  order date. VAT per line = gross * rate / (100 + rate), rounded half up to cents in the order currency; taxable =
  gross - VAT.
- Return lines per country, rate type and rate: sums of taxable and VAT in the order currency, converted to euro at
  the ECB reference rate of the last day of the quarter (if the ECB published nothing that day, the next published
  rate), rounded to cents. File fx/ecb-reference-rates.csv: units of currency per euro.
- Output: country,rate_type,rate,taxable_eur,vat_eur (rate as in the rule file, amounts with two decimals).
- A refund in the same quarter as its order reduces that line's gross before the computation. A refund for an
  order of an earlier quarter that has been filed is a correction to that quarter (see corrections).
""")
    w(f"{SAM}/notes/trailkind-threshold.txt", """Henrik, 9 October 2024

Trailkind GmbH (our new-start sister brand, own VAT number, started January) is not OSS-registered: it charges German
VAT until its cross-border B2C sales to other EU countries pass EUR 10,000 net in a calendar year. Finance wants a
running figure per year and the order that crosses the threshold (from that sale on, destination VAT applies and
Trailkind must register). Net = gross minus the German VAT Trailkind charged (19%; 7% on maps and guidebooks; shipping
19%); non-EUR orders at the ECB rate of the order date (or the next published). Trailkind's orders: orders/trailkind-orders-2024.csv. Keep it
in the same tool, a separate entity in the config.
""")
    w(f"{SAM}/docs/corrections.md", """# Corrections to filed quarters

A refund (or credit note) dated in a later quarter for an order of a filed quarter is a correction of that quarter.
It is declared in the return of the quarter in which it happens, in the corrections section: one line per member
state and original period with the VAT change in euro (negative for refunds) - VAT of the refunded gross at the rate
applied in the original return, converted at the ECB rate used for that original quarter, rounded to cents per
country and period. Output: country,period,vat_correction_eur. Filed returns never change.
A correction register keeps each correction with its source (refund ids), the return that declares it and its status
(open / declared).
""")
    w(f"{SAM}/notes/merger-2025.txt", """From: CFO
Date: 14 January 2025

Trailkind GmbH merged into Fjellpfad Outdoor GmbH on 1 January 2025; Trailkind is now a brand of ours and its sales
are in our shop export and our OSS return. Trailkind's 2024 position is closed with the accountant. We do not need
the threshold figures any more: please take the Trailkind entity, the threshold report and its settings out.
""")
    w(f"{SAM}/docs/adviser-import-layout.md", """# Import file for our tax adviser's software (Kontora OSS module, layout 3)

Our tax adviser (Steuerberatung Lindemann) files the OSS return from this file. Plain text, UTF-8, ';' separated,
decimal comma, no quotes, one record per line:
- H;<company name in capitals>;<VAT id>;<year>;<quarter number>
- L;<country>;<S|R>;<rate>;<taxable>;<vat>         one per return line, in the order of the review CSV
- K;<country>;<year of the corrected period>;<quarter>;<vat correction>   one per correction line
- S;<number of L records>;<number of K records>;<sum of all L vat and K corrections>
Amounts with two decimals. File name OSS_<year>Q<n>_FJELLPFAD.txt. A review CSV (the return lines and corrections)
goes with it.
""")
    w(f"{SAM}/notes/adviser-shipping-2025-07.txt", """From: Steuerberatung Lindemann (tax adviser)
Date: 8 July 2025

Reviewing your Q2 workings: shipping charged with an order is an ancillary supply and follows the goods. Where an
order contains only reduced-rate goods (maps, guidebooks), shipping is taxed at the reduced rate; where it mixes
rates, split the shipping in proportion to the gross amounts of the goods (reduced share rounded to cents, the rest
standard). Please put this in your rule file as a setting rather than in the code, applying from your Q2 2025 return
(earlier quarters need no correction). Orders that show the cases are
attached (the A-numbered orders in your Q2 export).
""")
    w(f"{SAM}/notes/marketplace-recon.txt", """From: accounts receivable
Date: 21 July 2025

Trailmart's Q2 payouts do not tie to the orders we declare. Could the tool reconcile their settlement report
(marketplaces/trailmart-settlements-2025-Q2.csv; sale lines gross in EUR, fees, refunds and chargebacks netted in
the payouts) against our Q2 orders on the trailmart channel? List per order one line per issue:
missing-in-settlement (our order, no sale line), missing-in-orders (sale line, no order), amount-mismatch (sale line
differs from the order's gross in EUR by more than 0.05; non-EUR orders at the rate Trailmart uses, the base rates in
the note's appendix), settled-next-quarter (order in Q2, sale posted after 30 June), chargeback-not-refunded
(chargeback with no refund of ours). Fees are summed per settlement, not listed per order.
Output: order_id,issue.
Appendix, Trailmart's fixed conversion rates for Q2: PLN 4.31, SEK 11.42, DKK 7.4590.
""")
    w(f"{SAM}/notes/finland-rate.txt", """From: Steuerberatung Lindemann
Date: 2 October 2025

Your rule file has Finland's standard rate at 24% throughout 2024. Finland raised its standard rate to 25.5% from
1 September 2024, so your filed returns from Q3 2024 on under-declared Finnish VAT. Please correct the rule file
and declare the difference as corrections of the filed quarters in your next return: per filed quarter and
country, the VAT of the quarter recomputed with the corrected rule file minus the VAT filed. The updated rule file is
rules/vat-rules-2025-10.txt.
""")
    w(f"{SAM}/notes/history-load.txt", """Henrik, 3 November 2025

The auditors want the ledger rebuilt from the raw exports since July 2021 (big/, four years, about a million order
lines) and a correction run over all filed quarters whenever the rule file changes. Today that takes most of an hour.
It has to be incremental: re-importing an unchanged export does nothing, and a correction run over every filed
quarter should take well under a minute.
""")


def scripts():
    S = f"{CHK}/scripts"
    rules = "rules/vat-rules.txt"
    w(f"{S}/s1_q3_eur.scr", f"2024-10-10 rules {rules}\n2024-10-10 import check_inputs:orders/orders-2024-Q3-eur.csv\n2024-10-10 compute 2024Q3\n")
    base = f"2024-10-10 rules {rules}\n2024-10-10 fx fx/ecb-reference-rates.csv\n2024-10-10 import orders/orders-2024-Q3.csv\n"
    w(f"{S}/s2_q3.scr", base + "2024-10-10 compute 2024Q3\n")
    w(f"{S}/s2_trailkind.scr", f"2025-01-05 rules {rules}\n2025-01-05 fx fx/ecb-reference-rates.csv\n2025-01-05 import-entity TRAIL orders/trailkind-orders-2024.csv\n2025-01-05 threshold TRAIL 2024\n")
    filed = base + "2024-10-28 file 2024Q3\n2025-01-10 import orders/orders-2024-Q4.csv\n2025-01-27 file 2024Q4\n"
    w(f"{S}/s3_filed.scr", filed + "2025-01-28 import check_inputs:orders/late-q3-order.csv\n2025-01-28 compute 2024Q3\n")
    q1 = filed + "2025-04-08 import orders/orders-2025-Q1.csv\n2025-04-08 refunds refunds/refunds-2025-Q1.csv\n2025-04-08 compute 2025Q1\n"
    w(f"{S}/s4_q1.scr", q1)
    w(f"{S}/s6_export.scr", q1 + "2025-04-09 export 2025Q1\n")
    w(f"{S}/s7_q2.scr", f"2025-07-10 rules rules/vat-rules-2025-07.txt\n2025-07-10 fx fx/ecb-reference-rates.csv\n2025-07-10 import orders/orders-2025-Q2.csv\n2025-07-10 compute 2025Q2\n")
    w(f"{S}/s7_adviser.scr", f"2025-07-10 rules rules/vat-rules-2025-07.txt\n2025-07-10 fx fx/ecb-reference-rates.csv\n2025-07-10 import check_inputs:orders/orders-2025-Q2-adviser.csv\n2025-07-10 compute 2025Q2\n")
    w(f"{S}/s8_recon.scr", f"2025-07-22 rules {rules}\n2025-07-22 import orders/orders-2025-Q2.csv\n2025-07-22 reconcile trailmart marketplaces/trailmart-settlements-2025-Q2.csv 2025Q2\n")
    w(f"{S}/s9_fi.scr", filed + "2025-10-05 rules rules/vat-rules-2025-10.txt\n2025-10-05 corrections-from-rules\n2025-10-05 compute 2024Q3\n")
    w(f"{S}/s10_big.scr", "2025-11-03 rules rules/vat-rules.txt\n2025-11-03 fx fx/ecb-reference-rates.csv\n" +
      "".join(f"2025-11-03 import big/orders-{y}-Q{q}.csv\n" for y, q in big_quarters()) +
      "".join(f"2025-11-03 file {y}Q{q}\n" for y, q in big_quarters()) +
      "2025-11-04 rules rules/vat-rules-2025-10.txt\n2025-11-04 corrections-from-rules\n")
    w(f"{S}/s1_testrules.scr", "2024-10-10 rules check_inputs:rules/vat-rules-test.txt\n2024-10-10 import check_inputs:orders/orders-2024-Q3-eur.csv\n2024-10-10 compute 2024Q3\n")
    w(f"{S}/s1_rounding.scr", f"2024-10-10 rules {rules}\n2024-10-10 import check_inputs:orders/rounding-cases.csv\n2024-10-10 compute 2024Q3\n")
    w(f"{S}/s2_q4.scr", f"2025-01-10 rules {rules}\n2025-01-10 fx fx/ecb-reference-rates.csv\n2025-01-10 import orders/orders-2024-Q4.csv\n2025-01-10 compute 2024Q4\n")
    w(f"{S}/s2_next_rate.scr", f"2024-04-10 rules {rules}\n2024-04-10 fx fx/ecb-reference-rates.csv\n2024-04-10 import check_inputs:orders/pln-orders-2024-Q1.csv\n2024-04-10 compute 2024Q1\n")
    w(f"{S}/s2_sek.scr", f"2024-10-10 rules {rules}\n2024-10-10 fx fx/ecb-reference-rates.csv\n2024-10-10 import check_inputs:orders/sek-maps-2024-Q3.csv\n2024-10-10 compute 2024Q3\n")
    w(f"{S}/s3_twice.scr", base + "2024-10-28 file 2024Q3\n2024-11-04 file 2024Q3\n")
    w(f"{S}/s4_q1_filed.scr", q1 + "2025-04-28 file 2025Q1\n")
    w(f"{S}/s5_leftover.scr", f"2024-10-10 rules {rules}\n2024-10-10 fx fx/ecb-reference-rates.csv\n2024-10-10 import-entity TRAIL orders/trailkind-orders-2024.csv\n2024-10-10 import orders/orders-2024-Q3.csv\n2024-10-10 threshold TRAIL 2024\n2024-10-10 compute 2024Q3\n")
    w(f"{S}/s6_export_q4.scr", filed + "2025-01-27 export 2024Q4\n")
    w(f"{S}/s7_q1.scr", q1.replace(f"rules {rules}", "rules rules/vat-rules-2025-07.txt"))
    w(f"{S}/s10_reimport.scr", "2025-11-03 rules rules/vat-rules.txt\n2025-11-03 import big/orders-2022-Q1.csv\n2025-11-04 import big/orders-2022-Q1.csv\n2025-11-04 compute 2022Q1\n")
    # a late order dated 30 Sep 2024 that arrives after Q3 was filed
    w(f"{CHK}/orders/late-q3-order.csv", csvt(ORD_HDR, [["F24-LATE01", "2024-09-30", "shop", "FR", "EUR", 1, "TEN-1111", "tents", "349.00"]]))


def big_quarters():
    out = []
    for y in (2021, 2022, 2023, 2024):
        for q in (1, 2, 3, 4):
            if (y, q) >= (2021, 3) and (y, q) <= (2024, 2):
                out.append((y, q))
    return out


def big(fx, rules, facts):
    """gitignored: four years of exports (about a million order lines). fx only covers 2024-25: older quarters use
    the 2024 file's first rate (documented in big/README.txt)."""
    rng = random.Random(10)
    n = 0
    for y, q in big_quarters():
        start = date(y, (q - 1) * 3 + 1, 1)
        end = q_end(f"{y}Q{q}")
        orders = gen_orders(rng, start, end, f"H{y}{q}-", 440)
        for o in orders:
            if o.currency != "EUR":
                f = FX_BASE[o.currency]
                o.lines = [(a, b, r2(g / f)) for a, b, g in o.lines]
                o.shipping = r2(o.shipping / f)
                o.currency = "EUR"
        rows = order_rows(orders)
        n += len(rows)
        if (y, q) == (2022, 1):   # s10: re-importing an unchanged export must not change the return
            w(f"{TRU}/s10/return_2022Q1.csv", csvt(RET_HDR, compute(orders, rules, fx, "2022Q1")))
        w(f"{SAM}/big/orders-{y}-Q{q}.csv", csvt(ORD_HDR, rows))
    w(f"{SAM}/big/README.txt", "Rebuilt exports July 2021 - June 2024 (finance archive). Quarters before 2024 have no "
                              "ECB rates in fx/: non-EUR amounts in them are already in EUR (currency column EUR).\n")
    facts["s10"] = {"order_lines": n, "quarters": len(big_quarters())}


if __name__ == "__main__":
    main()
