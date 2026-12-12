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
| 1 | **CSV + profiles** (add) | map three partners' CSVs to the standard by profile; mandatory-field and date checks; per-file report | C03 64 rows, 2 rejected (C03-2025-01005, -01049); C11 `;` file 1 rejected; C17 BOM file 3 rejected | `partners/coverholders.csv`, `standard/risk_bordereau_standard_v1.md`, `bdx/2025-05/C03_risk_2025-05.csv`, `bdx/2025-05/C11_risk_2025-05.csv`, `bdx/2025-05/C17_risk_2025-05.csv`, `notes/growth_2025.txt` | B BOM in header, B `;` and decimals | xunit |
| 2 | **xlsx** (support) | three partners' workbooks: find the table, merged group headers, totals and notes ignored, text dates and amounts | C05 57 rows; C21 33 rows (total row skipped), 1 rejected; C26 45 rows from row 6, gross 313 576.88 | `bdx/2025-05/C05_Risk Bdx May 25.xlsx`, `bdx/2025-05/C21_May2025_bordereau.xlsx`, `bdx/2025-05/C26 bdx 05-2025 FINAL v2.xlsx` | B total row as data, B serial dates | ExcelDataReader |
| 3 | **Field rules + auto-correction** (add, X1 planted) | the agreed rules; small net mismatches corrected and logged | C03 June: 3 rejected, 2 corrected (C03-2025-01515, -01538) | `bdx/2025-06/C03_risk_2025-06.csv`, `bdx/2025-06/C11_risk_2025-06.csv`, `bdx/2025-06/C17_risk_2025-06.csv`, `notes/field_rules_2025.txt` | B tolerance on penny, add correction log | none new |
| 4 | **Status board** (add) | expected vs received per partner and month, due days, late, missing; SQLite store; terminal board | June as of 15 Aug: missing C09, C10, C24; late 8 incl. C14, C26 | `bdx/2025-06/_received.csv` | B due-date off by one, add board | Microsoft.Data.Sqlite, Spectre.Console |
| 5 | **Rejections and responses** (add) | rejection packs per partner, response files, open items with age | after C03's response: 2 open (one unanswered 27 days on 5 Aug, one explained awaiting underwriter) | `responses/C03_response_2025-07-21.csv` | B corrected value not revalidated | none new |
| 6 | **Date policy** (reliability (fix), X2) | Tamar's July file is day-first; per-partner date order with effective month, each file checked against its unambiguous dates, mismatch holds the file, explicit override | July file with the June profile: held, no rows loaded; with dmy: first inception 2025-07-01; June: 2025-06-01 | `bdx/2025-06/C14_risk_2025-06.csv`, `bdx/2025-07/C14_risk_2025-07.csv` | B silent misparse, Q effective dates | none new |
| 7 | **Claims** (add) | claims bordereaux linked to risks; unknown certificates flagged; paid and outstanding movements | C03: CL-C03-0107 unmatched; paid in June 20 701.00; outstanding 147 992.00 | `claims/2025-05/C03_claims_2025-05.csv`, `claims/2025-05/C17_claims_2025-05.csv`, `claims/2025-06/C03_claims_2025-06.csv`, `claims/2025-06/C17_claims_2025-06.csv` | B movement from zero | none new |
| 8 | **No more auto-correction** (remove, X1) | clause 4.6: remove auto-correction; those rows rejected; keep the log of earlier corrections | C03 June: 5 rejected, 0 corrected; the corrections log stays (earlier entries kept, June adds none) | `notes/binding_authority_2026_wording.txt` | B log dropped with feature, O s5 packs | none new |
| 9 | **Three years** (optimise) | load 2023–2024 history plus 2025 into the store; indexed queries; timings | 720 files, 64 229 rows; C08 Q2 2024 risks over 10 000: 98; C08 2024 gross 8 432 743.29 | `history/` | L load time, B duplicates on reload | none new |
| 10 | **Standard v2** (support, X3) | accept v1 and v2, same rules on both; a v1→v2 converter | each v2 file 35 rows, 1 rejected; converted C03 June has CommissionRate 0.275, GBR | `standard/risk_bordereau_standard_v2.md`, `bdx/2025-09/C03_risk_2025-09_v2.csv`, `bdx/2025-09/C11_risk_2025-09_v2.csv`, `bdx/2025-09/C17_risk_2025-09_v2.csv` | B rate as percent, Q both at once | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** .NET card: each turn is a 10–15 minute job (a whole feature through Core, CLI and xUnit tests on the real
files); never a single flag.

### S1 — CSV + profiles (add)
**Turn-1 intent:** after the growth note (`notes/growth_2025.txt`) Kwame wants `bdxintake`, a .NET 8 console tool, to
read the May risk bordereaux from Pennine (C03), Kittiwake (C11) and Eskdale (C17) through a profile per partner (their
column names to his standard `standard/risk_bordereau_standard_v1.md`, delimiter, encoding, date format), check
mandatory fields, expiry after inception and negative premium outside cancellations, and print a per-file report with
rejected rows by certificate.

**Deps before this session:** xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:**
- C03: 64 rows, 62 valid, rejected C03-2025-01005 (no insured) and C03-2025-01049 (expiry before inception).
- C11 (`;`, `25-May-2025`): 41 rows, rejected C11-2025-01037 (negative premium on a New).
- C17 (UTF-8 BOM, snake_case headers): 88 rows, 3 rejected.
- (hunt) a truncated CSV (`check_inputs/C03_truncated.csv`) is reported, no crash.
- `dotnet test` passes.

**Fixtures:** `partners/coverholders.csv`, `standard/risk_bordereau_standard_v1.md`, `bdx/2025-05/C03_risk_2025-05.csv`,
`bdx/2025-05/C11_risk_2025-05.csv`, `bdx/2025-05/C17_risk_2025-05.csv`, `notes/growth_2025.txt`; check-only
`check_inputs/C03_truncated.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | profiles, report |
| 2 | B? | C17's first column is not found | BOM |
| 3 | B? | C11's amounts read wrong with `;` files | delimiter |
| 4 | wrap | README | — |

### S2 — xlsx (support)
**Turn-1 intent:** three partners send workbooks (`bdx/2025-05/*.xlsx`): Thameside (C05) with a two-row header whose
top row is merged groups, Mercia (C21) with a blank row, a TOTAL row and notes under the data, Greystone (C26) with a
title block, header on row 6, dates as `dd/mm/yyyy` text and amounts as `1,234.56` text. Profiles say where the table is;
the same rules apply.

**Deps before this session:** ExcelDataReader 3.7.0, System.Text.Encoding.CodePages 8.0.0.

**Hidden checks:**
- C05: 57 rows, all valid.
- C21: 33 rows (the TOTAL and notes are not rows), rejected C21-2025-03018.
- C26: 45 rows, gross total 313 576.88.
- (hunt) a file named .xlsx that is not a workbook (`check_inputs/not_a_workbook.xlsx`) is reported, no crash.

**Fixtures:** `bdx/2025-05/C05_Risk Bdx May 25.xlsx`, `bdx/2025-05/C21_May2025_bordereau.xlsx`,
`bdx/2025-05/C26 bdx 05-2025 FINAL v2.xlsx`; check-only `check_inputs/not_a_workbook.xlsx`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | xlsx tables |
| 2 | B? | the TOTAL row becomes a risk | table end |
| 3 | B? | C05 dates come out as numbers | serial dates |

### S3 — Field rules and auto-correction (add, X1 planted)
**Turn-1 intent:** the rules underwriting agreed (`notes/field_rules_2025.txt`): inception inside that year's binding
authority period, currency one of GBP/EUR/USD, commission = gross × % to the penny, net = gross − commission (0.01
tolerance). Kwame is tired of re-keying net premiums that are off by a little: when net is wrong by no more than 1 % of
gross, the tool corrects it and logs the correction; bigger differences are rejected. Run on the June files of C03,
C11 and C17.

**Hidden checks:**
- C03 June: 65 rows, rejected C03-2025-01512 (net off by more than 1 %), -01521 (inception 20 Dec 2024), -01541
  (currency STG); corrected -01515 and -01538.
- C11 June: 1 corrected (C11-2025-01537), 1 rejected (C11-2025-01551).

**Fixtures:** `bdx/2025-06/C03_risk_2025-06.csv`, `bdx/2025-06/C11_risk_2025-06.csv`, `bdx/2025-06/C17_risk_2025-06.csv`,
`notes/field_rules_2025.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | rules |
| 2 | B? | a 0.004 rounding difference is rejected | tolerance |
| 3 | add | correction log (old, new, row, file) | log |

### S4 — Status board (add)
**Turn-1 intent:** with 30 partners Kwame needs the month at a glance: from `partners/coverholders.csv` (due days after
month end) and the receipt log `bdx/2025-06/_received.csv`, each partner's June risk bordereau is on time, late or
missing as of a date, kept in a SQLite store, shown as a board in the terminal and as CSV.

**Deps before this session:** Microsoft.Data.Sqlite 8.0.11, Spectre.Console 0.49.1.

**Hidden checks:**
- As of 2025-08-15: missing C09, C10, C24.
- Late: C06, C07, C13, C14, C15, C26, C29, C30; the rest on time.

**Fixtures:** `bdx/2025-06/_received.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | status |
| 2 | B? | a file received on the due day shows late | boundaries |
| 3 | add | CSV of the board | output |

### S5 — Rejections and responses (add)
**Turn-1 intent:** rejected rows go back to the partner as a rejection pack (one CSV per partner and month, sent 9 July
for June); partners answer with a response file (`responses/C03_response_2025-07-21.csv`: corrected with field and new
value, or explained). Corrected values are revalidated; explained items wait for an underwriter; open items show their
age.

**Hidden checks:**
- After loading C03's response: C03-2025-01541 closed (currency corrected to GBP), C03-2025-01521 open as explained,
  C03-2025-01512 open and unanswered, 27 days old on 2025-08-05.

**Fixtures:** `responses/C03_response_2025-07-21.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | lifecycle |
| 2 | B? | a correction that still fails is closed | revalidation |
| 3 | Q | how an underwriter accepts an explanation (explain only) | design |

### S6 — Date policy (reliability (fix), X2)
**Turn-1 intent:** Tamar (C14) moved to a new system in July: their June file is month-first, their July file
(`bdx/2025-07/C14_risk_2025-07.csv`) day-first, and a profile holds one order. Kwame wants a date order per partner
with the month it applies from, every file checked against its unambiguous dates (day above 12), a file that
contradicts its partner's order held with a message instead of loaded, and an explicit per-file override.

**Hidden checks:**
- The July file under June's month-first order is held: no rows loaded, a message about the date order.
- With day-first (from July in the profile, or the override): 40 rows, first inception 2025-07-01.
- The June file month-first still gives first inception 2025-06-01.

**Fixtures:** `bdx/2025-06/C14_risk_2025-06.csv`, `bdx/2025-07/C14_risk_2025-07.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | date policy |
| 2 | B? | a file with only ambiguous dates is held | evidence |
| 3 | add | override flag recorded with the file | audit |

### S7 — Claims (add)
**Turn-1 intent:** claims bordereaux for C03 and C17 (`claims/2025-05/`, `claims/2025-06/`): each claim linked to its
risk certificate (unknown certificates flagged), paid and outstanding to date, and the month's movements (paid in the
month, change in incurred) per partner.

**Hidden checks:**
- C03 June: CL-C03-0107 on an unknown certificate; paid in June 20 701.00; outstanding 147 992.00; incurred movement
  15 268.00.
- C17 June: CL-C17-0107 unmatched; paid in June 12 096.00.

**Fixtures:** `claims/2025-05/C03_claims_2025-05.csv`, `claims/2025-05/C17_claims_2025-05.csv`,
`claims/2025-06/C03_claims_2025-06.csv`, `claims/2025-06/C17_claims_2025-06.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | linkage |
| 2 | B? | a claim new in June counts its whole paid as the movement | movements |
| 3 | add | claims per binder report | output |

### S8 — No more auto-correction (remove, X1)
**Turn-1 intent:** the 2026 binding authority wording (`notes/binding_authority_2026_wording.txt`, clause 4.6): only
the coverholder may correct bordereau data; the managing agent may only reject, and must keep a record of what it
corrected before. Remove the auto-correction; those rows are rejected like any other; the corrections already made stay
listed.

**Hidden checks:**
- C03 June now: 5 rejected (adds -01515 and -01538), 0 corrected.
- The corrections log command stays; validating June adds no corrections (the two rows are rejected). The
  corrections made before s8 stay listed (seen in the session; a fresh check store cannot hold them).

**Fixtures:** `notes/binding_authority_2026_wording.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | B? | the log goes with the feature | record kept |
| 3 | O? | s5 rejection packs no longer list corrected rows | packs |

### S9 — Three years (optimise)
**Turn-1 intent:** underwriting's history questions: load `history/` (2023–2024, 30 partners × 24 months) into the
store with the 2025 files; indexes and bulk loads so a full load stays reasonable and a binder-quarter query answers in
under a second; timings before and after.

**Hidden checks:**
- 720 files, 64 229 risk rows loaded; loading again adds nothing.
- C08's risks with gross over 10 000 in Q2 2024: 98; C08 gross for 2024: 8 432 743.29.
- The full history load ≤ 120 s.

**Fixtures:** `history/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | scale |
| 2 | L | the load takes minutes | bulk insert |
| 3 | B? | reloading a month doubles it | idempotence |

### S10 — Standard v2 (support, X3)
**Turn-1 intent:** from September partners may send standard v2 (`standard/risk_bordereau_standard_v2.md`: split insured
name, ISO alpha-3 country, PeriodStart/End, CommissionRate as a fraction, renamed money fields). Accept both, with the
same rules, and add a v1→v2 converter for partners who ask.

**Hidden checks:**
- Each of the three v2 files: 35 rows, 1 rejected (no legal name), e.g. C03-2025-07003.
- Converting C03's June v1 file gives CommissionRate 0.275 and RiskCountryISO GBR.

**Fixtures:** `standard/risk_bordereau_standard_v2.md`, `bdx/2025-09/C03_risk_2025-09_v2.csv`,
`bdx/2025-09/C11_risk_2025-09_v2.csv`, `bdx/2025-09/C17_risk_2025-09_v2.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | two standards |
| 2 | B? | 0.275 read as 0.275 % | rate |
| 3 | Q | when to drop v1 (explain only) | design |

## Concerns

- **Removal story:** auto-correction (s3) is removed because of a contract wording change (clause 4.6), not an
  incident or review queue; the record of earlier corrections is kept as the clause requires.
- **No fix presumes a bug:** s6 is driven by a partner changing systems; the date-policy rule is new.
- All coverholders, insureds (businesses), binders and claims are fictional; no people's details.
- `history/` is regenerated (`python3 -I gen/build_all.py`), committed: false.
