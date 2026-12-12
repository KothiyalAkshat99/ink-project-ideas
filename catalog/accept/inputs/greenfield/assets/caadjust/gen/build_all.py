#!/usr/bin/env python3
"""caadjust asset generator (stdlib only, deterministic).

Writes Cathal's fund-administration files into samples/, the check-only inputs into check_inputs/, the s9 bulk set
into samples/bulk/ (gitignored, MANIFEST committed:false) and truth/caadjust.json.

Everything is fictional (funds, issuers, ISINs with valid check digits on made-up issuer codes) except the ECB euro
reference rates, which come unchanged from gen/src/eurofxref-hist.zip.

Run from the assets folder:  python3 -I gen/build_all.py [--no-bulk]
"""
import csv
import gzip
import io
import json
import math
import os
import random
import sys
import zipfile
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP, ROUND_FLOOR

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "samples")
CI = os.path.join(ROOT, "check_inputs")
T = os.path.join(ROOT, "truth")
SEED = 20240528
C2 = Decimal("0.01")


def q2(x):
    return Decimal(x).quantize(C2, rounding=ROUND_HALF_UP)


def q4(x):
    return Decimal(x).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def d(s):
    return date(int(s[0:4]), int(s[5:7]), int(s[8:10]))


def ymd(x):
    return x.strftime("%Y%m%d")


def wcsv(path, header, rows, delim=",", crlf=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delim, lineterminator="\r\n" if crlf else "\n")
        w.writerow(header)
        for r in rows:
            w.writerow(r)


def wtext(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------------------------------------------------------------- calendars (public exchange holiday facts)
HOL = {
    "XNYS": ["2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29", "2023-06-19", "2023-07-04",
             "2023-09-04", "2023-11-23", "2023-12-25", "2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29",
             "2024-05-27", "2024-06-19", "2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25", "2025-01-01",
             "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04",
             "2025-09-01", "2025-11-27", "2025-12-25"],
    "XETR": ["2023-04-07", "2023-04-10", "2023-05-01", "2023-12-25", "2023-12-26", "2024-01-01", "2024-03-29",
             "2024-04-01", "2024-05-01", "2024-12-24", "2024-12-25", "2024-12-26", "2024-12-31", "2025-01-01",
             "2025-04-18", "2025-04-21", "2025-05-01", "2025-12-24", "2025-12-25", "2025-12-26", "2025-12-31"],
    "XPAR": ["2023-04-07", "2023-04-10", "2023-05-01", "2023-12-25", "2023-12-26", "2024-01-01", "2024-03-29",
             "2024-04-01", "2024-05-01", "2024-12-25", "2024-12-26", "2025-01-01", "2025-04-18", "2025-04-21",
             "2025-05-01", "2025-12-25", "2025-12-26"],
}
HOL["XNAS"] = HOL["XNYS"]
HOLS = {k: set(d(x) for x in v) for k, v in HOL.items()}
START, END = date(2023, 1, 2), date(2025, 12, 31)


def is_bd(mic, x):
    return x.weekday() < 5 and x not in HOLS[mic]


def bdays(mic, a, b):
    out, x = [], a
    while x <= b:
        if is_bd(mic, x):
            out.append(x)
        x += timedelta(days=1)
    return out


def add_bd(mic, x, n):
    step = 1 if n >= 0 else -1
    k = 0
    while k != n:
        x += timedelta(days=step)
        if is_bd(mic, x):
            k += step
    return x


CYCLES = [("XNYS", "2000-01-01", 2), ("XNYS", "2024-05-28", 1), ("XNAS", "2000-01-01", 2), ("XNAS", "2024-05-28", 1),
          ("XETR", "2000-01-01", 2), ("XPAR", "2000-01-01", 2)]


def cycle(mic, trade):
    c = None
    for m, f, n in CYCLES:
        if m == mic and d(f) <= trade:
            c = n
    return c


def derive_ex(mic, record):
    """First trade date whose regular-way settlement falls after the record date."""
    t = add_bd(mic, record, -4)
    while True:
        if is_bd(mic, t) and add_bd(mic, t, cycle(mic, t)) > record:
            return t
        t += timedelta(days=1)


# ---------------------------------------------------------------- identifiers
def _digits(s):
    return "".join(str(int(ch, 36)) for ch in s)


def luhn_check(num):
    total, dbl = 0, True
    for ch in reversed(num):
        v = int(ch)
        if dbl:
            v *= 2
            v = v // 10 + v % 10
        total += v
        dbl = not dbl
    return str((10 - total % 10) % 10)


def cusip_check(c8):
    s = 0
    for i, ch in enumerate(c8):
        v = int(ch) if ch.isdigit() else ord(ch) - 55
        if i % 2 == 1:
            v *= 2
        s += v // 10 + v % 10
    return str((10 - s % 10) % 10)


def rc(sec):
    """Short issuer code used in issuer references (the ISIN body without leading zeros, check digit dropped)."""
    return sec["isin"][2:11].lstrip("0")[:7]


def isin(cc, body9):
    return cc + body9 + luhn_check(_digits(cc + body9))


# ---------------------------------------------------------------- the main universe
ISSUER_WORDS = ["Harrowgate", "Bellmont", "Quarrybank", "Tessaline", "Northcote", "Varrow", "Ostlund", "Keswick Bay",
                "Pemberline", "Corvane", "Halvard", "Ironvale", "Marrick", "Selwyn Rock", "Pellston", "Albury",
                "Dunmore", "Fenwick Hill", "Garrow", "Holloway", "Innisfield", "Jarrell", "Kingsmoor", "Lanyard",
                "Merriton", "Newhaven", "Orrin", "Penhallow", "Quillon", "Redfern", "Stannard", "Tolliver", "Upworth",
                "Vantry", "Westerby", "Yarrowdale"]
US_SUFFIX = ["Industrial Corp", "Holdings Inc", "Systems Inc", "Bancorp", "Energy Co", "Therapeutics Inc",
             "Logistics Corp", "Materials Inc", "Software Inc", "Foods Co", "Instruments Corp", "Realty Trust"]
EU_WORDS = ["Brandauer", "Kellermann", "Stolberg", "Vintrich", "Haldern", "Ostwald", "Rehmer", "Sandvoss",
            "Tiedemann", "Ulmbach", "Wernicke", "Zollern", "Aubrac", "Bessanne", "Corbières", "Durandal",
            "Évrolle", "Fontclair", "Garonnet", "Hauterive", "Isarwerk", "Lechtal", "Montrevel", "Neuvialle"]
EU_SUFFIX_DE = ["AG", "SE", "Holding AG", "Werke AG"]
EU_SUFFIX_FR = ["SA", "SE", "Groupe SA"]


def build_universe(rng):
    secs = []
    for i in range(1, 37):
        cus8 = "Q9%02d%02d10" % (i, (i * 7) % 100)
        cus = cus8 + cusip_check(cus8)
        mic = "XNYS" if i % 3 else "XNAS"
        secs.append(dict(sec="S%02d" % i, isin=isin("US", cus), ticker=None,
                         name="%s %s" % (ISSUER_WORDS[i - 1], US_SUFFIX[i % len(US_SUFFIX)]), mic=mic, ccy="USD"))
    for i in range(37, 53):
        body = "000Q9%03d1" % i
        secs.append(dict(sec="S%02d" % i, isin=isin("DE", body), ticker=None,
                         name="%s %s" % (EU_WORDS[i - 37], EU_SUFFIX_DE[i % 4]), mic="XETR", ccy="EUR"))
    for i in range(53, 61):
        body = "0014Q9%02d7" % i
        secs.append(dict(sec="S%02d" % i, isin=isin("FR", body), ticker=None,
                         name="%s %s" % (EU_WORDS[i - 37], EU_SUFFIX_FR[i % 3]), mic="XPAR", ccy="EUR"))
    secs[14]["name"] = "Pellston Holdings Inc"
    # spin-off company of S15 (first trades on the spin-off ex-date)
    cus8 = "Q9156020"
    secs.append(dict(sec="S61", isin=isin("US", cus8 + cusip_check(cus8)), ticker=None,
                     name="Pellston Water Technologies Inc", mic="XNYS", ccy="USD", listed="2024-04-02"))
    used = set()
    for s in secs:
        w = "".join(ch for ch in s["name"].upper() if ch.isalpha())
        t = (w[:3] + w[-1]) if s["ccy"] == "USD" else w[:4]
        k = 1
        while t in used:
            t = w[:2] + w[2 + k] + w[-1]
            k += 1
        used.add(t)
        s["ticker"] = t
    return secs


FUND_WORDS = ["Cobalt Ridge", "Larkfield", "Aldermoor", "Tamsin Point", "Greyfriars", "Holmwood", "Silverbirch",
              "Eastwater", "Ravensworth", "Marlowe Street", "Ashcombe", "Brackenhurst", "Carrick Vale", "Dunnet Head",
              "Elmstead", "Foxcote", "Glenwhirry", "Hartland", "Ivybridge", "Juniper Hill"]
FUND_KINDS = ["Global Equity Fund", "US Value Fund", "European Opportunities Fund", "Dividend Income Fund",
              "Balanced Fund", "Small Cap Fund", "Quality Growth Fund", "Responsible Equity Fund"]


def build_funds():
    funds = []
    for i in range(1, 41):
        base = "USD" if i <= 20 else "EUR"
        word = FUND_WORDS[(i - 1) % 20]
        kind = FUND_KINDS[(i * 3) % 8]
        name = "%s %s" % (word, kind) + (" (EUR)" if base == "EUR" and i > 20 else "")
        funds.append(dict(fund="F%02d" % i, name=name, base=base))
    return funds


# ---------------------------------------------------------------- prices
def gen_prices(rng, secs, events_px):
    """events_px: sec -> list of (ex_date, kind, multiplier_on_price). Published closes, unadjusted."""
    prices = {}
    for s in secs:
        mic = s["mic"]
        first = d(s.get("listed", "2023-01-02"))
        last = d(s["delisted"]) if s.get("delisted") else END
        p = Decimal(str(round(rng.uniform(14, 240), 2))) if not s.get("start_px") else Decimal(s["start_px"])
        vol = rng.uniform(0.010, 0.022)
        jumps = {ex: m for (ex, k, m) in events_px.get(s["sec"], [])}
        ser = []
        for x in bdays(mic, first, last):
            if x in jumps:
                p = p * Decimal(str(jumps[x]))
            p = p * Decimal(str(math.exp(rng.gauss(0.0002, vol))))
            p = max(p, Decimal("0.50"))
            p = q2(p)
            ser.append((x, p))
        prices[s["sec"]] = ser
    return prices


def close_before(prices, sec, x):
    prev = None
    for dd, p in prices[sec]:
        if dd >= x:
            break
        prev = p
    return prev


def close_on(prices, sec, x):
    for dd, p in prices[sec]:
        if dd == x:
            return p
    return None


# ---------------------------------------------------------------- the engine (reference for truth)
class Book:
    def __init__(self, lots):
        self.lots = {}          # lot_id -> dict(fund, sec, qty, cost, trade, open)
        for l in lots:
            self.lots[l["lot"]] = dict(l, qty=int(l["qty"]), cost=Decimal(l["cost"]), open=True,
                                       opened=d(l["trade"]))
        self.journal = []       # entries
        self.cash = []          # (fund, event, kind, amount, ccy, date)
        self.factors = {}       # sec -> list of (ex, factor, event key)

    def holders(self, sec, ex):
        out = {}
        for lid, l in sorted(self.lots.items()):
            if l["sec"] == sec and l["open"] and l["opened"] < ex:
                out[lid] = l
        return out

    def je(self, ev, lot, fund, sec, kind, qb, qa, cb, ca, eff, cash=Decimal("0"), note=""):
        self.journal.append(dict(event=ev["key"], issuer_ref=ev["IssuerRef"], version=ev["Version"], lot=lot,
                                 fund=fund, sec=sec, kind=kind, qty_before=qb, qty_after=qa, cost_before=cb,
                                 cost_after=ca, effective=eff.isoformat(), cash=cash, note=note))

    def apply(self, ev, elections=None, prices=None):
        t = ev["EventType"]
        sec = ev["sec"]
        ex = ev["ex"]
        if t == "DVCA":
            per_fund = {}
            for lid, l in self.holders(sec, ex).items():
                per_fund.setdefault(l["fund"], 0)
                per_fund[l["fund"]] += l["qty"]
            for fund, qty in sorted(per_fund.items()):
                amt = q2(Decimal(qty) * Decimal(ev["Rate"]))
                self.cash.append((fund, ev["key"], "DIV", amt, ev["Currency"], ev["pay"]))
                self.je(ev, "", fund, sec, "DVCA", qty, qty, None, None, ex, cash=amt)
            return
        if t in ("SPLF", "SPLR", "DVSE"):
            if t == "DVSE":
                mult = Decimal(1) + Decimal(ev["Rate"]) / 100
            else:
                mult = Decimal(ev["RatioNew"]) / Decimal(ev["RatioOld"])
            self.factors.setdefault(sec, []).append((ex, Decimal(1) / mult, ev["key"]))
            for lid, l in self.holders(sec, ex).items():
                exact = Decimal(l["qty"]) * mult
                whole = int(exact.to_integral_value(rounding=ROUND_FLOOR))
                frac = exact - whole
                cb = l["cost"]
                cil_cost = q2(cb * frac / exact) if frac else Decimal("0.00")
                cil = q2(frac * Decimal(ev["CILPrice"])) if frac else Decimal("0.00")
                qb = l["qty"]
                l["qty"], l["cost"] = whole, cb - cil_cost
                self.je(ev, lid, l["fund"], sec, t, qb, whole, cb, l["cost"], ex, cash=cil,
                        note=("CIL %s sh" % frac.normalize()) if frac else "")
                if frac:
                    self.cash.append((l["fund"], ev["key"], "CIL", cil, ev["Currency"] or ev["ccy"], ev["pay"]))
            return
        if t == "RHTS":
            n_old, n_new = int(ev["RatioOld"]), int(ev["RatioNew"])
            sub = Decimal(ev["SubscrPrice"])
            pcum = close_before(prices, sec, ex)
            terp = (Decimal(n_old) * pcum + Decimal(n_new) * sub) / Decimal(n_old + n_new)
            self.factors.setdefault(sec, []).append((ex, terp / pcum, ev["key"]))
            for lid, l in self.holders(sec, ex).items():
                el = (elections or {}).get(l["fund"], "LAPSE")
                new = l["qty"] * n_new // n_old
                if el == "SUBSCRIBE" and new > 0:
                    nl = lid + "-R"
                    cost = q2(Decimal(new) * sub)
                    self.lots[nl] = dict(lot=nl, fund=l["fund"], sec=sec, qty=new, cost=cost, trade=ev["pay"].isoformat(),
                                         open=True, opened=ev["pay"])
                    self.je(ev, nl, l["fund"], sec, "RHTS", 0, new, Decimal("0.00"), cost, ev["pay"],
                            note="subscribed %d rights" % l["qty"])
                    self.cash.append((l["fund"], ev["key"], "SUBSCR", -cost, ev["Currency"], ev["pay"]))
                else:
                    self.je(ev, lid, l["fund"], sec, "RHTS", l["qty"], l["qty"], l["cost"], l["cost"], ex,
                            note="rights lapsed")
            return
        if t == "SOFF":
            new_sec = ev["new_sec"]
            ratio = Decimal(ev["RatioNew"]) / Decimal(ev["RatioOld"])
            pct_old = Decimal(ev["BasisPctOld"]) / 100
            self.factors.setdefault(sec, []).append((ex, pct_old, ev["key"]))
            for lid, l in self.holders(sec, ex).items():
                cb = l["cost"]
                parent_cost = q2(cb * pct_old)
                spin_total = cb - parent_cost
                exact = Decimal(l["qty"]) * ratio
                whole = int(exact.to_integral_value(rounding=ROUND_FLOOR))
                frac = exact - whole
                cil_cost = q2(spin_total * frac / exact) if frac else Decimal("0.00")
                cil = q2(frac * Decimal(ev["CILPrice"])) if frac else Decimal("0.00")
                l["cost"] = parent_cost
                self.je(ev, lid, l["fund"], sec, "SOFF", l["qty"], l["qty"], cb, parent_cost, ex)
                nl = lid + "-S"
                self.lots[nl] = dict(lot=nl, fund=l["fund"], sec=new_sec, qty=whole, cost=spin_total - cil_cost,
                                     trade=l["trade"], open=True, opened=l["opened"])
                self.je(ev, nl, l["fund"], new_sec, "SOFF", 0, whole, Decimal("0.00"), spin_total - cil_cost, ex,
                        cash=cil, note=("CIL %s sh" % frac.normalize()) if frac else "")
                if frac:
                    self.cash.append((l["fund"], ev["key"], "CIL", cil, ev["Currency"], ev["pay"]))
            return
        if t == "MRGR":
            for lid, l in self.holders(sec, ex).items():
                cb = l["cost"]
                if ev.get("CashPerShare"):
                    proceeds = q2(Decimal(l["qty"]) * Decimal(ev["CashPerShare"]))
                    self.je(ev, lid, l["fund"], sec, "MRGR", l["qty"], 0, cb, Decimal("0.00"), ex, cash=proceeds,
                            note="realised %s" % (proceeds - cb))
                    self.cash.append((l["fund"], ev["key"], "MRGR", proceeds, ev["Currency"], ev["pay"]))
                else:
                    ratio = Decimal(ev["RatioNew"]) / Decimal(ev["RatioOld"])
                    exact = Decimal(l["qty"]) * ratio
                    whole = int(exact.to_integral_value(rounding=ROUND_FLOOR))
                    frac = exact - whole
                    cil_cost = q2(cb * frac / exact) if frac else Decimal("0.00")
                    cil = q2(frac * Decimal(ev["CILPrice"])) if frac else Decimal("0.00")
                    self.je(ev, lid, l["fund"], sec, "MRGR", l["qty"], 0, cb, Decimal("0.00"), ex)
                    nl = lid + "-M"
                    self.lots[nl] = dict(lot=nl, fund=l["fund"], sec=ev["new_sec"], qty=whole, cost=cb - cil_cost,
                                         trade=l["trade"], open=True, opened=l["opened"])
                    self.je(ev, nl, l["fund"], ev["new_sec"], "MRGR", 0, whole, Decimal("0.00"), cb - cil_cost, ex,
                            cash=cil)
                    if frac:
                        self.cash.append((l["fund"], ev["key"], "CIL", cil, ev["Currency"], ev["pay"]))
                l["open"] = False
                l["qty"] = 0
                l["cost"] = Decimal("0.00")
            return
        raise ValueError(t)

    def position(self, fund, sec):
        q, c = 0, Decimal("0.00")
        for l in self.lots.values():
            if l["fund"] == fund and l["sec"] == sec and l["open"]:
                q += l["qty"]
                c += l["cost"]
        return q, c

    def adjusted(self, prices, sec, x):
        p = close_on(prices, sec, x)
        f = Decimal(1)
        for ex, fac, _ in self.factors.get(sec, []):
            if x < ex:
                f *= fac
        return q4(p * f)


def replay(lots, events, elections, prices, until=None):
    b = Book(lots)
    for ev in sorted(events, key=lambda e: (e["ex"], e["key"])):
        if until and ev["ex"] > until:
            continue
        b.apply(ev, elections.get(ev["key"]), prices)
    return b


# ---------------------------------------------------------------- feed rows
FEED_HDR = ["MsgRef", "IssuerRef", "Version", "Status", "EventType", "ISIN", "ExDate", "RecordDate", "PayDate",
            "RatioNew", "RatioOld", "Rate", "Currency", "NewISIN", "CashPerShare", "CILPrice", "BasisPctOld",
            "BasisPctNew", "SubscrPrice"]


def feed_row(ev, by_sec, msg):
    g = lambda k: ev.get(k, "")
    return [msg, ev["IssuerRef"], ev["Version"], ev["Status"], ev["EventType"], by_sec[ev["sec"]]["isin"],
            "" if ev.get("blank_ex") else ymd(ev["ex"]), ymd(ev["record"]), ymd(ev["pay"]), g("RatioNew"),
            g("RatioOld"), g("Rate"), g("Currency"), by_sec[ev["new_sec"]]["isin"] if ev.get("new_sec") else "",
            g("CashPerShare"), g("CILPrice"), g("BasisPctOld"), g("BasisPctNew"), g("SubscrPrice")]


def main():
    bulk = "--no-bulk" not in sys.argv
    rng = random.Random(SEED)
    secs = build_universe(rng)
    by_sec = {s["sec"]: s for s in secs}
    funds = build_funds()
    # ------------------------------------------------ opening lots (as at 2 Jan 2023)
    lots = []
    held = {}
    n = 0
    for f in funds:
        k = rng.randint(12, 20)
        pool = [s["sec"] for s in secs if s["sec"] != "S61"]
        # funds with EUR base lean European, USD base lean US
        weights = [3 if (by_sec[x]["ccy"] == f["base"]) else 1 for x in pool]
        chosen = set()
        while len(chosen) < k:
            chosen.add(rng.choices(pool, weights)[0])
        for sec in sorted(chosen):
            for j in range(rng.choice([1, 1, 1, 2, 2, 3])):
                n += 1
                qty = rng.choice([rng.randint(100, 9000), rng.randint(10, 400) * 25, rng.randint(1000, 60000)])
                if rng.random() < 0.35:
                    qty += rng.choice([1, 3, 7, 11, 13])
                tr = date(2018, 1, 2) + timedelta(days=rng.randint(0, 1700))
                while tr.weekday() >= 5:
                    tr += timedelta(days=1)
                px = Decimal(str(round(rng.uniform(12, 230), 4)))
                lots.append(dict(fund=f["fund"], sec=sec, lot="L%05d" % (n * 7 + 11), trade=tr.isoformat(), qty=qty,
                                 cost=str(q2(px * qty))))
                held.setdefault(sec, set()).add(f["fund"])
    # make sure the pinned securities are widely held
    for sec in ("S05", "S12", "S40", "S08", "S44", "S47", "S15", "S20", "S50", "S38", "S22", "S24", "S30", "S43",
                "S03", "S27", "S56"):
        for f in funds:
            if len(held.get(sec, ())) >= 9:
                break
            if f["fund"] not in held.get(sec, set()) and rng.random() < 0.5:
                n += 1
                qty = rng.randint(200, 30000) + rng.choice([0, 1, 3, 7])
                tr = date(2019, 3, 1) + timedelta(days=rng.randint(0, 1200))
                while tr.weekday() >= 5:
                    tr += timedelta(days=1)
                px = Decimal(str(round(rng.uniform(15, 200), 4)))
                lots.append(dict(fund=f["fund"], sec=sec, lot="L%05d" % (n * 7 + 11), trade=tr.isoformat(), qty=qty,
                                 cost=str(q2(px * qty))))
                held.setdefault(sec, set()).add(f["fund"])

    # ------------------------------------------------ events
    E = []

    def ev(key, ir, ver, status, typ, sec, ex, record, pay, **kw):
        e = dict(key=key, IssuerRef=ir, Version=str(ver), Status=status, EventType=typ, sec=sec,
                 ex=d(ex) if ex else None, record=d(record), pay=d(pay), ccy=by_sec[sec]["ccy"])
        e.update({k: str(v) for k, v in kw.items() if k not in ("new_sec", "blank_ex")})
        if "new_sec" in kw:
            e["new_sec"] = kw["new_sec"]
        if kw.get("blank_ex"):
            e["blank_ex"] = True
            e["ex"] = derive_ex(by_sec[sec]["mic"], e["record"])
        e.setdefault("Currency", by_sec[sec]["ccy"])
        E.append(e)
        return e

    # s1: Q2 2023 -- splits, a reverse split, cash dividends
    s1 = []
    s1.append(ev("S05-SPLF-2023", "US-Q90510-2023-SPLIT", 1, "CONF", "SPLF", "S05", "2023-05-15", "2023-05-05",
                 "2023-05-12", RatioNew=2, RatioOld=1, CILPrice=""))
    s1.append(ev("S12-SPLF-2023", "US-Q91284-2023-SPLIT", 1, "CONF", "SPLF", "S12", "2023-06-12", "2023-06-01",
                 "2023-06-09", RatioNew=3, RatioOld=2, CILPrice="61.84"))
    s1.append(ev("S40-SPLR-2023", "DE-Q9040-2023-RS", 1, "CONF", "SPLR", "S40", "2023-04-24", "2023-04-21",
                 "2023-04-24", RatioNew=1, RatioOld=10, CILPrice="23.70"))
    div_specs_s1 = [("S03", "0.42", "2023-04-13"), ("S07", "0.31", "2023-04-20"), ("S10", "0.88", "2023-05-04"),
                    ("S16", "0.25", "2023-05-11"), ("S22", "0.64", "2023-05-18"), ("S27", "1.15", "2023-06-01"),
                    ("S30", "0.50", "2023-06-08"), ("S33", "0.19", "2023-06-15"), ("S38", "1.85", "2023-05-05"),
                    ("S43", "2.40", "2023-05-11"), ("S56", "1.20", "2023-05-26"), ("S58", "0.95", "2023-06-02")]
    for i, (sec, rate, exd) in enumerate(div_specs_s1):
        x = d(exd)
        rec = add_bd(by_sec[sec]["mic"], x, 1)
        pay = rec + timedelta(days=14)
        while not is_bd(by_sec[sec]["mic"], pay):
            pay += timedelta(days=1)
        s1.append(ev("%s-DVCA-2023Q2" % sec, "%s-%s-2023-DIV%d" % (by_sec[sec]["isin"][:2], rc(by_sec[sec]),
                                                                   2 if i % 2 else 1),
                     1, "CONF" if i % 3 else "PREL", "DVCA", sec, exd, rec.isoformat(), pay.isoformat(), Rate=rate))
    # s2: Q3/Q4 2023 -- stock dividends and a rights issue (+ dividends, CONF and PREL)
    s2 = []
    s2.append(ev("S08-DVSE-2023", "US-Q90856-2023-SDIV", 1, "CONF", "DVSE", "S08", "2023-09-18", "2023-09-19",
                 "2023-10-02", Rate="5", CILPrice="37.15"))
    s2.append(ev("S44-DVSE-2023", "DE-Q9044-2023-SDIV", 1, "PREL", "DVSE", "S44", "2023-10-09", "2023-10-10",
                 "2023-10-16", Rate="2", CILPrice="54.10"))
    s2.append(ev("S47-RHTS-2023", "DE-Q9047-2023-RIGHTS", 1, "PREL", "RHTS", "S47", "2023-09-25", "2023-09-26",
                 "2023-10-16", RatioNew=1, RatioOld=4, SubscrPrice="8.40"))
    div_specs_s2 = [("S03", "0.42", "2023-07-13"), ("S07", "0.31", "2023-07-20"), ("S10", "0.88", "2023-08-03"),
                    ("S16", "0.25", "2023-08-10"), ("S22", "0.66", "2023-08-17"), ("S27", "1.15", "2023-08-31"),
                    ("S30", "0.50", "2023-09-07"), ("S03", "0.42", "2023-10-12"), ("S56", "0.60", "2023-11-24"),
                    ("S22", "0.66", "2023-11-16")]
    for i, (sec, rate, exd) in enumerate(div_specs_s2):
        x = d(exd)
        rec = add_bd(by_sec[sec]["mic"], x, 1)
        pay = rec + timedelta(days=14)
        while not is_bd(by_sec[sec]["mic"], pay):
            pay += timedelta(days=1)
        s2.append(ev("%s-DVCA-%s" % (sec, exd), "%s-%s-%s-DIV" % (by_sec[sec]["isin"][:2], rc(by_sec[sec]),
                                                                    exd.replace("-", "")[:6]),
                     1, "CONF" if i % 2 == 0 else "PREL", "DVCA", sec, exd, rec.isoformat(), pay.isoformat(), Rate=rate))
    elections = {"S47-RHTS-2023": {}}
    for f in sorted(held["S47"]):
        elections["S47-RHTS-2023"][f] = "SUBSCRIBE" if int(f[1:]) % 3 else "LAPSE"

    # s3: the week's two feed files (amendment semantics)
    # A pending PREL dividend resent with a new pay date (v2 supersedes v1)
    a1 = ev("S10-DVCA-2024Q1-v1", "US-Q91070-202401-DIV", 1, "PREL", "DVCA", "S10", "2024-01-25", "2024-01-26",
            "2024-02-15", Rate="0.88")
    a2 = ev("S10-DVCA-2024Q1-v2", "US-Q91070-202401-DIV", 2, "PREL", "DVCA", "S10", "2024-01-25", "2024-01-26",
            "2024-02-20", Rate="0.88")
    # A CONF dividend (auto-applied on import while auto-apply is on) whose v2 changes the rate: held, not re-applied
    b1 = ev("S27-DVCA-2024Q1-v1", "US-Q92718-202401-DIV", 1, "CONF", "DVCA", "S27", "2024-01-10", "2024-01-11",
            "2024-01-25", Rate="1.15")
    b2 = ev("S27-DVCA-2024Q1-v2", "US-Q92718-202401-DIV", 2, "CONF", "DVCA", "S27", "2024-01-10", "2024-01-11",
            "2024-01-25", Rate="1.21")
    # an unchanged resend (same issuer ref and version, new MsgRef)
    c1 = ev("S30-DVCA-2024Q1", "US-Q93090-202401-DIV", 1, "PREL", "DVCA", "S30", "2024-01-18", "2024-01-19",
            "2024-02-01", Rate="0.50")
    # a pending event the issuer withdrew (version 2, status CANC)
    d1 = ev("S33-DVCA-2024Q1-v1", "US-Q93348-202401-DIV", 1, "PREL", "DVCA", "S33", "2024-01-22", "2024-01-23",
            "2024-02-05", Rate="0.19")
    d2 = ev("S33-DVCA-2024Q1-v2", "US-Q93348-202401-DIV", 2, "CANC", "DVCA", "S33", "2024-01-22", "2024-01-23",
            "2024-02-05", Rate="0.19")
    e1 = ev("S43-DVCA-2024Q1", "DE-Q9043-202401-DIV", 1, "PREL", "DVCA", "S43", "2024-01-31", "2024-02-01",
            "2024-02-05", Rate="2.10")
    f1 = ev("S16-DVCA-2024Q1", "US-Q91648-202401-DIV", 1, "CONF", "DVCA", "S16", "2024-01-11", "2024-01-12",
            "2024-01-26", Rate="0.25")
    week1 = [a1, b1, c1, d1, f1]
    week2 = [a2, b2, c1, d2, e1]

    # s4: mergers and a spin-off
    s4 = []
    s4.append(ev("S20-MRGR-2024", "US-Q92035-2024-MRGR", 1, "PREL", "MRGR", "S20", "2024-03-28", "2024-03-27",
                 "2024-04-02", CashPerShare="48.25", Currency="USD"))
    s4.append(ev("S50-MRGR-2024", "DE-Q9050-2024-MRGR", 1, "PREL", "MRGR", "S50", "2024-04-08", "2024-04-05",
                 "2024-04-10", RatioNew=5, RatioOld=8, CILPrice="71.36", new_sec="S38"))
    s4.append(ev("S15-SOFF-2024", "US-Q91560-2024-SPIN", 1, "PREL", "SOFF", "S15", "2024-04-02", "2024-03-25",
                 "2024-04-01", RatioNew=1, RatioOld=3, BasisPctOld="87.40", BasisPctNew="12.60", CILPrice="22.18",
                 new_sec="S61"))
    for i, (sec, rate, exd) in enumerate([("S03", "0.42", "2024-04-11"), ("S38", "1.95", "2024-04-26"),
                                          ("S22", "0.68", "2024-04-18")]):
        x = d(exd)
        rec = add_bd(by_sec[sec]["mic"], x, 1)
        pay = rec + timedelta(days=14)
        while not is_bd(by_sec[sec]["mic"], pay):
            pay += timedelta(days=1)
        s4.append(ev("%s-DVCA-%s" % (sec, exd), "%s-%s-%s-DIV" % (by_sec[sec]["isin"][:2], rc(by_sec[sec]),
                                                                    exd.replace("-", "")[:6]),
                     1, "PREL", "DVCA", sec, exd, rec.isoformat(), pay.isoformat(), Rate=rate))
    by_sec["S20"]["delisted"] = "2024-03-27"
    by_sec["S50"]["delisted"] = "2024-04-05"

    # s5: issuer corrections after application
    s5_corr = []
    s5_corr.append(ev("S15-SOFF-2024-v2", "US-Q91560-2024-SPIN", 2, "PREL", "SOFF", "S15", "2024-04-02", "2024-03-25",
                      "2024-04-01", RatioNew=1, RatioOld=3, BasisPctOld="86.10", BasisPctNew="13.90", CILPrice="22.18",
                      new_sec="S61"))
    s5_corr.append(ev("S08-DVSE-2023-v2", "US-Q90856-2023-SDIV", 2, "CONF", "DVSE", "S08", "2023-09-18", "2023-09-19",
                      "2023-10-02", Rate="4", CILPrice="37.15"))
    s5_corr.append(ev("S03-DVCA-2024-04-11-v2", s4[3]["IssuerRef"], 2, "PREL", "DVCA", "S03", "2024-04-11",
                      s4[3]["record"].isoformat(), s4[3]["pay"].isoformat(), Rate="0.44"))
    s5_new = []
    for sec, rate, exd in [("S27", "1.21", "2024-07-11"), ("S56", "1.30", "2024-06-21")]:
        x = d(exd)
        rec = add_bd(by_sec[sec]["mic"], x, 1)
        pay = rec + timedelta(days=14)
        while not is_bd(by_sec[sec]["mic"], pay):
            pay += timedelta(days=1)
        s5_new.append(ev("%s-DVCA-%s" % (sec, exd), "%s-%s-%s-DIV" % (by_sec[sec]["isin"][:2],
                                                                        rc(by_sec[sec]),
                                                                        exd.replace("-", "")[:6]),
                         1, "PREL", "DVCA", sec, exd, rec.isoformat(), pay.isoformat(), Rate=rate))

    # s6: a fresh feed with CONF events that must wait for approval now
    s6 = []
    for i, (sec, rate, exd) in enumerate([("S07", "0.33", "2024-07-18"), ("S10", "0.90", "2024-07-25"),
                                          ("S30", "0.52", "2024-07-18")]):
        x = d(exd)
        rec = add_bd(by_sec[sec]["mic"], x, 1)
        pay = rec + timedelta(days=14)
        while not is_bd(by_sec[sec]["mic"], pay):
            pay += timedelta(days=1)
        s6.append(ev("%s-DVCA-%s" % (sec, exd), "%s-%s-%s-DIV" % (by_sec[sec]["isin"][:2], rc(by_sec[sec]),
                                                                    exd.replace("-", "")[:6]),
                     1, "CONF", "DVCA", sec, exd, rec.isoformat(), pay.isoformat(), Rate=rate))

    # s8: vendor leaves ExDate blank; record dates around the US move to T+1 and around holidays
    s8 = []
    s8_specs = [("S22", "0.68", "2024-05-21"), ("S24", "0.37", "2024-05-28"), ("S25", "0.29", "2024-05-29"),
                ("S28", "0.73", "2024-06-03"), ("S31", "0.14", "2024-01-16"), ("S41", "1.10", "2024-05-02"),
                ("S54", "2.05", "2024-04-02")]
    for sec, rate, rec in s8_specs:
        pay = d(rec) + timedelta(days=15)
        while not is_bd(by_sec[sec]["mic"], pay):
            pay += timedelta(days=1)
        s8.append(ev("%s-DVCA-R%s" % (sec, rec), "%s-%s-%s-DIV" % (by_sec[sec]["isin"][:2], rc(by_sec[sec]),
                                                                     rec.replace("-", "")[:6]),
                     1, "PREL", "DVCA", sec, None, rec, pay.isoformat(), Rate=rate, blank_ex=True))
    for sec in ("S22", "S24", "S25", "S31", "S41", "S54", "S28"):
        for f in funds:
            if len(held.get(sec, ())) >= 6:
                break
            if f["fund"] not in held.get(sec, set()):
                n += 1
                lots.append(dict(fund=f["fund"], sec=sec, lot="L%05d" % (n * 7 + 11), trade="2021-06-15",
                                 qty=rng.randint(300, 9000), cost=str(q2(Decimal(rng.randint(3000, 300000))))))
                held.setdefault(sec, set()).add(f["fund"])
    # buys around the T+1 boundary (lots in the s8 trades file)
    trades = [
        dict(fund="F03", sec="S24", lot="T24052401", trade="2024-05-24", qty=4000, cost="152880.00"),  # not entitled
        dict(fund="F09", sec="S25", lot="T24052801", trade="2024-05-28", qty=2500, cost="71125.00"),   # entitled
        dict(fund="F14", sec="S22", lot="T24052001", trade="2024-05-20", qty=1200, cost="70812.00"),   # ex day: no
        dict(fund="F27", sec="S41", lot="T24043001", trade="2024-04-30", qty=900, cost="58554.00"),    # ex day: no
        dict(fund="F31", sec="S54", lot="T24032701", trade="2024-03-27", qty=600, cost="49920.00"),    # entitled
        dict(fund="F05", sec="S31", lot="T24011201", trade="2024-01-12", qty=5000, cost="96350.00"),   # ex day: no
    ]

    # s10: dividends paid in another currency than the fund's base; ECB fixing per fund policy
    s10 = []
    for sec, rate, exd, pay in [("S03", "0.44", "2025-04-10", "2025-05-01"), ("S27", "1.27", "2025-04-03", "2025-04-24"),
                                ("S38", "2.05", "2025-04-25", "2025-05-02"), ("S56", "1.35", "2025-05-23", "2025-06-06")]:
        rec = add_bd(by_sec[sec]["mic"], d(exd), 0)
        s10.append(ev("%s-DVCA-%s" % (sec, exd), "%s-%s-%s-DIV" % (by_sec[sec]["isin"][:2], rc(by_sec[sec]),
                                                                     exd.replace("-", "")[:6]),
                     1, "PREL", "DVCA", sec, exd, rec.isoformat(), pay, Rate=rate))

    # ------------------------------------------------ prices (published, with event jumps)
    px_events = {}
    for e in E:
        t = e["EventType"]
        if t in ("SPLF", "SPLR"):
            px_events.setdefault(e["sec"], []).append((e["ex"], t, float(Decimal(e["RatioOld"]) / Decimal(e["RatioNew"]))))
        elif t == "DVSE" and e["Version"] == "1":
            px_events.setdefault(e["sec"], []).append((e["ex"], t, 1 / 1.04))
        elif t == "RHTS":
            px_events.setdefault(e["sec"], []).append((e["ex"], t, 0.91))
        elif t == "SOFF" and e["Version"] == "1":
            px_events.setdefault(e["sec"], []).append((e["ex"], t, 0.865))
    by_sec["S61"]["start_px"] = "22.40"
    by_sec["S40"]["start_px"] = "2.31"
    prices = gen_prices(random.Random(SEED + 1), secs, px_events)

    # ------------------------------------------------ write samples
    wcsv(os.path.join(S, "refdata/securities.csv"), ["sec_id", "isin", "ticker", "name", "mic", "currency"],
         [[s["sec"], s["isin"], s["ticker"], s["name"], s["mic"], s["ccy"]] for s in secs])
    wcsv(os.path.join(S, "refdata/funds.csv"), ["fund_id", "fund_name", "base_currency"],
         [[f["fund"], f["name"], f["base"]] for f in funds])
    wcsv(os.path.join(S, "holdings/lots_2023-01-02.csv"), ["fund_id", "lot_id", "isin", "trade_date", "quantity",
                                                           "cost_local"],
         [[l["fund"], l["lot"], by_sec[l["sec"]]["isin"], l["trade"], l["qty"], l["cost"]] for l in
          sorted(lots, key=lambda r: (r["fund"], r["lot"]))])
    wcsv(os.path.join(S, "holdings/trades_2024-05.csv"), ["fund_id", "lot_id", "isin", "trade_date", "quantity",
                                                          "cost_local"],
         [[t["fund"], t["lot"], by_sec[t["sec"]]["isin"], t["trade"], t["qty"], t["cost"]] for t in trades])
    rows = []
    for s in secs:
        for x, p in prices[s["sec"]]:
            rows.append([x.isoformat(), s["isin"], str(p)])
    rows.sort()
    wcsv(os.path.join(S, "prices/closes_2023-2025.csv"), ["date", "isin", "close"], rows)

    def feed(path, evs, tag):
        out = []
        for i, e in enumerate(evs):
            out.append(feed_row(e, by_sec, "%s%04d" % (tag, i + 1)))
        wcsv(os.path.join(S, path), FEED_HDR, out, delim="|", crlf=True)

    feed("feed/CAFEED_20230630.psv", s1, "M2306")
    feed("feed/CAFEED_20231031.psv", s2, "M2310")
    feed("feed/CAFEED_20240108.psv", week1, "M240108")
    feed("feed/CAFEED_20240112.psv", week2, "M240112")
    feed("feed/CAFEED_20240430.psv", s4, "M2404")
    feed("feed/CAFEED_20240715.psv", s5_corr + s5_new, "M2407")
    feed("feed/CAFEED_20240802.psv", s6, "M2408")
    feed("feed/CAFEED_20240603.psv", s8, "M2406")
    feed("feed/CAFEED_20250515.psv", s10, "M2505")
    wcsv(os.path.join(S, "elections/RHTS_DE-Q9047-2023-RIGHTS.csv"), ["fund_id", "election"],
         sorted(elections["S47-RHTS-2023"].items()))
    wcsv(os.path.join(S, "rules/settlement_cycles.csv"), ["mic", "effective_trade_date", "cycle_business_days"],
         [[m, f, n] for m, f, n in CYCLES])
    for mic in ("XNYS", "XETR", "XPAR"):
        wcsv(os.path.join(S, "calendars/%s_holidays_2023-2025.csv" % mic), ["date", "mic"], [[x, mic] for x in HOL[mic]])
    fx_policy = []
    for f in funds:
        i = int(f["fund"][1:])
        fx_policy.append([f["fund"], f["base"], "pay_date" if (i % 2 or i == 40) else "ex_date", "ECB"])
    wcsv(os.path.join(S, "refdata/fund_fx_policy.csv"), ["fund_id", "base_currency", "fixing_date", "rate_source"],
         fx_policy)
    # ECB rates (real), USD and GBP columns for 2023-2025, unchanged values
    with zipfile.ZipFile(os.path.join(HERE, "src/eurofxref-hist.zip")) as z:
        raw = z.read("eurofxref-hist.csv").decode()
    rd = csv.reader(io.StringIO(raw))
    hdr = next(rd)
    iu, ig, ic = hdr.index("USD"), hdr.index("GBP"), hdr.index("CHF")
    ecb = []
    for r in rd:
        if r and "2023-01-01" <= r[0] <= "2025-12-31":
            ecb.append([r[0], r[iu], r[ig], r[ic]])
    ecb.sort()
    wcsv(os.path.join(S, "rates/eurofxref-hist_2023-2025.csv"), ["Date", "USD", "GBP", "CHF"], ecb)
    ecb_usd = {d(r[0]): Decimal(r[1]) for r in ecb}

    wtext(os.path.join(S, "notes/desk_rules.txt"), DESK_RULES)
    wtext(os.path.join(S, "notes/vendor_feed_layout.txt"), FEED_LAYOUT)
    wtext(os.path.join(S, "notes/issuer_notice_US-Q91560-2024-SPIN.txt"), SPIN_NOTICE_V1)
    wtext(os.path.join(S, "notes/issuer_notice_US-Q91560-2024-SPIN_amended.txt"), SPIN_NOTICE_V2)
    s08 = sorted(held["S08"])[:3]
    wtext(os.path.join(S, "notes/ops_review_2024-08-07.txt"),
          OPS_REVIEW.replace("F03, F11 and F26", "%s, %s and %s" % tuple(s08))
          .replace("Bellmont", by_sec["S08"]["name"].rsplit(" ", 1)[0]))
    wtext(os.path.join(S, "notes/client_request_F12_as_published.txt"), CLIENT_REQ)
    wtext(os.path.join(S, "notes/t1_memo_2024-05.txt"), T1_MEMO)

    # ------------------------------------------------ check-only inputs
    os.makedirs(CI, exist_ok=True)
    bad = [feed_row(s1[0], by_sec, "X0001")]
    r2 = feed_row(s1[3], by_sec, "X0002")
    r2[5] = "US0000000000"
    bad.append(r2)
    r3 = feed_row(s1[4], by_sec, "X0003")
    r3[6] = "20230231"
    bad.append(r3)
    wcsv(os.path.join(CI, "CAFEED_broken.psv"), FEED_HDR, bad, delim="|", crlf=True)

    # ------------------------------------------------ truth
    lots_all = lots
    truth = {}

    def stage(evlist, until=None, extra_lots=()):
        return replay(list(lots_all) + list(extra_lots), evlist, elections, prices, until)

    def pos(b, f, s):
        q, c = b.position(f, s)
        return {"qty": q, "cost": str(c)}

    def pick_holders(sec, k=3):
        return sorted(held[sec])[:k]

    # s1
    bk1 = stage(s1)
    t1 = {"events": len(s1), "pending_after_import": len(s1), "positions": {}, "cash": {}, "adjusted": {},
          "journal_entries": len(bk1.journal)}
    for sec in ("S05", "S12", "S40"):
        for f in pick_holders(sec):
            t1["positions"]["%s.%s" % (f, sec)] = pos(bk1, f, sec)
    for f in pick_holders("S40"):
        t1["cash"]["%s.S40.CIL" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk1.cash
                                                 if ff == f and k == "S40-SPLR-2023"), Decimal("0.00")))
    for f in pick_holders("S43"):
        t1["cash"]["%s.S43.DIV" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk1.cash
                                                 if ff == f and k == "S43-DVCA-2023Q2"), Decimal("0.00")))
    t1["adjusted"]["S05.2023-05-12"] = str(bk1.adjusted(prices, "S05", d("2023-05-12")))
    t1["adjusted"]["S05.2023-03-31"] = str(bk1.adjusted(prices, "S05", d("2023-03-31")))
    t1["adjusted"]["S12.2023-06-09"] = str(bk1.adjusted(prices, "S12", d("2023-06-09")))
    t1["adjusted"]["S40.2023-04-21"] = str(bk1.adjusted(prices, "S40", d("2023-04-21")))
    t1["published"] = {"S05.2023-05-12": str(close_on(prices, "S05", d("2023-05-12"))),
                       "S05.2023-03-31": str(close_on(prices, "S05", d("2023-03-31"))),
                       "S40.2023-04-21": str(close_on(prices, "S40", d("2023-04-21")))}
    f_s40 = pick_holders("S40")
    t1["s40_holders"] = f_s40
    truth["s1"] = t1

    # s2 (auto-apply on: CONF events applied on import)
    bk2 = stage(s1 + s2)
    t2 = {"positions": {}, "cash": {}, "adjusted": {},
          "pending_after_import_auto": sorted(e["IssuerRef"] for e in s2 if e["Status"] != "CONF"),
          "auto_applied": sorted(e["IssuerRef"] for e in s2 if e["Status"] == "CONF")}
    for sec in ("S08", "S44", "S47"):
        for f in pick_holders(sec, 4):
            t2["positions"]["%s.%s" % (f, sec)] = pos(bk2, f, sec)
    for f in pick_holders("S47", 4):
        t2["cash"]["%s.S47.SUBSCR" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk2.cash
                                                    if ff == f and k == "S47-RHTS-2023"), Decimal("0.00")))
    for f in pick_holders("S08", 4):
        t2["cash"]["%s.S08.CIL" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk2.cash
                                                 if ff == f and k == "S08-DVSE-2023"), Decimal("0.00")))
    t2["adjusted"]["S47.2023-09-22"] = str(bk2.adjusted(prices, "S47", d("2023-09-22")))
    t2["adjusted"]["S08.2023-09-15"] = str(bk2.adjusted(prices, "S08", d("2023-09-15")))
    t2["elections"] = elections["S47-RHTS-2023"]
    truth["s2"] = t2

    # s3: after both week files (auto-apply still on: b1 applied with v1; b2 held; a2 pending; d cancelled)
    pend = sorted([a2["IssuerRef"] + "/v2", c1["IssuerRef"] + "/v1", e1["IssuerRef"] + "/v1"])
    t3 = {"pending": pend, "pending_count": len(pend), "cancelled": [d1["IssuerRef"]],
          "held_amendment": [b2["IssuerRef"] + "/v2"], "superseded": [a1["IssuerRef"] + "/v1"],
          "auto_applied": sorted([b1["IssuerRef"] + "/v1", f1["IssuerRef"] + "/v1"]),
          "a2_pay_date": "2024-02-20"}
    bk3 = stage(s1 + s2 + [a2, b1, c1, e1, f1])
    for f in pick_holders("S27"):
        t3["cash"] = t3.get("cash", {})
        t3["cash"]["%s.S27.DIV2024Q1" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk3.cash
                                                       if ff == f and k == b1["key"]), Decimal("0.00")))
    truth["s3"] = t3

    # s4: mergers and the spin-off
    base4 = s1 + s2 + [a2, b1, c1, e1, f1] + s4
    bk4 = stage(base4)
    t4 = {"positions": {}, "cash": {}, "why": {}}
    for sec, new in (("S20", None), ("S50", "S38"), ("S15", "S61")):
        for f in pick_holders(sec, 3):
            t4["positions"]["%s.%s" % (f, sec)] = pos(bk4, f, sec)
            if new:
                t4["positions"]["%s.%s" % (f, new)] = pos(bk4, f, new)
    for f in pick_holders("S20", 3):
        t4["cash"]["%s.S20.MRGR" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk4.cash
                                                  if ff == f and k == "S20-MRGR-2024"), Decimal("0.00")))
    for f in pick_holders("S50", 3):
        t4["cash"]["%s.S50.CIL" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk4.cash
                                                 if ff == f and k == "S50-MRGR-2024"), Decimal("0.00")))
    # why: a fund holding S15 -> its S61 cost comes from the spin-off; a fund holding S05 (split) and S08
    wf = pick_holders("S15", 1)[0]
    t4["why"]["fund"] = wf
    t4["why"]["S61.issuer_refs"] = ["US-Q91560-2024-SPIN"]
    wf2 = pick_holders("S12", 1)[0]
    refs = sorted(set(j["issuer_ref"] for j in bk4.journal if j["fund"] == wf2 and j["sec"] == "S12"))
    t4["why"]["fund2"] = wf2
    t4["why"]["S12.issuer_refs"] = refs
    wf3 = pick_holders("S50", 2)[1]
    t4["why"]["fund3"] = wf3
    t4["why"]["S38.issuer_refs"] = sorted(set(j["issuer_ref"] for j in bk4.journal if j["fund"] == wf3 and
                                              j["sec"] == "S38" and j["kind"] != "DVCA"))
    truth["s4"] = t4

    # s5: corrections (reverse + re-apply), and the held S27 amendment approved
    v2_spin, v2_dvse, v2_s03 = s5_corr
    base5 = [e for e in base4 if e["key"] not in ("S15-SOFF-2024", "S08-DVSE-2023", "S03-DVCA-2024-04-11",
                                                 "S27-DVCA-2024Q1-v1")] + [v2_spin, v2_dvse, v2_s03, b2] + s5_new
    bk5 = stage(base5)
    t5 = {"positions": {}, "cash": {}, "adjusted": {}}
    for f in pick_holders("S15", 3):
        t5["positions"]["%s.S15" % f] = pos(bk5, f, "S15")
        t5["positions"]["%s.S61" % f] = pos(bk5, f, "S61")
    for f in pick_holders("S08", 3):
        t5["positions"]["%s.S08" % f] = pos(bk5, f, "S08")
    for f in pick_holders("S03", 3):
        t5["cash"]["%s.S03.DIV2024Q2" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk5.cash
                                                       if ff == f and k == v2_s03["key"]), Decimal("0.00")))
    for f in pick_holders("S27", 3):
        t5["cash"]["%s.S27.DIV2024Q1" % f] = str(sum((a for (ff, k, kind, a, c, dd) in bk5.cash
                                                       if ff == f and k == b2["key"]), Decimal("0.00")))
    t5["adjusted"]["S15.2024-03-28"] = str(bk5.adjusted(prices, "S15", d("2024-03-28")))
    t5["adjusted"]["S08.2023-09-15"] = str(bk5.adjusted(prices, "S08", d("2023-09-15")))
    truth["s5"] = t5

    # s6: CONF events no longer skip approval
    truth["s6"] = {"pending_after_import": sorted(e["IssuerRef"] for e in s6), "pending_count": len(s6)}

    # s7: the client's as-published valuation of F12 (positions at month ends x published closes)
    base6 = base5 + s6
    t7 = {"F12": {}}
    for me in ("2023-03-31", "2023-06-30", "2023-12-29", "2024-03-28", "2024-06-28"):
        b = stage(base6, until=d(me))
        tot = Decimal("0")
        hold = {}
        for l in b.lots.values():
            if l["fund"] == "F12" and l["open"] and l["qty"] > 0:
                hold[l["sec"]] = hold.get(l["sec"], 0) + l["qty"]
        rows_ = {}
        for sec, q in hold.items():
            p = close_on(prices, sec, d(me))
            if p is None:
                continue
            mv = q2(Decimal(q) * p)
            rows_[sec] = {"qty": q, "close": str(p), "mv": str(mv), "ccy": by_sec[sec]["ccy"]}
        t7["F12"][me] = {"holdings": rows_,
                         "mv_usd_securities": str(sum((Decimal(v["mv"]) for v in rows_.values() if v["ccy"] == "USD"),
                                                      Decimal("0.00"))),
                         "mv_eur_securities": str(sum((Decimal(v["mv"]) for v in rows_.values() if v["ccy"] == "EUR"),
                                                      Decimal("0.00")))}
    bk6 = stage(base6)
    t7["adjusted_unchanged"] = {"S05.2023-03-31": str(bk6.adjusted(prices, "S05", d("2023-03-31"))),
                                "S15.2024-03-28": str(bk6.adjusted(prices, "S15", d("2024-03-28"))),
                                "S47.2023-09-22": str(bk6.adjusted(prices, "S47", d("2023-09-22")))}
    t7["published"] = {"S05.2023-03-31": str(close_on(prices, "S05", d("2023-03-31"))),
                       "S15.2024-03-28": str(close_on(prices, "S15", d("2024-03-28")))}
    truth["s7"] = t7

    # s8: derived ex-dates and entitlements with the May 2024 trades
    bk8 = stage(base6 + s8, extra_lots=trades)
    t8 = {"ex_dates": {e["IssuerRef"]: e["ex"].isoformat() for e in s8}, "cash": {}}
    for t in trades:
        ek = [e for e in s8 if e["sec"] == t["sec"]][0]["key"]
        t8["cash"]["%s.%s" % (t["fund"], t["sec"])] = str(sum((a for (ff, k, kind, a, c, dd) in bk8.cash
                                                                if ff == t["fund"] and k == ek), Decimal("0.00")))
    t8["naive_wrong"] = {e["IssuerRef"]: add_bd(by_sec[e["sec"]]["mic"], e["record"], -1).isoformat() for e in s8}
    truth["s8"] = t8

    # s10: dividends converted into the fund's base currency at its chosen ECB fixing
    bk10 = stage(base6 + s8 + s10, extra_lots=trades)
    pol = {r[0]: r[2] for r in fx_policy}
    base_ccy = {f["fund"]: f["base"] for f in funds}

    def fixing(x):
        while x not in ecb_usd:
            x -= timedelta(days=1)
        return x

    t10 = {"converted": {}}
    for e in s10:
        for (ff, k, kind, a, c, dd) in bk10.cash:
            if k != e["key"] or base_ccy[ff] == c:
                continue
            fx_day = fixing(e["pay"] if pol[ff] == "pay_date" else e["ex"])
            rate = ecb_usd[fx_day]
            conv = q2(a / rate) if c == "USD" else q2(a * rate)
            t10["converted"]["%s.%s" % (ff, e["sec"])] = {"amount": str(a), "ccy": c, "base": base_ccy[ff],
                                                         "fixing_date": fx_day.isoformat(), "rate": str(rate),
                                                         "converted": str(conv), "policy": pol[ff]}
    truth["s10"] = t10

    # ------------------------------------------------ s9 bulk (15 years) -- written only with bulk
    if bulk:
        truth["s9"] = build_bulk(funds)
    else:
        with open(os.path.join(T, "caadjust.json")) as f:
            truth["s9"] = json.load(f)["s9"]
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "caadjust.json"), "w") as f:
        json.dump(truth, f, indent=1, sort_keys=True, default=str)
        f.write("\n")


# ---------------------------------------------------------------- the bulk set (s9)
def build_bulk(funds):
    rng = random.Random(SEED + 9)
    out = os.path.join(S, "bulk")
    os.makedirs(out, exist_ok=True)
    nsec = 2000
    secs = []
    for i in range(1, nsec + 1):
        cus8 = "Q8%04d%s" % (i, "10")
        secs.append(dict(sec="B%04d" % i, isin=isin("US", cus8 + cusip_check(cus8)), mic="XNYS", ccy="USD",
                         name="%s %s %d" % (ISSUER_WORDS[i % 36], US_SUFFIX[i % 12], i)))
    by = {s["sec"]: s for s in secs}
    wcsv(os.path.join(out, "securities_bulk.csv"), ["sec_id", "isin", "ticker", "name", "mic", "currency"],
         [[s["sec"], s["isin"], "B%04d" % int(s["sec"][1:]), s["name"], s["mic"], s["ccy"]] for s in secs])
    # lots
    lots = []
    k = 0
    for f in funds:
        for sec in sorted(rng.sample([s["sec"] for s in secs], 260)):
            k += 1
            tr = date(2009, 1, 5) + timedelta(days=rng.randint(0, 600))
            while tr.weekday() >= 5:
                tr += timedelta(days=1)
            qty = rng.randint(100, 50000)
            lots.append(dict(fund=f["fund"], sec=sec, lot="BL%06d" % k, trade=tr.isoformat(), qty=qty,
                             cost=str(q2(Decimal(qty) * Decimal(str(round(rng.uniform(8, 150), 2)))))))
    wcsv(os.path.join(out, "lots_2011-01-03.csv"), ["fund_id", "lot_id", "isin", "trade_date", "quantity", "cost_local"],
         [[l["fund"], l["lot"], by[l["sec"]]["isin"], l["trade"], l["qty"], l["cost"]] for l in lots])
    # events: 40 % quarterly dividend payers, ~150 splits
    a, b = date(2011, 1, 3), date(2025, 12, 31)
    cal = [x for x in bdays("XNYS", a, b)]
    calset = set(cal)
    events = []
    for s in secs:
        i = int(s["sec"][1:])
        if i % 5 in (0, 2):
            rate = Decimal(str(round(rng.uniform(0.05, 1.2), 2)))
            off = rng.randint(0, 60)
            y, m = 2011, 1 + (i % 3)
            while (y, m) <= (2025, 12):
                x = date(y, m, 1) + timedelta(days=(off % 25))
                while x not in calset:
                    x += timedelta(days=1)
                if x <= b:
                    events.append(dict(key="%s-D%s" % (s["sec"], ymd(x)), IssuerRef="%s-%s-DIV" % (s["isin"][2:8], ymd(x)),
                                       Version="1", Status="CONF", EventType="DVCA", sec=s["sec"], ex=x,
                                       record=x, pay=x + timedelta(days=14), Rate=str(rate), Currency="USD", ccy="USD"))
                if rng.random() < 0.15:
                    rate = q2(rate * Decimal("1.05"))
                m += 3
                if m > 12:
                    m -= 12
                    y += 1
        if i % 13 == 0:
            x = rng.choice(cal[300:-50])
            events.append(dict(key="%s-SPLF" % s["sec"], IssuerRef="%s-%s-SPLIT" % (s["isin"][2:8], ymd(x)), Version="1",
                               Status="CONF", EventType="SPLF", sec=s["sec"], ex=x, record=x, pay=x, RatioNew="2",
                               RatioOld="1", CILPrice="", Currency="USD", ccy="USD"))
    wcsv(os.path.join(out, "events_applied_2011-2025.psv"), FEED_HDR + ["ApprovedBy", "ApprovedAt"],
         [feed_row(e, by, "H%06d" % (j + 1)) + ["history-import", e["ex"].isoformat()] for j, e in
          enumerate(sorted(events, key=lambda e: (e["ex"], e["key"])))], delim="|", crlf=True)
    # prices (gzip, deterministic header)
    raw = io.StringIO()
    w = csv.writer(raw, lineterminator="\n")
    w.writerow(["date", "isin", "close"])
    splits = {e["sec"]: e["ex"] for e in events if e["EventType"] == "SPLF"}
    prng = random.Random(SEED + 10)
    series = {}
    for s in secs:
        p = prng.uniform(10, 160)
        series[s["sec"]] = p
    for x in cal:
        for s in secs:
            sid = s["sec"]
            if splits.get(sid) == x:
                series[sid] /= 2
            series[sid] *= math.exp(prng.gauss(0.0002, 0.015))
            w.writerow([x.isoformat(), s["isin"], "%.2f" % series[sid]])
    data = raw.getvalue().encode()
    with open(os.path.join(out, "closes_2011-2025.csv.gz"), "wb") as f:
        with gzip.GzipFile(filename="closes_2011-2025.csv", mode="wb", fileobj=f, mtime=0, compresslevel=6) as g:
            g.write(data)
    # truth for three queries (replay only the queried security; entitlement is per security)
    split_secs = {e["sec"] for e in events if e["EventType"] == "SPLF"}
    div_secs = {e["sec"] for e in events if e["EventType"] == "DVCA"}
    queries = []
    for fund, asof, want_split in (("F07", "2019-06-28", True), ("F23", "2024-12-31", False), ("F38", "2016-03-31", True)):
        mine = sorted({l["sec"] for l in lots if l["fund"] == fund and l["sec"] in div_secs and
                       ((l["sec"] in split_secs and next(e["ex"] for e in events if e["sec"] == l["sec"] and
                                                         e["EventType"] == "SPLF") <= d(asof)) == want_split)})
        queries.append((fund, mine[len(mine) // 2], asof))
    # make sure the queried funds hold those securities
    res = {"queries": [], "securities": nsec, "events": len(events), "lots": len(lots)}
    for fund, sec, asof in queries:
        if not any(l["fund"] == fund and l["sec"] == sec for l in lots):
            k += 1
            lots.append(dict(fund=fund, sec=sec, lot="BL%06d" % k, trade="2010-03-15", qty=12345, cost="234567.89"))
    # rewrite lots in case queries added any
    wcsv(os.path.join(out, "lots_2011-01-03.csv"), ["fund_id", "lot_id", "isin", "trade_date", "quantity", "cost_local"],
         [[l["fund"], l["lot"], by[l["sec"]]["isin"], l["trade"], l["qty"], l["cost"]] for l in lots])
    for fund, sec, asof in queries:
        mine = [l for l in lots if l["sec"] == sec]
        evs = [e for e in events if e["sec"] == sec and e["ex"] <= d(asof)]
        bk = Book(mine)
        for e in sorted(evs, key=lambda e: (e["ex"], e["key"])):
            bk.apply(e)
        q, c = bk.position(fund, sec)
        divs = sum((a for (ff, kk, kind, a, cc, dd) in bk.cash if ff == fund), Decimal("0.00"))
        nj = len([j for j in bk.journal if j["fund"] == fund and j["sec"] == sec])
        res["queries"].append(dict(fund=fund, sec=sec, isin=by[sec]["isin"], asof=asof, qty=q, cost=str(c),
                                   dividends_to_date=str(divs), journal_entries=nj))
    res["lots"] = len(lots)
    res["price_rows"] = len(cal) * nsec
    return res


DESK_RULES = """Corporate actions desk -- how we book events (T. W., kept next to the feed folder)

Entitlement
- A lot is entitled to an event if its trade date is before the ex-date.
- Share-changing events (splits, reverse splits, stock dividends, spin-offs, mergers) change the position on the
  ex-date. Rights issues: new shares arrive on the pay date, only for funds that elected to subscribe.
- Fractions are worked out per lot (the custodian's tax-lot reports do the same) and paid as cash in lieu at the CIL
  price in the event. The cost of the fraction leaves the lot: cost x fraction / exact new quantity, to the cent.

Cost basis
- Splits, reverse splits, stock dividends: total lot cost unchanged (less the fraction's cost).
- Spin-off: the parent keeps BasisPctOld of the lot cost (to the cent); the rest goes to a new lot of the spun-off
  company with the parent lot's trade date.
- Stock merger: the old lot is closed; a new lot in the acquirer carries the old cost (less the fraction's cost).
- Cash merger: the lot is closed; proceeds = shares x cash per share; realised = proceeds - cost.
- Cash dividends: per fund, entitled shares (all lots) x rate, rounded to the cent, in the dividend currency.
- Money is rounded half up to the cent; never floats.

Prices
- The analysts' tools read the prices table directly and expect split-adjusted history: when a share-changing event
  is applied, every close before its ex-date is multiplied by the event's factor (split old/new; stock dividend
  1/(1+rate); rights TERP / last cum close; spin-off BasisPctOld). Cash dividends do not adjust prices.

Approvals
- Today every event is approved by a named person before it is applied. Every application writes journal entries:
  fund, lot, security, event, version, approver, effective date, quantity and cost before and after, cash.
"""

FEED_LAYOUT = """Vendor corporate-actions feed (pipe-delimited, CRLF, one header row; delivered as CAFEED_<yyyymmdd>.psv)

MsgRef        vendor message id, unique per row (a resend gets a new MsgRef)
IssuerRef     the issuer's reference for the event
Version       1, 2, ... (the vendor increments it when the issuer changes the terms)
Status        PREL preliminary, CONF confirmed by the vendor, CANC withdrawn
EventType     ISO 15022 style: DVCA cash dividend, DVSE stock dividend, SPLF split, SPLR reverse split,
              RHTS rights issue, SOFF spin-off, MRGR merger
ISIN          the security the event is on
ExDate, RecordDate, PayDate   YYYYMMDD
RatioNew, RatioOld   new for old (SPLF 3/2 = 3 new for 2 old; SPLR 1/10; SOFF 1/3 = 1 new per 3 held;
                     RHTS 1/4 = 1 new share per 4 rights; MRGR 5/8 = 5 acquirer shares per 8 target shares)
Rate          DVCA: amount per share; DVSE: percent
Currency      payment currency
NewISIN       SOFF: the spun-off company; MRGR (stock): the acquirer
CashPerShare  MRGR (cash)
CILPrice      cash-in-lieu price for fractions
BasisPctOld, BasisPctNew   SOFF cost allocation from the issuer's notice
SubscrPrice   RHTS subscription price
"""

SPIN_NOTICE_V1 = """Pellston Holdings Inc -- Report of Organizational Actions Affecting Basis of Securities (summary)
Action: distribution of Pellston Water Technologies Inc common stock (ex-date 2 April 2024)
Distribution ratio: 1 share of Pellston Water Technologies for every 3 shares of Pellston Holdings held.
Cash in lieu of fractional shares at USD 22.18 per whole share.
Allocation of basis: Pellston Holdings 87.40 %, Pellston Water Technologies 12.60 %,
based on the volume-weighted prices on the first day of regular-way trading.
(Prepared for shareholders; not tax advice.)
"""

SPIN_NOTICE_V2 = """Pellston Holdings Inc -- AMENDED Report of Organizational Actions Affecting Basis of Securities (summary)
This amends the report issued for the 2 April 2024 distribution.
The basis allocation is corrected to Pellston Holdings 86.10 %, Pellston Water Technologies 13.90 %
(the first report used a volume-weighted price that included after-hours trades).
Distribution ratio and cash in lieu (USD 22.18) unchanged.
"""

OPS_REVIEW = """Operations review, 7 August 2024 (excerpt)

Finding: the Bellmont stock dividend (US-Q90856-2023-SDIV) came from the vendor as CONF at 5 % and was applied by the
auto-apply rule without an approval. The issuer paid 4 %. Funds F03, F11 and F26 were valued on the wrong share count
from September 2023 until the July 2024 correction.

Decision: from today every event is approved by a named person before it is applied, whatever the vendor's status.
Entries that were applied without an approval stay in the journal and are marked for review.
"""

CLIENT_REQ = """From the F12 client's operations team, 14 August 2024:

For our restatement file we need F12's holdings at each month end from March 2023 to June 2024 valued at the closing
prices as they were published on that day -- not the split-adjusted history your analysts use. Quantity, close, market
value per holding, in the security's currency. The adjusted history must of course stay exactly as it is for everyone
else.
"""

T1_MEMO = """Desk memo, May 2024: US settlement moves to T+1

From trade date 28 May 2024 regular-way US equity trades settle T+1 (was T+2). European markets stay T+2.
Ex-date follows from settlement: it is the first trade date whose settlement date falls after the record date.
Under T+2 that is normally one business day before the record date; under T+1 it is the record date itself.
The vendor's new feed often leaves ExDate empty until the exchange publishes it, so we derive it from the record date,
the market's settlement cycle in force on the trade date, and the exchange holiday calendar.
Watch the week of the switch (Memorial Day is 27 May 2024).
"""


if __name__ == "__main__":
    main()
