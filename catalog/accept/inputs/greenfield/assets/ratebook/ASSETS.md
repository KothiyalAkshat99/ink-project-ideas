# ratebook assets — Erin's pricing share

Fully synthetic: `gen/build_all.py` (stdlib only, deterministic, seeds in the file) writes every sample, the
check-only inputs and `truth/ratebook.json`. The insurer, its BOP program, class codes (own scheme, not ISO's),
territories, agencies, policies, manual rules and filing letters are fictional. No public small-business rate manual
is freely usable (ISO's commercial manuals are licensed), so nothing is copied from one.

Regenerate: `python3 -I gen/build_all.py` (about 8 s). Truth premiums are computed with `decimal`, half-up rounding
at each manual step (cents, then whole dollars).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/tables/2025-01-01/*.csv` | base rates (14 classes), IL territories, deductible, protection class, increased limits, minimum premium | s1–s10 | generated | CC0 | 3 KB | build_all.py |
| `samples/tables/2025-07-01/*.csv` | partial version: base rates (restaurants up) and IL territories | s2–s10 | generated | CC0 | 1 KB | build_all.py |
| `samples/quotes/quote_requests_2025-06.csv` | three quotes with agency tier | s1, s2, s6–s8 | generated | CC0 | 0.4 KB | build_all.py |
| `samples/manual/*.txt` | rating steps (Rules 2–6), Rule 4.C log interpolation | s1, s5 | generator | CC0 | 2 KB | build_all.py |
| `samples/book/inforce_2025-09-30.csv` | 50 000 IL policies, expiring premium, renewal 2026 | s3, s4, s8, s9 | generated (seed 3) | CC0 | 4.1 MB | build_all.py |
| `samples/proposals/2026-01-01/*.csv` | 2026 proposal: base rates, new 10 000 deductible | s3, s4, s9, s10 | generated | CC0 | 1 KB | build_all.py |
| `samples/notes/agency_commission_request.txt` | the planted agency tier factor request | s3 | generator | CC0 | 0.4 KB | build_all.py |
| `samples/book/new_limit_options_2025-10.csv`, `samples/filing/DOI_objection_2025-10-21.txt` | 6 000 policies with 750 000 / 1 500 000 limits, the first objection | s5 | generated | CC0 | 0.5 MB | build_all.py |
| `samples/legacy/rating_workbook_2024/` | old workbook export (wide, CRLF, "1,000,000" keys) | s7 | generated | CC0 | 3 KB | build_all.py |
| `samples/filing/compliance_memo_commission_2025-11.txt`, `samples/filing/DOI_objection_2025-12-09.txt` | s8 and s9 triggers | s8, s9 | generator | CC0 | 1 KB | build_all.py |
| `samples/tables_multistate/`, `samples/book/inforce_multistate_2025-12-31.csv` | IL/IN/WI territories, 9 000-policy multistate book | s10 | generated | CC0 | 0.7 MB | build_all.py |
| `check_inputs/book_with_errors.csv`, `check_inputs/proposal_with_errors/`, `check_inputs/tables_with_agency_tier/` | unknown class, limit above the table; a proposal with three errors; a table folder still carrying the agency tier factor (s8 warning); never staged | s1, s5, s6, s8 | generated | CC0 | 3 KB | build_all.py |
| `truth/ratebook.json` | worksheets, version-dated premiums, study totals/bands/tiers, capping probes, interpolation factors, legacy premiums, order-sensitive renewals, multistate probes, changed rows | all | generator | — | 8 KB | build_all.py |

Totals: samples 5.3 MB, all committed (largest file 4.1 MB).
