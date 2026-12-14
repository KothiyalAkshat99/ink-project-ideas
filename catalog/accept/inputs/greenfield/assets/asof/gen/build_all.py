#!/usr/bin/env python3
"""Generate every asof asset (stdlib only, deterministic). Hand-written 2026-12-14 (next50 carding pass, w3).

Small set (committed): Feb-Mar 2019 for 800 customers of a fictional São Paulo digital bank -- the data team's
extract, the bitemporal event log by known date (to 7 Apr), labels, review points, a partner acquirer's legacy files,
Beatriz's notes -- and truth/asof.json from the reference rules in gen/asofref.py.
--big also writes the year (Jul 2018 - Jun 2019, 40,000 customers, about 1.6 GB, not committed) and its weekly
points. Every customer has an own random stream, so the year's truth for the sampled customers is computed without
writing the year.
Usage: python3 -I gen/build_all.py [--big]
"""
import json, math, random, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asofref as A  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S, T, C = ROOT / "samples", ROOT / "truth", ROOT / "check_inputs"
DAY = 86400
CH_W = [("card", 60), ("pix", 35), ("boleto", 5)]


def ts(s):
    return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def put(rel, data, base=S):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(data, encoding="utf-8")


def poisson(r, lam):
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= r.random()
        if p <= L:
            return k
        k += 1


class Cust:
    def __init__(self, num, tag, nmerch):
        self.num = num
        self.id = "C%05d" % num
        self.r = r = random.Random("%s-%d" % (tag, num))
        self.rate = r.choice([0.3, 0.6, 1.0, 1.5, 2.5])
        self.fav = [("M%04d" % r.randint(1, nmerch)) for _ in range(r.randint(3, 9))]
        self.payees = ["evp:%012x" % r.getrandbits(48) for _ in range(r.randint(2, 6))]
        self.fraud_p = r.choice([0.002, 0.002, 0.004, 0.02])
        self.seq = 0
        self.nmerch = nmerch

    def day(self, d0):
        """Event versions and labels for the 24 h from d0 (UTC)."""
        r = self.r
        evs, labs = [], []
        for _ in range(poisson(r, self.rate)):
            self.seq += 1
            txn = "T%05d%05d" % (self.num, self.seq)
            et = d0 + int(r.random() ** 0.8 * DAY)
            u = r.random()
            ch = "card" if u < 0.60 else ("pix" if u < 0.95 else "boleto")
            merch = r.choice(self.fav) if (ch == "card" and r.random() < 0.7) else ("M%04d" % r.randint(1, self.nmerch))
            key = ""
            if ch == "pix":
                key = r.choice(self.payees) if r.random() < 0.8 else "evp:%012x" % r.getrandbits(48)
                merch = ""
            amt = int(math.exp(r.gauss(8.6 if ch == "card" else 9.3, 0.9)))
            st = "approved" if r.random() < 0.95 else "declined"
            v = r.random()
            if v < 0.03:
                ka = et + r.randint(DAY, 10 * DAY)
            elif v < 0.04:
                ka = et + r.randint(3600, 6 * 3600)
            else:
                ka = et + r.randint(5, 600)
            base = {"txn": txn, "ver": 1, "cust": self.id, "merch": merch, "ch": ch, "amt": amt, "key": key,
                    "et": et, "ka": ka, "st": st}
            evs.append(base)
            if st == "approved" and r.random() < 0.012:
                c2 = dict(base, ver=2, ka=max(ka, et) + r.randint(2 * DAY, 20 * DAY))
                if r.random() < 0.6:
                    c2["st"] = "reversed"
                else:
                    c2["amt"] = max(100, int(amt * r.choice([0.5, 0.8, 1.1, 1.5])))
                evs.append(c2)
            if st == "approved" and ch != "boleto" and r.random() < self.fraud_p:
                lt = "chargeback" if ch == "card" else "med"
                rt = et + (r.randint(5 * DAY, 60 * DAY) if lt == "chargeback" else r.randint(2 * DAY, 40 * DAY))
                labs.append((txn, lt, rt))
                if lt == "med" and r.random() < 0.25:
                    labs.append((txn, "med_withdrawn", rt + r.randint(3 * DAY, 15 * DAY)))
        return evs, labs


COLS = "txn_id,version,customer_id,merchant_id,channel,amount_cents,pix_key,event_time,known_at,status"


def row(e):
    return "%s,%d,%s,%s,%s,%d,%s,%s,%s,%s" % (e["txn"], e["ver"], e["cust"], e["merch"], e["ch"], e["amt"], e["key"],
                                              A.iso(e["et"]), A.iso(e["ka"]), e["st"])


def gen_customers(custs, t0, t1):
    evs, labs = [], []
    d = t0
    while d < t1:
        for c in custs:
            e, l = c.day(d)
            evs += e
            labs += l
        d += DAY
    return evs, labs


def by_cust(evs):
    m = {}
    for e in evs:
        m.setdefault(e["cust"], []).append(e)
    return m


def labels_map(labs, with_withdrawn=False):
    m = {}
    for txn, lt, rt in labs:
        if lt == "med_withdrawn" and not with_withdrawn:
            continue
        m.setdefault(txn, []).append((lt, rt))
    return m


# ------------------------------------------------------------------------------------------------------ notes
NOTE_FEATURES = """Fraud features v1 -- definitions (Beatriz Nogueira, ML platform)

Input: the data team's extract (extract/transactions_2019-02-03.csv), one row per transaction, columns
txn_id,customer_id,merchant_id,channel,amount_cents,pix_key,event_time,status (times UTC, ISO 8601 with Z).
Points file: customer_id,as_of (UTC). For each point, in the same order, one output row with a header line:
customer_id,as_of,<features...>. Only transactions of that customer with status approved and event_time strictly
before as_of count.
  n_txn_24h        transactions with event_time in [as_of - 24 h, as_of)
  sum_amount_7d    sum of amount_cents over [as_of - 7 days, as_of)
  n_merchants_30d  distinct merchant_id of card transactions over [as_of - 30 days, as_of)
All integers. A risk analyst should be able to read the output in a spreadsheet.
"""

NOTE_TRAINING = """Training sets (B. Nogueira)

A training set is cut at a snapshot time with a label maturity in days. Rows: every transaction whose status is
approved and whose event_time is between the data start and snapshot - maturity; its decision time is its own
event_time, and its features are computed at that moment exactly as for a point (customer_id, event_time).
label = 1 if the labels file (labels/labels_2019.csv: txn_id,label_type,reported_at; label types chargeback and med)
has a report for it with reported_at <= min(snapshot, event_time + maturity), else 0.
New feature from now on: prior_labels, the number of reports on the customer's own transactions with reported_at
<= as_of (for points as well).
Rows sorted by decision time, then txn_id. Columns: txn_id,customer_id,decision_time,<features>,label.

The team re-cuts training sets every day while iterating, and recomputing all features each time is slow. Please
also write a daily snapshot file per day with every customer's features as of the end of that day, and let the
training build read from the snapshots when they exist.
"""

NOTE_LEAK = """Model validation finding (B. Nogueira, forwarded from the model risk review)

Offline AUC 0.94, production AUC 0.71 in the first week. The review traced it to the training data: the extract is
taken weeks later, so it holds the final version of every transaction -- reversals and amount corrections that were
not known at decision time, and transactions that only reached the warehouse days late (partner reconciliation).

The warehouse's raw log (log/known_date=YYYY-MM-DD/part-0.csv) has every version with the time it became known:
txn_id,version,customer_id,merchant_id,channel,amount_cents,pix_key,event_time,known_at,status.
From now on, a feature at as_of may only use what was known at as_of: for each transaction, the highest version with
known_at <= as_of (none if no version was known yet); labels with reported_at <= as_of. The same holds for the
training set (status as known at the snapshot; features at decision time as known then). Old extracts have no
known_at: treat every row as known at its event_time.

And the analysts want one more feature, the way customers see their day:
  n_today_local    approved transactions on the same São Paulo calendar date as as_of, before as_of.
São Paulo was on summer time (UTC-2) from 2018-11-04 00:00 to 2019-02-17 00:00 local, UTC-3 otherwise; summer time
was abolished in 2019. On 2019-02-16 the clocks went back from 00:00 to 23:00, so that day had 25 hours.
"""

NOTE_PIX = """Pix features (B. Nogueira)

Pix transfers carry the payee's Pix key (pix_key). Points files for Pix may have a third column, pix_key, the payee
of the transfer being decided.
  n_pix_keys_7d   distinct pix_key of approved pix transactions over [as_of - 7 days, as_of)
  new_payee       only when the point has a pix_key: 1 if the customer made no approved pix transaction to that key
                  in [as_of - 90 days, as_of), else 0
"""

NOTE_YEAR = """The year (B. Nogueira)

The fraud team wants weekly features for every customer for July 2018 - June 2019 (40,000 customers, 52 Mondays at
12:00 UTC): points/weekly_2018_2019.csv against the year's raw log (year/log/known_date=.../part-0.csv, about 1.6 GB)
and year/labels/labels_year.csv. It must run on the shared analysis VM, where a job gets 512 MB. Same definitions,
same output order (the points file order).
"""

NOTE_PARTNER = """Partner acquirer files (B. Nogueira)

Card payments through our partner acquirer reach us once a day in their legacy fixed-width file
(partner/acq_YYYYMMDD.txt). The first line is 'H' + delivery time UTC (YYYYMMDDHHMMSS); everything in the file becomes
known at that delivery time. Then one 'D' line per transaction:
  col 1      'D'
  cols 2-11  txn_id (10)
  cols 12-17 customer_id (6)
  cols 18-22 merchant_id (5)
  cols 23-34 amount in cents, zero-padded (12)
  cols 35-48 local São Paulo wall time YYYYMMDDHHMMSS (14) -- no offset
  col 49     '1' if this is the second occurrence of a repeated local hour (the night clocks go back), else '0'
  col 50     'A' approved, 'D' declined
They are card transactions, version 1. Their local times must be converted with the São Paulo rules.
"""

NOTE_RESTATED = """The restated daily table (B. Nogueira)

Monitoring wants a daily table: for every customer and every São Paulo day from 2019-02-01 to 2019-03-31, the
features as of the end of that day (local midnight), but computed with everything we know now -- late arrivals and
corrections included (a "restated" view; training still uses as-known features). Columns:
customer_id,day,n_txn_24h,sum_amount_7d,n_merchants_30d,n_today_local,prior_labels,n_pix_keys_7d, sorted by
customer_id then day; prior_labels counts reports known now on transactions before the end of the day.

Every morning a new partition of the raw log arrives and today we rebuild the whole table (all customers, all days).
It has to update incrementally: keep its state, read only the new partition, recompute only the rows whose inputs
changed, and end byte-identical to a full rebuild. Print how many rows were recomputed so we can watch it.
"""

NOTE_SNAP_REMOVAL = """Snapshots -- decision (B. Nogueira, platform review)

The daily snapshot files take 61 GB on the shared volume and twice in March a model was trained on snapshots that
were stale after a backfill. The restated table and the as-known engine are fast enough now. Snapshots go: no more
snapshot writing, training never reads them; if an old snapshots folder is found, say it is ignored.
"""

NOTE_LINEAGE = """Lineage (B. Nogueira, for the model risk review)

For any feature value we must be able to show which rows produced it: for a customer, an as_of and a feature, list
the source rows as txn_id@version (for prior_labels: txn_id@label_type). Same rules as the value itself.
"""

NOTE_MED2 = """MED 2.0 (B. Nogueira)

From this quarter MED reports can be withdrawn after the bank's review: labels/labels_2019_v2.csv adds rows with
label_type med_withdrawn and the time of withdrawal. Label policy v2: a MED report withdrawn at or before the label
cut-off does not count, and the maturity is 28 days. Policy v1 (the current one: every chargeback or med report
counts, withdrawals unknown) must stay exactly reproducible, because the production model was trained with it.
"""


# -------------------------------------------------------------------------------------------------------- main
def main(big):
    truth = {}
    t0, t1 = ts("2019-02-01T02:00:00Z"), ts("2019-04-08T03:00:00Z")   # local 2019-02-01 00:00 (-02) .. 04-08 00:00
    custs = [Cust(n, "small", 600) for n in range(1, 801)]
    evs, labs = gen_customers(custs, t0, t1)
    log_end = ts("2019-04-08T00:00:00Z")
    evs = [e for e in evs if e["ka"] < log_end]
    # raw log partitions
    parts = {}
    for e in evs:
        parts.setdefault(A.iso(e["ka"])[:10], []).append(e)
    for day, es in sorted(parts.items()):
        es.sort(key=lambda e: (e["ka"], e["txn"], e["ver"]))
        put(f"log/known_date={day}/part-0.csv", COLS + "\n" + "\n".join(row(e) for e in es) + "\n")
    # extract (as the warehouse stood at 2019-04-02 12:00 UTC: final version among the known ones), Feb-Mar events
    xt = ts("2019-04-02T12:00:00Z")
    data_end = ts("2019-04-01T03:00:00Z")
    known = [e for e in evs if e["ka"] <= xt and e["et"] < data_end]
    fin = {}
    for e in known:
        if e["txn"] not in fin or e["ver"] > fin[e["txn"]]["ver"]:
            fin[e["txn"]] = e
    ext = sorted(fin.values(), key=lambda e: (e["et"], e["txn"]))
    put("extract/transactions_2019-02-03.csv", "txn_id,customer_id,merchant_id,channel,amount_cents,pix_key,event_time,status\n" +
        "\n".join("%s,%s,%s,%s,%d,%s,%s,%s" % (e["txn"], e["cust"], e["merch"], e["ch"], e["amt"], e["key"], A.iso(e["et"]), e["st"])
                  for e in ext) + "\n")
    lab_known = [l for l in labs if l[2] < log_end]
    put("labels/labels_2019.csv", "txn_id,label_type,reported_at\n" + "\n".join(
        "%s,%s,%s" % (a, b, A.iso(c)) for a, b, c in sorted(lab_known, key=lambda x: (x[2], x[0])) if b != "med_withdrawn") + "\n")
    put("labels/labels_2019_v2.csv", "txn_id,label_type,reported_at\n" + "\n".join(
        "%s,%s,%s" % (a, b, A.iso(c)) for a, b, c in sorted(lab_known, key=lambda x: (x[2], x[0]))) + "\n")
    LM = labels_map([l for l in lab_known if l[1] != "med_withdrawn"])
    WD = {a: c for a, b, c in lab_known if b == "med_withdrawn"}
    ext_evs = [dict(e, ver=1, ka=e["et"]) for e in ext]
    BX, BB = by_cust(ext_evs), by_cust(evs)
    r = random.Random(7)

    # s1 points (March, extract)
    pts1 = sorted(((c.id, ts("2019-03-01T03:00:00Z") + r.randint(0, 30 * DAY)) for c in r.sample(custs, 200)),
                  key=lambda p: (p[1], p[0]))
    put("points/review_queue_march.csv", "customer_id,as_of\n" + "\n".join(f"{c},{A.iso(t)}" for c, t in pts1) + "\n")
    truth["s1_points"] = [{"customer_id": c, "as_of": A.iso(t), **{k: v for k, v in A.features(BX.get(c, []), LM, t, "extract").items()
                                                                  if k in ("n_txn_24h", "sum_amount_7d", "n_merchants_30d")}} for c, t in pts1]

    # s2 training on the extract
    snap, mat, start = ts("2019-04-01T03:00:00Z"), 21, t0
    tr = A.training(ext_evs, LM, snap, mat, start, "extract")
    truth["s2_training"] = {"snapshot": A.iso(snap), "maturity_days": mat, "start": A.iso(start), "rows": len(tr),
                            "positives": sum(x[4] for x in tr),
                            "sample": [{"txn_id": x[0], "customer_id": x[1], "decision_time": A.iso(x[2]), **x[3], "label": x[4]}
                                       for x in tr[::max(1, len(tr) // 12)][:12]]}

    # s3 points: around the DST end + ones where the extract leaks
    cand = []
    for c in custs:
        for e in BB.get(c.id, []):
            if e["ver"] == 2 or e["ka"] - e["et"] > DAY:
                cand.append((c.id, e["et"] + r.randint(60, 3 * DAY)))
    r.shuffle(cand)
    leak = []
    for c, t in cand:
        if t >= data_end:
            continue
        fb = A.features(BB[c], LM, t, "bitemporal")
        fx = A.features(BX.get(c, []), LM, t, "extract")
        if any(fb[k] != fx[k] for k in ("n_txn_24h", "sum_amount_7d", "n_merchants_30d")):
            leak.append((c, t))
        if len(leak) >= 80:
            break
    dst = []
    act = [c.id for c in custs if any(ts("2019-02-16T01:00:00Z") <= e["et"] < ts("2019-02-17T02:00:00Z") for e in BB.get(c.id, []))]
    for c in act[:60]:
        dst.append((c, ts("2019-02-17T02:00:00Z") + r.randint(1, 3 * 3600 - 1)))
    # just after local midnight on summer-time days: a fixed UTC-3 day would still be "yesterday"
    for c in r.sample(custs, 60):
        dd = r.randint(1, 15)
        dst.append((c.id, ts("2019-02-%02dT02:00:00Z" % dd) + r.randint(60, 3599)))
    rest = [(c.id, ts("2019-02-05T03:00:00Z") + r.randint(0, 50 * DAY)) for c in r.sample(custs, 40)]
    pts3 = sorted(set(leak + dst + rest), key=lambda p: (p[1], p[0]))
    put("points/review_queue_feb_mar.csv", "customer_id,as_of\n" + "\n".join(f"{c},{A.iso(t)}" for c, t in pts3) + "\n")
    F3 = ("n_txn_24h", "sum_amount_7d", "n_merchants_30d", "n_today_local", "prior_labels")
    truth["s3_points"] = [{"customer_id": c, "as_of": A.iso(t), **{k: v for k, v in A.features(BB[c], LM, t, "bitemporal").items() if k in F3}}
                          for c, t in pts3]
    truth["s3_leak_points"] = len(leak)
    truth["s3_dst_points"] = len(dst)
    # how a fixed UTC-3 day would differ (evidence for the DST trap)
    def naive_today(c, t):
        ld = lambda x: datetime.fromtimestamp(x - 10800, timezone.utc).strftime("%Y-%m-%d")
        vis = [e for e in A.visible(BB[c], t, "bitemporal") if e["et"] < t and e["st"] == "approved"]
        return sum(1 for e in vis if ld(e["et"]) == ld(t))
    truth["s3_dst_naive_differs"] = sum(1 for c, t in dst if naive_today(c, t) != A.features(BB[c], LM, t, "bitemporal")["n_today_local"])
    tr3 = A.training(evs, LM, snap, mat, start, "bitemporal")
    truth["s3_training"] = {"rows": len(tr3), "positives": sum(x[4] for x in tr3),
                            "sample": [{"txn_id": x[0], "customer_id": x[1], "decision_time": A.iso(x[2]), **x[3], "label": x[4]}
                                       for x in tr3[::max(1, len(tr3) // 12)][:12]]}

    # s4 pix points
    pts4 = []
    for c in r.sample(custs, 150):
        t = ts("2019-03-05T03:00:00Z") + r.randint(0, 25 * DAY)
        k = r.choice(c.payees) if r.random() < 0.6 else "evp:%012x" % r.getrandbits(48)
        pts4.append((c.id, t, k))
    pts4.sort(key=lambda p: (p[1], p[0]))
    put("points/pix_payments_march.csv", "customer_id,as_of,pix_key\n" + "\n".join(f"{c},{A.iso(t)},{k}" for c, t, k in pts4) + "\n")
    truth["s4_points"] = [{"customer_id": c, "as_of": A.iso(t), "pix_key": k,
                           **{x: v for x, v in A.features(BB[c], LM, t, "bitemporal", pix_key=k).items() if x in ("n_pix_keys_7d", "new_payee")}}
                          for c, t, k in pts4]

    # s6 partner acquirer files: events around the repeated hour, delivered next morning
    pr = random.Random(66)
    partner_evs = []
    files = {}
    for day, deliver in (("20190216", "20190217090000"), ("20190217", "20190218090000")):
        lines = ["H" + deliver]
        for i in range(120):
            c = pr.choice(custs)
            if day == "20190216":
                h = pr.choice([20, 21, 22, 23, 23, 23])
            else:
                h = pr.choice([0, 0, 1, 8, 12, 18])
            mi, se = pr.randint(0, 59), pr.randint(0, 59)
            dup = 1 if (day == "20190216" and h == 23 and pr.random() < 0.5) else 0
            txn = "P%09d" % (len(partner_evs) + 1)
            merch = "M%04d" % pr.randint(1, 600)
            amt = pr.randint(500, 90000)
            st = "A" if pr.random() < 0.95 else "D"
            y, mo, d = int(day[:4]), int(day[4:6]), int(day[6:])
            et = A.local_to_utc(y, mo, d, h, mi, se, dup)
            ka = ts(deliver[:4] + "-" + deliver[4:6] + "-" + deliver[6:8] + "T" + deliver[8:10] + ":" + deliver[10:12] + ":" + deliver[12:14] + "Z")
            partner_evs.append({"txn": txn, "ver": 1, "cust": c.id, "merch": merch, "ch": "card", "amt": amt, "key": "",
                                "et": et, "ka": ka, "st": "approved" if st == "A" else "declined"})
            lines.append("D%-10s%-6s%-5s%012d%04d%02d%02d%02d%02d%02d%d%s" % (txn, c.id, merch, amt, y, mo, d, h, mi, se, dup, st))
        files[day] = lines
        put(f"partner/acq_{day}.txt", "\n".join(lines) + "\n")
    BP = by_cust(evs + partner_evs)
    pts6 = []
    for e in partner_evs[:240:3]:
        pts6.append((e["cust"], max(e["ka"], e["et"]) + pr.randint(60, 6 * 3600)))
    for e in [p for p in partner_evs if p["et"] >= ts("2019-02-17T00:00:00Z") and p["et"] < ts("2019-02-17T04:00:00Z")][:40]:
        pts6.append((e["cust"], ts("2019-02-18T09:30:00Z") - DAY + 3 * 3600))
    pts6 = sorted(set(pts6), key=lambda p: (p[1], p[0]))
    put("points/partner_review.csv", "customer_id,as_of\n" + "\n".join(f"{c},{A.iso(t)}" for c, t in pts6) + "\n")
    truth["s6_points"] = [{"customer_id": c, "as_of": A.iso(t), **{k: v for k, v in A.features(BP[c], LM, t, "bitemporal").items() if k in F3}}
                          for c, t in pts6]
    truth["s6_partner_utc_sample"] = [{"txn_id": e["txn"], "event_time": A.iso(e["et"])} for e in partner_evs if e["et"] < ts("2019-02-17T03:00:00Z")][:12]

    # s7 restated table, incremental from K0 to K1
    K0, K1 = ts("2019-04-01T00:00:00Z"), ts("2019-04-08T00:00:00Z")
    days = []
    d = ts("2019-02-01T02:00:00Z")
    while True:
        ld = A.local_date(d)
        nxt = d + DAY
        nxt -= A.sp_offset(nxt) - A.sp_offset(d)  # local midnight to local midnight across the DST change
        days.append((ld, nxt))
        d = nxt
        if ld == "2019-03-31":
            break
    FT = ("n_txn_24h", "sum_amount_7d", "n_merchants_30d", "n_today_local", "prior_labels", "n_pix_keys_7d")
    LMall = LM
    LM0 = labels_map([l for l in lab_known if l[1] != "med_withdrawn" and l[2] <= K0])

    def restated(cid, K, lm):
        return [(ld, A.features(BB.get(cid, []), lm, tend, "bitemporal", cutoff=K)) for ld, tend in days]
    affected = changed = 0
    sample_rows = []
    for c in custs:
        new_v = [e for e in BB.get(c.id, []) if K0 < e["ka"] <= K1]
        new_l = [(txn, rt) for txn, lt, rt in lab_known if lt != "med_withdrawn" and K0 < rt <= K1 and txn.startswith("T%05d" % c.num)]
        r0 = restated(c.id, K0, LM0) if (new_v or new_l) else None
        r1 = restated(c.id, K1, LMall) if (new_v or new_l) else None
        etx = {e["txn"]: e["et"] for e in BB.get(c.id, [])}
        for i, (ld, tend) in enumerate(days):
            aff = any(tend - 30 * DAY <= e["et"] < tend for e in new_v) or any(etx.get(txn, 10 ** 12) < tend for txn, _ in new_l)
            affected += aff
            if r0 is not None and r0[i][1] != r1[i][1]:
                changed += 1
        if c.num % 97 == 0:
            rr = r1 if r1 is not None else restated(c.id, K1, LMall)
            for ld, f in rr:
                sample_rows.append({"customer_id": c.id, "day": ld, **{k: f[k] for k in FT}})
    cust_aff = sum(1 for c in custs if any(K0 < e["ka"] <= K1 for e in BB.get(c.id, [])) or
                   any(K0 < rt <= K1 and txn.startswith("T%05d" % c.num) for txn, lt, rt in lab_known if lt != "med_withdrawn"))
    truth["s7_restated"] = {"customers_touched": cust_aff, "per_customer_recompute_rows": cust_aff * len(days),"K0": A.iso(K0), "K1": A.iso(K1), "rows": len(custs) * len(days), "days": len(days),
                            "affected_rows": affected, "changed_rows": changed, "sample": sample_rows,
                            "new_partitions": sorted(p for p in parts if p >= "2019-04-01")}

    # s9 lineage
    lin = []
    for c, t in pts3[5::23][:8]:
        f = A.features(BB[c], LM, t, "bitemporal", lineage=True)
        for feat in ("sum_amount_7d", "n_merchants_30d", "n_today_local"):
            if f["_lineage"][feat] and len(lin) < 9 and (feat != "n_merchants_30d" or f["n_merchants_30d"] >= 2):
                lin.append({"customer_id": c, "as_of": A.iso(t), "feature": feat, "value": f[feat], "rows": f["_lineage"][feat]})
    truth["s9_lineage"] = lin

    # s10 policy v2
    tr10 = A.training(evs, LM, snap, 28, start, "bitemporal", policy="v2", withdrawn=WD)
    truth["s10_v2"] = {"maturity_days": 28, "rows": len(tr10), "positives": sum(x[4] for x in tr10),
                       "withdrawn_in_window": sum(1 for x in tr10 if x[0] in WD),
                       "sample": [{"txn_id": x[0], "label": x[4]} for x in tr10 if x[0] in LM][:15]}

    # notes
    for n, t in (("features_v1.txt", NOTE_FEATURES), ("training_sets.txt", NOTE_TRAINING), ("validation_finding.txt", NOTE_LEAK),
                 ("pix_features.txt", NOTE_PIX), ("the_year.txt", NOTE_YEAR), ("partner_files.txt", NOTE_PARTNER),
                 ("restated_table.txt", NOTE_RESTATED), ("snapshots_decision.txt", NOTE_SNAP_REMOVAL),
                 ("lineage.txt", NOTE_LINEAGE), ("med2.txt", NOTE_MED2)):
        put("notes/" + n, t)
    # hostile (never staged): a partition with a broken line, a far-future known_at, a duplicate version
    put("bad_log/known_date=2019-02-01/part-0.csv", COLS + "\n"
        "T9999900001,1,C99999,M0001,card,1000,,2019-02-01T10:00:00Z,2019-02-01T10:00:05Z,approved\n"
        "T9999900002,1,C99999,M0001,card,abc,,2019-02-01T11:00:00Z,2019-02-01T11:00:05Z,approved\n"
        "T9999900003,1,C99999,M0001,card,1000,,2019-02-01T12:00:00Z\n"
        "T9999900001,1,C99999,M0002,card,2000,,2019-02-01T10:00:00Z,2019-02-01T10:00:09Z,approved\n", base=C)
    put("bad_points.csv", "customer_id,as_of\nC99999,2019-02-01T13:00:00Z\nC99999,not-a-time\n", base=C)

    # the year
    y0, y1 = ts("2018-07-01T03:00:00Z"), ts("2019-07-01T03:00:00Z")
    mondays = []
    m = ts("2018-07-02T12:00:00Z")
    while m < y1:
        mondays.append(m)
        m += 7 * DAY
    sample_ids = list(range(1, 40001, 1601))[:25]
    sc = [Cust(n, "year", 5000) for n in sample_ids]
    sevs, slabs = gen_customers(sc, y0, y1)
    sevs = [e for e in sevs if e["ka"] < y1 + 10 * DAY]
    SL = labels_map([l for l in slabs if l[2] < y1 + 10 * DAY])
    SB = by_cust(sevs)
    yr = []
    for c in sc:
        for mi, t in enumerate(mondays):
            f = A.features(SB.get(c.id, []), SL, t, "bitemporal")
            yr.append({"customer_id": c.id, "as_of": A.iso(t), "row": mi * 40000 + c.num - 1, **{k: f[k] for k in FT}})
    truth["s5_year"] = {"customers": 40000, "mondays": len(mondays), "points": 40000 * len(mondays),
                        "point_index_rule": "points file order: Monday, then customer number", "sample": yr}
    if big:
        write_year(y0, y1, mondays)

    T.mkdir(parents=True, exist_ok=True)
    (T / "asof.json").write_text(json.dumps(truth, indent=1) + "\n")
    print("events", len(evs), "extract", len(ext), "labels", len(lab_known), "s1", len(pts1), "s3", len(pts3),
          "leak", len(leak), "dst", len(dst), "naive_dst_differs", truth["s3_dst_naive_differs"], "train2", len(tr),
          "train3", len(tr3), "s6", len(pts6), "affected", affected, "changed", changed, "lineage", len(lin))


def write_year(y0, y1, mondays):
    custs = [Cust(n, "year", 5000) for n in range(1, 40001)]
    base = S / "year" / "log"
    pending = {}
    labs_out = []
    d = y0
    end = y1 + 10 * DAY
    while d < end:
        if d < y1:
            for c in custs:
                e, l = c.day(d)
                for x in e:
                    if x["ka"] < end:
                        pending.setdefault(A.iso(x["ka"])[:10], []).append(x)
                labs_out += [q for q in l if q[2] < end and q[1] != "med_withdrawn"]
        day = A.iso(d)[:10]
        es = pending.pop(day, [])
        if es:
            es.sort(key=lambda e: (e["ka"], e["txn"], e["ver"]))
            p = base / f"known_date={day}"
            p.mkdir(parents=True, exist_ok=True)
            with open(p / "part-0.csv", "w") as f:
                f.write(COLS + "\n")
                f.writelines(row(e) + "\n" for e in es)
        d += DAY
    put("year/labels/labels_year.csv", "txn_id,label_type,reported_at\n" + "\n".join(
        "%s,%s,%s" % (a, b, A.iso(c)) for a, b, c in sorted(labs_out, key=lambda x: (x[2], x[0]))) + "\n")
    with open(S / "points" / "weekly_2018_2019.csv", "w") as f:
        f.write("customer_id,as_of\n")
        for t in mondays:
            it = A.iso(t)
            f.writelines("C%05d,%s\n" % (n, it) for n in range(1, 40001))


if __name__ == "__main__":
    main("--big" in sys.argv)
