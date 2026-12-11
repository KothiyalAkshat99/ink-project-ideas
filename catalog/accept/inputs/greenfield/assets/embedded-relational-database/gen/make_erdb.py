#!/usr/bin/env python3
"""embedded-relational-database asset generator (own work, stdlib only, deterministic).

Usage: python3 -I gen/make_erdb.py [ASSET_DIR]              # samples/ + truth/ (committed set)
       python3 -I gen/make_erdb.py [ASSET_DIR] --big        # samples/data/big/ (staging only, ~150 MB, not committed)
Truth answers are computed by running the same SQL on Python's bundled SQLite (an independent engine) over the same
CSV data, and written as CSV (header row, LF, NULL as empty cell).
"""
import csv
import io
import json
import random
import sqlite3
import sys
from pathlib import Path

CITIES = ["Lund", "Malmö", "Ystad", "Kalmar", "Växjö", "Visby"]
FIRST = ["Hedda", "Arvid", "Signe", "Nils", "Ebba", "Tore", "Maja", "Leif", "Ylva", "Sixten", "Greta", "Bror"]
LAST = ["Lund", "Berg", "Holm", "Ek", "Strand", "Dahl", "Sjö", "Falk", "Nyberg", "Ask"]


def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(["" if v is None else v for v in r])
    path.write_bytes(buf.getvalue().encode("utf-8"))


def load(con, table, path, types):
    rows = list(csv.reader(open(path, encoding="utf-8")))
    hdr = rows[0]
    con.execute(f"CREATE TABLE {table} ({', '.join(f'{h} {t}' for h, t in zip(hdr, types))})")
    def cv(v, t):
        if v == "":
            return None
        return int(v) if t.startswith("INTEGER") else v
    con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(hdr))})",
                    [[cv(v, t) for v, t in zip(r, types)] for r in rows[1:]])


def q(con, sql, out):
    cur = con.execute(sql)
    hdr = [d[0] for d in cur.description]
    wcsv(out, hdr, cur.fetchall())


def s1(S, T, J):
    rng = random.Random(101)
    cust = [(i, f"{FIRST[i % 12]} {LAST[(i * 7) % 10]}", CITIES[i % 6]) for i in range(1, 9)]
    orders = []
    oid = 1000
    for c in (1, 1, 1, 2, 3, 3, 5, 5, 5, 5, 6, 7, 99, 99, 2):        # customer 4 and 8 never ordered; 99 does not exist
        amount = rng.randrange(900, 25000, 50)
        paid = None if oid % 5 == 2 else (amount if oid % 3 == 0 else rng.randrange(0, amount, 50))
        orders.append((oid, c, amount, paid))
        oid += 1
    wcsv(S / "data/s1/customers.csv", ["id", "name", "city"], cust)
    wcsv(S / "data/s1/orders.csv", ["id", "customer_id", "amount_cents", "paid_cents"], orders)
    con = sqlite3.connect(":memory:")
    load(con, "customers", S / "data/s1/customers.csv", ["INTEGER PRIMARY KEY", "TEXT", "TEXT"])
    load(con, "orders", S / "data/s1/orders.csv", ["INTEGER PRIMARY KEY", "INTEGER", "INTEGER", "INTEGER"])
    Q = {
        "unpaid_inner": "SELECT c.id, c.name, SUM(o.amount_cents - COALESCE(o.paid_cents, 0)) AS unpaid_cents "
                        "FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.id, c.name "
                        "HAVING SUM(o.amount_cents - COALESCE(o.paid_cents, 0)) > 0 ORDER BY c.id",
        "left_join_counts": "SELECT c.id, c.name, COUNT(o.id) AS orders FROM customers c LEFT JOIN orders o "
                            "ON o.customer_id = c.id GROUP BY c.id, c.name ORDER BY c.id",
        "orphan_orders": "SELECT o.id, o.customer_id FROM orders o LEFT JOIN customers c ON c.id = o.customer_id "
                         "WHERE c.id IS NULL ORDER BY o.id",
        "null_counts": "SELECT COUNT(*) AS order_rows, COUNT(paid_cents) AS paid_known, "
                       "SUM(paid_cents) AS paid_sum FROM orders",
        "customer_5": "SELECT id, amount_cents, paid_cents FROM orders WHERE customer_id = 5 ORDER BY id",
    }
    for k, sql in Q.items():
        q(con, sql, T / f"s1_{k}.csv")
    J["s1"] = {"sql": Q, "orders": len(orders), "customers": len(cust), "null_paid": sum(1 for o in orders if o[3] is None)}


def s2(S, T, J):
    # a populated table (from an older version of the app) plus the migration she wants
    rng = random.Random(202)
    rows = [(i, rng.randrange(1, 9), rng.randrange(500, 40000, 10), f"2026-0{1 + i % 9}-{1 + i % 28:02d}")
            for i in range(1, 401)]
    wcsv(S / "data/s2/orders_v1.csv", ["id", "customer_id", "amount_cents", "ordered_on"], rows)
    dup = rows[:]
    dup.append((401, 3, 1200, "2026-09-30"))
    dup.append((402, 3, 1200, "2026-09-30"))   # two orders that would violate UNIQUE(customer_id, amount, ordered_on)
    wcsv(S / "data/s2/orders_v1_dupes.csv", ["id", "customer_id", "amount_cents", "ordered_on"], dup)
    con = sqlite3.connect(":memory:")
    load(con, "orders", S / "data/s2/orders_v1.csv", ["INTEGER PRIMARY KEY", "INTEGER", "INTEGER", "TEXT"])
    con.execute("ALTER TABLE orders ADD COLUMN note TEXT")
    con.execute("ALTER TABLE orders ADD COLUMN currency TEXT NOT NULL DEFAULT 'SEK'")
    con.execute("INSERT INTO orders (id, customer_id, amount_cents, ordered_on) VALUES (401, 4, 990, '2026-10-01')")
    q(con, "SELECT id, amount_cents, note, currency FROM orders WHERE id IN (1, 2, 400, 401) ORDER BY id",
      T / "s2_after_migration.csv")
    q(con, "SELECT COUNT(*) AS n, SUM(amount_cents) AS total, COUNT(note) AS notes FROM orders",
      T / "s2_totals.csv")
    J["s2"] = {"rows": 400, "sum_before": sum(r[2] for r in rows)}


def ledger_rows(n, seed):
    rng = random.Random(seed)
    for i in range(1, n + 1):
        acct = rng.randrange(1, 2001)
        yield (i, acct, rng.randrange(-50000, 90000), f"2026-{1 + (i * 12) // (n + 1):02d}-{1 + i % 28:02d}",
               rng.choice(["card", "cash", "transfer", "refund"]))


def s3(S, T, J):
    rows = list(ledger_rows(100000, 303))
    wcsv(S / "data/s3/ledger_100k.csv", ["id", "account", "amount_cents", "booked_on", "kind"], rows)
    con = sqlite3.connect(":memory:")
    load(con, "ledger", S / "data/s3/ledger_100k.csv", ["INTEGER PRIMARY KEY", "INTEGER", "INTEGER", "TEXT", "TEXT"])
    q(con, "SELECT id, amount_cents FROM ledger WHERE account = 1234 ORDER BY id", T / "s3_account_1234.csv")
    q(con, "SELECT id FROM ledger WHERE account BETWEEN 700 AND 702 ORDER BY id", T / "s3_range_700_702.csv")
    con.execute("UPDATE ledger SET account = 1999 WHERE id = (SELECT MIN(id) FROM ledger WHERE account = 1234)")
    q(con, "SELECT id, amount_cents FROM ledger WHERE account = 1234 ORDER BY id", T / "s3_account_1234_after_update.csv")
    q(con, "SELECT COUNT(*) AS n FROM ledger WHERE account = 1999", T / "s3_account_1999_count_after_update.csv")
    q(con, "SELECT id FROM ledger WHERE account = 77 AND booked_on >= '2026-06-01' ORDER BY id", T / "s3_prefix_77_june.csv")
    first = con.execute("SELECT MIN(id) FROM ledger WHERE account = 1999").fetchone()[0]
    J["s3"] = {"rows": len(rows)}


def s4(S, T, J):
    wcsv(S / "data/s4/accounts.csv", ["id", "owner", "balance_cents"], [(1, "Till A", 500000), (2, "Till B", 300000),
                                                                       (3, "Safe", 1200000)])
    J["s4"] = {"total": 2000000, "transfer": "move 75000 from 1 to 2 in two UPDATEs inside one transaction",
               "after": {"1": 425000, "2": 375000, "3": 1200000}}


def s5(S, T, J):
    rng = random.Random(505)
    accts = [(i, f"acct-{i:04d}", rng.randrange(10000, 2000000)) for i in range(1, 1001)]
    wcsv(S / "data/s5/accounts_1000.csv", ["id", "label", "balance_cents"], accts)
    tr = []
    for k in range(1, 501):
        a, b = rng.sample(range(1, 1001), 2)
        tr.append((k, a, b, rng.randrange(100, 50000)))
    wcsv(S / "data/s5/transfers_500.csv", ["seq", "from_id", "to_id", "amount_cents"], tr)
    total = sum(a[2] for a in accts)
    bal = {a[0]: a[2] for a in accts}
    for k, a, b, m in tr:
        bal[a] -= m
        bal[b] += m
        if k == 200:
            b200 = dict(bal)
    # s9: an account whose balance changes only after transfer 200 (backup taken after 200 commits)
    probe = next(i for i in sorted(bal) if b200[i] != bal[i] and all(i not in (x[1], x[2]) for x in tr[180:200]))
    J["s9"] = {"probe_account": probe, "balance_after_200": b200[probe], "balance_after_500": bal[probe]}
    wcsv(T / "s5_balances_after_all.csv", ["id", "balance_cents"], sorted(bal.items()))
    J["s5"] = {"total": total, "transfers": 500}


def s6(S, T, J):
    rng = random.Random(606)
    rows = []
    for i in range(1, 61):
        acct = ["A-10", "A-10", "B-20", "C-30", "D-40"][i % 5]
        amt = None if i % 11 == 0 else rng.randrange(-3000, 9000)
        cat = None if i % 13 == 0 else ["food", "rent", "fuel", "misc"][i % 4]
        rows.append((i, acct, cat, amt))
    rows.append((61, "E-50", "misc", None))      # a group whose only amount is NULL
    wcsv(S / "data/s6/ledger_small.csv", ["id", "account", "category", "amount_cents"], rows)
    con = sqlite3.connect(":memory:")
    load(con, "ledger", S / "data/s6/ledger_small.csv", ["INTEGER PRIMARY KEY", "TEXT", "TEXT", "INTEGER"])
    q(con, "SELECT account, COUNT(*) AS n_rows, COUNT(amount_cents) AS n_amounts, SUM(amount_cents) AS total, "
           "MIN(amount_cents) AS lo, MAX(amount_cents) AS hi FROM ledger GROUP BY account ORDER BY account",
      T / "s6_by_account.csv")
    q(con, "SELECT category, COUNT(*) AS n, SUM(amount_cents) AS total FROM ledger GROUP BY category ORDER BY category",
      T / "s6_by_category.csv")
    q(con, "SELECT account, SUM(amount_cents) AS total FROM ledger GROUP BY account HAVING SUM(amount_cents) > 20000 "
           "ORDER BY account", T / "s6_having.csv")
    big = list(ledger_rows(120000, 616))
    wcsv(S / "data/s6/ledger_120k.csv", ["id", "account", "amount_cents", "booked_on", "kind"], big)
    con2 = sqlite3.connect(":memory:")
    load(con2, "ledger", S / "data/s6/ledger_120k.csv", ["INTEGER PRIMARY KEY", "INTEGER", "INTEGER", "TEXT", "TEXT"])
    q(con2, "SELECT kind, COUNT(*) AS n, SUM(amount_cents) AS total FROM ledger GROUP BY kind ORDER BY kind",
      T / "s6_120k_by_kind.csv")
    q(con2, "SELECT substr(booked_on, 1, 7) AS month, COUNT(*) AS n, SUM(amount_cents) AS total FROM ledger "
            "GROUP BY month ORDER BY month", T / "s6_120k_by_month.csv")


def s7(S, T, J):
    rng = random.Random(707)
    def till_event(i, n):
        # 2026-12-11 realism: a till log line instead of "xxxx"; built from the row id only (no extra rng draw),
        # cut to the drawn length n so every payload length (and the s7 byte totals) stays as before
        kind = ("sale", "sale", "sale", "refund", "void", "z-report", "sync")[i % 7]
        s = (f"{kind};shop={i % 11 + 1:02d};till={i % 3 + 1};sku=B-{(i * 37) % 64 + 1:03d};qty={(i * 13) % 4 + 1};"
             f"cents={((i * 7919) % 900 + 120) * 5};rcpt={i:06d}")
        return s[:n]
    rows = [(i, f"dev-{rng.randrange(1, 300):03d}", till_event(i, rng.randrange(8, 48))) for i in range(1, 60001)]
    wcsv(S / "data/s7/events_60k.csv", ["id", "device", "payload"], rows)
    keep = [r for r in rows if r[0] % 10 == 0]
    wcsv(T / "s7_kept_ids_sample.csv", ["id", "device"], [(r[0], r[1]) for r in keep[:50]])
    J["s7"] = {"rows": len(rows), "kept_after_delete": len(keep), "delete_rule": "id % 10 != 0",
               "payload_bytes_total": sum(len(r[2]) for r in rows),
               "payload_bytes_kept": sum(len(r[2]) for r in keep)}
    (T / "s7_counts.json").write_text(json.dumps(J["s7"], indent=1) + "\n")


def s8(S, T, J):
    wcsv(S / "data/s8/stock.csv", ["sku", "name", "qty"], [("B-001", "rye loaf", 40), ("B-002", "cardamom bun", 120),
                                                         ("B-003", "seed roll", 75)])


def s9(S, T, J):
    pass   # reuses s5 accounts + transfers


def s10(S, T, J):
    rng = random.Random(1010)
    cust = [(i, f"{FIRST[i % 12]} {LAST[(i * 3) % 10]}", CITIES[i % 6]) for i in range(1, 5001)]
    orders = [(i, rng.randrange(1, 5001) if i % 50 else rng.randrange(1, 40), rng.randrange(500, 90000))
              for i in range(1, 120001)]
    wcsv(S / "data/s10/customers_5k.csv", ["id", "name", "city"], cust)
    wcsv(S / "data/s10/orders_120k.csv", ["id", "customer_id", "amount_cents"], orders)
    con = sqlite3.connect(":memory:")
    load(con, "customers", S / "data/s10/customers_5k.csv", ["INTEGER PRIMARY KEY", "TEXT", "TEXT"])
    load(con, "orders", S / "data/s10/orders_120k.csv", ["INTEGER PRIMARY KEY", "INTEGER", "INTEGER"])
    q(con, "SELECT c.city, COUNT(*) AS n, SUM(o.amount_cents) AS total FROM orders o JOIN customers c "
           "ON c.id = o.customer_id GROUP BY c.city ORDER BY c.city", T / "s10_city_totals.csv")
    q(con, "SELECT COUNT(*) AS n FROM orders o JOIN customers c ON c.id = o.customer_id WHERE c.city = 'Visby'",
      T / "s10_visby_count.csv")
    n_visby_c = con.execute("SELECT COUNT(*) FROM customers WHERE city = 'Visby'").fetchone()[0]
    J["s10"] = {"customers_visby": n_visby_c,
                "join_rows": con.execute("SELECT COUNT(*) FROM orders o JOIN customers c ON c.id = o.customer_id").fetchone()[0]}


def big(S):
    wcsv(S / "data/big/ledger_3m.csv", ["id", "account", "amount_cents", "booked_on", "kind"], ledger_rows(3000000, 909))


def main():
    a = sys.argv[1:]
    asset = Path(a[0]) if a and not a[0].startswith("--") else Path(__file__).resolve().parent.parent
    S, T = asset / "samples", asset / "truth"
    if "--big" in a:
        big(S)
        return
    T.mkdir(parents=True, exist_ok=True)
    J = {}
    for f in (s1, s2, s3, s4, s5, s6, s7, s8, s9, s10):
        f(S, T, J)
    (T / "facts.json").write_text(json.dumps(J, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
