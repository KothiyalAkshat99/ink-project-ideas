# settletrace assets (card ranked-settlement-duration-waterfall) — Ifeoma's treasury drop folders

Everything is generated (own work, CC0) by one seeded payment model (`gen/build_all.py`, file writers in
`gen/payfiles.py`): payments are approved in the ERP, picked up by the next payment run (09:30, 13:30, 16:00 London,
weekdays), accepted by the bank, optionally held for sanctions screening, debited and credited per route (Faster
Payments seconds; SEPA Instant seconds; SEPA credit transfer next business morning; SWIFT gpi via two correspondents
with optional deducted charges). Files are written in the formats Ifeoma receives: Microsoft Dynamics 365 Finance
vendor payment export (UTF-8 with BOM, CRLF, `dd/mm/yyyy HH:MM:SS` London local time without offset), ISO 20022
pain.001.001.09, pain.002.001.10, camt.054.001.08, camt.053.001.08 (bank local time with offset), and a SWIFT gpi tracker
CSV export (UTC, `Z`). The insurer (Fenwright General Insurance), suppliers, banks and BICs (XINS…, XBRW…, XLRK…,
XCHS…, XRBC…, XCIT…, XBNS…) are fictional; IBANs carry valid ISO 13616 check digits on fictional bank codes.

Regenerate (from this folder): `python3 -I gen/build_all.py` (s1–s8, s10, about 1 s) and
`python3 -I gen/build_all.py --big` (adds `samples/trail/s9`, 60 000 payments, about 25 s, 112 MB, not committed).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/trail/s1/` (36 files) | 16 March, 41 payments; probe SUP-20419 (USD gpi) | s1, s2, regression | generated, seed 316 | CC0 | 0.19 MB | build_all |
| `samples/notes/phases.txt` | her five-phase definition | s2 | hand-written in build_all | CC0 | 1 KB | build_all |
| `samples/trail/s3/` | 18 March; three screening holds (PDNG → ACSP / RJCT) | s3 | seed 318 | CC0 | 0.18 MB | build_all |
| `samples/trail/s4/` | 27–31 March across the BST change | s4 | seed 327 | CC0 | 0.24 MB | build_all |
| `samples/trail/s5/` (+ `camt053_GB01_USD_202604.xml`, `ledger_AP_open_2026-04.csv`) | instalments, charges, ledger | s5 | seed 404 | CC0 | 0.31 MB | build_all |
| `samples/trail/s6/` (571 files) | May, 600 payments on four routes | s6, s10 | seed 505 | CC0 | 2.8 MB | build_all |
| `samples/trail/s7/` | 26–30 June; `camt054_IE01_EUR_20260630_080500.xml` truncated mid-entry | s7 | seed 630 | CC0 | 0.30 MB | build_all |
| `samples/trail/s8/` (+ `policy.yaml`) | 14–15 July; 4 late ERP approvals, 3 date-only bookings | s8 | seed 707 | CC0 | 0.23 MB | build_all |
| `samples/trail/s9/` (1 034 files) | August, 60 000 payments, 760 cancelled in the ERP only | s9 | seed 808 | CC0 | 112 MB, **not committed** | build_all --big |
| `samples/notes/bridge_questions.txt` | the treasury manager's questions | s10 | hand-written in build_all | CC0 | 1 KB | build_all |
| `truth/settletrace.json` | probe events; all s1 waterfalls; holds; clock-change waterfalls; instalments, charges, net received; route medians and deciding phases; open items at the cut-off; policy changes; input hashes | s1–s10 | generator | — | 20 KB | build_all |
| `truth/s9_cohorts.json` | August cohorts by ISO week of approval (released, cancelled, median total) | s9 | generator | — | 1 KB | build_all --big |

Totals: committed ≈ 2.2 MB; uncommitted 112 MB (`samples/trail/s9/`, listed in `.gitignore`, staged only through
`project:trail/s9`).

Truth notes: every duration is whole seconds between instants (UTC); phases follow `notes/phases.txt` (beneficiary
credit is the gpi ACCC for SWIFT and the pain.002 ACSC for FPS/SEPA; the hold is PDNG → ACSP and is taken out of
clearing). Medians of even counts are the mean of the middle two. Open items: released (pain.001) before the cut-off
and not credited by it. Policy rules as written in `policy.yaml`. pain.002 status times are written in
`AccptncDtTm` for every status (a simplification).
