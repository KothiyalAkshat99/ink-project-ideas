# nettingrun — intercompany netting cycles with bank statement intake for an industrial group (C# 12 / .NET 8, xUnit + CsvHelper from s1, Microsoft.Data.Sqlite from s7, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#3`, audit verdict PASS) · **Domain:**
corporate treasury / in-house bank / bank statement formats · **Depth:** 4/5 · **Card id:** `nettingrun`

**Persona:** Ingrid Maas, 41, in-house bank analyst in the group treasury of a family-owned pump and valve maker
(fictional, unnamed) with 25 subsidiaries in 9 countries; the netting centre is the Dutch treasury company NL01.
Every month the subsidiaries' intercompany invoices are netted so each pays or receives one amount in its own
currency. The cycle runs today in the netting module of the house bank's portal, whose contract ends at year end; the
portal also cannot read the statements of the group's other banks (MT940 from the Polish, Italian and one German
bank, BAI2 from the US banks), so she checks bilateral payments and settlements by hand. Ingrid came from the ERP
finance team, maintains treasury's small .NET tools and writes C#. She is careful, reads agreement clauses literally,
and wants every number in a cycle report to be reproducible from files she can name.

**Why not an existing tool:** statement parsers exist one format at a time; a multilateral netting engine is part of
treasury management systems the group will not buy for one monthly run. She wants one offline .NET tool that reads
every bank's statements into one model, builds the cycle from the ERP register, nets it at ECB rates and keeps a
locked, explainable history.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, one solution `NettingRun.sln`: `NettingRun.Core` (statement readers,
canonical lines, register, netting, calendar), `NettingRun.Cli` (console app `nettingrun`), `NettingRun.Tests` (xUnit).
NuGet restores from a local folder `packages/` only. XML through `System.Xml.Linq` (in the SDK).

| Library | Why (one line) | From |
|---|---|---|
| CsvHelper 33.0.1 | the ERP register (semicolon, CRLF), entities file, ECB rates CSV, report CSVs | s1 |
| xunit 2.9.2 + xunit.runner.visualstudio 2.8.2 + Microsoft.NET.Test.Sdk 17.11.1 | tests | s1 |
| Microsoft.Data.Sqlite 8.0.11 (+ SQLitePCLRaw.bundle_e_sqlite3 2.1.10) | the canonical statement store and cycle history (s7 on) | s7 |

**Kept hand-written (the measurable core):** camt.053 (.02 and .08), MT940 and BAI2 readers into one canonical line
model, balance and control-total checks, the format sniffer, direct-payment detection from remittance text and
structured references, the netting arithmetic in `decimal`, the agreement's rounding and residual rules, the cycle
calendar over several holiday calendars, locking, the carry-forward of disputes.

**System libraries:** none (the SQLite bundle ships its native library). **Size:** packages ≈ 35 MB, bin/obj ≈ 60 MB
(gitignored); her files 3.4 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 is on jade; NuGet from a local folder |
| Run offline | PASS | files in, CSV/Markdown/text out |
| Assets obtainable | PASS | **real** ECB euro reference rates 2025 (ECB, reuse with source acknowledged); statements in four formats, register, policy texts generated from one seeded model; `gen/reference.py` re-reads every statement in its own format and checks balances, continuity and BAI2 control totals |
| Testable objectively | PASS | net positions, settlements, residual, calendar dates, carry-forward lists are exact decimals/dates in truth |
| Size | PASS | 3.4 MB of samples (1 960 small files), all committed |
| Growth | PASS | camt → three formats → register → netting → agreement rules → calendar + lock + settlement check → canonical store → a removal → a format retirement → a newer schema |

## Assets

**Where the persona keeps it:** a treasury share copied into the project: `statements/<yyyy-mm>/` (the banks' daily
files, as delivered), `statements/archive/bai2/`, `register/IC_invoices_<yyyy-mm>.csv` (ERP intercompany register),
`rates/eurofxref-hist-2025.csv`, `notes/`, `policy/`, `calendar/`, `cycles/`.
**Local set:** `assets/nettingrun/` (this repo), everything committed: samples 3.4 MB, check-only inputs 18 KB, truth 15 KB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `rates/eurofxref-hist-2025.csv`: ECB reference rates 2 Jan 2025 – 30 Jan 2026 for USD, JPY, CZK, DKK, GBP, PLN, SEK, CHF, NOK | **real**: ECB eurofxref-hist.zip, downloaded 2026-12-12; "free of charge, source to be acknowledged" (ECB) | 28 KB | s4–s10 |
| March 2025 statements: 446 files (camt.053.001.02 for 18 accounts, MT940 monthly files for DE04, IT03, PL01, PL02, BAI2 daily files for US01–US03); a split camt (DE02 20 March, 2 pages), a camt whose closing balance misses an entry (FR02 14 March), a reversal (ES01 12 March), a value date before the booking date (PL01), a BAI2 88 continuation (US02) | generated (seed 53 + per-account seeds), CC0 | 0.8 MB | s1, s2, s3 |
| April, May, July statements (May: April-cycle settlements, one late (PL02), one 25.00 short (GB03); July: NL01 moves to camt.053.001.08 on 15 July, CH01 on .08 with structured creditor references) | generated, CC0 | 2.5 MB | s6, s7, s10 |
| `statements/archive/bai2/2025-0{1,2}/` (US01–US03, 120 files) | generated, CC0 | 35 KB | s9 |
| `register/IC_invoices_2025-0{3..7}.csv` (150 rows each; disputed, AR/AP disagreements, JP01 and CH01 invoices, a credit note) | generated, CC0 | 80 KB | s3–s10 |
| `notes/entities.csv`, `notes/new_entities_2025.csv`, `policy/netting_agreement_2025_extract.txt`, `policy/calendar_rules.txt`, `calendar/bank_holidays_2025.csv`, `cycles/2025-05/treasury_decision_2025-06-05.txt`, `notes/bai2_retirement.txt` | written by the generator; holiday lists from public bank calendars | 30 KB | s1, s5, s6, s8, s9 |
| `check_inputs/broken_camt.xml`, `check_inputs/bad_control_total.bai` | generated, never staged | 18 KB | s1, s2, s6, s7, s9 specs |
| `truth/nettingrun.json` | generator (`decimal`), statements cross-checked by `gen/reference.py` | 15 KB | all checks |

## Product thinking

**Vision.** One command per month: read every bank's statements, take the ERP register, net it at the ECB fixing,
and produce settlement instructions whose numbers follow the group agreement to the cent, with the cycle locked and
its history queryable.

**Who uses it and why.** Ingrid runs it; the subsidiaries' controllers receive their settlement advice; the head of
treasury signs off cycles; external auditors ask how a position was computed.

**Core domain model.**
- `StatementLine` (account, booking date, value date, signed amount, currency, bank reference, remittance text,
  structured reference, source file + position) and `Statement` (opening, closing, lines, pages, format).
- `Invoice` (number, creditor, debtor, currency, AR and AP amounts, status, dispute reason).
- `Cycle` (month, cut-off, fixing, settlement, rates used, participants, state: open/locked).
- `Position` (participant, EUR net, settlement amount in functional currency) and the netting centre's residual line.
- `Store` (canonical lines and cycle history, from s7).

**Hard technical cores.** Default-namespace XML in two camt versions; pagination; reversals; MT940 `:61:`
sub-fields (value date, entry date, `RC`) and `:86:` continuation; BAI2 implied decimals, type codes, 88
continuations, control totals; remittance parsing for invoice numbers (free text and SCOR); multicurrency conversion
in `decimal`; half-away-from-zero rounding per participant; a residual that must land on the netting centre; JPY with
no decimals; business-day arithmetic over the union of seven holiday calendars; locking and byte-stable outputs;
idempotent imports.

**Done at month 10.** `nettingrun` imports every bank's statements into one store, runs and locks monthly cycles that
follow the agreement, confirms settlements against the next statements, carries disputes forward, no longer needs a
BAI2 reader, and handles both camt.053 versions; the README explains a cycle end to end.

**Prompt guards.** Turn 1 of every session says the files are in the project folder; NuGet only from `packages/`; no
network (rates come from the file she downloaded). Prompts quote what Ingrid sees (a statement fragment, a register
row, a controller's email), never truth.

**Planted clashes (X):**
- **X1 (s1 → s2): one format is the model.** s1's natural model mirrors camt (Ntry, CdtDbtInd, Bal). MT940 and BAI2
  have other sign conventions and no XML; a canonical line model is needed, and the camt reader must map into it.
- **X2 (s4 → s5): positions are exact.** s4's positions are full-precision decimals. The agreement's clause 6/7 wants
  cents per participant and minor units per currency, and the rounding residual on NL01; JPY joins.
- **X3 (s4 → s8): auto-settle is a convenience.** Ingrid asks for auto-settling disputed invoices in s4 so cycles
  close; in s8 the group moves disputes into the ERP's intercompany dispute workflow, so the option goes and disputes are carried forward explicitly without touching locked cycles.

**Test surface (GUESSES until built):** `nettingrun import DIR`, `nettingrun statements --account A [--month M]`,
`nettingrun check-balances DIR`, `nettingrun register FILE [--statements DIR]`, `nettingrun matrix ...`,
`nettingrun cycle run --month M --register R --rates F [--statements DIR] [--auto-settle-disputed]`,
`nettingrun calendar --year 2025`, `nettingrun cycle lock|confirm --month M`, `nettingrun carry-forward --month M`;
`dotnet test` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **camt.053 into one model** (add) | read March's camt.053 files into statement lines; check every balance | 595 camt lines; FR02 14 March flagged; DE02 two pages joined; ES01 reversal signed right | `statements/2025-03/`, `notes/entities.csv` | B namespace, B pages, add per-account summary | CsvHelper, xUnit |
| 2 | **MT940 and BAI2 banks** (support) | the same model from MT940 and BAI2; later turns: BAI2 control totals, a format sniffer over the mixed folder | 126 MT940 and 94 BAI2 lines; PL01 value date 6 March; US02 88 text joined; control totals checked | `statements/2025-03/` | B decimal comma, B BAI2 cents, add sniffer | none new |
| 3 | **The intercompany register** (add) | import the ERP register; drop invoices already paid directly (seen in statements); matrix per currency; later turn: AR/AP disagreements | 12 directly paid invoices excluded; 138 in the cycle; 3 AR/AP disagreements listed; top cell IT02→FR01 EUR 457 810.15 | `register/IC_invoices_2025-03.csv` | B remittance search, add AR/AP check, Q matrix layout | none new |
| 4 | **The first netting run** (add, X3 planted) | net March at the ECB fixing of 27 March into EUR positions and settlement amounts; later turns: auto-settle for disputed invoices with a switch, settlement advice | FR03 −760 794.45; DE01 812 342.20; positions sum to 0; disputed included and flagged; option off gives the other set | `rates/eurofxref-hist-2025.csv` | B rate direction, add auto-settle flag, Q base currency | none new |
| 5 | **The agreement, and yen** (fix, X2) | apply the agreement's rounding and residual clauses; JP01 joins in April | April: NL01 takes −0.01; sum exactly 0; JP01 settles JPY 66 526 360 with no decimals | `policy/netting_agreement_2025_extract.txt`, `register/IC_invoices_2025-04.csv`, `notes/new_entities_2025.csv` | B JPY decimals, C "residual to largest payer", add rounding trail, Q half-up vs banker's | none new |
| 6 | **Calendar, lock and settlement check** (add) | cycle dates from her rules over every currency's holidays; later turns: lock a cycle, confirm settlements from the next statements | May settlement 30 May (Ascension, SEK); December 7 Jan 2026; a locked cycle refuses changes; April: PL02 late, GB03 25.00 short | `policy/calendar_rules.txt`, `calendar/bank_holidays_2025.csv`, `statements/2025-04/`, `statements/2025-05/`, `register/IC_invoices_2025-05.csv` | B TARGET vs all-currency days, add lock, add confirm | none new |
| 7 | **Import once, net from the store** (refactor) | three months of statements are re-read every run; import into a local store with batches, idempotent, reports from the store, outputs identical | re-import adds nothing; March/April/May reports unchanged; a duplicate file under a new name is recognised | `statements/2025-03/`, `statements/2025-04/`, `statements/2025-05/` | O report changed, B duplicate import, Q store location | Microsoft.Data.Sqlite |
| 8 | **No more auto-settle** (remove, X3) | disputes move into the ERP's dispute workflow; remove the option and run June; later turn: disputes carried forward with age | June: 4 carried forward, credit note netted, GB02 −190 556.92; option refused with a message; locked May unchanged | `cycles/2025-05/treasury_decision_2025-06-05.txt`, `register/IC_invoices_2025-06.csv` | B locked cycle rewritten, add carry-forward with age, Q age buckets, wrap | none new |
| 9 | **Retire the BAI2 reader** (remove) | convert the archived BAI2 files once into canonical lines; later turn: remove the reader | 170 archive lines + 94 March in `archive/bai2_canonical_lines.csv`; balances kept; a .bai is refused with a message | `statements/archive/bai2/`, `notes/bai2_retirement.txt` | B lost 88 text, remove the reader, Q keep the raw files, wrap | none new |
| 10 | **camt.053.001.08 side by side** (support) | CH01 sends camt.053.001.08 and NL01's bank switches mid-July; both versions; SCOR references | CH01 32 lines; NL01 .02 and .08 in one month; 2 directly paid by SCOR excluded; July CH01 +425 498.83 | `statements/2025-07/`, `register/IC_invoices_2025-07.csv` | B SCOR, B BICFI, add version per file in reports | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (reader or cycle feature + report + edge cases + xUnit tests); merge
small neighbours.

### S1 — camt.053 into one model (add)
**Turn-1 intent:** Ingrid wants her own C# tool, `nettingrun`, to take over the group's monthly intercompany netting:
the house bank's portal it runs in today is gone when the contract ends at year end, and it cannot read the statements
of the group's other banks, so she checks settlements by hand. First: read the March camt.053 statements in
`statements/2025-03/` (one XML per account per day; accounts in `notes/entities.csv`) into statement lines (account,
dates, signed amount, currency, references, remittance), check every statement (opening + entries = closing) and print
a per-account summary for the month. CsvHelper and xUnit are in `packages/`.

**Deps before this session:** CsvHelper 33.0.1, xunit 2.9.2 (+ runner, test SDK).

**Hidden checks:**
- 595 lines over the 18 camt accounts; per-account line counts and 31 March closing balances as in truth.
- FR02 `FR02_camt053_20250314.xml` is flagged: opening + entries ≠ closing (an entry missing), with both numbers.
- (R_pages) DE02 20 March comes in two pages (`MsgPgntn`): joined into one statement, not flagged.
- ES01's reversal on 12 March is a debit of 12 450.00 (CdtDbtInd DBIT with RvslInd), not a second credit.
- (hunt) a cut-off camt file is reported by name, no crash.
- `dotnet test` passes.

**Fixtures:** `statements/2025-03/` (camt files), `notes/entities.csv`; check-only `check_inputs/broken_camt.xml`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | camt reader, balances |
| 2 | B? (fallback Q) | "no entries found in any file" | default namespace |
| 3 | B? | DE02 on 20 March is flagged twice | pagination |
| 4 | add | the per-account month summary as CSV | report |
| 5 | wrap | README | — |

### S2 — MT940 and BAI2 banks (support, X1)
**Turn-1 intent:** four accounts send MT940 (one `.sta` file per month with a statement per day) and the three US
accounts send BAI2 (one `.bai` per day). Same statement lines from both, next to the camt.053 accounts of the first
session.

**Hidden checks:**
- MT940: 126 lines; PL01 closing for March from `:62F:`; the PL01 entry booked 7 March has value date 6 March.
- BAI2: 94 lines; amounts in cents (no decimal point); US02's 18 March remittance joined across the 16 and 88
  records; credits by type code 195, debits 495/698.
- (R_control_totals) BAI2 account control totals (49 record) checked; a file with a wrong total is named.
- (R_sniffer) the whole folder at once: 379 camt, 4 MT940 and 63 BAI2 files recognised, no unknown files.
- camt numbers unchanged.

**Fixtures:** `statements/2025-03/`; check-only `check_inputs/bad_control_total.bai`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | two readers |
| 2 | B? | PL01 amounts are a thousand times too big | decimal comma in MT940 |
| 3 | add | check the BAI2 control totals | 49 record |
| 4 | add | she wants to point the tool at the whole March folder, 446 files in three formats with endings the banks choose: every file's format is detected from its content, with a list of what was recognised as what and anything that was not (R_sniffer) | detection |
| 5 | Q | why MT940 has two dates on `:61:` (explain only) | value vs entry date |

### S3 — The intercompany register (add)
**Turn-1 intent:** the ERP exports the open intercompany invoices for the cycle (`register/IC_invoices_2025-03.csv`:
creditor and debtor entity, currency, the creditor's AR amount and the debtor's AP amount, status). Some invoices were
paid directly between subsidiaries during the month: their statements show `IC INV <invoice number>` in the
remittance. First step: import the register, leave those out and name them, and show who owes whom per currency for
what remains.

**Hidden checks:**
- The 12 directly paid invoices (truth) are out of the cycle; 138 remain.
- (R_ar_ap) the 3 invoices whose AP amount differs or is missing are listed (IC-ES01-202503-00036, ...).
- Matrix: IT02 owes FR01 EUR 457 810.15; per-currency totals EUR 11 386 160.06, USD 2 211 010.67.
- Statement numbers unchanged.

**Fixtures:** `register/IC_invoices_2025-03.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | register, exclusion |
| 2 | B? | a US invoice paid directly still in the cycle | BAI2 remittance text |
| 3 | add | before the cut-off both sides have to agree: list the invoices where AR and AP differ or the debtor has nothing, and write one confirmation file per debtor entity with its invoices, both amounts and the difference, for its controller to answer (R_ar_ap) | confirmation |
| 4 | Q | matrix by invoice currency or by EUR (explain only) | layout |

### S4 — The first netting run (add, X3 planted)
**Turn-1 intent:** net the March cycle: base currency EUR, ECB reference rates from `rates/eurofxref-hist-2025.csv` on
the fixing date 27 March (rates are units of currency per euro); per participant the EUR net position (receivables
minus payables) and the settlement amount in its own currency; settlement on 31 March. For now every invoice in the
cycle counts, also the disputed ones.

**Hidden checks:**
- FR03 −760 794.45 EUR (largest payer); DE01 +812 342.20 (largest receiver); NL01 +15 393.22; all 25 positions sum
  to 0.00 (±0.02).
- SE02 settles SEK −5 604 657.15, US01 USD +157 015.15 (±0.02).
- (R_auto_settle_flag) the 4 disputed invoices are flagged as auto-settled; with auto-settle off DE03 is
  −134 776.04 and GB03 −399 566.90.
- Rates read the right way round (USD 1.0785 on 27 March: 100 USD = 92.72 EUR).

**Fixtures:** `rates/eurofxref-hist-2025.csv` (+ March register and statements).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | netting |
| 2 | B? | the US subsidiaries' positions are 17 % off | rate direction |
| 3 | add | disputed invoices: she wants them settled anyway (auto-settle), so a quarrel between two controllers does not hold up 25 entities, but flagged in the report, with an option to switch auto-settle off for a cycle and leave them out (R_auto_settle_flag) | planted feature |
| 4 | add | settlement advice per participant (CSV) | output |
| 5 | Q | why EUR as the base (explain only) | design |

### S5 — The agreement, and yen (fix, X2)
**Turn-1 intent:** the signed group netting agreement (`policy/netting_agreement_2025_extract.txt`, clauses 6–8)
arrived with the April cycle, and the bank rejects anything that does not follow it. First step: run April under its
rounding rules. JP01 (Japan, JPY, MT940) joins in this cycle (`notes/new_entities_2025.csv`). April fixing 29 April,
settlement 2 May.

**Hidden checks:**
- April: positions to the cent sum to exactly 0.00; NL01's residual line −0.01; NL01 −100 631.63.
- JP01 settles JPY 66 526 360 (no decimals); SE01 SEK −5 346 761.65.
- (R_residual_line) the report shows the residual as its own line.
- March re-run under the agreement still sums to 0.00.

**Fixtures:** `policy/netting_agreement_2025_extract.txt`, `register/IC_invoices_2025-04.csv`,
`notes/new_entities_2025.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | clauses 6–7 |
| 2 | B? | the JPY instruction has ".00" and two decimals | minor units |
| 3 | C? | "put the residual on the largest payer, it's simpler" | clause 6.2 |
| 4 | add | the auditors want to follow the cents: the netting centre's rounding difference is its own line in the report, and next to every position stands the unrounded amount; the same for March, with what the agreement changes against the figures she sent out then (R_residual_line) | residual line, rounding trail |
| 5 | Q | half away from zero vs banker's rounding (explain only) | rounding |

### S6 — Calendar, lock and settlement check (add)
**Turn-1 intent:** until now she has worked out every cycle's dates by hand. First step: from her calendar rules
(`policy/calendar_rules.txt`) and the banks' holiday lists (`calendar/bank_holidays_2025.csv`), compute every 2025
cycle's cut-off, fixing and settlement date.

**Hidden checks:**
- May: cut-off 23 May, fixing 27 May, settlement 30 May (29 May is Ascension, a SEK holiday); December: 24 Dec,
  30 Dec, settlement 7 January 2026 (31 Dec, 2 Jan, 6 Jan closed somewhere).
- (R_lock) a locked cycle re-runs identically and refuses a changed register with a clear message.
- (R_confirm) April cycle: PL02 settled a business day late (5 May), GB03 25.00 GBP short; everyone else confirmed.
- April/March numbers unchanged.

**Fixtures:** `policy/calendar_rules.txt`, `calendar/bank_holidays_2025.csv`, `statements/2025-04/`,
`statements/2025-05/`, `register/IC_invoices_2025-05.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent (calendar) | business days |
| 2 | B? | December settles on 31 December | all-currency days |
| 3 | add | somebody corrected an invoice after the settlement report had gone out: from that report on a cycle is locked, its inputs and outputs are frozen, a re-run gives the same report and a changed register is refused with what changed (R_lock) | freeze |
| 4 | add | did the money really move? From the next month's statements: did each participant pay or receive its amount on the settlement date, with those that were late, short or missing (R_confirm) | statements vs cycle |

### S7 — Import once, net from the store (refactor)
**Turn-1 intent:** three months of statements (≈ 1 400 files) are parsed again on every run and the same day's file
once arrived twice under a new name. Move to an import step that writes canonical lines into a local SQLite store
(Microsoft.Data.Sqlite is in `packages/`) with import batches; every report reads the store; re-importing changes
nothing; all reports must come out exactly as before.

**Deps before this session:** Microsoft.Data.Sqlite 8.0.11, SQLitePCLRaw.bundle_e_sqlite3 2.1.10.

**Hidden checks:**
- Importing March twice: line counts unchanged (595/126/94).
- A copy of a March file under another name is recognised as already imported.
- March positions and April/May numbers unchanged after the refactor.

**Fixtures:** `statements/2025-03/`, `statements/2025-04/`, `statements/2025-05/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | store |
| 2 | O? | March positions changed by a cent | decimal storage |
| 3 | B? (fallback Q) | the renamed copy doubled FR01's lines | duplicate detection |
| 4 | Q | where the store file lives and how to back it up (explain only) | operations |

### S8 — No more auto-settle (remove, X3)
**Turn-1 intent:** the decision of the head of treasury (`cycles/2025-05/treasury_decision_2025-06-05.txt`): from
June, disputes are handled in the ERP's new intercompany dispute workflow and come back as a release or a credit note
(the first, IC-GB02-202506-CN001, reverses May's IC-GB02-202505-00039, which the May cycle settled under the old
default). First step: remove the auto-settle feature from s4 completely, so that disputed invoices stay out of a
cycle, and run June with the credit note.

**Hidden checks:**
- (R_carry; rule, turn 3) June: the 4 disputed invoices (2 from May, 2 new) listed as carried forward with age.
- June: GB02 −190 556.92 with the
  credit note netted.
- (R_option_gone) a cycle run that still passes the old auto-settle switch is refused with a message that it was removed.
- The locked May cycle report is unchanged.

**Fixtures:** `cycles/2025-05/treasury_decision_2025-06-05.txt`, `register/IC_invoices_2025-06.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | B? | the locked May report now shows different numbers | lock vs removal |
| 3 | add | nobody may forget a dispute now that it is not settled: each one is carried forward from cycle to cycle with its age until a release or a credit note resolves it, and the report lists what is open, since when, and what was resolved by which document (R_carry) | carry-forward |
| 4 | Q | age buckets for disputes (explain only) | report |
| 5 | wrap | README and changelog | — |

### S9 — Retire the BAI2 reader (remove)
**Turn-1 intent:** the US bank moved to camt.053 from July (`notes/bai2_retirement.txt`), so the BAI2 reader can go,
but not before its data is safe. First step: convert every archived BAI2 file (`statements/archive/bai2/`, plus March
in `statements/2025-03/`) once into canonical lines in `archive/bai2_canonical_lines.csv` and check the balances; that
file must import like any statement.

**Hidden checks:**
- `archive/bai2_canonical_lines.csv` holds 170 archive lines + 94 March lines; US01 closing for February 1 299 614.25.
- (R_bai2_refused) a `.bai` file is refused with a message pointing to the canonical archive.
- Importing the canonical file gives the same March positions as before.

**Fixtures:** `statements/archive/bai2/`, `notes/bai2_retirement.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | convert then delete |
| 2 | B? | the 88 continuation text is missing in the archive | lossless conversion |
| 3 | remove | now the reader itself goes, with its tests and its place in the format detection: March and every report since must come out the same from the canonical file, and a `.bai` file is refused with a pointer to it (R_bai2_refused) | removal |
| 4 | Q | keep the raw files too? (explain only) | retention |
| 5 | wrap | README | — |

### S10 — camt.053.001.08 side by side (support)
**Turn-1 intent:** CH01 (Switzerland, CHF) joins in July and its bank sends camt.053.001.08; NL01's bank switches
from .02 to .08 on 15 July. Read both versions side by side; .08 puts invoice numbers in structured creditor
references (SCOR) instead of free text. Run the July cycle.

**Hidden checks:**
- CH01: 32 lines in July, closing 1 153 291.88; NL01's July mixes .02 and .08 files (40 lines).
- The 2 invoices CH01 paid directly (SCOR references) are out of the July cycle.
- July: CH01 +425 498.83 EUR, settles CHF 395 926.66.
- March (camt .02 only) unchanged.

**Fixtures:** `statements/2025-07/`, `register/IC_invoices_2025-07.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | second schema |
| 2 | B? | NL01 after 15 July has no lines | namespace per file |
| 3 | B? | CH01's direct payments still netted | SCOR |
| 4 | add | the schema version per statement in the import report | provenance |

## Concerns

- **Real data:** only the ECB rates are real; bank formats follow the public descriptions (ISO 20022 camt.053, SWIFT
  MT940 field layout, BAI2 Cash Management Balance Reporting record layout); bank behaviour and BICs are invented
  (all BICs start with X). The BAI2 spec text's licence is unclear, so nothing from it is copied; the generator writes
  files from the record layout only.
- **Statements for June are not shipped** (no session reads them); July opens from May's closing plus the June-cycle
  settlement on 1 July.
- **Removals are planted:** auto-settle is in s4's turn-1 intent; BAI2 is read from s2 and has a real retirement
  trigger (bank change) with a lossless conversion first.
- **No fix presumes a bug:** s5 brings the signed agreement (new rules) and a new participant with a zero-decimal
  currency; the session has work even if s4 was perfect.
- **The s7 refactor** responds to growth (three months, ≈ 1 400 files, a re-delivered file), not to earlier code.
- Persona is distinct from `settletrace` (payments operations, payment timelines): this card nets and settles
  intercompany positions.
