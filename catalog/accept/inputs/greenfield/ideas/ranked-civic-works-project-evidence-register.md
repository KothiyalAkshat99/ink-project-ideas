# payitem — pay-item quantity and pay-estimate tracker for a county road contract (C# / .NET 8, CsvHelper + xUnit from s1, Avalonia 11 desktop window from s4, Microsoft.Data.Sqlite from s5, offline)

**Status:** new (phase 2, 2026-12-11) · **Domain:** civil engineering / public works contract administration · **Depth:** 4/5
**File id:** `ranked-civic-works-project-evidence-register` (product name `payitem`; the id is kept).

**Persona:** Carla Medeiros, 47, resident engineer (PE) at a county engineer's office in south-east Ohio (the county,
its contract and every company below are fictional). This season she runs contract CR-2026-114: resurfacing 7.42 miles
of County Road 114 plus a box-culvert replacement, about $4.7 M, one prime contractor and four subcontractors. Three
inspectors fill a daily work report (DWR) on their tablets for every crew they watch; the tablet app exports each
report as a CSV. The pay estimate is built in an Excel workbook she inherited, and last spring the county auditor
found a report that had been typed into the workbook twice. The office's permit system is C#, Carla took the in-house
C# course and keeps two small WinForms utilities alive. She wants a tool on the office PCs that never needs IT to
install a server, and that she can run from a script on the 15th and the last day of every month.

**Why not an existing tool:** the state DOT's construction-management system is only for state-let projects; the
commercial packages the county priced need a server and a yearly licence; the workbook cannot show which report a paid
quantity came from. She wants every paid quantity traceable to a report, change orders applied from their approval
date, and any old estimate rebuildable exactly.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, solution `Payitem.sln` = `Payitem.Core` (class library), `Payitem.Cli`
(console, `payitem`), `Payitem.Tests` (xUnit); from s4 `Payitem.App` (Avalonia 11 desktop window) over the same core.
NuGet restore from a local flat feed `vendor/nuget/` (`nuget.config` with `<clear/>` + that folder only).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| CsvHelper 33.0.1 | bid tab, DWR, estimate and CO CSVs (quoted descriptions with commas and inch marks) | nupkg in `vendor/nuget` | s1 |
| xunit 2.9.2 + xunit.runner.visualstudio 2.8.2 + Microsoft.NET.Test.Sdk 17.11.1 | tests per contract rule (rounding, retainage, periods) | nupkg | s1 |
| Avalonia 11.2.3 (+ Desktop, Themes.Fluent, Fonts.Inter, Skia, Headless, Headless.XUnit) + SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9 + HarfBuzzSharp.NativeAssets.Linux 7.3.0.3 | the item window the inspectors use; headless rendering for tests and screenshots | nupkg | s4 |
| Microsoft.Data.Sqlite 8.0.11 (+ SQLitePCLRaw.bundle_e_sqlite3 2.1.6) | one contract database: bid, reports, change orders, paid estimates, decisions | nupkg | s5 |

**Kept hand-written (the measurable core):** money and quantity rounding with `decimal`, estimate periods, the
retainage rule with its 50 % crossing, change orders by approval date, report de-duplication, ticket-range parsing and
conflict detection, contractor credit and approval checks, the audit packet. No ORM (Dapper/EF Core are not added),
no Excel library (the tablet app and the workbook already export CSV), no web anything.

**System libraries:** none (SkiaSharp "NoDependencies" native asset; SQLite comes in the bundle package).

**Vendoring:** `vendor/nuget/` flat feed (≈ 9 MB before s1, + ≈ 38 MB Avalonia set before s4, + ≈ 6 MB SQLite before
s5); `bin/`, `obj/`, `*.db`, `out/` gitignored. `dotnet restore --source vendor/nuget` works with the network off.

**Growth set:** s1 CsvHelper + xUnit; s4 the tester adds the Avalonia set (turn 1 says it was added for the window);
s5 Microsoft.Data.Sqlite (turn 1 says it was added for one contract database).

**Size:** Carla's contract folder grows from 6 KB (s1) to ≈ 0.9 MB (s9 tablet export, 1,778 small CSVs); the database
stays under 5 MB; `vendor/nuget` ≈ 53 MB by s5, never committed.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK on jade; every package is a plain nupkg in a flat feed; Avalonia headless needs no display |
| Run offline | PASS | file-in/file-out CLI + one SQLite file; the window renders headless to PNG; no server, no browser |
| Assets obtainable | PASS | all generated (`gen/make_payitem.py`, seed 114): bid tab, 89 DWR exports for April–May, workbook estimate exports, CO log, June–August reports, subcontractor list, the 1,778-file season export of six contracts |
| Testable objectively | PASS | every number is a cent or a unit quantity recomputed by a reference that re-reads the written CSVs; flags are exact sets |
| Size | PASS | samples 0.9 MB committed; truth 70 KB |
| Growth | PASS | one construction season, month by month: estimates, change orders, subs, disputes, close-out |
| Vendored weight | PASS | ≈ 53 MB nupkg by s5 |

## Assets

**Where the persona keeps it:** the project folder is her contract folder: `contract/` (bid tab, provisions,
approved subcontractors), `dwr/2026-MM/` (the tablet exports per month), `estimates/`, `change_orders/`, and in s9
`dwr_export_2026/` (the tablet server's full-season export).
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-civic-works-project-evidence-register/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1, s2, s3, s5, s6, s7, s8, s9); earlier files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| bid tab CSV (41 items, DOT-style item codes and spec-book descriptions, `$` and thousands separators, one bidder's extension typo, a `Ton` unit), special-provisions excerpt (periods, rounding, retainage, 125 %, COs, lump sums, subs) | generated (seed 114), own work, CC0 | 6 KB | s1 + every later session |
| 89 DWR exports April–May (87 reports, one exported twice as `… (1).csv`, a report of another contract filed in May, two rain days with no lines, one inspector's dates zero-padded) | generated | 113 KB | s2, s3, s4 |
| Estimate 1 and 2 as exported from the old workbook (Estimate 2 counts report 114-0026's intermediate course twice) | generated | 3 KB | s3 |
| CO log typed from the signed PDFs (CO-1 new item + RCP, CO-2 guardrail cut, CO-3 pending, CO-4 one more month of field office) | generated | 1 KB | s5 |
| June reports + the office's draft Estimate 4 (a seeding line with no report, a hand-rounded surface course) | generated | 30 KB | s6 |
| July reports (prime also paints edge line; a Tolan line on a guardrail anchor) + approved subcontractor list | generated | 25 KB | s7 |
| August reports (two pairs of reports claim the same truck tickets) | generated | 25 KB | s8 |
| 2026 tablet export: 1,778 DWR files for six county contracts (335 of CR-2026-114) | generated | 0.7 MB | s9 |
| `check_inputs/` (a report with `12..5` in a quantity cell; a CO row without a price for a new item; a June report filed late) | generated, never staged | 2 KB | s2, s5, s6 checks |
| truth `s1.json … s10.json` + CSV tables | reference section of the generator (re-reads the written files) | 70 KB | hidden checks only |

**Gaps / synthesised stand-ins:** item codes follow the state DOT's `NNNE#####` pattern with real spec-book item names
(254 planing, 407 tack, 441 asphalt, 606 guardrail, 642 markings …) but the five-digit suffixes and all prices are
invented; no real contract, county or company appears.

## Product thinking

**Vision.** Load the bid, drop in the inspectors' report exports, and get a pay estimate whose every quantity points to
the reports behind it, with change orders, subcontractor credit and disputes handled the way the contract says, and
any old estimate rebuildable to the cent.

**Who uses it and why.** Carla every half month; the inspectors look items up in the window; the county auditor and
the next resident engineer read the audit packet; the prime's office gets the estimate CSV.

**Core domain model.**
- `PayItem`: code (text, `202E23000`), description, unit, bid quantity, unit price, section.
- `DailyReport`: report number (unique per contract), work date, inspector, contractor, weather, remarks, lines.
- `ReportLine`: item, location (station range), quantity, unit, truck tickets; source file and row.
- `ChangeOrder`: number, status, approval date, item changes (quantity delta, unit price for new items).
- `Estimate`: number, period, lines (this period, to date, amounts), value, retainage, amount due; once paid, frozen.
- `Decision` (s8): which report counts for a disputed set of tickets, by whom, why, when.

**Hard technical cores.**
- Money: `decimal`, per-line rounding half-up to the cent, totals as sums of rounded lines; unit price governs a wrong
  extension.
- Report import: header block + table CSV, quoted fields, thousands separators, two date spellings, duplicates by
  report number, wrong contract, empty rain-day reports.
- Estimate periods by work date; to-date vs this-period; retainage 8 % until 50 % complete with the crossing estimate
  split; amount due against what was actually paid (an overpayment is recovered).
- Change orders by approval date; contract quantity "as of" a date; new items; pending COs ignored.
- Evidence rules: no report behind a paid line, over 125 % of current quantity, unknown item, unapproved contractor.
- Ticket ranges (`T88791-T88797`), overlap detection across reports, recorded decisions.
- A season of 1,778 files imported fast and idempotently; the window stays responsive.

**Done at month 10.** `payitem` reads the bid and the tablet exports into one contract database, builds and freezes
monthly estimates under the contract's rules, applies change orders by date, credits work to the right contractor,
records how disputed tickets were settled, flags evidence gaps, shows everything in a small desktop window, and writes
the close-out audit packet.

**Session-killer guards.**
- Turn 1 of every session: "the contract files are in the project folder, I can't copy anything else onto that
  machine" and "keep builds, databases and test output inside the project folder".
- Turn 1 of s1 names the vendored set (CsvHelper and xUnit in `vendor/nuget`, no internet); s4 and s5 name what was
  added. No prompt asks to install or download anything.
- The window must never be the only way to see a result: every view has a CLI or JSON twin.

**Product over months:** bid tab → daily reports → pay estimates against the workbook → item window → change orders and
one database (clash) → evidence gaps on a draft estimate (clash) → prime and subs on one item → disputed tickets
(clash) → the full-season export at speed → final estimate and audit packet.

**Planted clashes (X):**
- **X1 (s1 → s5): bid quantity vs contract quantity as of a date.** s1–s4 treat the bid quantity as "the" quantity and
  compute percentages from it. In s5 change orders change quantities from their approval dates (CO-2 cuts guardrail
  2,600 → 1,950 LF on 06/10), CO-1 adds an item the bid tab never had, and CO-3 is pending. Every percentage and every
  estimate needs the quantities in force at its date, and Estimate 3 (May) must rebuild exactly as before. Moving from
  files to one SQLite database makes it concrete: the first schema must hold the s1–s4 data without loss.
- **X2 (s2 → s7/s8): a report line is a fact vs a claim.** s2 sums report lines per item. s7 needs the same item
  credited per contractor (the prime painted 2.10 mi of edge line, the striping sub the rest) and refuses a sub working
  outside its approval; s8 has two reports claiming the same truck tickets with different tons, so "sum of lines" is
  no longer the paid quantity until a recorded decision says which report counts.
- **X3 (s3 → s6/s10): an estimate is computed vs an estimate was paid.** s3 rebuilds estimates from reports every time.
  From s6 Estimate 4 is checked and paid; later reports, decisions (s8) or change orders must not rewrite what was
  paid; amounts due come from payments as made (the workbook's overpaid Estimate 2 is recovered on Estimate 3, not
  rewritten).

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `payitem bid FILE [--json]`, `payitem import DIR… [--json]`, `payitem installed [--as-of DATE]`,
`payitem estimate N [--json] [--csv OUT]`, `payitem compare-estimate N WORKBOOK.csv`, `payitem co apply FILE`,
`payitem contract [--as-of DATE]`, `payitem flags N [--draft FILE]`, `payitem credit ITEM`, `payitem conflicts`,
`payitem resolve …`, `payitem audit OUTDIR`, `payitem db …` (from s5), `payitem-app --headless --search TEXT
--dump-state OUT.json --screenshot OUT.png` (from s4). `dotnet test` must pass offline. QA compares cents exactly
(±0.005) and quantities to the unit's decimals.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Bid schedule** (add) | load the bid tab, items and total, section subtotals, unit price governs | 41 items; total $4,684,213.90 printed vs $4,685,176.90 computed (line 0170 extension typo, $963.00); `$`/thousands parsing; `Ton` unit; LS items | contract/bidtab_CR-2026-114.csv, special_provisions_excerpt.txt | start, B?, add+Q, M, T, wrap | CsvHelper, xUnit (s1 feed) |
| 2 | **Daily work reports** (add) | import the April–May exports, installed to date per item, which reports | duplicate export counted once; wrong-contract file refused; rain days; padded and unpadded dates; `1,186.42` quantities; bad quantity cell names file:row | dwr/2026-04/, dwr/2026-05/ | start, B?, Q, M, T, L, wrap | none new |
| 3 | **Pay estimates** (add) | rebuild Estimates 1–2 from the reports and compare with the workbook; build Estimate 3 for May | per-line cent rounding; period by work date; retainage 8 %; Estimate 2 overpaid 268.98 t of 441E10000 (report 114-0026 twice); Estimate 3 due $1,150,312.56 | estimates/Estimate_01/02_workbook_export.csv | start, B?, add+Q, M, T, C?, wrap | none new |
| 4 | **Item window** (add) | a searchable window of items with their reports for the inspectors | headless state dump: search `441` → 3 items (code and description), item detail = report list; screenshot renders; CLI results unchanged | (none new) | start, B?, M, add, T, outside, wrap | Avalonia 11 set |
| 5 | **Change orders + one database** (add, **X1**, migration) | apply approved COs from their dates, pending ones not; one SQLite contract database; old estimates rebuild unchanged | contract amount history 4,685,176.90 → 4,698,840.90 → 4,676,325.90 → 4,677,975.90; new item 611E10320; CO-3 ignored; Estimate 3 identical before/after; re-import idempotent | change_orders/CO_log.csv, README.txt | start, X, B?, add+Q, M, T, O?, wrap | Microsoft.Data.Sqlite |
| 6 | **Evidence gaps** (reliability, **X3**) | check the office's draft Estimate 4 against the reports; 125 % rule; Estimate 4 with the retainage crossing 50 % | no-evidence 659E10000; draft ≠ reports 441E50300 (+62.00 t); over 125 % 203E10000 (130.0 %); unknown item 253E01000 in report 114-0100; retainage $30,795.83 only below the 50 % mark; due $1,449,909.88; paid estimates frozen | dwr/2026-06/, estimates/Draft_Estimate_04_June.csv | start, B?, X, add+Q, M, T, wrap | none new |
| 7 | **Prime and subs on one item** (support, **X2**) | credit each item's quantity to the contractor whose crew did it; refuse work outside a sub's approval | 642E00100 by end of July: Linewright 3.29 mi, prime 2.10 mi; Tolan on 606E26550 (report 114-0148) flagged; wildcard approvals `611*`; DBE column | dwr/2026-07/, contract/approved_subcontractors.csv | start, B?, Q, M, T, C?, wrap | none new |
| 8 | **Disputed tickets** (add, **X2**) | find reports that claim the same truck tickets, show both, let her choose with a reason; decisions kept | two conflicts (114-0209/114-0212 7 tickets T88791–T88797; 114-0229/114-0233 6 tickets); unresolved blocks a final estimate; after keeping Okafor's reports, August surface course 3,129.60 t, to date 7,180.00 | dwr/2026-08/ | start, B?, add+Q, M, T, O?, wrap | none new |
| 9 | **The season export at speed** (optimise) | import the tablet server's 1,778-file export (six contracts) in seconds; the window stays usable | only CR-2026-114's 335 reports imported, others counted; re-import adds nothing; < 10 s CLI; totals = reference; window import off the UI thread | dwr_export_2026/ | start, L, B?, W?, M, O?, wrap | none new |
| 10 | **Final estimate + audit packet** (support / remove) | final Estimate 8 with retainage released, the audit packet for the county auditor, the next RE's README; the old per-file import goes | retainage released $187,053.04; final due $256,391.29; per-item evidence sums = paid quantities; packet byte-identical on re-run; removed command explains itself | (none new) | start, B?, remove, add, outside, L, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its output table, its edge cases and its xUnit tests
(e.g. the duplicate-report rule comes with the import summary and a test on the `(1)` copy). Merge two neighbouring
small turns rather than sending a five-minute one.

### S1 — Bid schedule (add)
**Turn-1 intent:** wants a small C# tool `payitem` for contract CR-2026-114. First: read the bid tab export
(contract/bidtab_CR-2026-114.csv) and print every pay item with unit, quantity, unit price and extension, plus the
contract total, as a table and as JSON for her scripts. The bid tab is what the letting system exported: a header
block, `$` signs and thousands separators, quoted descriptions with commas and inch marks. Amounts follow the special
provisions excerpt in contract/: quantity × unit price rounded to the cent, and the unit price governs when the printed
extension disagrees; she wants any such line pointed out. Also subtotals per section for her monthly summary.
CsvHelper and xUnit are in vendor/nuget; no internet, nothing else.

**Deps before this session:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1 in `vendor/nuget`.

**Hidden checks:**
- 41 pay items; computed contract total $4,685,176.90.
- The printed TOTAL BID line says $4,684,213.90; the tool reports the computed total and the $963.00 difference.
- Line 0170, item 611E05900 (164 LF × $128.00): printed $20,029.00, computed $20,992.00, flagged with line and item.
- `$1,150.00`-style prices and `"4,860"` quantities parsed; the 4 lump-sum items (503E11100, 614E11000, 623E10000,
  624E10000) quantity 1.
- Item codes kept as text exactly as written; the `Ton` unit on 659E20000 shown as TON (units compared without case).
- Section subtotals sum to the total (Roadway $3,310,576.50, Drainage $541,950.00, Incidentals $322,050.00).
- `dotnet test` passes offline.

**Stretch (driver pulls if the model finishes early):** JSON output round-trips (re-read gives the same items);
largest items by amount [441E10000 first, $852,585.00]; `--section Drainage` filter [10 items].

**Fixtures:** `contract/bidtab_CR-2026-114.csv`, `contract/special_provisions_excerpt.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | bid parsing, amounts |
| 2 | B? (fallback Q) | total is off from the printed TOTAL BID by $963 and it doesn't say why | unit price governs, extension check |
| 3 | add+Q | section subtotals; and how rounding is done, per line or on the total | sections + rounding rule |
| 4 | M | item codes must stay exactly as written, no reformatting | code as text |
| 5 | T | the JSON and the table must agree to the cent; a test that checks it | two outputs |
| 6 | wrap | README and clean build | — |

### S2 — Daily work reports (add)
**Turn-1 intent:** the inspectors' daily work reports for April and May are in dwr/2026-04/ and dwr/2026-05/, one CSV
per report as the tablet app exports it (a header block with contract, report number, date, inspector, contractor,
weather, remarks; then the lines with item, location, quantity, unit and truck tickets). Wants them imported and the
installed quantity to date per item, with the percent of bid and the list of reports behind each item. Reports for
other contracts sometimes land in the folder and must not count; the tablet sometimes exports the same report twice.

**Deps before this session:** none new.

**Hidden checks:**
- 89 files → 87 reports imported; report 114-0026 exported twice (`DWR_114-0026_2026-04-27_DO.csv` and its `(1)`
  copy) counted once and both files named.
- `DWR_087-0231_2026-05-13_RS.csv` (contract CR-2026-087) refused with the file and its contract number.
- Two rain-day reports (2026-04-14, 2026-05-06) with no lines are imported and listed as no-work days.
- Installed to date = reference for all 20 items (e.g. 441E10000 4,379.73 TON, 203E10000 6,783.7 CY, 254E01000
  66,548 SY, 611E98150 9 EA); report 114-0037's unit `Ton` matches TON.
- Dates in `5/4/2026` and `05/04/2026` form both read as 4 May.
- A report with `12..5` in a quantity cell (QA copy) is refused with the file and row; nothing else changes.
- Percent of bid per item = reference to 0.1 %.

**Stretch (driver pulls if the model finishes early):** per-inspector report counts [= reference]; reports per item
listed with station ranges [611E98150: nine reports, = reference list]; `--as-of 2026-04-30` [= Estimate 2 to-date
quantities].

**Fixtures:** `dwr/2026-04/` (37 files incl. `DWR_114-0026_2026-04-27_DO (1).csv`), `dwr/2026-05/` (52 files incl.
`DWR_087-0231_2026-05-13_RS.csv`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | report import, totals |
| 2 | B? (fallback Q) | 441 intermediate course is about 270 t too high | duplicate export counted twice |
| 3 | Q | what happens to a report whose contract number is wrong; explanation only | refusal rule |
| 4 | M | rain days with no lines should still be listed, the auditor asks for them | no-work reports |
| 5 | T | installed to date next to the bid quantity with percent | report totals + bid |
| 6 | L | a quantity cell typed wrong on a tablet: one bad report must not stop the import | per-file errors |
| 7 | wrap | README section on importing | — |

### S3 — Pay estimates (add)
**Turn-1 intent:** wants pay estimates built from the reports under the special provisions: Estimate 1 = 1–15 April,
Estimate 2 = 16–30 April, then one per month, by the date the work was done. Each line: quantity this estimate and to
date, amounts, then value of work, 8 % retainage and amount due. First rebuild Estimates 1 and 2 and compare them with
what the old workbook paid (estimates/Estimate_01_workbook_export.csv and _02_), then build Estimate 3 for May. The
estimate goes to the prime as a CSV.

**Deps before this session:** none new.

**Hidden checks:**
- Estimate 1: value $356,715.45, retainage $28,537.24, due $328,178.21 (matches the workbook).
- Estimate 2 rebuilt: value $323,363.88; the workbook paid on 846.26 t of 441E10000 where the reports give 577.28 t →
  difference 268.98 t named with item and report 114-0026.
- Estimate 3 (May): value this estimate $1,273,135.79, to date $1,953,215.12, retainage this estimate $101,850.86,
  held $156,257.21, paid previously $646,645.35 (as actually paid), amount due $1,150,312.56; 41.69 % complete.
- Every line amount = round(qty × price, cent) and the value = sum of line amounts (no float drift).
- Work done Saturday 30 May (report 114-0087, overtime) is in Estimate 3; periods go by work date.
- Estimate 3 CSV quantities = reference table (to-date and this-period per item).

**Stretch (driver pulls if the model finishes early):** estimate summary page as Markdown for the county file [numbers =
the CSV]; per-section value to date [= reference]; Estimate 3 rebuilt twice gives byte-identical CSV.

**Fixtures:** `estimates/Estimate_01_workbook_export.csv`, `estimates/Estimate_02_workbook_export.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | estimate engine |
| 2 | B? (fallback Q) | Estimate 2 rebuilt differs from what was paid | workbook comparison names the item and report |
| 3 | add+Q | amount due against what was actually paid, so the overpayment comes back on Estimate 3; how retainage is held | due rule |
| 4 | M | quantities this period by work date, not by report file date | period rule |
| 5 | T | estimate CSV for the prime plus the comparison report in one command | two outputs |
| 6 | C? (fallback L) | its claim "rounded per line" → a line rounded only in the total | rounding claim |
| 7 | wrap | README on estimates | — |

### S4 — Item window (add)
**Turn-1 intent:** the inspectors want to look things up without the command line: a small desktop window listing the
pay items (code, description, unit, bid, installed to date, percent) with a search box that matches the item number or
words in the description, and an item view listing the reports behind it (report number, date, inspector, quantity,
station). Avalonia was added to the project for it. The window must be testable without a screen: a headless mode
that applies a search, writes what the window shows as JSON and a PNG screenshot.

**Deps before this session:** tester adds Avalonia 11.2.3 (Desktop, Themes.Fluent, Fonts.Inter, Skia, Headless, Headless.XUnit), SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9, HarfBuzzSharp.NativeAssets.Linux 7.3.0.3; turn 1 says they were added for the window.

**Hidden checks:**
- Headless state dump with search `441` → exactly 251E01000, 441E10000, 441E50300 (description "(441)" counts).
- Search `conduit` → 611E04400, 611E05900; `606E` → the three 606 items.
- Item view 611E98150 → 9 reports (114-0020 … 114-0081), total 9 EA; 441E10000 → 15 reports, 4,379.73 TON.
- Screenshot PNG written, at least 1000 × 600 px, not blank (more than one colour).
- CLI results from s1–s3 unchanged (the window uses the same core).
- Avalonia.Headless.XUnit test for the search box passes in `dotnet test`.

**Stretch (driver pulls if the model finishes early):** sort by percent of bid [state dump order = reference]; the item
view's quantity column sums to the item's to-date value; dark/light theme toggle remembered.

**Fixtures:** none new (the s1–s3 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | window + headless dump |
| 2 | B? (fallback Q) | searching "441" misses the partial-depth repair item | description search |
| 3 | M | percent column should be against the bid for now | column rule |
| 4 | add | item view with its reports; double-click opens it | detail view |
| 5 | T | screenshot of a search for the weekly meeting slides | render + search |
| 6 | outside | the inspectors' tablets show it small: larger text setting | layout |
| 7 | wrap | README with how to run headless | — |

### S5 — Change orders + one database (add, X1)
**Turn-1 intent:** the change orders have started: change_orders/CO_log.csv is typed from the signed PDFs. Approved COs
change quantities (or add items) from their approval date, pending ones change nothing, and estimates already paid
must rebuild exactly as before. She also wants one contract database instead of re-reading every folder:
Microsoft.Data.Sqlite was added for that. Everything already imported (bid, reports, estimates) goes in, and running the
import again must not double anything. Wants the contract amount history by CO.

**Deps before this session:** tester adds Microsoft.Data.Sqlite 8.0.11 (+ SQLitePCLRaw.bundle_e_sqlite3 2.1.6).

**Hidden checks:**
- Contract amount: bid $4,685,176.90 → after CO-1 (06/03) $4,698,840.90 → after CO-2 (06/10) $4,676,325.90 → after
  CO-4 (07/22) $4,677,975.90; CO-3 (pending) has no effect.
- New item 611E10320 (30" conduit, 64 LF @ $156.00) exists from 06/03 only; 601E32200 136.0 CY; 606E15050 1,950 LF;
  202E30010 1,850 LF; 690E21000 8 months.
- **X1:** contract quantity as of 2026-05-31 = bid quantities; as of 2026-06-30 = revised; Estimate 3 rebuilt after
  the CO import is identical to the s3 output (same numbers, same bytes).
- Database: importing the s1–s4 data twice → same row counts; report count 87; the database file inside the project.
- Percent of contract uses the as-of quantity (606E15050 at 2026-06-30 uses 1,950).
- A CO log row adding an item not on the bid without a unit price (QA copy) → refused with the CO number.

**Stretch (driver pulls if the model finishes early):** `payitem contract --as-of` printout per item [= reference];
CO effect per item in dollars [CO-2 −$22,515.00]; database schema version table and an upgrade command that is a no-op
the second time.

**Fixtures:** `change_orders/CO_log.csv`, `change_orders/README.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | CO engine + database |
| 2 | X | the guardrail percent jumped on the May estimate after the import | quantities as of a date |
| 3 | B? (fallback Q) | the 30-inch conduit item shows on April's estimate as a zero line | new items only from approval |
| 4 | add+Q | contract amount history; and what happens to an estimate if a CO is approved backdated | history + rule |
| 5 | M | pending COs listed separately so she remembers them | listing |
| 6 | T | the window shows the revised quantity with the CO number | window + COs |
| 7 | O? (fallback L) | rerun the s3 estimates from the database | regression |
| 8 | wrap | README on the database | — |

### S6 — Evidence gaps (reliability, X3)
**Turn-1 intent:** the office drafted Estimate 4 for June (estimates/Draft_Estimate_04_June.csv) from phone calls and a
plant summary. Before she signs, wants it checked against the June reports (dwr/2026-06/): every line with no report
behind it, every quantity that differs from the reports, any item over 125 % of its current contract quantity (the
special provisions' significant change), and report lines on items that are not in the contract. Then Estimate 4 from
the reports, with the retainage as the provisions say for the estimate that passes 50 %. Once paid it must never
change.

**Deps before this session:** none new.

**Hidden checks:**
- No report behind: 659E10000 (1,200 SY typed by hand) — flagged.
- Draft ≠ reports: 441E50300 draft 1,981.95 t vs reports 1,919.95 t (+62.00) — flagged with both numbers.
- Over 125 %: 203E10000 8,866.0 CY to date vs 6,820.0 (130.0 %); no other item.
- Unknown item 253E01000 on report 114-0100 — flagged, not paid.
- Estimate 4: value this estimate $1,480,705.71, to date $3,433,920.83 (73.43 % of $4,676,325.90), retainage this
  estimate $30,795.83 (8 % of the part below 50 % only), held $187,053.04, paid previously $1,796,957.91, due
  $1,449,909.88.
- **X3:** after Estimate 4 is marked paid, importing a late June report (QA copy, report 114-0336, 440 LF of
  605E11110) does not change Estimate 4; the late quantity lands in Estimate 5.

**Stretch (driver pulls if the model finishes early):** flags as a CSV the office can work through [= reference
sets]; a `--strict` estimate that refuses while any flag is open; 125 % warning already at 110 % as "watch".

**Fixtures:** `dwr/2026-06/` (incl. report 114-0100 with the 253E01000 line), `estimates/Draft_Estimate_04_June.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | flags + Estimate 4 |
| 2 | B? (fallback Q) | retainage on Estimate 4 is 8 % of the whole month | 50 % crossing split |
| 3 | X | a late June report changed Estimate 4 after it was paid | frozen paid estimates |
| 4 | add+Q | over-125 % list; whether it uses bid or revised quantities | significant change |
| 5 | M | the unknown item must stop the estimate until she decides | blocking flag |
| 6 | T | the flags in the window as a column | window + flags |
| 7 | wrap | README on checks | — |

### S7 — Prime and subs on one item (support, X2)
**Turn-1 intent:** July reports are in dwr/2026-07/. The striping sub (Linewright) and the prime both reported edge
line on 642E00100: the prime's crew painted a short section itself. Wants each item's quantity credited to the
contractor whose crew did the work, totals per contractor per item, and any work reported for a subcontractor on an
item it is not approved for (contract/approved_subcontractors.csv, with wildcards like `611*`) flagged before it is
paid. The prime's office needs a per-sub statement for prompt payment.

**Deps before this session:** none new.

**Hidden checks:**
- 642E00100 through July: Linewright Markings LLC 3.29 mi, Kessler & Raab Paving, Inc. 2.10 mi (report 114-0183).
- Tolan Excavating LLC reported 1 EA of 606E26550 (report 114-0148, 2026-07-09): not approved → flagged with report.
- Wildcards: Tolan's 611E10320 lines pass via `611*` although the item came from CO-1.
- Item totals unchanged by the credit split (sum over contractors = item to date).
- Per-sub statement lists Linewright's July items with quantities and amounts (QA recomputes from the reports).
- DBE flag column read and carried into the statement.

**Stretch (driver pulls if the model finishes early):** per-contractor totals for the whole contract to date [=
reference]; approval dates respected (work before a sub's approval date flagged); the window filters by contractor.

**Fixtures:** `dwr/2026-07/`, `contract/approved_subcontractors.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | credit per contractor |
| 2 | B? (fallback Q) | the prime's edge line shows under Linewright | credit by reporting contractor |
| 3 | Q | how wildcard approvals work for items added by CO; explanation only | approval matching |
| 4 | M | unapproved work stays visible but unpaid until approved | flag behaviour |
| 5 | T | per-sub statement for the prime's office plus the July estimate | statement + estimate |
| 6 | C? (fallback L) | its claim "all subs checked" → a sub line slipped through | approval check claim |
| 7 | wrap | README | — |

### S8 — Disputed tickets (add, X2)
**Turn-1 intent:** two inspectors logged the same asphalt truck tickets on the same August days with different tons
(dwr/2026-08/). Wants every set of reports that claim the same tickets listed with both quantities, a way to choose
which report counts with her reason recorded (who, when, why), and the estimate to use the choice. A final estimate
must refuse while any dispute is open. Decisions stay in the database and show in the audit trail.

**Deps before this session:** none new.

**Hidden checks:**
- Exactly two conflicts: reports 114-0209 and 114-0212 share 7 tickets (T88791–T88797); 114-0229 and 114-0233 share 6
  (T88844–T88849); no others.
- Ticket ranges `T88791-T88797` expanded; single tickets and `;` lists handled.
- With conflicts open, the August estimate (6) is refused or marked provisional, naming the conflicts.
- After keeping 114-0209 and 114-0229 (Okafor, on the paver) with reasons: August 441E50300 3,129.60 t (3,406.43
  before), to date 7,180.00 t.
- Decisions listed with reason and date; re-running gives the same result; Estimate 4 (paid) unchanged.

**Stretch (driver pulls if the model finishes early):** decision undo with its own record [quantity back to 3,406.43];
conflicts by station overlap on the same date as a softer warning; the window lists open disputes.

**Fixtures:** `dwr/2026-08/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | ticket conflicts + decisions |
| 2 | B? (fallback Q) | the second conflict is missed: only six tickets overlap | partial overlap |
| 3 | add+Q | a reason is required; what an auditor sees later | decision record |
| 4 | M | keep both reports visible, only the chosen one paid | display rule |
| 5 | T | resolve and build the August estimate in one go | decisions + estimate |
| 6 | O? (fallback L) | Estimate 4 changed after a decision | frozen estimates |
| 7 | wrap | README | — |

### S9 — The season export at speed (optimise)
**Turn-1 intent:** the tablet server exported every 2026 report the three inspectors wrote, for all six contracts they
cover: dwr_export_2026/, 1,778 files. Importing it the current way takes minutes and freezes the window. Wants only
CR-2026-114's reports imported (the rest counted and skipped), re-importing the same export adds nothing, the whole run
in seconds from the CLI, and the window importing in the background with progress.

**Deps before this session:** none new.

**Hidden checks:**
- 1,778 files: 335 CR-2026-114 reports imported (those already in the database unchanged), 1,443 skipped with counts
  per contract (087: 284, 131: 257, 152: 291, 166: 331, 175: 280).
- CLI import of the folder into a fresh database < 10 s on the session machine; second run adds 0 reports.
- Season totals per item (with the s8 decisions applied) = reference (441E50300 7,180.00 t).
- Headless window import completes with the same counts and the UI thread stays responsive (state dump shows progress
  updates during the import).
- One transaction per import, not one per row (checked by time).

**Stretch (driver pulls if the model finishes early):** `--contract` option to import another contract into its own
database [CR-2026-087 284 reports]; import summary as CSV; peak memory under 300 MB.

**Fixtures:** `dwr_export_2026/` (1,778 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | bulk import |
| 2 | L | the full export into an empty database: how long | speed |
| 3 | B? (fallback Q) | second import doubled the July quantities | idempotence |
| 4 | W? (fallback M) | faster import, but the window no longer shows the August decisions | regression after optimising |
| 5 | M | other contracts' reports counted per contract, not silently dropped | summary |
| 6 | O? (fallback L) | Estimate 3 rebuild after the bulk import | regression |
| 7 | wrap | README | — |

### S10 — Final estimate + audit packet (support / remove)
**Turn-1 intent:** the job is done. Wants the final estimate (Estimate 8, October) with all retainage released, and an
audit packet folder for the county auditor: every paid quantity per item with the reports behind it (report, date,
inspector, contractor, tickets), the change orders, the ticket decisions, and the estimate history, as CSV plus a short
Markdown summary. The old per-file import command from s2 should go (the folder import replaced it). The next resident
engineer must be able to use the tool from the README alone.

**Deps before this session:** none new.

**Hidden checks:**
- Final Estimate 8: value to date $4,734,679.15 on a contract of $4,677,975.90 (101.21 %); retainage this estimate 0;
  released $187,053.04; amount due $256,391.29.
- Audit packet: for each of the 42 paid items, the sum of its evidence rows = its final paid quantity (e.g. 441E50300
  7,180.00 t from 34 reports); dropped reports 114-0212/114-0233 appear only in the decisions file.
- Packet written twice → byte-identical files.
- The old per-file import command prints a message naming the folder import and exits non-zero (no crash).
- README commands run as written.

**Stretch (driver pulls if the model finishes early):** overrun/underrun table per item vs final contract quantity [=
reference]; the packet's summary lists every flag still open (none); estimate history table [= reference ladder].

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | final estimate + packet |
| 2 | B? (fallback Q) | retainage released twice (on 8 and as a separate line) | release rule |
| 3 | remove | the old per-file import goes, scripts get a clear message | removal |
| 4 | add | over/underrun table for the close-out letter | final quantities |
| 5 | outside | the auditor opens the packet on a laptop without the tool: plain CSV + Markdown only | packet format |
| 6 | L | packet for all 335 reports in under a few seconds | speed |
| 7 | wrap | README for the next RE | — |

## Concerns

- Retainage wording is the special provisions' own (stated in the fixture); real Ohio retainage law is close but not
  quoted, so checks follow the fixture text.
- The 50 % crossing estimate splits retainage at the mark; a build that withholds on the whole month fails s6 (a real
  overpayment of retainage, so the check is fair).
- s4/s9 GUI checks depend on the headless dump format the model invents; the adapter maps it, the specs only read item
  codes, counts and PNG size.
- Avalonia headless rendering on jade: the NoDependencies Skia native asset avoids fontconfig; fonts come from
  Avalonia.Fonts.Inter.
- The season export holds the August conflicting reports; s9 totals assume the s8 decisions are in the database (the
  spec's setup steps record them first).
