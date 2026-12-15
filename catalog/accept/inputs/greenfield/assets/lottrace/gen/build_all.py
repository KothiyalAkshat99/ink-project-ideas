#!/usr/bin/env python3
"""Build every lottrace fixture (samples/), check-only input (check_inputs/) and truth file (truth/).

Stdlib only, deterministic:   python3 -I gen/build_all.py           (samples, check_inputs, truth; ~1.5 MB)
                              python3 -I gen/build_all.py --bulk    (also the s8 three-year export, ~90 MB gzipped,
                                                                     not committed)

Everything is fictional: the snack company and its two plants, the suppliers (Fenland Starch, Baltic Seed Oils,
Cheshire Brine, Pemberton Spice, Calder Flexibles, Ribble Board), the customers and every lot code. SSCCs use a made-up
GS1 company prefix (5099999) with correct mod-10 check digits. The generator carries its own trace model (direct
consumption, silo fills and cleans, rework totes with time order, inferred links, relabels, line scans, units) and
computes truth from it.
"""
import sys
sys.dont_write_bytecode = True
import json, random, gzip, hashlib
from datetime import date, datetime, timedelta, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
TRUTH = {}

ITEMS = {  # item: (description, uom, plant-1 supplier)
    "POT-FLK": ("Potato flakes, big bag 1000 kg", "KG", "FENLAND"),
    "SUNOIL": ("High-oleic sunflower oil, bulk", "KG", "BALTIC"),
    "SALT-FINE": ("Fine vacuum salt, 25 kg sack", "KG", "CHESHIRE"),
    "SEAS-PAP": ("Smoky paprika seasoning", "KG", "PEMBERTON"),
    "SEAS-CHO": ("Cheese and onion seasoning", "KG", "PEMBERTON"),
    "FILM-40": ("Metallised film reel, 40 g bag", "EA", "CALDER"),
    "CTN-32": ("Shipper carton, 32 x 40 g", "EA", "RIBBLE"),
}
FG = {"FG-CRISP-PAP40": ("Ridge crisps paprika 40 g, case of 32", "SEAS-PAP"),
      "FG-CRISP-CHO40": ("Ridge crisps cheese & onion 40 g, case of 32", "SEAS-CHO"),
      "FG-STICK-PAP40": ("Potato sticks paprika 40 g, case of 32", "SEAS-PAP")}
SUPPLIERS = {"FENLAND": "Fenland Starch Ltd", "BALTIC": "Baltic Seed Oils", "CHESHIRE": "Cheshire Brine Co",
             "PEMBERTON": "Pemberton Spice", "CALDER": "Calder Flexibles", "RIBBLE": "Ribble Board"}
CUSTOMERS = {"C101": "Brindle Wholesale", "C102": "Hawthorn Cash & Carry", "C103": "Moorgate Retail DC Wakefield",
             "C104": "Moorgate Retail DC Daventry", "C105": "Halden Vending", "C106": "Pennine Foodservice",
             "C107": "Oxbow Convenience", "C108": "Larkfield Stores", "C109": "Corrie Distribution",
             "C110": "Tamsin Snacks Export"}
DAYS = [date(2025, 3, d) for d in (3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21)]


def w(rel, text, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def ts(t):
    return t.strftime("%Y-%m-%d %H:%M")


def sscc(serial):
    body = f"0{5099999}{serial:09d}"
    s = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(reversed(body)))
    return body + str((10 - s % 10) % 10)


class World:
    def __init__(self):
        self.receipts = {}        # rlot -> dict(plant, date, item, supplier, slot, qty)
        self.cons = []            # (t, plant, batch, item, src, qty)  src = rlot | SILO-x | RW-Tx
        self.silo = []            # (t, plant, silo, kind fill|clean, rlot, qty)
        self.tote = []            # (t, plant, tote, kind put|empty, batch, qty)
        self.batches = {}         # batch -> dict(plant, date, t, line, fg, cases)
        self.pallets = {}         # sscc -> (batch, cases)
        self.relabel = {}         # old -> (new, t)
        self.ship = []            # (t, shipment, customer, sscc, cases)
        self.scans = []           # (t, plant, line, batch, rlot)
        self.missing = set()      # (batch, item) with no ERP consumption row


def build_world(rng, plant="P1", days=DAYS, serial0=100000, seqbase=0):
    W = World()
    rseq = [0]

    def receive(d, item, slot, qty, plant=plant):
        rseq[0] += 1
        r = f"R{plant[-1]}-{d:%y%m%d}-{rseq[0] + seqbase:03d}"
        W.receipts[r] = dict(plant=plant, date=d, item=item, supplier=ITEMS[item][2], slot=slot, qty=qty)
        return r

    # receipts across the month (a few days before the first production day too)
    pre = [date(2025, 2, 26), date(2025, 2, 27), date(2025, 2, 28)]
    stock = {k: [] for k in ITEMS}
    pf = 117
    for d in pre + days:
        if d.weekday() in (0, 2, 4) or d in pre:
            for _ in range(2):
                stock["POT-FLK"].append([receive(d, "POT-FLK", f"PF-25{d.month:02d}-{pf}", 4000.0), 4000.0])
                pf += 1
        if d.weekday() in (1, 3) or d == pre[0]:
            stock["SALT-FINE"].append([receive(d, "SALT-FINE", f"CB{d:%y%m%d}", 150.0), 150.0])
        if d in (pre[1], date(2025, 3, 7), date(2025, 3, 14)):
            r = receive(d, "SUNOIL", f"BSO/25/{d:%m%d}", 24000.0)
            W.silo.append((datetime.combine(d, time(6, 30)), plant, "SILO-OIL-1", "fill", r, 24000.0))
        if d.weekday() in (0, 2, 4) or d == pre[2]:
            for it in ("SEAS-PAP", "SEAS-CHO"):
                n = 24000 + (d - date(2025, 1, 1)).days * 3 + (0 if it == "SEAS-PAP" else 1)
                stock[it].append([receive(d, it, f"PS-{n}", 600.0), 600.0])
        if d.weekday() == 0 or d == pre[2]:
            stock["FILM-40"].append([receive(d, "FILM-40", f"CF{8800 + d.day}-0{d.weekday() + 1}", 400.0), 400.0])
            stock["CTN-32"].append([receive(d, "CTN-32", f"RB{d:%m%d}A", 30000.0), 30000.0])
    # silo cleans
    W.silo.append((datetime(2025, 3, 7, 5, 0), plant, "SILO-OIL-1", "clean", "", 0.0))
    W.silo.append((datetime(2025, 3, 14, 5, 0), plant, "SILO-OIL-1", "clean", "", 0.0))
    W.silo.sort()

    def take(item, qty):
        out = []
        while qty > 1e-9:
            lot = stock[item][0]
            q = min(qty, lot[1])
            out.append((lot[0], q))
            lot[1] -= q
            qty -= q
            if lot[1] <= 1e-9:
                stock[item].pop(0)
        return out

    serial = [serial0]
    bseq = 0
    for d in days:
        for line, n in (("L1", 4), ("L2", 3)):
            for k in range(n):
                bseq += 1
                t = datetime.combine(d, time(6 + k * 4 if line == "L1" else 7 + k * 5, 10 if line == "L1" else 40))
                fg = rng.choice(["FG-CRISP-PAP40", "FG-CRISP-CHO40"]) if line == "L1" else "FG-STICK-PAP40"
                b = f"B{plant[-1]}-{d:%y%m%d}-{line}{k + 1}"
                cases = rng.choice([540, 600, 660, 720])
                W.batches[b] = dict(plant=plant, date=d, t=t, line=line, fg=fg, cases=cases)
                kg = cases * 32 * 0.040
                for lot, q in take("POT-FLK", round(kg * 0.55)):
                    W.cons.append((t, plant, b, "POT-FLK", lot, q))
                W.cons.append((t, plant, b, "SUNOIL", "SILO-OIL-1", round(kg * 0.33)))
                for lot, q in take(FG[fg][1], round(kg * 0.06, 1)):
                    W.cons.append((t, plant, b, FG[fg][1], lot, q))
                for lot, q in take("SALT-FINE", round(kg * 0.012, 1)):
                    if line == "L2":
                        W.missing.add((b, "SALT-FINE"))     # line 2 backflush posts no salt rows
                        W.scans.append((t + timedelta(minutes=5), plant, line, b, lot)) if d >= date(2025, 3, 10) else None
                    else:
                        W.cons.append((t, plant, b, "SALT-FINE", lot, q))
                        W.scans.append((t + timedelta(minutes=5), plant, line, b, lot))
                for lot, q in take("FILM-40", round(cases * 32 / 2500, 1)):
                    W.cons.append((t, plant, b, "FILM-40", lot, q))
                for lot, q in take("CTN-32", cases):
                    W.cons.append((t, plant, b, "CTN-32", lot, q))
                left = cases
                while left > 0:
                    c = min(60, left)
                    serial[0] += 1
                    W.pallets[sscc(serial[0])] = (b, c)
                    left -= c
    return W, stock


def add_rework(W, rng):
    """broken product from batches goes to tote RW-T07 and back into later L1 batches (P1 only)"""
    bs = sorted([b for b, x in W.batches.items() if x["line"] == "L1" and x["plant"] == "P1"],
                key=lambda b: W.batches[b]["t"])
    puts = []
    for i, b in enumerate(bs):
        if i % 3 == 0 and i + 2 < len(bs):
            t = W.batches[b]["t"] + timedelta(hours=2, minutes=30)
            W.tote.append((t, "P1", "RW-T07", "put", b, 35.0))
            puts.append(b)
        if i % 3 == 2:
            t = W.batches[b]["t"]
            W.cons.append((t, "P1", b, "REWORK", "RW-T07", 30.0))
        if i % 9 == 8:
            W.tote.append((W.batches[b]["t"] + timedelta(minutes=30), "P1", "RW-T07", "empty", "", 0.0))
    # a stick batch also feeds the tote and takes from it: closes a loop between lines
    sb = sorted([b for b, x in W.batches.items() if x["line"] == "L2"], key=lambda b: W.batches[b]["t"])
    W.tote.append((W.batches[sb[4]]["t"] + timedelta(hours=1), "P1", "RW-T07", "put", sb[4], 20.0))
    W.cons.append((W.batches[sb[5]]["t"], "P1", sb[5], "REWORK", "RW-T07", 15.0))
    W.tote.sort()
    return puts


def ships(W, rng, relabel_rate=0.0):
    """ship pallets 1-3 working days after production; some relabelled at dispatch"""
    by_day = {}
    for s, (b, c) in W.pallets.items():
        d = W.batches[b]["date"]
        k = rng.choice([1, 1, 2, 3, 4])
        idx = DAYS.index(d) + k if d in DAYS else None
        if idx is None or idx >= len(DAYS):
            continue                  # still in the warehouse at month end
        if rng.random() < 0.06:
            continue                  # held back, still on site
        by_day.setdefault(DAYS[idx], []).append(s)
    shipno = 5000
    for d in sorted(by_day):
        pal = sorted(by_day[d])
        rng.shuffle(pal)
        custs = list(CUSTOMERS)
        while pal:
            shipno += 1
            cu = rng.choice(custs)
            n = rng.randint(2, 7)
            t = datetime.combine(d, time(rng.randint(6, 15), rng.choice([0, 15, 30, 45])))
            for s in pal[:n]:
                lab = s
                if rng.random() < relabel_rate:
                    new = sscc(900000 + len(W.relabel) + 1)
                    W.relabel[s] = (new, t - timedelta(minutes=40))
                    lab = new
                W.ship.append((t, f"DN{shipno}", cu, lab, W.pallets[s][1]))
            pal = pal[n:]
    W.ship.sort()


# ---------------------------------------------------------------- trace model
def forward(W, rlots, rules, plant_scans=None, date_bounds=None):
    """rules: set of 'silo', 'rework', 'inferred', 'relabel', 'scans'. returns batches(dict b->via), pallets, shipments"""
    batches = {}
    rl = set(rlots)
    for t, plant, b, item, src, q in W.cons:
        if src in rl:
            batches.setdefault(b, "direct")
    if "scans" in rules:
        for t, plant, line, b, lot in W.scans:
            if lot in rl:
                batches.setdefault(b, "scan")
    if "silo" in rules:
        for r in rl:
            fills = [x for x in W.silo if x[3] == "fill" and x[4] == r]
            for f in fills:
                nxt = [x[0] for x in W.silo if x[3] == "clean" and x[0] > f[0] and x[2] == f[2]]
                end = min(nxt) if nxt else datetime(2100, 1, 1)
                for t, plant, b, item, src, q in W.cons:
                    if src == f[2] and f[0] <= t < end and plant == f[1]:
                        batches.setdefault(b, "silo")
    if "inferred" in rules:
        for r in rl:
            rc = W.receipts[r]
            for (b, item) in W.missing:
                if item != rc["item"] or W.batches[b]["plant"] != rc["plant"]:
                    continue
                if "scans" in rules and any(x[3] == b for x in W.scans):
                    continue
                bd = W.batches[b]["date"]
                if bd - timedelta(days=3) <= rc["date"] <= bd:
                    batches.setdefault(b, "inferred")
    if "rework" in rules:
        changed = True
        while changed:
            changed = False
            for t, plant, tote, kind, b, q in W.tote:
                if kind != "put" or b not in batches:
                    continue
                empties = [x[0] for x in W.tote if x[3] == "empty" and x[0] > t]
                end = min(empties) if empties else datetime(2100, 1, 1)
                for t2, p2, b2, item, src, q2 in W.cons:
                    if src == tote and t < t2 < end and b2 not in batches:
                        batches[b2] = "rework"
                        changed = True
    if date_bounds:
        lo, hi = date_bounds
        batches = {b: v for b, v in batches.items() if lo <= W.batches[b]["date"] <= hi}
    pallets = {s: (b, c) for s, (b, c) in W.pallets.items() if b in batches}
    lab = {}
    for s in pallets:
        lab[s] = W.relabel[s][0] if ("relabel" in rules and s in W.relabel) else s
    inv = {v: k for k, v in lab.items()}
    shipped = [x for x in W.ship if x[3] in inv]
    return batches, pallets, shipped


def per_customer(shipped):
    out = {}
    for t, dn, cu, s, c in shipped:
        out[cu] = out.get(cu, 0) + c
    return dict(sorted(out.items()))


def backward(W, pallet_label, rules):
    s = pallet_label
    if "relabel" in rules:
        for old, (new, t) in W.relabel.items():
            if new == pallet_label:
                s = old
    b0 = W.pallets[s][0]
    seen_b, lots = set(), {}
    stack = [b0]
    while stack:
        b = stack.pop()
        if b in seen_b:
            continue
        seen_b.add(b)
        for t, plant, bb, item, src, q in W.cons:
            if bb != b:
                continue
            if src in W.receipts:
                lots[src] = lots.get(src, 0) + q
            elif src.startswith("SILO") and "silo" in rules:
                fills = [x for x in W.silo if x[2] == src and x[0] <= t]
                last_clean = max([x[0] for x in fills if x[3] == "clean"], default=datetime(2000, 1, 1))
                for x in fills:
                    if x[3] == "fill" and x[0] >= last_clean:
                        lots.setdefault(x[4], 0)
            elif src.startswith("RW-") and "rework" in rules:
                puts = [x for x in W.tote if x[2] == src and x[0] < t]
                last_empty = max([x[0] for x in puts if x[3] == "empty"], default=datetime(2000, 1, 1))
                for x in puts:
                    if x[3] == "put" and x[0] >= last_empty:
                        stack.append(x[4])
    return sorted(seen_b), {k: round(v, 1) for k, v in sorted(lots.items())}


# ---------------------------------------------------------------- writers
def p1_files(W, upto_rework=True):
    w("erp/p1/receipts_2025-03.csv", "receipt_lot,received,item,supplier,supplier_lot,qty,uom\n" + "".join(
        f"{r},{x['date']},{x['item']},{x['supplier']},{x['slot']},{x['qty']:.1f},{ITEMS[x['item']][1]}\n"
        for r, x in sorted(W.receipts.items(), key=lambda kv: (kv[1]['date'], kv[0])) if x["plant"] == "P1"))
    w("erp/p1/consumption_2025-03.csv", "posted,batch,item,source_lot,qty,uom\n" + "".join(
        f"{ts(t)},{b},{item},{src},{q:.1f},{'KG' if item not in ('FILM-40', 'CTN-32') else 'EA'}\n"
        for t, plant, b, item, src, q in W.cons if plant == "P1" and item != "REWORK"))
    w("erp/p1/production_2025-03.csv", "produced,batch,line,item,cases,best_before\n" + "".join(
        f"{ts(x['t'])},{b},{x['line']},{x['fg']},{x['cases']},{x['date'] + timedelta(days=84):%d/%m/%Y}\n"
        for b, x in sorted(W.batches.items(), key=lambda kv: kv[1]['t']) if x["plant"] == "P1"))
    w("erp/p1/pallets_2025-03.csv", "sscc,batch,cases\n" + "".join(
        f"{s},{b},{c}\n" for s, (b, c) in sorted(W.pallets.items()) if W.batches[b]["plant"] == "P1"))
    w("erp/p1/shipments_2025-03.csv", "shipped,delivery_note,customer,sscc,cases\n" + "".join(
        f"{ts(t)},{dn},{cu},{s},{c}\n" for t, dn, cu, s, c in W.ship))


def rework_files(W):
    w("erp/p1/silo_2025-03.csv", "at,silo,event,receipt_lot,qty_kg\n" + "".join(
        f"{ts(t)},{silo},{kind},{r},{q:.0f}\n" for t, plant, silo, kind, r, q in W.silo))
    w("erp/p1/rework_2025-03.csv", "at,tote,event,batch,qty_kg\n" + "".join(
        [f"{ts(t)},{tote},{kind},{b},{q:.1f}\n" for t, plant, tote, kind, b, q in W.tote] +
        [f"{ts(t)},{src},take,{b},{q:.1f}\n" for t, plant, b, item, src, q in W.cons if item == "REWORK"]))


def main(bulk=False):
    rng = random.Random(20250303)
    W, stock = build_world(rng)
    puts = add_rework(W, rng)
    ships(W, rng, relabel_rate=0.05)
    p1_files(W)
    rework_files(W)
    w("master/recipes.csv", "fg_item,ingredient,kg_per_case\n" + "".join(
        f"{fg},{ing},{q}\n" for fg, (_, seas) in FG.items()
        for ing, q in (("POT-FLK", 0.704), ("SUNOIL", 0.422), (seas, 0.077), ("SALT-FINE", 0.015))))
    w("master/customers.csv", "code,name\n" + "".join(f"{k},{v}\n" for k, v in CUSTOMERS.items()))
    w("master/suppliers.csv", "code,name\n" + "".join(f"{k},{v}\n" for k, v in SUPPLIERS.items()))
    # s3: WMS relabel export (the ERP shipments only know the new label)
    w("wms/relabels_2025-03.csv", "relabelled_at,old_sscc,new_sscc,reason\n" + "".join(
        f"{ts(t)},{old},{new},{'damaged label' if i % 3 else 'pallet rebuilt at dispatch'}\n"
        for i, (old, (new, t)) in enumerate(sorted(W.relabel.items(), key=lambda kv: kv[1][1]))))
    # s4: WMS stock snapshot on the recall morning
    snap_t = datetime(2025, 3, 24, 7, 0)
    shipped_old = {x[3] for x in W.ship}
    shipped_old |= {o for o, (n, t) in W.relabel.items() if n in shipped_old}
    on_site = [s for s in W.pallets if s not in shipped_old]
    w("wms/stock_snapshot_2025-03-24.csv", "kind,id,item,qty,uom,location\n" + "".join(
        [f"pallet,{s},{W.batches[W.pallets[s][0]]['fg']},{W.pallets[s][1]},CS,FGW-{rng.randint(1, 40):02d}\n"
         for s in sorted(on_site)] +
        [f"lot,{lot},{it},{q:.1f},{ITEMS[it][1]},RMW-{rng.randint(1, 12):02d}\n"
         for it, lots in sorted(stock.items()) for lot, q in lots if q > 0]))
    w("templates/customer_notice.txt", NOTICE_TEMPLATE)
    w("notes/recall_drill_2025-03-24.txt", DRILL_NOTE)

    # plant 2 (s6): its own ERP, units, a supplier lot shared with plant 1
    rng2 = random.Random(20250304)
    W2, stock2 = build_world(rng2, plant="P2", serial0=300000, seqbase=500)
    ships(W2, rng2)
    shared_slot = W.receipts[sorted([r for r, x in W.receipts.items() if x["item"] == "POT-FLK"
                                     and x["date"] == date(2025, 3, 5)])[0]]["slot"]
    p2_shared = sorted([r for r, x in W2.receipts.items() if x["item"] == "POT-FLK"
                        and x["date"] == date(2025, 3, 5)])[0]
    W2.receipts[p2_shared]["slot"] = shared_slot
    p2_files(W2)
    # s7: MES line-scan backfill (both plants), scanners on P1 line 2 from 10 March only
    w("mes/line_scans_2025-03.csv", "scanned_at,plant,line,batch,lot\n" + "".join(
        f"{ts(t)},{plant},{line},{b},{lot}\n" for t, plant, line, b, lot in sorted(W.scans + W2.scans)))
    w("notes/mes_go_live.txt", MES_NOTE)

    # ------------------------------------------------ truth
    t = {}
    allr = {"silo", "rework", "relabel"}
    # s1: a paprika seasoning lot (direct consumption only, no relabelled pallet among its shipments)
    paps = sorted([r for r, x in W.receipts.items() if x["item"] == "SEAS-PAP"])
    film = sorted([r for r, x in W.receipts.items() if x["item"] == "FILM-40"])
    chos = sorted([r for r, x in W.receipts.items() if x["item"] == "SEAS-CHO"])
    best = None
    for r in paps + chos:
        b1, p1, sh1 = forward(W, [r], set())
        bF, pF, shF = forward(W, [r], allr | {"inferred", "scans"})
        c1, cF = per_customer(sh1), per_customer(shF)
        stable = sorted(k for k in c1 if cF.get(k) == c1[k])
        score = (len(stable), len(b1))
        if len(b1) >= 3 and len(c1) >= 3 and (best is None or score > best[0]):
            best = (score, r, stable)
    s1lot, stable = best[1], best[2]
    b1, p1, sh1 = forward(W, [s1lot], set())
    bF, pF, shF = forward(W, [s1lot], allr | {"inferred", "scans"})
    unreached = sorted(set(CUSTOMERS) - {x[2] for x in shF})
    pal_full = sorted(W.pallets)
    bk_pal = next(x[3] for x in W.ship if x[3] not in {n for n, _ in W.relabel.values()}
                  and W.batches[W.pallets[x[3]][0]]["line"] == "L1")
    bb, bl = backward(W, bk_pal, set())
    t["s1"] = {"lot": s1lot, "supplier_lot": W.receipts[s1lot]["slot"], "batches": sorted(b1),
               "customers": per_customer(sh1), "never_customers": unreached,
               "stable_customer_cases": {k: per_customer(sh1)[k] for k in stable},
               "delivery_notes": sorted({x[1] for x in sh1}),
               "backward_pallet": bk_pal, "backward_batch": W.pallets[bk_pal][0], "backward_lots": bl,
               "not_batches": sorted(set(W.batches) - set(bF))[:12],
               "silo_ref_lines": sum(1 for x in W.cons if x[4].startswith("SILO"))}
    # s2: rework loop, silo merge, inferred salt links
    rw_lot = None
    for r in paps:
        bd, _, _ = forward(W, [r], set())
        br, _, _ = forward(W, [r], {"rework"})
        if len(br) > len(bd) + 1:
            rw_lot = r
            break
    bd, _, _ = forward(W, [rw_lot], set())
    br, pr, shr = forward(W, [rw_lot], {"rework", "silo"})
    rework_only = sorted(set(br) - set(bd))
    # a batch that took from the tote BEFORE the lot's batch put into it (time-order trap)
    before = []
    first_put = min([x[0] for x in W.tote if x[3] == "put" and x[4] in bd], default=None)
    for tt, plant, b, item, src, q in W.cons:
        if src == "RW-T07" and first_put and tt < first_put and b not in br:
            before.append(b)
    oil = sorted([r for r, x in W.receipts.items() if x["item"] == "SUNOIL"])[1]   # the 7 March tanker
    bo, _, _ = forward(W, [oil], {"silo"})
    salt = sorted([r for r, x in W.receipts.items() if x["item"] == "SALT-FINE" and x["date"] == date(2025, 3, 4)])[0]
    bs_direct, _, _ = forward(W, [salt], set())
    bs_inf, _, _ = forward(W, [salt], {"inferred"})
    inferred_only = sorted(b for b, v in bs_inf.items() if v == "inferred")
    stick_b = sorted(b for b in W.batches if W.batches[b]["line"] == "L2")[0]
    rw_pal = sorted(s for s, (b, c) in W.pallets.items() if b == rework_only[0])[0]
    bkb, bkl = backward(W, rw_pal, {"rework", "silo"})
    t["s2"] = {"rework_lot": rw_lot, "direct_batches": sorted(bd), "rework_batches": rework_only,
               "rework_customers": sorted(per_customer(shr)), "before_put_not_affected": sorted(set(before))[:6],
               "oil_lot": oil, "oil_supplier_lot": W.receipts[oil]["slot"], "oil_batches": sorted(bo),
               "oil_batch_count": len(bo),
               "oil_not_batches": sorted(b for b in W.batches if W.batches[b]["date"] < date(2025, 3, 7))[:5] +
                                  sorted(b for b in W.batches if W.batches[b]["date"] >= date(2025, 3, 14))[:5],
               "salt_lot": salt, "salt_direct_batches": sorted(bs_direct), "salt_inferred_batches": inferred_only,
               "rework_backward_batches": bkb, "rework_backward_pallet": rw_pal}
    # s3: relabels
    rel_lot = None
    for r in paps + film:
        b_, p_, sh_ = forward(W, [r], {"silo", "rework"})
        b2_, p2_, sh2_ = forward(W, [r], {"silo", "rework", "relabel"})
        extra = [x for x in sh2_ if x not in sh_]
        if extra:
            rel_lot = r
            break
    b_, p_, sh_ = forward(W, [rel_lot], {"silo", "rework"})
    b2_, p2_, sh2_ = forward(W, [rel_lot], {"silo", "rework", "relabel"})
    extra = [x for x in sh2_ if x not in sh_]
    t["s3"] = {"lot": rel_lot, "relabelled_shipments": sorted({x[1] for x in extra}),
               "relabelled_new_sscc": sorted({x[3] for x in extra}),
               "relabelled_customers": sorted({x[2] for x in extra}),
               "customers": per_customer(sh2_), "relabel_count": len(W.relabel)}
    old_of = {n: o for o, (n, _) in W.relabel.items()}
    rl_new = sorted({x[3] for x in extra})[0]
    t["s3"]["backward_from_new_label"] = rl_new
    t["s3"]["backward_batch"] = W.pallets[old_of[rl_new]][0]
    # s4: the recall drill: Pemberton paprika lot of 10 March, scope 10-21 March
    drill = sorted([r for r, x in W.receipts.items() if x["item"] == "SEAS-PAP" and x["date"] == date(2025, 3, 10)])[0]
    bD, pD, shD = forward(W, [drill], allr | {"inferred"}, date_bounds=(date(2025, 3, 10), date(2025, 3, 21)))
    hold_p = sorted(s for s in pD if s in on_site)
    hold_l = [lot for it, lots in stock.items() for lot, q in lots if lot == drill and q > 0]
    t["s4"] = {"lot": drill, "supplier_lot": W.receipts[drill]["slot"], "batches": sorted(bD),
               "customers": per_customer(shD), "hold_pallets": hold_p, "hold_lots": hold_l,
               "hold_pallet_count": len(hold_p), "customer_names": sorted(CUSTOMERS[c] for c in per_customer(shD)),
               "unaffected_customers": sorted(set(CUSTOMERS) - set(per_customer(shD))),
               "shipped_not_on_hold": sorted({x[3] for x in shD})[:5]}
    # s5: notifications + close-out timings
    cu = sorted(per_customer(shD), key=lambda k: -per_customer(shD)[k])[0]
    lines = sorted({(W.relabel.get(s, (s,))[0] if s in W.relabel else s) for s in pD})
    cust_rows = sorted({(dn, x_t.date().isoformat(), W.pallets[old_of.get(sc, sc)][0]) for x_t, dn, c, sc, cs in shD if c == cu})
    t["s5"] = {"customer": cu, "customer_name": CUSTOMERS[cu], "customer_cases": per_customer(shD)[cu],
               "customer_delivery_notes": sorted({r[0] for r in cust_rows}),
               "customer_batches": sorted({r[2] for r in cust_rows}),
               "customer_delivery_dates": sorted({r[1] for r in cust_rows}),
               "timings": {"opened": "2025-03-24T08:05", "scoped": "2025-03-24T08:47", "notified": "2025-03-24T09:30",
                           "all_acknowledged": "2025-03-24T13:10", "time_to_scope_min": 42, "time_to_notify_min": 85,
                           "time_to_ack_min": 305},
               "notice_count": len(per_customer(shD))}
    # s6: plant 2 + units + shared supplier lot
    p1_lot = [r for r, x in W.receipts.items() if x["slot"] == shared_slot][0]
    bA, _, shA = forward(W, [p1_lot], allr | {"inferred"})
    bB, _, shB = forward(W2, [p2_shared], {"silo", "relabel"})
    kg1 = sum(q for t_, p, b, it, src, q in W.cons if src == p1_lot)
    kg2 = sum(q for t_, p, b, it, src, q in W2.cons if src == p2_shared)
    t["s6"] = {"supplier_lot": shared_slot, "p1_lot": p1_lot, "p2_lot": p2_shared,
               "p1_batches": sorted(bA), "p2_batches": sorted(bB), "kg_total": round(kg1 + kg2, 1),
               "kg_p1": round(kg1, 1), "kg_p2": round(kg2, 1), "p2_customers": sorted(per_customer(shB)),
               "p2_cases": per_customer(shB), "sack_kg": 25}
    p2pal = sorted(s for s, (b, c) in W2.pallets.items() if b == sorted(bB)[0])[0]
    p2b, p2l = backward(W2, p2pal, {"silo"})
    t["s6"]["p2_backward_pallet"] = p2pal
    t["s6"]["p2_backward_potato_kg"] = round(sum(v for k, v in p2l.items() if W2.receipts[k]["item"] == "POT-FLK"), 1)
    t["s6"]["p2_backward_lots"] = sorted(p2l)
    # s7: inferred links removed; scans replace them; gaps for unscanned line-2 batches
    bs7, _, _ = forward(W, [salt], {"scans"})
    gaps = sorted(b for (b, it) in W.missing if not any(x[3] == b for x in W.scans))
    t["s7"] = {"salt_lot": salt, "salt_batches_with_scans": sorted(bs7),
               "former_inferred_not_scanned": sorted(set(inferred_only) - set(bs7)),
               "former_inferred_now_scanned": sorted(set(inferred_only) & set(bs7)),
               "gap_batches": gaps, "gap_count": len(gaps)}
    # s9: supplier notice with lot code variants (Pemberton)
    pem = sorted([(x["slot"], r, x["plant"]) for r, x in list(W.receipts.items()) + list(W2.receipts.items())
                  if x["supplier"] == "PEMBERTON"])
    seen, picks = set(), []
    for slot, r, plant in pem:
        if slot not in seen and len(picks) < 5 and slot >= "PS-24170":
            seen.add(slot)
            picks.append((slot, r, plant))
    variants = []
    for i, (slot, r, plant) in enumerate(picks):
        n = slot.split("-")[1]
        v = [slot, f"PS{n}", f"00{n}", f"{slot}-01", slot.lower()][i % 5]
        variants.append((v, slot))
    variants.append(("PS-24199", None))
    PRODUCT = {x["slot"]: ("Smoky paprika seasoning" if x["item"] == "SEAS-PAP" else "Cheese and onion seasoning")
               for x in W.receipts.values() if x["supplier"] == "PEMBERTON"}
    w("notices/PEMBERTON_supplier_recall_2025-04-02.csv",
      "Supplier,Product,Lot,Best before,Reason\n" + "".join(
          f"Pemberton Spice,{PRODUCT.get(s, 'Smoky paprika seasoning')},{v},{(date(2025, 3, 1) + timedelta(days=270 + i)):%d/%m/%Y},Undeclared mustard (cross-contact at blending)\n"
          for i, (v, s) in enumerate(variants)))
    matched = {}
    for v, s in variants:
        if s:
            matched[v] = sorted(r for W_ in (W, W2) for r, x in W_.receipts.items() if x["slot"] == s)
    t["s9"] = {"matched": matched, "unmatched": ["PS-24199"],
               "match_kind": {v: ("exact" if v == s else "normalised") for v, s in variants if s},
               "receipt_lots": sorted({r for v in matched.values() for r in v})}
    allP1 = [r for v in matched.values() for r in v if r in W.receipts]
    allP2 = [r for v in matched.values() for r in v if r in W2.receipts]
    b9a, _, sh9a = forward(W, allP1, allr | {"scans"})
    b9b, _, sh9b = forward(W2, allP2, {"silo", "relabel", "scans"})
    t["s9"]["customers"] = sorted(set(per_customer(sh9a)) | set(per_customer(sh9b)))
    t["s9"]["batch_count"] = len(b9a) + len(b9b)
    # s10: late shipment posted after the case was closed
    late_pal = sorted(s for s in pD if s not in {x[3] for x in W.ship} and s not in W.relabel)[0]
    late_row = (datetime(2025, 3, 21, 14, 30), "DN5999", "C108", late_pal, W.pallets[late_pal][1])
    w("late/shipments_late_posted_2025-04-03.csv", "shipped,delivery_note,customer,sscc,cases\n"
      f"{ts(late_row[0])},{late_row[1]},{late_row[2]},{late_row[3]},{late_row[4]}\n")
    t["s10"] = {"late_delivery_note": "DN5999", "late_sscc": late_pal, "late_customer": "C108",
                "late_customer_name": CUSTOMERS["C108"], "late_cases": late_row[4],
                "pack_customers": sorted(per_customer(shD))}
    t["s8"] = BULK_TRUTH
    TRUTH.update(t)
    w("lottrace.json", json.dumps(TRUTH, indent=1, sort_keys=True, default=str) + "\n", base=T)
    # check-only damaged export
    w("consumption_damaged.csv", "posted,batch,item,source_lot,qty,uom\n2025-03-03 06:10,B1-250303-L11,POT-FLK,"
      "R1-250226-001,1200.0,KG\n2025-03-03 06:10,B1-250303-L11,SEAS-PAP,,48.0,KG\nnot,a,row\n"
      "2025-03-03 06:10,B1-250303-L11,SALT-FINE,R1-250226-003,-15.0,KG\n2025-03-03 06:1", base=C)
    w("cyclic_rework.csv", "at,tote,event,batch,qty_kg\n2025-03-03 08:00,RW-T99,put,B1-250303-L11,10.0\n"
      "2025-03-03 09:00,RW-T99,take,B1-250303-L11,10.0\n2025-03-03 09:30,RW-T99,put,B1-250303-L11,5.0\n", base=C)
    if bulk:
        build_bulk()


NOTICE_TEMPLATE = """PRODUCT WITHDRAWAL NOTICE -- PLEASE ACT TODAY

To: {{customer_name}} ({{customer_code}})
Our reference: {{case_id}}      Issued: {{issued_at}}

We are withdrawing the products below as a precaution. Please quarantine any remaining stock of these
batches, do not sell or distribute it, and confirm receipt of this notice by return.

{{lines}}

Total cases delivered to you: {{total_cases}}

Quality team -- direct line 0113 496 0000 (24 h)
"""
DRILL_NOTE = """Mock recall drill, Monday 24 March (SO)

Scenario from the certification body's unannounced drill: Pemberton Spice tells us the smoky paprika seasoning we
received on 10 March may contain undeclared mustard. Start the clock at 08:05 when the call came in.
Last time (November, two plants after the acquisition) it took 9 hours across three exports and a whiteboard.
Target under 4 hours from call to every customer notified, with the timings on the close-out report.
Scope: anything made from 10 March onwards.
"""
MES_NOTE = """MES go-live (SO, 1 September)

Both plants now scan every ingredient lot at the line when it is tipped. Engineering backfilled the scans they had
from the scanner logs since 3 March. Plant 1 line 2 only got its scanner on 10 March, so 3-7 March on that line has
no scans. The ERP still does not post salt on line 2 (backflush).
"""


def p2_files(W2):
    conv = {"POT-FLK": ("SACK", 25.0), "SALT-FINE": ("G", 0.001), "SEAS-PAP": ("KG", 1.0), "SEAS-CHO": ("KG", 1.0),
            "SUNOIL": ("L", 0.92), "FILM-40": ("EA", 1.0), "CTN-32": ("EA", 1.0)}

    def dec(x):
        return f"{x:.3f}".rstrip("0").rstrip(".").replace(".", ",")
    w("erp/p2/GR_2025-03.csv", "PostingDate;GRDoc;Material;Vendor;VendorBatch;Qty;UoM\n" + "".join(
        f"{x['date']:%d.%m.%Y};{r};{x['item']};{x['supplier']};{x['slot'].replace('PS-', '') if x['supplier'] == 'PEMBERTON' else x['slot']};"
        f"{dec(x['qty'] / conv[x['item']][1])};{conv[x['item']][0]}\n"
        for r, x in sorted(W2.receipts.items(), key=lambda kv: (kv[1]['date'], kv[0]))))
    w("erp/p2/ORDER_CONS_2025-03.csv", "PostingDate;Order;Material;Batch;Qty;UoM\n" + "".join(
        f"{t:%d.%m.%Y %H:%M};{b};{item};{src.replace('SILO-OIL-1', 'T-OEL-2')};{dec(q / conv[item][1])};{conv[item][0]}\n"
        for t, plant, b, item, src, q in W2.cons if item != "REWORK"))
    w("erp/p2/ORDER_OUTPUT_2025-03.csv", "PostingDate;Order;Material;Qty;UoM;SSCC\n" + "".join(
        f"{W2.batches[b]['t']:%d.%m.%Y %H:%M};{b};{W2.batches[b]['fg']};{c * 32};EA;{s}\n"
        for s, (b, c) in sorted(W2.pallets.items())))
    w("erp/p2/DELIVERIES_2025-03.csv", "GoodsIssue;Delivery;ShipTo;SSCC;Qty;UoM\n" + "".join(
        f"{t:%d.%m.%Y %H:%M};{dn.replace('DN', '80')};{cu};{s};{c};CS\n" for t, dn, cu, s, c in W2.ship))
    w("erp/p2/SILO_2025-03.csv", "PostingDate;Silo;Event;GRDoc;Qty;UoM\n" + "".join(
        f"{t:%d.%m.%Y %H:%M};{silo.replace('SILO-OIL-1', 'T-OEL-2')};{kind.upper()};{r};{dec(q / 0.92) if q else ''};L\n"
        for t, plant, silo, kind, r, q in W2.silo))
    w("erp/p2/uom_conversions.csv", "material,uom,base_uom,factor\n" + "".join(
        f"{m},{u},{'KG' if u not in ('EA',) else 'EA'},{f}\n" for m, (u, f) in conv.items()) +
      "FG-CRISP-PAP40,CS,EA,32\nFG-CRISP-CHO40,CS,EA,32\nFG-STICK-PAP40,CS,EA,32\nFG-CRISP-PAP40,EA,KG,0.04\n"
      "FG-CRISP-CHO40,EA,KG,0.04\nFG-STICK-PAP40,EA,KG,0.04\n")


# ---------------------------------------------------------------- s8 bulk (three years, two plants)
BULK_TRUTH = {"months": 36, "plants": 2, "events_approx": 5000000, "probe_lot": "R1-230614-777",
              "probe_batch_ids": [f"B1-2306{14 + i // 6:02d}-P{i:02d}" for i in range(18)],
              "probe_customer_codes": [f"C10{k}" for k in range(1, 8)],
              "probe_batches": 18, "probe_customers": 7, "trace_max_ms": 2000, "scope_max_s": 10}


def build_bulk():
    """36 monthly gzipped exports per plant, ~5M rows; the probe lot is consumed directly by exactly 18 batches whose
    pallets go to exactly 7 customers. Everything else is random filler with its own lots."""
    rng = random.Random(2023)
    base = S / "bulk"
    probe_batches = set()
    rows = 0
    for plant in ("p1", "p2"):
        for m in range(36):
            y, mo = 2022 + (m + 6) // 12, (m + 6) % 12 + 1
            d0 = date(y, mo, 1)
            dirp = base / plant / f"{y}-{mo:02d}"
            dirp.mkdir(parents=True, exist_ok=True)
            rec, con, pal, shp = [], [], [], []
            for day in range(28):
                d = d0 + timedelta(days=day)
                if d.weekday() >= 5:
                    continue
                lots = []
                for k in range(14):
                    r = f"R{plant[1]}-{d:%y%m%d}-{k + 1:03d}"
                    lots.append(r)
                    rec.append(f"{r},{d},ING-{k:02d},SUP{k % 6},{rng.randint(10000, 99999)},1000.0,KG\n")
                for bn in range(56):
                    b = f"B{plant[1]}-{d:%y%m%d}-{bn:02d}"
                    for c in range(40):
                        con.append(f"{d} {6 + bn % 12:02d}:00,{b},ING-{c % 14:02d},{rng.choice(lots)},{rng.randint(1, 90)}.0,KG\n")
                    for p in range(10):
                        s = f"{plant}{d:%y%m%d}{bn:02d}{p:02d}"
                        pal.append(f"{s},{b},60\n")
                        shp.append(f"{d + timedelta(days=2)} 10:00,DN{d:%y%m%d}{bn:02d},C1{rng.randint(11, 60):02d},{s},60\n")
            if plant == "p1" and (y, mo) == (2023, 6):
                for i in range(18):
                    b = f"B1-2306{14 + i // 6:02d}-P{i:02d}"
                    probe_batches.add(b)
                    con.append(f"2023-06-{14 + i // 6} 07:00,{b},ING-PRB,R1-230614-777,5.0,KG\n")
                    s = f"probe{i:03d}"
                    pal.append(f"{s},{b},60\n")
                    shp.append(f"2023-06-{20 + i // 6} 11:00,DNP{i:03d},C10{1 + i % 7},{s},60\n")
                rec.append("R1-230614-777,2023-06-14,ING-PRB,SUP9,PRB-0614,90.0,KG\n")
            for name, head, data in (("receipts", "receipt_lot,received,item,supplier,supplier_lot,qty,uom\n", rec),
                                     ("consumption", "posted,batch,item,source_lot,qty,uom\n", con),
                                     ("pallets", "sscc,batch,cases\n", pal),
                                     ("shipments", "shipped,delivery_note,customer,sscc,cases\n", shp)):
                with gzip.GzipFile(dirp / f"{name}.csv.gz", "wb", mtime=0) as fh:
                    fh.write((head + "".join(data)).encode())
                rows += len(data)
    print("bulk rows", rows)


if __name__ == "__main__":
    main(bulk="--bulk" in sys.argv)
