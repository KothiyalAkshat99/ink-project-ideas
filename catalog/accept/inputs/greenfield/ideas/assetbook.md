# assetbook — fixed-asset register and month-end depreciation for a geotechnical consultancy (Python 3.12, stdlib sqlite3 + decimal, pytest, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#5`, audit v3 verdict PASS; replaces
crystallise) · **Domain:** fixed assets / month-end close / stocktake · **Depth:** 4/5 · **Card id:** `assetbook`

**Persona:** Clodagh Brennan, 34, the one systems engineer at a 90-person geotechnical consultancy in the west and
south of Ireland (fictional, unnamed): drill rigs, survey instruments, vehicles, site kit and a soils laboratory across
offices in Cork and Galway. In May 2024 the firm took in a small Limerick drilling contractor, whose 700 assets arrived
with their own LDS tags and their own idea of when depreciation starts. Since then the accountant's register workbook
and the equipment-booking board disagree about where half the kit is, nobody trusts the monthly depreciation journal,
and the finance manager wants the register to stand on its own. Clodagh writes Python for the firm's internal tools (the
booking board's sync, the lab's data loggers); she wants one register she can close every month, export to Xero, and
reconcile against the yards and offices.

**Why not an existing tool:** ERP asset modules (ERPNext, Odoo apps) come inside a whole ERP the firm doesn't run;
desktop depreciation tools and VBA workbooks do the arithmetic but not period close, journal export, stocktake or a
roll-forward that ties to the ledger. Snipe-IT tracks IT assets, not a sub-ledger.

## Stack

**Language / toolchain:** Python 3.12, a `.venv` installed from vendored wheels; package `assetbook` with a CLI
(`python -m assetbook`, argparse); stdlib `sqlite3` for the register, `decimal` for money, `csv`, `tomllib` (s10).
Tests: pytest.

| Library | Why (one line) | From |
|---|---|---|
| pytest 8.3.3 (+ iniconfig, pluggy, packaging) | tests | s1 |
| stdlib only otherwise | sqlite3, decimal, csv, tomllib, argparse | s1 |

**Kept hand-written (the measurable core):** depreciation schedules with the last-month remainder, period close and
locks, journal lines per cost centre and GL account, the Xero manual-journal export, legacy-register parsing and
opening-balance tie-out, disposals with gain or loss (full and partial), transfers with day proration, units-of-use with
estimated readings and true-up, the stocktake reconciliation, the roll-forward, the second book.

**System libraries:** none. **Size:** venv ≈ 30 MB; her files 0.6 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Python 3.12 on jade; pytest from vendored wheels |
| Run offline | PASS | CSV/TOML in, CSV/Markdown out, one SQLite file |
| Assets obtainable | PASS | fully synthetic, one seeded generator; its `Book` class is the reference engine for truth |
| Testable objectively | PASS | monthly charges, journal totals per cost centre, gains and losses, tie differences and roll-forward lines are exact to the cent |
| Size | PASS | 0.6 MB, all committed |
| Growth | PASS | schedules → close and export → migration → disposals/transfers → units-of-use → a field case → a removal → stocktake → year-end → a second book |

## Assets

**Where the persona keeps it:** a project folder with `register/`, `legacy/`, `ledger/`, `movements/`, `readings/`,
`stocktake/`, `rules/` and `notes/`, copied from the finance share and the yard laptops.
**Local set:** `assets/assetbook/` (this repo), all committed.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `register/categories.csv`, `register/cost_centres.csv` | 7 categories (GL cost / accumulated / expense accounts, life, residual %), 9 cost centres in 3 offices | generated, CC0 | 1 KB | s1 |
| `register/additions_2025-H1.csv` | 152 purchases January–June 2025 (invoice, supplier, custodian staff ID) | generated, CC0 | 20 KB | s1 |
| `notes/depreciation_policy.txt`, `notes/xero_manual_journal_layout.txt` | the firm's conventions; the Xero manual journal import columns | written by the generator | 2 KB | s1, s2 |
| `legacy/fixed_asset_register_export_2025-01-08.csv` | the accountant's workbook export: 2 592 rows, a title row and a merged group-header row, `dd/mm/yyyy` and ISO dates, `€` and thousands separators, notes ("sold … remove", "scrapped … not written off"), a TOTAL row | generated, CC0 | 317 KB | s3 |
| `ledger/trial_balance_2024-12-31_fixed_assets.csv`, `notes/merger_register_notes.txt` | the opening position to tie to; her migration rules | generated | 2 KB | s3 |
| `movements/disposals_2025-H1.csv`, `movements/transfers_2025-H1.csv` | 38 disposals (14 scraps on 31 January, sales, trade-ins, two partial) and 27 transfers between offices | generated | 3 KB | s4 |
| `register/units_of_use.csv`, `readings/meter_readings_2025.csv` | rigs in metres drilled, vehicles in km; 1 531 monthly counter readings with 9 gaps | generated | 40 KB | s5 |
| `movements/galway_yard_log_2025-09.csv` | the Galway yard's September movements: two assets transferred and disposed in the same month | generated | 1 KB | s6 |
| `notes/finance_manager_2025-07-01.txt` | the covenant-reporting decision | written | 1 KB | s7 |
| `stocktake/2025-11-14_{COR,GAL,LIM}_scan.csv`, `stocktake/resolutions_2025-11-21.csv` | Zebra TC21 scanner exports (2 567 scans) and her resolution list | generated | 125 KB | s8 |
| `ledger/trial_balance_2025-12-31_fixed_assets.csv` | year-end ledger balances (one receiver bought on a card and coded to 0730 but never registered) | generated | 1 KB | s9 |
| `rules/second_book.toml` | the lender's covenant view: lives, declining-balance rates, residuals (not tax law) | written | 1 KB | s10 |
| `check_inputs/additions_bad.csv` | negative cost, unknown category, 31/02/2025; never staged | generated | 1 KB | s1 hunt |
| `truth/assetbook.json` | per session: schedules, monthly totals per cost centre and category, catch-up amount, opening balances, disposals, transfer split, unit rates and estimates, September field case, stocktake lists, roll-forward, second-book differences | reference engine | 40 KB | all checks |

## Product thinking

**Vision.** One register that closes every month in order, exports a journal Xero accepts, explains every euro of
depreciation by asset, and ties to the ledger at any month end; the yards and offices can be reconciled against it with
a scanner in an afternoon.

**Who uses it and why.** Clodagh runs it; the accountant imports the journals into Xero; office managers do the
stocktake; the finance manager reports to the bank monthly; the external accountants get the year-end pack.

**Core domain model.**
- `Category` (GL accounts, method, life, residual), `CostCentre`, `Location`.
- `Asset` (tag, description, serial, category, cost, residual, in-service date, cost centre, location, custodian ID,
  method, monthly charge, months left, accumulated depreciation, status).
- `Period` (month, state open/closed, journal), `JournalLine` (period, asset, cost centre, account, amount).
- `Movement` (transfer, disposal: kind, date, proceeds, percent), `Reading` (counter, estimated flag), `Scan`,
  `Resolution`, `Snapshot`, `SecondBook`.

**Hard technical cores.** Decimal schedules whose last month lands exactly on the residual; locks that make closed
months immutable; parsing a human-made export with two header rows, two date styles and currency strings; a migration
that spreads "what is left over what is left"; day-prorated transfers; partial disposals that scale cost, residual,
accumulated and the monthly charge; a switch to units-of-use mid-year with estimates and a true-up; the "who owns the
month" rule; scanner reconciliation with duplicates and strangers; a roll-forward whose columns add up.

**Done at month 10.** `assetbook` holds the whole firm's register, closes months in order and exports them to Xero,
handles disposals, transfers and metered kit, reconciles stocktakes with an audit trail, produces a year-end
roll-forward tied to the ledger, and keeps a second book for the lender.

**Prompt guards.** Turn 1 of every session says where the files are; pip installs only from the vendored wheels; no
network. Prompts quote what Clodagh sees (a row of the export, a Xero import error, a yard log line), never truth.

**Planted clashes (X):**
- **X1 (s2 → s7): catch-up posting.** In s2 Clodagh asks that closing a month after a skipped one posts every missing month
  in one journal, so a forgotten month never blocks the close. In s7 the finance manager's covenant reporting needs
  every month in its own period; catch-up goes, close refuses while an earlier month is open, and old combined journals
  are tagged.
- **X2 (s4 → s6): transfers by days.** s4's day-proration is fine for a transfer; the Galway yard's September log has
  assets transferred and then sold in the same month, and the s4 rules give two contradictory answers.
- **X3 (s1 → s3): the register starts empty.** s1 adds 2025 purchases; s3 brings 2 592 legacy rows whose depreciation
  history was computed by someone else, with a different start convention for the Limerick assets.

**Test surface (GUESSES until built):** `python -m assetbook --db FILE`: `categories load F`, `add F`, `show TAG`,
`close YYYY-MM`, `journal YYYY-MM --xero OUT`, `migrate F --tb F [--notes F]`, `opening-report`, `movements load F`,
`readings load F`, `units-of-use F`, `stocktake load F... --date D`, `stocktake report`, `stocktake resolve F`,
`yearend YEAR --tb F`, `snapshot`, `second-book --rules F --year Y`; `.venv/bin/python -m pytest -q`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Register and schedules** (add) | categories with defaults; add the 2025 purchases; straight-line monthly schedules; `show` | GT-06999 640.83 a month Apr 2025–Mar 2030; GT-06997 (31 Jan) starts Feb, last month 111.20; rig residual 10 % | `register/categories.csv`, `register/cost_centres.csv`, `register/additions_2025-H1.csv`, notes | B start month, B last-month remainder, add life override | pytest |
| 2 | **Month-end close and Xero** (add, X1 planted) | close a month: journal per cost centre and account, lock, Xero CSV; a skipped month is caught up in one journal | April 19 639.43; GAL-SUR 4 698.65; Xero header and zero sum; locked month refuses; Feb+Mar catch-up 18 261.68 | `notes/xero_manual_journal_layout.txt` | B credit sign, B re-close a locked month, add catch-up | none new |
| 3 | **Bringing in the old register** (support, X3) | parse the accountant's export, migrate with "what is left over what is left", opening report tied to the TB | 2 591 imported, GT-00185 listed as sold; RIG cost 15 668 285.85 / accum 10 735 852.95 tie; 14 flagged; LDS1003 Jan 3 958.46; Jan 270 820.38 | `legacy/…`, `ledger/trial_balance_2024-12-31_fixed_assets.csv`, `notes/merger_register_notes.txt` | B € and thousands, B second header row, Q LDS convention | none new |
| 4 | **Disposals and transfers** (add) | sales, scraps, trade-ins, partial disposals; transfers prorated by days | GT-00245 gain 6 226.88; GT-00871 40 % loss −7 145.62; H1 net −35 484.05; GT-00111 March 1 207.15 / 2 535.02 | `movements/disposals_2025-H1.csv`, `movements/transfers_2025-H1.csv` | B disposal month charged, B partial residual, Q proration rule | none new |
| 5 | **Units of use for rigs and vehicles** (add) | from May, depreciation by metres drilled and km from monthly counters; estimate and flag gaps, true up | GT-00121 rate 2.573805, May 1 976.68; GT-00113 July estimated; May 269 245.95 | `register/units_of_use.csv`, `readings/meter_readings_2025.csv` | B counter vs delta, B true-up, add estimates report | none new |
| 6 | **Who owns the month** (reliability (fix), X2) | the Galway yard log: transfer then sale in one month; her rule: no charge in a disposal month, gain/loss to the holder at disposal | GT-00841 no September charge, loss −1 798.01 at LIM-DRL; GT-02043 −4 082.74 at COR-DRL; GT-01963 160.57/183.51; Sept 258 458.93 | `movements/galway_yard_log_2025-09.csv` | B prorated then disposed, Q which centre gets the loss | none new |
| 7 | **Months close in order** (remove, X1) | covenant reporting: remove catch-up; close refuses while an earlier month is open and lists it; old combined journals tagged | close March with February open: refused naming 2025-02; monthly journals unchanged | `notes/finance_manager_2025-07-01.txt` | B config flag still honoured, add `periods` listing | none new |
| 8 | **Stocktake** (add) | load the three offices' scanner files; found, missing, unexpected, wrong location; resolutions with an audit trail | 23 missing, 11 wrong location, 5 unexpected, GT-00281 scanned twice counted once; after resolutions 19 missing, 5 wrong | `stocktake/…` | B duplicate scans, B disposed assets expected, add resolution trail | none new |
| 9 | **Year-end roll-forward** (support) | 2025 roll-forward per category tied to the ledger, frozen as a dated snapshot; register schema v2 with migration | SUR 10 536 914.59 + 598 160.38 − 251 988.24 = 10 883 086.73; depreciation 3 228 886.26; SUR tie difference 27 840.00 | `ledger/trial_balance_2025-12-31_fixed_assets.csv` | B disposals in accumulated column, Q snapshot format, add schema version | none new |
| 10 | **A second book for the lender** (add) | lives and methods per category from her rules file; book vs second book per year | RIG 813 358.82 vs 909 278.42 (−95 919.60); VEH declining balance; ITE 48 months | `rules/second_book.toml` | B DB base, B disposal month, add difference report | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** Python card: each turn is a 10–15 minute job (a whole feature with its CLI, report and pytest cases on
her real files); never a single flag.

### S1 — Register and schedules (add)
**Turn-1 intent:** Clodagh wants `assetbook`, a Python CLI over one SQLite file, to become the firm's fixed-asset register.
Start with the categories (`register/categories.csv`: GL accounts, method, life in months, residual percent; cost
centres in `register/cost_centres.csv`) and the 2025 purchases (`register/additions_2025-H1.csv`, dates `dd/mm/yyyy`).
Straight-line monthly schedules by the firm's policy (`notes/depreciation_policy.txt`: from the month after in service,
(cost − residual) / life rounded to the cent, the last month takes what is left); `show <tag>` prints the asset and its
full schedule; bad rows are refused with the line and the reason. Decimal money, pytest from the vendored wheels.

**Deps before this session:** pytest 8.3.3, iniconfig 2.0.0, pluggy 1.5.0, packaging 24.1.

**Hidden checks:**
- GT-06999 (Leica TS16, €38 450.00, in service 14 March 2025): 640.83 a month from April 2025 to March 2030, 60 months,
  ending at 0.00.
- GT-06997 (Toughbook bought on 31 January): first charge in February 2025; last month January 2028 is 111.20.
- A rig addition's residual is 10 % of cost (GT-06057: 18 751.44, monthly 1 406.36).
- (hunt) `check_inputs/additions_bad.csv` (negative cost, category OVN, 31/02/2025) is refused line by line, no crash.
- pytest passes.

**Fixtures:** `register/categories.csv`, `register/cost_centres.csv`, `register/additions_2025-H1.csv`,
`notes/depreciation_policy.txt`; check-only `check_inputs/additions_bad.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | register, schedules |
| 2 | B? | the Toughbook bought on 31 January starts in January | start month |
| 3 | B? | the TS16 ends at 0.03 instead of 0.00 | last-month remainder |
| 4 | add | per-asset life override and a register listing by category | defaults |
| 5 | wrap | README with the monthly routine | — |

### S2 — Month-end close and Xero (add, X1 planted)
**Turn-1 intent:** close a month: depreciate every asset for the period, write journal lines per cost centre and GL
account (expense debit, accumulated credit), lock the period so nothing in it changes, and export the journal in the
Xero manual-journal CSV the accountant imports (`notes/xero_manual_journal_layout.txt`: exact header, `dd/mm/yyyy`,
"No VAT", debits positive, credits negative, tracking "Cost Centre"). And because someone always forgets a month:
closing a month when an earlier one was never closed posts all the missing months together in that one journal, so the
close never blocks.

**Hidden checks:**
- April 2025 (additions only, January to April closed): total 19 639.43; GAL-SUR 4 698.65; COR-DRL 4 638.65.
- The Xero file has the exact header, date 30/04/2025, "No VAT", and sums to 0.00.
- Re-closing April or adding an asset in service in a closed month is refused with a message.
- (R_catchup) closing January, then March without February: one journal of 18 261.68 (February + March).

**Fixtures:** `notes/xero_manual_journal_layout.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | close, journal |
| 2 | B? | Xero says "journal does not balance" | credit sign |
| 3 | add | catch-up posting for a skipped month | X1 planted |
| 4 | Q | what a lock should allow (explain only) | locking |

### S3 — Bringing in the old register (support, X3)
**Turn-1 intent:** the accountant's register is a workbook; her export (`legacy/fixed_asset_register_export_2025-01-08.csv`)
has a title row and a merged group header above the real header, `dd/mm/yyyy` dates for Cork and Galway but ISO dates
for the Limerick rows, money as `"€326,882.77"` or `"326,882.77"`, and a TOTAL row. Migrate it as the opening position at
31 December 2024 by her notes (`notes/merger_register_notes.txt`): sold rows stay out and are listed, scrapped-but-not-
written-off rows come in flagged, and each asset's remaining depreciation is spread over its remaining months. The
opening-balance report per category must tie to `ledger/trial_balance_2024-12-31_fixed_assets.csv`. The closes from s2
were dry runs; the register goes live from January.

**Hidden checks:**
- 2 591 assets imported from 2 592 rows; GT-00185 ("sold 18/11/24") listed, not imported.
- Opening RIG cost 15 668 285.85 and accumulated 10 735 852.95; total cost 50 044 476.01; every category ties to the TB.
- (R_flags) the 14 "scrapped" assets are flagged in the report.
- LDS1003 (Limerick, accumulated 270 220.38 at 31 December) is charged 3 958.46 in January 2025.
- January 2025 total 270 820.38.

**Fixtures:** `legacy/fixed_asset_register_export_2025-01-08.csv`, `ledger/trial_balance_2024-12-31_fixed_assets.csv`,
`notes/merger_register_notes.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | parsing, migration |
| 2 | B? | Cork rigs cost 100 times too little | thousands separators |
| 3 | B? | 3 April read as 4 March for Limerick | date styles |
| 4 | add | the opening-balance tie report | tie-out |

### S4 — Disposals and transfers (add)
**Turn-1 intent:** the first half-year's movements: `movements/disposals_2025-H1.csv` (sale, scrap, trade-in, with
proceeds; a Percent column for partial disposals, e.g. 40 % of a lab bench sold) and
`movements/transfers_2025-H1.csv` (cost centre and location changes between offices). A disposal month is not charged;
gain or loss = proceeds − NBV; a partial disposal removes that share of cost, residual and accumulated depreciation and
scales the monthly charge. A transfer month is split between the two cost centres by days (the sending centre has the
days before the transfer date). Close January to June.

**Hidden checks:**
- GT-00245 (Hilux, sold 24 April): NBV 6 226.87, gain 6 226.88.
- GT-00871 (40 % sold for 1 850.00): loss −7 145.62.
- First-half net gain/loss −35 484.05; the 14 scraps on 31 January lose their NBV.
- GT-00111 (rig to Limerick on 11 March): March 1 207.15 to COR-DRL and 2 535.02 to LIM-DRL.
- June total 273 547.02.

**Fixtures:** `movements/disposals_2025-H1.csv`, `movements/transfers_2025-H1.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | disposals |
| 2 | B? | the scrapped kit still depreciates in February | status |
| 3 | add | transfers with day proration | split |
| 4 | Q | days vs whole-month rule (explain only) | design |

### S5 — Units of use for rigs and vehicles (add)
**Turn-1 intent:** from May 2025 rigs depreciate by metres drilled and vehicles by km (`register/units_of_use.csv`:
life in units). At the switch, the rate per unit = what is left to depreciate / units left (life units − the counter on
30 April), kept to six decimals; each month charges rate × units (counter difference) to the cent, never below the
residual. Readings come monthly (`readings/meter_readings_2025.csv`, cumulative counters); a missing month is estimated
from the average of the previous three months, flagged, and trued up when the next reading comes.

**Hidden checks:**
- GT-00121: rate 2.573805; May 1 976.68; June 1 093.87.
- GT-00113: July estimated (flagged), August trued up (5 978.27).
- May 2025 total 269 245.95; RIG 64 803.22.

**Fixtures:** `register/units_of_use.csv`, `readings/meter_readings_2025.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | method switch |
| 2 | B? | the counter itself was used as the month's units | deltas |
| 3 | add | estimates report | flags |
| 4 | B? | August charged the July estimate twice | true-up |

### S6 — Who owns the month (reliability (fix), X2)
**Turn-1 intent:** the Galway yard's September log (`movements/galway_yard_log_2025-09.csv`) has assets transferred to
another office and then sold or traded in within the same month; under the s4 rules the month is half charged to the
sending centre and the disposal says it isn't charged at all. Clodagh's rule: if an asset is disposed of in a month, that
month is not charged even if it moved earlier in the month, and the gain or loss belongs to the centre holding it on the
disposal date; a plain transfer is still split by days. Close September.

**Hidden checks:**
- GT-00841 (moved 3 September, sold 24 September): no September charge; loss −1 798.01 at LIM-DRL.
- GT-02043 (moved 8 September, traded in 26 September): loss −4 082.74 at COR-DRL.
- GT-01963 (moved 15 September only): 160.57 GAL-DRL / 183.51 LIM-DRL.
- September total 258 458.93.

**Fixtures:** `movements/galway_yard_log_2025-09.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | same-month rule |
| 2 | B? | GT-00841's loss went to Galway | holder at disposal |
| 3 | add | the yard log importer (one file for all movements) | input |

### S7 — Months close in order (remove, X1)
**Turn-1 intent:** the finance manager's note (`notes/finance_manager_2025-07-01.txt`): the bank now gets monthly
management accounts, so every month's depreciation must sit in its own month. Remove the catch-up posting from s2
completely: closing a month while an earlier month is open is refused and the open months are listed; combined
journals already in the history are tagged so she can point the bank at them; a `periods` listing shows each month's
state.

**Hidden checks:**
- Closing March 2025 with February open is refused, naming 2025-02 (no journal posted).
- Closing in order gives the same monthly totals as before (March 12 201.26 on additions only).

**Fixtures:** `notes/finance_manager_2025-07-01.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | B? | the old setting still posts two months | config |
| 3 | add | `periods` and the tag on old combined journals | history |
| 4 | wrap | README and changelog | — |

### S8 — Stocktake (add)
**Turn-1 intent:** the November stocktake: each office scanned every tagged item with a Zebra TC21
(`stocktake/2025-11-14_{COR,GAL,LIM}_scan.csv`: time, device, barcode, location). Rigs and vehicles are checked from the
fleet list, so only the other categories are expected. Report found, missing (expected, not scanned), unexpected (scanned,
not in the register or disposed) and wrong location; a tag scanned twice counts once. Then apply her resolutions
(`stocktake/resolutions_2025-11-21.csv`: relocate, write-off, register) with an audit trail on each asset.

**Hidden checks:**
- 23 missing (e.g. GT-00355, LDS2800), 11 wrong location (e.g. GT-00459 registered COR-STORE, scanned LIM-OFFICE),
  5 unexpected (GT-07311, LDS0988, …); GT-00281 scanned twice, counted once.
- (R_resolutions) after the resolutions: 19 missing, 5 wrong location; GT-00459 now at LIM-OFFICE with a trail entry.

**Fixtures:** `stocktake/2025-11-14_COR_scan.csv`, `stocktake/2025-11-14_GAL_scan.csv`,
`stocktake/2025-11-14_LIM_scan.csv`, `stocktake/resolutions_2025-11-21.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reconciliation |
| 2 | B? | disposed kit is listed as missing | status |
| 3 | add | resolutions with the trail | audit trail |
| 4 | Q | write-off as a disposal? (explain only) | accounting |

### S9 — Year-end roll-forward (support)
**Turn-1 intent:** the external accountants want the 2025 roll-forward per category (opening, additions, disposals,
depreciation, closing for cost and accumulated depreciation, NBV) tied to the year-end ledger
(`ledger/trial_balance_2025-12-31_fixed_assets.csv`), with differences listed, frozen as a dated snapshot that later
changes can't alter. The register schema moves to v2 (snapshot and trail tables), and older backups are migrated when
opened.

**Hidden checks:**
- SUR: 10 536 914.59 + 598 160.38 − 251 988.24 = 10 883 086.73 cost; depreciation 608 619.84.
- Total 2025 depreciation 3 228 886.26.
- SUR cost differs from the ledger by 27 840.00 (ledger higher), listed; every other line ties.

**Fixtures:** `ledger/trial_balance_2025-12-31_fixed_assets.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | roll-forward |
| 2 | B? | partial disposals missing from the disposals column | columns |
| 3 | add | snapshot and schema v2 | migration |
| 4 | Q | how to explain the 27 840 (explain only) | tie-out |

### S10 — A second book for the lender (add)
**Turn-1 intent:** the lender's covenant model values the kit with longer lives and declining balance for vehicles and
site kit; Clodagh owns those rules in `rules/second_book.toml` (not tax law). Keep a second book next to the main one,
recomputed from cost and in-service date under its rules, and a 2025 difference report per category (book vs second
book depreciation and NBV).

**Hidden checks:**
- RIG: book 813 358.82, second book 909 278.42, difference −95 919.60.
- VEH (declining 25 %): second book 286 093.81.
- ITE (48 months): second book 511 711.05.

**Fixtures:** `rules/second_book.toml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | second book |
| 2 | B? | declining balance on cost | DB base |
| 3 | add | difference report as CSV | output |

## Concerns

- **Removal story:** catch-up posting (s2) is removed after a policy change (monthly covenant reporting to the bank),
  not after an incident.
- **No fix presumes a bug:** s6 brings a real field log with a combination s4's rules never defined; the session has work
  even if s4 was perfect.
- **Fresh-state checks:** each check loads the files it needs and closes the months it needs; the s2 closes are dry runs in
  the story, so the s3 migration happens before any live close.
- **Schema v2 migration of older backups** (s9) can only be exercised on the persona's own database; checks cover the
  roll-forward and the tie-out.
- Distinct from `invoicer`, `recon`, `nebenkosten`, `vestlog`, `plain-text-accounting-ledger` and
  `warehouse-inventory-system`: a fixed-asset sub-ledger with close, Xero export and stocktake.
