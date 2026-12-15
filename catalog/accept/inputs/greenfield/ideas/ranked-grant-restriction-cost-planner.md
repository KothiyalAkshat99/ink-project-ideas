# restricta — restricted-grant cost allocation ledger: award rules, exact splits, indirects, approvals, corrections and funder reports (C# / .NET 8, YamlDotNet + CsvHelper from s1, Spectre.Console s3, ClosedXML s9, xUnit, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal; the vague "grant coordinator" stub became a finance
systems analyst's allocation ledger) · **Domain:** nonprofit fund accounting · **Depth:** 3/5 · **Card id:**
`ranked-grant-restriction-cost-planner` (product name restricta)

**Persona:** Grace Mwangi, 38, finance systems analyst at a public-health research nonprofit in Nairobi with a field
office in Kisumu (organisation, funders and awards fictional). Fourteen active restricted awards are allocated in a
40-tab Excel workbook; last year the auditor found salary charged to a grant after its end date. Chartered accountant
who taught herself C# to automate Xero exports; thinks in journals, wants `decimal`, never floats; precise about
clause numbers because funders quote them back at her.

**Why not an existing tool:** Xero tracking categories record a project but not award rules (periods, allowable
categories, indirect bases, approval thresholds); fund-accounting suites are priced for large NGOs and still end in
Excel for the funder's own template.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, `Restricta.sln` (console app, core library, xUnit tests), restore from a
local NuGet folder (`packages/`, `nuget.config` with only that source). Money is `decimal` throughout.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| YamlDotNet 16.1.3 (MIT) | award terms | nupkg | s1 |
| CsvHelper 33.0.1 (MS-PL / Apache-2.0) | Xero GL export, plans, receipts | nupkg | s1 |
| xunit 2.9.2 + runner + Microsoft.NET.Test.Sdk (Apache-2.0 / MIT) | tests | nupkg | s1 |
| Spectre.Console 0.49.1 (MIT) | balance and audit tables | nupkg | s3 |
| ClosedXML 0.104.1 (MIT; DocumentFormat.OpenXml, ExcelNumberFormat, RBush, SixLabors.Fonts) | fill the funder's .xlsx | nupkg | s9 |

**Kept hand-written (the measurable core):** award rule checks (period, category, receipt), the split rounding rule,
indirect bases, draft / approved status, the append-only allocation store and its audit, what-if isolation, the
proposal checker, report mapping and the auditors' export.

**Size:** packages ≈ 45 MB, bin/obj ≈ 70 MB (gitignored); fixtures 0.1 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 on jade; packages from a local folder |
| Run offline | PASS | YAML / CSV in, CSV / xlsx out |
| Assets obtainable | PASS | generated award YAML, a Xero-format GL export (dd/MM/yyyy, tracking options), opening balances, an old Excel export, plan, approvals, credit note, receipts, proposal and a funder template .xlsx written with zipfile |
| Testable objectively | PASS | every rule is stated in an ask; truth from an independent Decimal allocator (`gen/alloc.py`); balances read from the tool's balances CSV through `check_inputs/csvpick.py`; the report through `check_inputs/xlsxcells.py` (cell values and formula count) |
| Size | PASS | 0.1 MB |
| Growth | PASS | read → allocate → periods → splits → indirects / approvals → what-if → corrections → proposals → report → handover |

## Assets

**Where the persona keeps it:** `awards/` (one YAML per award), `gl/` (Xero exports), `ledger/` (opening balances),
`excel/` (the old workbook export), `plans/`, `receipts/`, `proposals/`, `templates/`, `notes/`. **Local set:**
`catalog/accept/inputs/greenfield/assets/ranked-grant-restriction-cost-planner/`. **Placement:**
`samples/<dir>/<file>` copied into the project as `<dir>/<file>` before the session that names it. **QA measurers
(never staged):** `check_inputs/csvpick.py`, `check_inputs/xlsxcells.py`.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `awards/KF-MAL-2025-014.yaml` (Kestrel, to 30 Jun 2027, 10 % MTDC excl. equipment, threshold 5,000), `HT-TB-2024-007.yaml` (Harbourline, ends 31 Aug 2026, 8 % TDC), `AF-WASH-2026-002.yaml` (Amaranth, 7 % of salaries, threshold 2,500) | hand-authored, CC0 | 4 KB | s1+ |
| `gl/gl-2026Q3.csv` (99 rows), `ledger/opening_2026-06-30.csv`, `excel/FY2026_allocations_export.csv` (MAL travel +2,972.60), `notes/xero_export_howto.txt` | generated (seed 2026) | 18 KB | s1+ |
| `notes/split_rounding.txt` | hand-written | 1 KB | s4 |
| `plans/q3_allocation_plan.csv` (100 lines), `plans/approvals_2026-10-09.csv` (17 approvals) | generated | 5 KB | s5+ |
| `gl/gl-2026-10-credit-notes.csv` (CN-0193, 624.00) | generated | 1 KB | s7+ |
| `proposals/P-0412.yaml`, `receipts/receipts_2026Q3.csv` | generated | 3 KB | s8+ |
| `templates/kestrel_financial_report_template.xlsx` | generated (zipfile) | 4 KB | s9 |
| truth `truth/restricta.json` | `gen/alloc.py` | 12 KB | hidden checks |

## Product thinking

**Vision.** Every number in a funder report can be traced to GL journals and award clauses, and every refusal says
which clause refused it, so the next audit finds nothing Grace has not already seen.

**Who uses it and why.** Grace runs the quarter's allocation; the finance director approves drafts; programme managers
send proposals; her assistant runs the year end from the run book; auditors get the export.

**Core domain model.** `Award` (id, funder, period, clauses, budget lines with accounts, indirect rate / base /
exclusions, approval threshold), `GlRow` (journal, date, account, source, reference, amount, tracking option),
`Allocation` (id, journal, award, line, direct, indirect, status, corrects), `Refusal` (journal, award, line, clauses),
`Balance` (budget, opening, approved, draft, remaining), `Proposal`, `Report`.

**Hard technical cores.** Day-first dates; inclusive periods; category vs account mapping per line; a deterministic
split rule that always sums exactly; indirect on per-award bases; draft vs approved with thresholds per award; an
append-only store with linked corrections; a what-if that never writes; collecting every failure; writing values
(not formulas) into a template that must keep its layout.

**Done at month 10.** All fourteen awards on restricta; the Excel workbook retired; two funder reports a quarter come
out of templates; the auditor's sample traced from report to journal in minutes.

**Session-killer guards.** Turn 1 of every session: files are in the folders above; NuGet only from `packages/`; money
is decimal. Every rule is stated where it first appears: GL dates are dd/MM/yyyy; amount = Debit − Credit; periods
inclusive of both ends; a row is allowable only if its account is listed on the line; the balances CSV has columns
award, line, budget, opening, remaining (approved and draft from s5), remaining = budget − opening − approved − draft;
splits per `notes/split_rounding.txt`; indirect = direct × rate on the award's base, rounded half up per allocation,
charged to the IDC line with the same status; draft when the direct amount is strictly above the threshold; `CORE` in
the plan is an unrestricted share that is not booked to any award. Prompts quote what Grace sees (a balance, an
auditor's note, the director's email), never truth.

**Planted clashes (X):**
- **X1 (s2 → s5): one allocation reduces the line vs money waiting for sign-off.** s2's "the line goes down" must
  survive the s5 draft status: drafts stay committed, and the draft column appears without moving earlier balances.
- **X2 (s4 → s7): exact splits vs corrections.** A credit note against one share must reverse direct and indirect
  without re-splitting or editing the original row.
- **X3 (s1 → s10): the Excel import vs Xero as the source.** The s1 tie-out command is removed in s10 with a clear
  message, and nothing else depended on it.

**Test surface:** `restricta balances [--csv OUT]`, `awards`, `gl`, `import-excel FILE`, `allocate --award A --line L
--gl J`, `split --gl J --to A:L:P ...`, `period-check`, `audit`, `allocate --plan CSV`, `approve --file CSV`, `drafts`,
`whatif --award A --exclude-category C`, `correct --credit J --against J`, `proposal FILE --receipts CSV`, `report
--award A --template T --from D --to D --out X`, `export --out CSV`, each with `--data DIR --awards DIR --gl FILE
--opening FILE` (GUESSES until built); `dotnet test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read awards and the ledger** (add, X3) | terms and balances | MAL PER 121,579.45; TB VEH 11,180.00; 99 rows; rent 9,450.00; Excel +2,972.60 | `awards/`, `gl/gl-2026Q3.csv`, `ledger/`, `excel/`, `notes/xero_export_howto.txt` | B month-first dates, GL totals, tie-out | YamlDotNet, CsvHelper, xunit |
| 2 | **Allocate one cost** (add, X1) | one allocation, clause refusals | PER 106,798.47; FRG 15,489.91; welfare refused C4.2 | no new files | B welfare booked, clause text, audit | none new |
| 3 | **Period rules** (reliability) | refuse outside the period | 03/09 refused A3.2; 09/08 accepted; 31/08 accepted; Sept salaries refused | no new files | B day-first, preview, Q grace | Spectre.Console |
| 4 | **Splits** (add, X2) | split one GL row by percentages across awards, shares exact to the cent | 1,481.48 / 987.65; 1,481.48 alone; 115.02 / 86.27 / 86.26 | `notes/split_rounding.txt` | start, B?, add, add | none new |
| 5 | **Indirects and approvals** (add, X1) | plan run, bases, drafts; then approvals | PER draft 74,084.37; IDC 3,600.83; after approvals 47,495.08; WASH draft 3,125.60; 12 refused | `plans/` | B WASH base, approvals, summary, drafts | none new |
| 6 | **What-if** (add) | exclude occupancy | 6 rows; 4,127.43; 412.74; ledger untouched | no new files | B writes, idc, Q where | none new |
| 7 | **Receipt correction** (support, X2) | book the credit note as a new negative allocation; the original stays | SUP 13,053.57; IDC 11,570.87; both journals in audit | `gl/gl-2026-10-credit-notes.csv` | start, B?, add, O? | none new |
| 8 | **Blocked proposal** (support) | all failures | 110 % and no receipt; nothing booked; exit code | `proposals/`, `receipts/` | B first failure only, exit, receipts | none new |
| 9 | **Annual report** (add) | fill the Financial Report sheet of the funder's template | D10 74084.37; D13 13053.57; B18 472600; F18 123134.36; no formulas; GL Detail | `templates/` | start, B?, add, Q | ClosedXML |
| 10 | **Year-end handover** (support, X3) | audit export | 83 rows; 221,615.28; refs; import-excel gone; same bytes | no new files | B drafts dropped, remove import, O tests, README | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + xUnit tests); merge small neighbours.

### S1 — Read awards and the ledger (add, X3)
**Turn-1 intent:** after last year's audit found salary charged to a grant after its end date, Grace wants a C#
command-line tool, `restricta`, to take restricted-award allocation out of the 40-tab Excel workbook. First move: read
the three awards' terms in `awards/`, the Q3 GL export `gl/gl-2026Q3.csv` and spending to 30 June in
`ledger/opening_2026-06-30.csv`; show each award's period, categories and lines, and write a balances CSV (award, line,
budget, opening, remaining).

**Hidden checks:** MAL PER remaining 121,579.45; TB VEH 11,180.00; MAL IDC 22,844.91; periods shown; 99 GL rows;
(R_gl_totals) 6400 = 9,450.00; (R_excel_tie) MAL TRV off by 2,972.60.

**Fixtures:** `awards/*.yaml`, `gl/gl-2026Q3.csv`, `ledger/opening_2026-06-30.csv`, `excel/FY2026_allocations_export.csv`,
`notes/xero_export_howto.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | readers, balances |
| 2 | B? (fallback Q) | dates read month-first | dd/MM |
| 3 | add | totals per GL account for the quarter (amount = Debit − Credit) | summary |
| 4 | add | does the Excel export tie to the opening | tie-out |

### S2 — Allocate one cost (add, X1)
**Turn-1 intent:** allocate the September field-staff payroll for malaria (journal 20657) to KF-MAL-2025-014 PER and
show the line going down; a row whose account is not listed on the chosen line is refused with the award's allowable
clause (MAL: C4.2).

**Hidden checks:** PER remaining 106,798.47; on-costs 20659 → FRG 15,489.91; welfare lunch 20610 refused C4.2;
PER unchanged after the refusal; (R_clause_text) the clause sentence quoted; (R_audit) both in an audit list.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | allocation |
| 2 | B? | welfare booked to personnel | category |
| 3 | add | quote the clause | text |
| 4 | add | audit list | history |

### S3 — Period rules (reliability)
**Turn-1 intent:** the auditor's point: anything dated outside an award's period is refused with its period clause
(both ends inclusive; the GL date counts, whatever the invoice says); Spectre tables for balances.

**Hidden checks:** 20594 (03/09/2026) refused A3.2; 20506 (09/08/2026) accepted, TB SUP 4,739.48; 20587 (31/08)
accepted, TB TRV 3,867.25; Sept TB salaries 20666 refused, TB PER unchanged; (R_period_preview) both listed by
`period-check`.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | periods |
| 2 | B? | 09/08 read as 8 Sept | day-first |
| 3 | add | preview rows after the end | preview |
| 4 | Q | 30-day grace for late invoices; explanation only | policy |

### S4 — Splits (add, X2)
**Turn-1 intent:** Some bills belong to more than one award, the Land Cruiser lease for one, and she works the shares
out by hand. First step: split one GL row by percentages across awards, `MAL:VEH:60 TB:VEH:40`, rounded as
`notes/split_rounding.txt` says, so that the shares add up to the cent. Percentages below 100 are allowed; the rest
stays unallocated.

**Hidden checks:** lease 20402 → MAL 1,481.48, TB 987.65; Sept lease 60 % only → 1,481.48; utilities 20415 → 115.02 /
86.27 / 86.26 (R_three_way); (R_split_detail) unrounded 1481.478 shown.

**Fixtures:** `notes/split_rounding.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | rounding |
| 2 | B? | one cent short | sum |
| 3 | add | rent and utilities go three ways and part of them is nobody's grant: a share that stays on unrestricted funds, `CORE:-:30`, counted in the rounding and shown apart from the awards | core |
| 4 | add | exact products and the cent | detail |

### S5 — Indirects and approvals (add, X1)
**Turn-1 intent:** run the Q3 allocation plan (`plans/q3_allocation_plan.csv`; several lines per journal = a split),
with each allocation's indirect cost on its award's own base as the terms say, onto IDC with the same status; a direct
charge above the award's approval threshold stays draft and still counts against remaining.

**Hidden checks:** before approvals MAL PER draft 74,084.37, MAL IDC approved 3,600.83; (rule, turn 3, R_approve)
after `approve --file plans/approvals_2026-10-09.csv`: MAL PER remaining 47,495.08, WASH SUP draft 3,125.60, WASH IDC
1,812.18, TB IDC 4,059.12; (rule, turn 4, R_refusal_summary) 12 refused; (rule, turn 5, R_draft_list) 20649 listed.

**Fixtures:** `plans/q3_allocation_plan.csv`, `plans/approvals_2026-10-09.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | bases, status |
| 2 | B? | WASH indirect on supplies | base |
| 3 | add | the finance director signed `plans/approvals_2026-10-09.csv`: `approve --file` turns those drafts approved, and the balances CSV gains approved and draft columns | approvals |
| 4 | add | plan-run summary | counts |
| 5 | add | drafts waiting | list |

### S6 — What-if (add)
**Turn-1 intent:** Kestrel may stop paying occupancy; `whatif` lists the MAL allocations that would come off, their
direct total and why (category), without writing anything.

**Hidden checks:** journals 20404, 20415, 20500, 20518, 20595, 20605; 4,127.43; ledger OCC approved still 4,127.43;
(R_whatif_idc) 412.74.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | scenario |
| 2 | B? | the what-if changed balances | isolation |
| 3 | add | indirect that goes with them | idc |
| 4 | Q | where would they go instead; explanation only | — |

### S7 — Receipt correction (support, X2)
**Turn-1 intent:** In October the supplier credited part of the RDT kits bill: CN-0193, 624.00, in
`gl/gl-2026-10-credit-notes.csv`, against journal 20617, which was approved last month. First step: book it as a new
negative allocation with the same award, line and status and its own indirect cost. The original stays as it was.

**Hidden checks:** MAL SUP approved 13,053.57; IDC approved 11,570.87; audit has 20617 and 20791; (R_audit_link)
correction row points at the original.

**Fixtures:** `gl/gl-2026-10-credit-notes.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | corrections |
| 2 | B? | original edited in place | append-only |
| 3 | add | the auditor wants to follow it both ways: every correction names the allocation it corrects and the original lists its corrections, with what is left of it after them; a correction larger than what is left is refused | audit |
| 4 | O? | what-if breaks on negatives | regression |

### S8 — Blocked proposal (support)
**Turn-1 intent:** Achieng's `proposals/P-0412.yaml` puts the data forms (journal 20696) 70 % on MAL and 40 % on
WASH; receipts are listed in `receipts/receipts_2026Q3.csv`; check proposals against every rule (shares over 100 %,
periods, categories, a bill or spend without a receipt) and report all failures; never book a failing proposal.

**Hidden checks:** both failures (110 %, no receipt); MAL SUP approved unchanged; no crash; (R_exit_code) non-zero
exit.

**Fixtures:** `proposals/P-0412.yaml`, `receipts/receipts_2026Q3.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | validation |
| 2 | B? | only the first failure | all failures |
| 3 | add | exit code | scripting |
| 4 | add | receipt rule over the plan | evidence |

### S9 — Annual report (add)
**Turn-1 intent:** Kestrel's report for 1 July to 30 September 2026 is due, and she has always typed it in by hand.
First step: fill the Financial Report sheet of `templates/kestrel_financial_report_template.xlsx` for KF-MAL-2025-014:
B4 award, rows 10–17 per line in the template's order (B budget, C prior periods = opening, D this period = approved,
E cumulative, F remaining = budget − cumulative, G % spent), row 18 totals. Values only, the funder's system reads
values.

**Hidden checks:** B4; D10 74084.37; D13 13053.57; B18 472600; F18 123134.36; formulas 0; (R_gl_detail) 35 rows
(header + 35, or + a total row).

**Fixtures:** `templates/kestrel_financial_report_template.xlsx`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | template |
| 2 | B? | totals as formulas | values |
| 3 | add | the programme officer asks what is behind a figure: the GL Detail sheet with every allocation in the period, journal, date, line, amount and allocation id, its subtotals per line agreeing with column D | trace |
| 4 | Q | TB final report too; explanation only | scope |

### S10 — Year-end handover (support, X3)
**Turn-1 intent:** the year is closing and the auditors are coming: export every allocation (all awards, drafts and
corrections included) to one CSV with journal, date, account, award, line, direct, indirect, status and what it
corrects; repeated exports identical.

**Hidden checks:** 83 rows; direct sum 221,615.28; 20791, 20617, 20657 present; (rule, turn 3, R_import_removed)
import-excel refused with a usage message, no crash; same bytes twice; (rule, turn 5, R_readme) README.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | drafts dropped | completeness |
| 3 | remove | Xero is the source now: remove `import-excel` | removal |
| 4 | O? | tests still use the import | cleanup |
| 5 | wrap | run book (README) for her assistant | docs |

## Concerns

- ClosedXML is the heaviest dependency (≈ 10 MB with its OpenXml and font packages); the template is a minimal xlsx
  written with zipfile, checked with openpyxl; ClosedXML reading it was not tried here (no NuGet access).
- The export's direct-sum check needs a direct amount column; the column names are given in the s10 ask, and the
  adapter reads the CSV with a small stdlib script.
- Balances are read from the balances CSV (`csvpick.py`) so the checks do not depend on table layout.
- The plan's notes column carries Grace's own remarks ("above threshold", "invoice dated after end"); they describe
  her intent, not the expected numbers.
