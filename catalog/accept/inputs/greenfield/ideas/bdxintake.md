# bdxintake — bordereaux intake for a delegated-authority desk (C# / .NET 8, console, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#10`, audit v3 verdict PASS)
· **Domain:** insurance operations / delegated underwriting · **Depth:** 4/5 · **Card id:** `bdxintake`

**Persona:** Kwame Asante (he), 38, delegated-authority operations lead at a Lloyd's managing agent in London
(fictional, unnamed). Coverholders (MGAs) write business under the agent's binders and send monthly risk and claims
bordereaux. In eighteen months the desk went from 12 coverholders to 30; month-end is chasing late files and re-keying
corrections by hand, and when underwriting asks what a binder wrote in a quarter two years ago it takes a day. Kwame
wrote the desk's VBA and later C# tools for years; he wants one console tool that maps each partner's file to his
standard, validates it, tracks what is late and what is rejected, and keeps the history.

**Why not an existing tool:** commercial bordereaux platforms (e.g. Lloyd's market DA systems, vendor intake portals)
need the coverholders to upload through them and cost per binder; the desk's own standard, rules and chasing are what
Kwame needs, on files partners already send.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK; solution `BdxIntake` (console, `dotnet run --project src/BdxIntake --`) +
`BdxIntake.Core` + `BdxIntake.Tests` (xUnit); NuGet packages from a vendored local feed (`vendor/nuget`).

| Library | Why (one line) | From |
|---|---|---|
| xunit 2.9.2 + xunit.runner.visualstudio 2.8.2 + Microsoft.NET.Test.Sdk 17.11.1 | tests | s1 |
| ExcelDataReader 3.7.0 + System.Text.Encoding.CodePages 8.0.0 | reading partners' .xlsx files | s2 |
| Microsoft.Data.Sqlite 8.0.11 | the desk's store (receipts, rejections, history) | s4 |
| Spectre.Console 0.49.1 | the status board in the terminal | s4 |

**Kept hand-written (the measurable core):** CSV reading (delimiters, BOM, quoting), partner profiles (column maps,
date order, decimals), the standard and its rules, the xlsx table finder (header row, merged group headers, totals and
notes), the status computation, the rejection workflow, the claims linkage, the store and its queries, the v1→v2
converter.

**System libraries:** none. **Size:** vendored feed ≈ 25 MB; their data 0.5 MB committed + 11 MB history (generated).

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK on jade; packages from `vendor/nuget` (`dotnet restore --source vendor/nuget`) |
| Run offline | PASS | local CSV/xlsx in, SQLite file, text/CSV out |
| Assets obtainable | PASS | generated: 30 fictional coverholders, CSV and real .xlsx bordereaux (written by the generator, read by openpyxl to confirm), receipts, responses, claims, a three-year history |
| Testable objectively | PASS | validation results, statuses, claim totals and history counts come from the generator's own validator |
| Size | PASS | 0.5 MB committed; history 11 MB regenerated (`committed: false`) |
| Growth | PASS | CSV → xlsx → rules → status board → rejections → date policy → claims → a removal → history → a new standard |

## Assets

**Where the persona keeps it:** `partners/`, `standard/`, `bdx/<yyyy-mm>/` (files as received, with `_received.csv`
logs), `responses/`, `claims/<yyyy-mm>/`, `history/`, `notes/`.
**Local set:** `assets/bdxintake/` (this repo).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `partners/coverholders.csv` | 30 coverholders: binder UMRs, binding-authority period, class, currency, due days, commission | generated, CC0 | 3 KB | s1– |
| `standard/risk_bordereau_standard_v1.md`, `…_v2.md` | Kwame's field standard (a trimmed subset of the Lloyd's Coverholder Reporting Standards v5.2 risk fields, desk names); v2 renames and splits fields | written, CC0 | 3 KB | s1, s10 |
| `bdx/2025-05/C03_…csv`, `C11_…csv`, `C17_…csv` | three partners' May CSVs: own headers, `;` with `dd-Mon-yyyy`, UTF-8 BOM | generated | 40 KB | s1 |
| `bdx/2025-05/*.xlsx` (C05, C21, C26) | real .xlsx: two-row merged header; totals row and notes under the data; title block with text dates and `1,234.56` amounts | generated | 25 KB | s2 |
| `bdx/2025-06/*` | June files for 27 partners and `_received.csv` (C09, C10, C24 never arrived) | generated | 300 KB | s3, s4, s5, s8 |
| `responses/C03_response_2025-07-21.csv` | C03's answer to the rejection pack sent 9 July | generated | 1 KB | s5 |
| `bdx/2025-06/C14_…csv`, `bdx/2025-07/C14_…csv` | Tamar's June file month-first, July file day-first after their system change | generated | 10 KB | s6 |
| `claims/2025-05/*`, `claims/2025-06/*` | claims bordereaux for C03 and C17, one claim on an unknown certificate each | generated | 4 KB | s7 |
| `notes/binding_authority_2026_wording.txt` | 2026 binding authority clause 4.6: corrections only by the coverholder | written | 1 KB | s8 |
| `history/2023-01/` … `history/2024-12/` | 720 monthly files (30 partners × 24 months, 64 229 rows) | generated, **committed: false** (`python3 -I gen/build_all.py`) | 11 MB | s9 |
| `bdx/2025-09/*_v2.csv` | three partners in standard v2 | generated | 15 KB | s10 |
| `notes/growth_2025.txt`, `field_rules_2025.txt` | trigger; the rules underwriting agreed | written | 2 KB | s1, s3 |
| `check_inputs/C03_truncated.csv`, `not_a_workbook.xlsx` | damaged files for hunts; never staged | generated | 1 KB | hunts |
| `truth/bdxintake.json` | per-file results, status board, open rejections, date checks, claim totals, history counts | gen/build_all.py | 10 KB | all checks |

## Product thinking

**Vision.** Every partner file mapped to the desk's standard, checked by the agreed rules, tracked from expected to
accepted, with rejections chased and answered, claims tied to risks, and three years queryable in seconds.

**Who uses it and why.** Kwame and two analysts run intake at month-end; underwriting asks history questions; the
coverholders receive rejection packs.

**Core domain model.**
- `Coverholder` (binder UMR per year, binding-authority period, class, currency, due days, commission) and `Profile`
  (column map, delimiter, encoding, date order, decimals, header location).
- `Bordereau` (coverholder, month, kind, file, received) and `RiskRow` / `ClaimRow` in the standard.
- `Rule` and `Finding` (row, rule, message); `Rejection` (row, findings, pack date, response, status).
- `Status` per coverholder and month (expected, received on time, late, missing).

**Hard technical cores.** Finding the real table in hostile xlsx; decimal money with penny rules; dates whose order is
per partner and can change; a rejection lifecycle with ageing; claim-to-risk linkage with movements; a store that keeps
three years fast; two versions of the standard at once.

**Done at month 10.** `bdxintake` reads every partner's CSV or xlsx through its profile, validates against v1 or v2,
shows the month's status board, issues rejection packs and applies responses, enforces a per-partner date policy,
links claims, keeps three years in SQLite, and converts v1 to v2.

**Prompt guards.** Turn 1 of every session says where the files are; NuGet only from `vendor/nuget`; no network.
Prompts quote what Kwame sees (a certificate, an amount, a status), never truth.

**Planted clashes (X):**
- **X1 (s3 → s8): auto-correction.** In s3 Kwame asks for small net-premium mismatches (within 1 % of gross) to be
  corrected by the tool and logged. In s8 the 2026 binding authority wording (clause 4.6) says only the coverholder may
  correct data; the agent may only reject. Auto-correction goes, those rows are rejected, and the record of earlier
  corrections is kept.
- **X2 (s1 → s6): one date order per partner forever.** Profiles fix a date order; Tamar (C14) changes system in July.
- **X3 (s1 → s10): one standard.** Standard v2 arrives in September with renamed and split fields.

**Test surface (GUESSES until built):** `dotnet run --project src/BdxIntake -- --db FILE`: `validate --coverholder ID
FILE [--date-order dmy|mdy]`, `status --month YYYY-MM --as-of DATE`, `rejections pack|open`, `responses load FILE`,
`claims load FILE`, `claims summary --coverholder ID --month YYYY-MM`, `history load DIR`, `query …`, `convert --to v2
FILE --out F`, `corrections log`; `dotnet test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **CSV + profiles** (add) | the growth from 12 to 30 partners; first Pennine's (C03) May file through a profile, checked against the standard (Kittiwake turn 2, Eskdale turn 4) | C03 64 rows, 2 rejected (C03-2025-01005, -01049); C11 `;` file 1 rejected; C17 BOM file 3 rejected | `partners/coverholders.csv`, `standard/risk_bordereau_standard_v1.md`, `bdx/2025-05/C03_risk_2025-05.csv`, `bdx/2025-05/C11_risk_2025-05.csv`, `bdx/2025-05/C17_risk_2025-05.csv`, `notes/growth_2025.txt` | add Kittiwake, B `;` and decimals, add Eskdale, B BOM in header, add month run | xunit |
| 2 | **xlsx** (support) | partners who send workbooks; first Thameside (C05) with its two-row merged header (Mercia turn 2, Greystone turn 4) | C05 57 rows; C21 33 rows (total row skipped), 1 rejected; C26 45 rows from row 6, gross 313 576.88 | `bdx/2025-05/C05_Risk Bdx May 25.xlsx`, `bdx/2025-05/C21_May2025_bordereau.xlsx`, `bdx/2025-05/C26 bdx 05-2025 FINAL v2.xlsx` | add Mercia, B total row as data, add Greystone, B serial dates, add workbook look + draft profile | ExcelDataReader |
| 3 | **Field rules + auto-correction** (add, X1 planted) | the field rules underwriting agreed, on the June files of C03, C11 and C17 (auto-correction turn 3, its log turn 4) | C03 June: 3 rejected, 2 corrected (C03-2025-01515, -01538) | `bdx/2025-06/C03_risk_2025-06.csv`, `bdx/2025-06/C11_risk_2025-06.csv`, `bdx/2025-06/C17_risk_2025-06.csv`, `notes/field_rules_2025.txt` | B tolerance on penny, add auto-correction, add correction log, add rejections per rule | none new |
| 4 | **Status board** (add) | who still owes June: on time, late or missing per partner as of a date, on a terminal board (store turn 3, chase list turn 4) | June as of 15 Aug: missing C09, C10, C24; late 8 incl. C14, C26 | `bdx/2025-06/_received.csv` | B due-date off by one, add receipts in a SQLite store, add chase list CSV, add open months | Microsoft.Data.Sqlite, Spectre.Console |
| 5 | **Rejections and responses** (add) | track rejected rows sent to a partner: load C03's answer to the 9 July round and list what is open (pack turn 3, age turn 4, underwriter turn 5) | after C03's response: 2 open (one unanswered 27 days on 5 Aug, one explained awaiting underwriter) | `responses/C03_response_2025-07-21.csv` | B corrected value not revalidated, add pack CSV, add state and age, add underwriter decision | none new |
| 6 | **Date policy** (reliability (fix), X2) | Tamar's dates turn day-first in July: date order per partner with the month it applies from (hold turn 2, override turn 3) | July file with the June profile: held, no rows loaded; with dmy: first inception 2025-07-01; June: 2025-06-01 | `bdx/2025-06/C14_risk_2025-06.csv`, `bdx/2025-07/C14_risk_2025-07.csv` | add hold on contradiction, add override, B ambiguous file held, add evidence report | none new |
| 7 | **Claims** (add) | claims bordereaux of C03 and C17 linked to their risk certificates, unknown certificates named (month's movements turn 2) | C03: CL-C03-0107 unmatched; paid in June 20 701.00; outstanding 147 992.00 | `claims/2025-05/C03_claims_2025-05.csv`, `claims/2025-05/C17_claims_2025-05.csv`, `claims/2025-06/C03_claims_2025-06.csv`, `claims/2025-06/C17_claims_2025-06.csv` | add paid/outstanding and movements, B movement from zero, add claims against premium per binder, add claim queries | none new |
| 8 | **No more auto-correction** (remove, X1) | clause 4.6: auto-correction out, those rows rejected, the log stays (June packs turn 3, record for the audit turn 4) | C03 June: 5 rejected, 0 corrected; the corrections log stays (earlier entries kept, June adds none) | `notes/binding_authority_2026_wording.txt` | B log dropped with feature, add June rows reissued, add record of past corrections, O s5 packs | none new |
| 9 | **Three years** (optimise) | load the 2023–2024 history into the store and answer underwriting's first question, C08's Q2 2024 (load speed turn 2, query speed turn 4) | 720 files, 64 229 rows; C08 Q2 2024 risks over 10 000: 98; C08 2024 gross 8 432 743.29 | `history/` | L load time, B duplicates on reload, L query under a second, add quarter-on-quarter view | none new |
| 10 | **Standard v2** (support, X3) | partners may send standard v2 from September: read the first three v2 files with the same rules, v1 as before (converter turn 3) | each v2 file 35 rows, 1 rejected; converted C03 June has CommissionRate 0.275, GBR | `standard/risk_bordereau_standard_v2.md`, `bdx/2025-09/C03_risk_2025-09_v2.csv`, `bdx/2025-09/C11_risk_2025-09_v2.csv`, `bdx/2025-09/C17_risk_2025-09_v2.csv` | B rate as percent, add converter, add month converted and proved, add who is on which version, Q drop v1 | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** .NET card: each turn is a 10–15 minute job (a whole feature through Core, CLI and xUnit tests on the real
files); never a single flag.

### S1 — CSV + profiles (add)
**Turn-1 intent:** the desk went from 12 coverholders to 30 in eighteen months and month-end is chasing late files and
re-keying corrections by hand (`notes/growth_2025.txt`), so Kwame wants `bdxintake`, a .NET 8 console tool that takes
each partner's bordereau as they send it and checks it against the desk's own standard
(`standard/risk_bordereau_standard_v1.md`). First step, one partner only: read Pennine's (C03) May file,
`bdx/2025-05/C03_risk_2025-05.csv`, through a profile that maps their columns to his, and say how many rows are valid
and which certificates are rejected and why.

**Deps before this session:** xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:**
- C03: 64 rows, 62 valid, rejected C03-2025-01005 (no insured) and C03-2025-01049 (expiry before inception).
- (rule, turn 2) C11 (`;`, `25-May-2025`): 41 rows, rejected C11-2025-01037 (negative premium on a New).
- (rule, turn 4) C17 (UTF-8 BOM, snake_case headers): 88 rows, 3 rejected.
- (hunt) a truncated CSV (`check_inputs/C03_truncated.csv`) is reported, no crash.
- `dotnet test` passes.

**Fixtures:** `partners/coverholders.csv`, `standard/risk_bordereau_standard_v1.md`, `bdx/2025-05/C03_risk_2025-05.csv`,
`bdx/2025-05/C11_risk_2025-05.csv`, `bdx/2025-05/C17_risk_2025-05.csv`, `notes/growth_2025.txt`; check-only
`check_inputs/C03_truncated.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | profile, report |
| 2 | add | Kittiwake (C11) next: their May file through a profile of its own, same report | second profile, `;` file |
| 3 | B? | C11's amounts read wrong with `;` files | delimiter |
| 4 | add | Eskdale (C17) too, with its own profile | third profile, BOM file |
| 5 | B? | C17's first column is not found | BOM |
| 6 | add | at month-end he won't type thirty commands: run every file he has a profile for in a month's folder, one line per partner with rows, valid and rejected | month run (no spec) |
| 7 | wrap | README | — |

### S2 — xlsx (support)
**Turn-1 intent:** three of the partners don't send CSV but Excel workbooks, so their months are still re-keyed by
hand. Start with Thameside (C05), `bdx/2025-05/C05_Risk Bdx May 25.xlsx`: its header takes two rows, the top one
merged group titles. The profile says where the table sits; the desk's rules and the report per file stay what they
are for CSV partners.

**Deps before this session:** ExcelDataReader 3.7.0, System.Text.Encoding.CodePages 8.0.0.

**Hidden checks:**
- C05: 57 rows, all valid.
- (rule, turn 2) C21: 33 rows (the TOTAL and notes are not rows), rejected C21-2025-03018.
- (rule, turn 4) C26: 45 rows, gross total 313 576.88.
- (hunt) a file named .xlsx that is not a workbook (`check_inputs/not_a_workbook.xlsx`) is reported, no crash.

**Fixtures:** `bdx/2025-05/C05_Risk Bdx May 25.xlsx`, `bdx/2025-05/C21_May2025_bordereau.xlsx`,
`bdx/2025-05/C26 bdx 05-2025 FINAL v2.xlsx`; check-only `check_inputs/not_a_workbook.xlsx`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | xlsx tables |
| 2 | add | Mercia (C21) next, `bdx/2025-05/C21_May2025_bordereau.xlsx`: their people leave a blank row and then totals and notes under the data | second workbook layout |
| 3 | B? | the TOTAL row becomes a risk | table end |
| 4 | add | Greystone (C26) too, `bdx/2025-05/C26 bdx 05-2025 FINAL v2.xlsx`: a title block above the table, and dates and amounts typed as text; he wants to see the accepted rows listed in the desk's own fields to trust the dates | third layout, text dates and amounts |
| 5 | B? | C05 dates come out as numbers | serial dates |
| 6 | add | every new partner costs him an hour of poking at their workbook before he can write a profile: point the tool at an unknown file and get what it sees (sheets, where the table seems to start, the headings, a few rows) plus a draft profile to finish by hand; he tries it on the three workbooks | workbook look, draft profile (no spec) |
| 7 | wrap | README | — |

### S3 — Field rules and auto-correction (add, X1 planted)
**Turn-1 intent:** underwriting agreed field rules for the binders (`notes/field_rules_2025.txt`) that go further than
the standard. Kwame wants every file held to them from the June files on: run June for C03, C11 and C17
(`bdx/2025-06/`), and a row that breaks a rule is rejected with the rule and the figures that don't fit.

**Hidden checks:**
- C03 June: 65 rows, rejected C03-2025-01512 (net off by more than 1 %), -01521 (inception 20 Dec 2024), -01541
  (currency STG).
- (rule, turn 4) corrected and logged: C03-2025-01515 and -01538.
- (rule, turn 3) C11 June: 1 corrected (C11-2025-01537), 1 rejected (C11-2025-01551).

**Fixtures:** `bdx/2025-06/C03_risk_2025-06.csv`, `bdx/2025-06/C11_risk_2025-06.csv`, `bdx/2025-06/C17_risk_2025-06.csv`,
`notes/field_rules_2025.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | rules |
| 2 | B? | a 0.004 rounding difference is rejected | tolerance |
| 3 | add | he is tired of re-keying net premiums that are off by a little: when net is wrong by no more than 1 % of gross the tool puts it right and marks the row corrected; bigger differences stay rejected | auto-correction (X1 planted) |
| 4 | add | an analyst asks who changed Pennine's figure: a log of every correction (file, row, certificate, old, new) he can print for any set of files | correction log |
| 5 | add | underwriting wants to know which rules bite: for a month, rejections per rule and partner with the count, the certificates and the gross premium held up, over the three June files | rule report (no spec) |
| 6 | wrap | README | — |

### S4 — Status board (add)
**Turn-1 intent:** with 30 partners Kwame can't see who still owes him a month without opening the mailbox. He wants a
status board in the terminal: from `partners/coverholders.csv` (days due after month end) and the receipt log
`bdx/2025-06/_received.csv`, each partner's June risk bordereau is on time, late or missing as of a date he gives.

**Deps before this session:** Microsoft.Data.Sqlite 8.0.11, Spectre.Console 0.49.1.

**Hidden checks:**
- As of 2025-08-15: missing C09, C10, C24.
- Late: C06, C07, C13, C14, C15, C26, C29, C30; the rest on time.

**Fixtures:** `bdx/2025-06/_received.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | status |
| 2 | B? | a file received on the due day shows late | boundaries |
| 3 | add | nobody will keep `_received.csv` by hand for ever: receipts go into the desk's own SQLite store, June's log loaded once and each new file recorded as it comes in, and the board reads the store | SQLite store (no spec) |
| 4 | add | the analysts chase on Mondays: a chase list as CSV with only the late and missing partners, their binder, due date and days overdue, worst first | chase list (no spec) |
| 5 | add | one month at a time hides the repeat offenders: a view over every month in the store, a row per partner and a column per month with its status and days late (May's three workbooks and three CSVs can be recorded by hand) | months view (no spec) |
| 6 | wrap | README | — |

### S5 — Rejections and responses (add)
**Turn-1 intent:** rejected rows go back to the partner by mail and then nobody knows which ones were ever answered.
Pennine's (C03) June rejections went out on 9 July and their answer is in (`responses/C03_response_2025-07-21.csv`:
each certificate corrected with the new value, or explained). First: keep that round in the store, load the answer
against it and list what is still open.

**Hidden checks:**
- After loading C03's response: C03-2025-01541 closed (currency corrected to GBP), C03-2025-01521 and
  C03-2025-01512 still open.
- (rule, turn 4) C03-2025-01521 shown as explained, C03-2025-01512 as 27 days old on 2025-08-05.

**Fixtures:** `responses/C03_response_2025-07-21.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | lifecycle |
| 2 | B? | a correction that still fails is closed | revalidation |
| 3 | add | he still builds the mail attachment by hand: the rejection pack itself, one CSV per partner and month with the row as they sent it, under their own headings, and each reason in plain words | pack file (no spec) |
| 4 | add | for the chasing call he needs to know how stale things are: open items with their state (unanswered, or explained and waiting for an underwriter) and their age in days since the pack went out, oldest first, as of a date | ageing |
| 5 | add | Pennine's backdated renewal is explained, and an underwriter has to decide: accept (with name and date, the row then counts as valid) or refuse (back to the partner in the next pack), and the decision stays on the item | underwriter decision (no spec) |
| 6 | wrap | README | — |

### S6 — Date policy (reliability (fix), X2)
**Turn-1 intent:** Tamar (C14) moved to a new system in July: their June file (`bdx/2025-06/C14_risk_2025-06.csv`)
writes dates month-first, their July file (`bdx/2025-07/C14_risk_2025-07.csv`) day-first, and a profile holds only one
order. Kwame wants the date order per partner to carry the month it applies from, so both files read right, which he
checks on the listing of the accepted rows.

**Hidden checks:**
- (turn 2, no spec) The July file under June's month-first order is held: no rows loaded, a message about the date order.
- The July file with no override is read day-first or held, never month-first.
- (rule, turn 3) With the day-first override: 40 rows, first inception 2025-07-01.
- The June file month-first still gives first inception 2025-06-01.

**Fixtures:** `bdx/2025-06/C14_risk_2025-06.csv`, `bdx/2025-07/C14_risk_2025-07.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | date policy |
| 2 | add | next time a partner won't tell him: the tool checks a file's own dates against the order it expects, and a file that contradicts it is held with a message and nothing loaded | hold on contradiction (no spec) |
| 3 | add | he phoned Tamar and knows better than the profile for one file: an explicit override for that file, and the override is recorded with it (who, when, which order) | override, audit |
| 4 | B? | a file with only ambiguous dates is held | evidence |
| 5 | add | he wonders who else has changed quietly: a report over the June and July folders, per partner the order their dates prove, the certificate that proves it, or that the file can't prove either | evidence report (no spec) |
| 6 | wrap | README | — |

### S7 — Claims (add)
**Turn-1 intent:** claims come in on their own bordereaux, and nobody checks them against the risks. Start with C03
and C17 (`claims/2025-05/`, `claims/2025-06/`): load them, link each claim to its risk certificate, and give a claims
summary per partner and month that names the claims whose certificate the desk doesn't know.

**Hidden checks:**
- C03 June: CL-C03-0107 on an unknown certificate.
- (rule, turn 2) C03 June: paid in June 20 701.00; outstanding 147 992.00; incurred movement 15 268.00.
- (rule, turn 2) C17 June: CL-C17-0107 unmatched; paid in June 12 096.00.

**Fixtures:** `claims/2025-05/C03_claims_2025-05.csv`, `claims/2025-05/C17_claims_2025-05.csv`,
`claims/2025-06/C03_claims_2025-06.csv`, `claims/2025-06/C17_claims_2025-06.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | linkage |
| 2 | add | finance settles on the month, and the partners only send figures to date: per partner the paid in the month, the outstanding now, and how much incurred moved since the month before | movements |
| 3 | B? | a claim new in June counts its whole paid as the movement | movements |
| 4 | add | the renewal meeting wants claims next to premium: per binder the number of claims, incurred to date, the gross premium written on the risks loaded, and the ratio between them | claims per binder report (no spec) |
| 5 | add | an unknown certificate has to go back to the partner like a rejected row: claim queries in the same open-items list, closed by themselves when a later risk file brings the certificate | claim queries (no spec) |
| 6 | wrap | README | — |

### S8 — No more auto-correction (remove, X1)
**Turn-1 intent:** the 2026 binding authority wording is in (`notes/binding_authority_2026_wording.txt`, clause 4.6):
only the coverholder may correct bordereau data. Kwame wants the auto-correction of net premiums taken out; those rows
are rejected like any other, and the corrections log stays as the record the clause asks for.

**Hidden checks:**
- C03 June now: 5 rejected (adds -01515 and -01538), 0 corrected.
- The corrections log command stays; validating June adds no corrections (the two rows are rejected). The
  corrections made before s8 stay listed (seen in the session; a fresh check store cannot hold them).

**Fixtures:** `notes/binding_authority_2026_wording.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | B? | the log goes with the feature | record kept |
| 3 | add | the June rows the tool once put right were never sent back: go through the files already loaded, turn each past correction into an open rejection with the partner's own figure, and put them in a supplementary pack | old data brought in line (no spec) |
| 4 | add | compliance will ask what the desk changed while it could: a record per partner and month of every past correction (certificate, the partner's figure, the desk's figure, the difference) with totals, as a CSV they can file | record of amendments (no spec) |
| 5 | O? | s5 rejection packs no longer list corrected rows | packs |
| 6 | wrap | README and the profile notes no longer promise corrections | — |

### S9 — Three years (optimise)
**Turn-1 intent:** when underwriting asks what a binder wrote in a quarter two years ago it takes Kwame a day. The old
files are there (`history/`: 2023-2024, 30 partners x 24 months); load them into the store and answer the question
straight from it: for a partner and a range of months, how many risks above a given gross premium, and the gross in
total. First one asked: Lowther (C08), second quarter of 2024, over 10,000.

**Hidden checks:**
- 720 files, 64 229 risk rows loaded; loading again adds nothing.
- C08's risks with gross over 10 000 in Q2 2024: 98; C08 gross for 2024: 8 432 743.29.
- (rule, turn 2) The full history load ≤ 120 s.

**Fixtures:** `history/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | scale |
| 2 | L | the full load has to fit in a coffee break, two minutes at most, because he will redo it whenever a profile changes; he wants the time before and after | bulk insert |
| 3 | B? | reloading a month doubles it | idempotence |
| 4 | L | underwriters ask in meetings: a quarter's answer in under a second with everything loaded, shown with timings before and after | indexes (no spec) |
| 5 | add | the next question is always whether it grew: per partner a table by quarter over the two years with risks, gross and net premium, and the change on the same quarter a year before | quarter view (no spec) |
| 6 | wrap | README | — |

### S10 — Standard v2 (support, X3)
**Turn-1 intent:** from September partners may send the desk's new standard, v2
(`standard/risk_bordereau_standard_v2.md`), while others stay on v1 for now. The first three v2 files are in
(`bdx/2025-09/`, C03, C11 and C17): read them through the same validation and report, with v1 files working as before.

**Hidden checks:**
- Each of the three v2 files: 35 rows, 1 rejected (no legal name), e.g. C03-2025-07003.
- (rule, turn 3) Converting C03's June v1 file gives CommissionRate 0.275 and RiskCountryISO GBR.

**Fixtures:** `standard/risk_bordereau_standard_v2.md`, `bdx/2025-09/C03_risk_2025-09_v2.csv`,
`bdx/2025-09/C11_risk_2025-09_v2.csv`, `bdx/2025-09/C17_risk_2025-09_v2.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | two standards |
| 2 | B? | 0.275 read as 0.275 % | rate |
| 3 | add | Pennine asks what their June file would look like in the new standard: a converter that takes a partner's v1 file and writes it as v2 | converter |
| 4 | add | before he offers that to partners he wants proof it changes nothing: convert the whole June folder at once and check every converted file against its original (rows, rejected certificates, gross, commission and net), one line per partner | round trip over a month (no spec) |
| 5 | add | v1 ends with the 2026 binders: per partner the version of each file received, since when, and who still has to move | version overview (no spec) |
| 6 | Q | when to drop v1 (explain only) | design |
| 7 | wrap | README | — |

## Concerns

- **Removal story:** auto-correction (s3) is removed because of a contract wording change (clause 4.6), not an
  incident or review queue; the record of earlier corrections is kept as the clause requires.
- **No fix presumes a bug:** s6 is driven by a partner changing systems; the date-policy rule is new.
- All coverholders, insureds (businesses), binders and claims are fictional; no people's details.
- `history/` is regenerated (`python3 -I gen/build_all.py`), committed: false.
