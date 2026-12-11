# restricta assets (card ranked-grant-restriction-cost-planner) — Grace's awards/, gl/, ledger/, excel/, plans/, receipts/, proposals/, templates/ and notes/

Everything is generated (own work, CC0) by `gen/build_all.py` (Python stdlib + PyYAML, used only to read back the
award YAML it writes). Funders (Kestrel Foundation, Harbourline Trust, Amaranth Fund), suppliers, people and award
numbers are fictional; account codes follow a typical Xero chart for a Kenyan nonprofit. The award terms are
hand-authored YAML (`gen/awards.py`); the GL rows, payroll amounts and splits are drawn with seed 2026. The funder's
report template is a minimal valid .xlsx written with `zipfile` (inline strings, no formulas; opens in openpyxl and
ClosedXML). Truth is computed by `gen/alloc.py` (Decimal; its docstring states every rule) on the files exactly as
written.

Regenerate (from this folder): `python3 -I gen/build_all.py` (under 1 s).

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/awards/{KF-MAL-2025-014,HT-TB-2024-007,AF-WASH-2026-002}.yaml` | terms: period, clauses, budget lines with accounts, indirect rate and base, approval threshold | s1+ | hand-authored | CC0 | 4 KB | gen/awards.py |
| `samples/gl/gl-2026Q3.csv` | Xero General Ledger Exporter, 99 rows Jul–Sep 2026, dates dd/MM/yyyy, TrackingOption = project; TB rows after 31 Aug; welfare and entertainment rows; bills above thresholds | s1+ | generated (seed 2026) | CC0 | 14 KB | build_all |
| `samples/ledger/opening_2026-06-30.csv` | spent to date per award line (MAL, TB; WASH starts 1 Jul) | s1+ | generated | CC0 | 1 KB | build_all |
| `samples/excel/FY2026_allocations_export.csv` | the old workbook's export (UTF-8 BOM, quoted thousands); one MAL travel row duplicated (+2,972.60) | s1 (s10 removal) | generated | CC0 | 3 KB | build_all |
| `samples/notes/xero_export_howto.txt`, `samples/notes/split_rounding.txt` | export settings; the auditors' rounding rule for splits | s1, s4 | hand-written | CC0 | 1 KB | build_all |
| `samples/plans/q3_allocation_plan.csv`, `samples/plans/approvals_2026-10-09.csv` | Grace's 100-line Q3 plan (gl_journal, award, line, percent, note; CORE = unrestricted share); finance director's approvals (17 of 18 drafts) | s5+ | generated | CC0 | 5 KB | build_all |
| `samples/gl/gl-2026-10-credit-notes.csv` | credit note CN-0193, 624.00 against INV-5521 (journal 20617) | s7+ | generated | CC0 | 1 KB | build_all |
| `samples/proposals/P-0412.yaml`, `samples/receipts/receipts_2026Q3.csv` | proposal 70 % MAL + 40 % WASH on journal 20696; receipts for every bill except 20696 | s8+ | generated | CC0 | 3 KB | build_all |
| `samples/templates/kestrel_financial_report_template.xlsx` | funder template: "Financial Report" (B4 award, rows 10–17 lines, 18 total, columns B–G) and "GL Detail" | s9 | generated | CC0 | 4 KB | build_all (zipfile) |
| `truth/restricta.json` | balances per session state, refusals, drafts, split shares, what-if, correction, report and export totals | s1–s10 | gen/alloc.py | — | 12 KB | build_all |
| `check_inputs/csvpick.py`, `check_inputs/xlsxcells.py` | QA measurers (never staged): one CSV cell; cell values, formula count and last used rows of an .xlsx | s1–s10 | hand-written | CC0 | 5 KB | hand-written |

Totals: committed ≈ 0.1 MB; nothing uncommitted.

Truth notes: remaining = budget − opening − approved − draft from s1 on (in s1–s4 nothing is draft; s5 introduces the
draft column, so earlier checks keep their values). The funder report counts approved money only. Splits round each
share down to the cent and hand out the leftover cents by largest discarded remainder, ties to the share listed
first; indirect is rounded half up per allocation and follows the allocation's status. The credit note is booked as a
negative allocation with the original's status (approved) and its own indirect (−62.40).
