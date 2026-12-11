# embedded-relational-database — asset set

Persona: Oskar Lindqvist, backend developer of an offline bakery till app, building `ledgerdb`. Folder:
`samples/data/` (placed as the project's `data/`, gitignored), one subfolder per session's question.

Model: `gen/make_erdb.py` (stdlib, seeded). Tables are written as CSV (header row, LF, NULL = empty cell). Every
expected query answer is computed by running the same SQL on Python's bundled SQLite (an independent engine) over the
same CSV, then written as CSV in `truth/`. Invariants (totals, counts, probe balances) are in `truth/facts.json`.

| File | Purpose (session / check) | Source | Licence | Size | How made |
|---|---|---|---|---|---|
| `samples/data/s1/customers.csv`, `orders.csv` | s1 joins: customers 4/8 without orders, customer 99 missing, 3 NULL paid | generated | own work | 0.5 KB | `make_erdb.py` s1, seed 101 |
| `samples/data/s2/orders_v1.csv`, `orders_v1_dupes.csv` | s2 ALTER/default/NOT NULL, UNIQUE violated by two orders | generated | own work | 18 KB | s2, seed 202 |
| `samples/data/s3/ledger_100k.csv` | s3 indexes, updates of indexed keys, ranges with duplicates, composite prefix | generated | own work | 3.4 MB | s3, seed 303 |
| `samples/data/s4/accounts.csv` | s4 snapshot reader during a paused transfer | generated | own work | 0.1 KB | s4 |
| `samples/data/s5/accounts_1000.csv`, `transfers_500.csv` | s5 crash/recovery invariants; s9 backup during writes | generated | own work | 30 KB | s5, seed 505 |
| `samples/data/s6/ledger_small.csv` | s6 GROUP BY with NULL amounts/categories, HAVING | generated | own work | 1 KB | s6, seed 606 |
| `samples/data/s6/ledger_120k.csv` | s6 aggregates at size | generated | own work | 4.1 MB | s6, seed 616 |
| `samples/data/s7/events_60k.csv` | s7 delete 90 % + compaction | generated | own work | 2.5 MB | s7, seed 707 |
| `samples/data/s8/stock.csv` | s8 savepoints | generated | own work | 0.1 KB | s8 |
| `samples/data/s10/customers_5k.csv`, `orders_120k.csv` | s10 EXPLAIN ANALYZE estimated vs actual rows | generated | own work | 2.1 MB | s10, seed 1010 |
| `samples/data/big/ledger_3m.csv` | s3/s6 timing on 3 M rows (NOT committed) | generated on the machine | own work | ≈ 105 MB | `--big`, seed 909 |
| `truth/s1_*.csv` … `truth/s10_*.csv` | SQLite's answers to the session queries | generated | own work | 90 KB | with the samples |
| `truth/facts.json`, `truth/s7_counts.json` | SQL text, totals, invariants, s9 probe account | generated | own work | 4 KB | with the samples |
| `gen/make_erdb.py` | the generator | own script | own work | 12 KB | — |

Regenerate from this folder: `python3 -I gen/make_erdb.py .` (≈ 4 s, samples + truth) and `python3 -I gen/make_erdb.py . --big` (≈ 20 s, the 3 M-row ledger). `MANIFEST.json` lists every file with
sha256, size, committed flag and make command.
Gaps: no real shop data; values are uniform random within plausible ranges.

**Realism pass 2026-12-11:** `s7/events_60k.csv` payloads are till log lines (`sale;shop=02;till=2;sku=B-038;qty=2;cents=…`) instead of runs of `x`; each payload is cut to the same drawn length as before, so the byte totals and every truth value are unchanged.
