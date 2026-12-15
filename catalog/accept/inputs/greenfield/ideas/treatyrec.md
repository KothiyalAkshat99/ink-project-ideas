# treatyrec — reinsurance recoveries and statement reconciliation desk (F# / .NET 8, console, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#11`, audit v3 verdict MINOR, edits applied)
· **Domain:** insurance / outwards reinsurance accounting · **Depth:** 5/5 · **Card id:** `treatyrec`

**Persona:** Rin Takahashi (they), 34, reinsurance accountant at a UK property and motor insurer in Leeds (fictional,
unnamed), who has written F# for the finance team's tooling for three years. In summer 2025 the colleague who ran
outwards reinsurance for twelve years moved to the group's Dublin office and handed Rin the recoveries workbook: a
macro-laden file with a tab per treaty, hard-coded event lists and statement differences kept in cell comments. With
the Q2 statements due and Storm Ilse still developing, Rin wants the programme, the recoveries and the reinsurers'
statements in a tool they can test.

**Why not an existing tool:** reinsureR (R) computes quota share, excess of loss and stop loss with reinstatements as a
library; it has no programme register by year, no event assignment with overrides, no statement queue with carried
disputes and no audit trail. Commercial outwards systems exist but at enterprise cost and with their own data model.

## Stack

**Language / toolchain:** F# 8 / .NET 8 SDK; solution `TreatyRec` (console, `dotnet run --project src/TreatyRec --`) +
`TreatyRec.Core` + `TreatyRec.Tests` (Expecto); NuGet only from the vendored local feed `vendor/nuget`.

| Library | Why (one line) | From |
|---|---|---|
| Expecto 10.2.1 + YoloDev.Expecto.TestSdk 0.14.3 + Microsoft.NET.Test.Sdk 17.11.1 | tests | s1 |
| Microsoft.Data.Sqlite 8.0.11 | the store (assignments, statements, queue, audit trail) | s3 |
| Spectre.Console 0.49.1 | the reconciliation queue views | s5 |

**Kept hand-written (the measurable core):** the programme model with a per-programme inuring order, quota share and
excess-of-loss cessions, cat layers with aggregate limits and reinstatements (pro rata as to amount and as to time),
event assignment rules with overrides, statement matching, the queue with carried disputes and audit trail, currency
conversion per treaty year, the slip reader and check report, stop loss and commutation, incremental recomputation.

**System libraries:** none. **Size:** vendored feed ≈ 25 MB; data 1.3 MB committed + 29 MB ten-year file (generated).

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK on jade; F# compiler ships with the SDK; packages from `vendor/nuget` |
| Run offline | PASS | CSV in, SQLite file, text/CSV out |
| Assets obtainable | PASS | generated: programmes for 2024 and 2025, ~8 500 claims, events, statements, slips, worked example, ten years (400 000 claims) |
| Testable objectively | PASS | every recovery, reinstatement premium, queue item and commutation figure comes from the generator's `Engine` with the rules as written |
| Size | PASS | 1.3 MB committed; 29 MB bulk regenerated (`committed: false`) |
| Growth | PASS | per-risk → cat with reinstatements → event rules → premium base → statement queue → a removal → currencies → slips → stop loss and commutation → ten years |

## Assets

**Where the persona keeps it:** `register/`, `claims/`, `events/`, `reserving/`, `statements/`, `slips/`, `notes/`,
`bulk/`.
**Local set:** `assets/treatyrec/` (this repo).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `register/programmes_2024_2025.csv`, `premium_2024_2025.csv`, `treaty_notes.txt` | PROP (QS 30 % / PR1 750k xs 250k / PR2 2m xs 1m / cat C1 5m xs 5m, C2 10m xs 10m, inuring QS>XOLR>CAT) and MOTOR (MX1 1.5m xs 500k inuring to a 40 % QS: XOL>QS), GWP and GNPI | generated, CC0 | 2 KB | s1– |
| `claims/claims_2025Q2.csv` | 4 858 UY2025 claims at 30 June 2025 (paid, outstanding) | generated | 0.3 MB | s1 |
| `claims/claims_2025Q2_with_events.csv`, `events/events_2025.csv` | the same with the claims handlers' event codes; three events with hours clauses and regions | generated | 0.3 MB | s2, s3 |
| `events/overrides_2025.csv` | two claims into Storm Ilse, one out of the flood, each with a reason | generated | 1 KB | s3 |
| `reserving/development_factors_2025Q2.csv` | Rin's factors to ultimate per layer | generated | 1 KB | s3 |
| `statements/norrland_re_reinstatement_example_2025-08.txt` | Norrland Re's clause 7.3 and worked example | written | 1 KB | s4 |
| `statements/hallam_re_2025Q2.csv`, `hallam_re_2025Q3.csv` | Hallam Re's 40 % statements | generated | 2 KB | s5, s9 |
| `notes/ibnr_policy_2025-10.txt`, `reserving/ibnr_recoveries_2025Q3_from_reserving.csv` | the policy change; reserving's figures | written | 1 KB | s6 |
| `register/rates_of_exchange.csv`, `claims/branch_claims_2025Q3.csv` | ROE per treaty year; six branch claims in EUR and USD | generated | 1 KB | s7 |
| `slips/slip_summary_2025_from_broker.csv`, `slip_summary_2026_from_broker.csv` | the broker's structured slip summaries | generated | 1 KB | s8 |
| `notes/stop_loss_2025.txt`, `notes/commutation_2024_cat.txt`, `claims/claims_uy2024_2025Q3.csv`, `claims/claims_2025Q3.csv` | motor stop loss; commutation of the 2024 cat layers; claims at 30 September 2025 | generated | 0.6 MB | s9 |
| `bulk/claims_2016_2025.csv` | 400 000 claims over ten underwriting years | generated, **committed: false** | 29 MB | s10 |
| `check_inputs/statement_bad_amounts.csv` | a statement with a malformed and an empty amount (hunt); never staged | generated | 1 KB | hunts |
| `truth/treatyrec.json` | expected results per session | gen/build_all.py | 10 KB | all checks |

## Product thinking

**Vision.** Each year's programme applied to every claim in its inuring order; cat recoveries by event with
reinstatements; every reinsurer statement matched line by line, differences worked in a queue that carries disputes
between quarters with an audit trail.

**Who uses it and why.** Rin runs quarter-end; the head of reinsurance reads the queue; reserving supplies IBNR; the
broker sends slips.

**Core domain model.**
- `Programme` (year, inuring order) of `Cover`s: `QuotaShare` (share, commission), `RiskXoL` and `CatXoL` layers
  (retention, limit, premium or rate on GNPI, reinstatements, RP %, pro rata as to time, RP base).
- `Claim` (programme, year, loss date, peril, region, currency, paid, outstanding); `Event` (peril, start, hours,
  regions) and `Override` (claim, event or none, reason).
- `Recovery` (claim or event, layer, amount); `ReinstatementPremium`.
- `StatementLine`, `QueueItem` (status, owner, comments, quarter carried from), `AuditEntry`.

**Hard technical cores.** Inuring order as data; cat layers consuming aggregate limit event by event with reinstatement
premium; rule-based event assignment with overrides; statement matching and carried disputes; currency per treaty
year; commutation closing a treaty mid-life; recomputing only what an event change touches.

**Done at month 10.** `treatyrec` holds two years of programmes (and builds the next from the broker's slip), applies
them to every claim in each programme's inuring order, assigns claims to events, computes cat recoveries and
reinstatement premiums per treaty setting, reconciles reinsurers' statements through a queue, handles currencies, stop
loss and commutation, and runs ten years at quarter-end in under a minute.

**Prompt guards.** Turn 1 of every session says where the files are; NuGet only from `vendor/nuget`; no network.
Prompts quote what Rin sees (a claim, a layer amount, a statement line), never truth.

**Planted clashes (X):**
- **X1 (s3 → s6): estimated IBNR recoveries on statements.** In s3 Rin wants the quarterly statements to carry an
  estimated IBNR recoveries line from their development factors. In s6 both reinsurers refuse statements with
  estimates and the reserving team owns IBNR: the line goes; reserving's file can feed the internal report.
- **X2 (s2 → s4): which premium a reinstatement is based on.** s2 states the reinstatement terms but not the base;
  Norrland Re's worked example (clause 7.3) says C2 uses the adjusted premium.
- **X3 (s2 → s3): handlers' event codes vs rules.** Codes are incomplete; rules plus overrides replace them.

**Test surface (GUESSES until built):** `dotnet run --project src/TreatyRec -- --db FILE`: `register load F`,
`claims load F`, `cessions --claim ID`, `cat --year Y [--events handler|rules]`, `events load F`, `overrides load F`,
`statement build --reinsurer R --quarter Q`, `statement import F`, `queue list|show|set`, `audit`, `report internal
--quarter Q`, `slip check F`, `slip build F --year Y`, `stoploss --year Y`, `commute F`, `quarter-end --quarter Q`;
`dotnet test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Programme register and per-risk cessions** (add) | register by year; what the quota share and the per-risk layers take on one PROP claim; MOTOR, totals per cover and the quota share's premium and commission follow in later turns | CL2025-001505: QS 1 671 428.57, PR1 750 000, PR2 2 000 000; motor CL2025-004858: MX1 1 500 000 then QS 440 000; QS premium 14 580 000, commission 4 738 500 | `register/programmes_2024_2025.csv`, `register/premium_2024_2025.csv`, `register/treaty_notes.txt`, `claims/claims_2025Q2.csv` | B order hard-coded, B commission on gross | Expecto |
| 2 | **Cat XoL by event** (add, X2) | cat layers per event on the net after QS and per-risk, with the handlers' event codes; reinstatement premiums and the event report follow in later turns | Ilse (handler codes): C1 5 000 000, RP 600 000; C2 3 042 082.90; Ashbeck C1 1 477 931.60 and no RP (reinstatement used) | `claims/claims_2025Q2_with_events.csv`, `events/events_2025.csv` | add reinstatement premiums, B second reinstatement charged, add event report, Q, wrap | none new |
| 3 | **Events by rule, IBNR line** (add, X1 planted, X3) | assignment by peril, window and region with overrides; the quarterly statement with the estimated IBNR line follows in later turns | Ilse 918 claims, C2 4 366 233.70; overrides applied; Hallam IBNR PR1 708 748.49 | `events/overrides_2025.csv`, `reserving/development_factors_2025Q2.csv` | B window edge, add handlers against rules, add statement, add IBNR line, wrap | Microsoft.Data.Sqlite |
| 4 | **Reinstatement premium base** (reliability (fix), X2) | Norrland Re's clause 7.3 example; an RP-base setting per layer with worked examples as tests | example 272 633.42; C2 Ilse RP on adjusted 813 000: 333 579.06 (was 307 729.76 on deposit) | `statements/norrland_re_reinstatement_example_2025-08.txt` | B C1 changes too | none new |
| 5 | **Statement queue** (add) | Hallam Re's Q2 statement matched line by line, every difference an item in a queue; status with owner and audit trail, and Q3 with carry-forward follow in later turns | Q2: 5 items (2 amounts, 1 missing, 1 not ours, the C1 RP); Q3: 3 open incl. the carried RP dispute and a 2024 cat line | `statements/hallam_re_2025Q2.csv`, `statements/hallam_re_2025Q3.csv`, `claims/claims_uy2024_2025Q3.csv`, `events/events_2024.csv` | start, add working the queue with audit, add Q3 with carry forward, B carried item duplicated, add terminal view, wrap | Spectre.Console |
| 6 | **No more estimates on statements** (remove, X1) | remove the IBNR line and the factors from statements; reserving's own figures in the internal report follow in a later turn | statements carry no IBNR; internal report shows reserving's PR1 318 400.00 labelled | `notes/ibnr_policy_2025-10.txt`, `reserving/ibnr_recoveries_2025Q3_from_reserving.csv` | B factors file still read, O s5 matching | none new |
| 7 | **Currencies** (support) | branch claims in EUR and USD converted at the treaty's rate of exchange; a currency setting per layer follows in a later turn | BR2025-0001 (EUR 1 400 000 at 0.8450): PR1 578 100.00; BR2024-0004 at 0.8500: PR1 583 000.00 | `register/rates_of_exchange.csv`, `claims/branch_claims_2025Q3.csv` | B today's rate, B UY vs loss year | none new |
| 8 | **Slips** (support) | check the broker's 2025 slip against the register; building the 2026 programmes follows in a later turn | 2025 slip: PR2 limit and C1 reinstatements differ; 2026 built: QS 25 %, C2 retention 12m | `slips/slip_summary_2025_from_broker.csv`, `slips/slip_summary_2026_from_broker.csv` | B silent overwrite | none new |
| 9 | **Stop loss and commutation** (add) | motor aggregate stop loss on the Q3 claims; the commutation of the 2024 cat layers follows in a later turn | stop loss 1 262 156.40; 2024 C1 outstanding at commutation 2 110 570.09, result −660 570.09; C1-2024 item closed as commuted | `notes/stop_loss_2025.txt`, `notes/commutation_2024_cat.txt`, `claims/claims_2025Q3.csv` | start, add commutation, B later movement recovered, B queue item left open, add Q2 to Q3 movement, wrap | none new |
| 10 | **Ten years** (optimise) | 400 000 claims × programmes: quarter-end under a minute; recomputing only what an override touches follows in a later turn | load + quarter-end ≤ 60 s; 400 000 claims; 2025 Ilse figures unchanged | `bulk/claims_2016_2025.csv` | L memory, add partial recompute, B stale cached layers, add ten-year table, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** F# card: each turn is a 10–15 minute job (a whole feature through Core, CLI and Expecto tests on the
files); never a single flag.

### S1 — Programme register and per-risk cessions (add)
**Turn-1 intent:** The colleague who ran outwards reinsurance for twelve years has moved to the Dublin office and
left Rin a macro-laden recoveries workbook, and the Q2 statements are due. So Rin starts `treatyrec`, an F# console
tool (.NET 8, offline) that can be tested, to take the workbook's place. First move: load the programme register
(`register/programmes_2024_2025.csv`, explained in `register/treaty_notes.txt`) and the Q2 claims
(`claims/claims_2025Q2.csv`), and show for one claim of the property programme, PROP, what each per-claim cover
takes on incurred (paid + outstanding) and what is left net. MOTOR and the cat layers come later.

**Deps before this session:** Expecto 10.2.1, YoloDev.Expecto.TestSdk 0.14.3, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:**
- CL2025-001505 (gross 5 571 428.57): QS 1 671 428.57, PR1 750 000.00, PR2 2 000 000.00, net 1 150 000.00.
- CL2025-001511: PR1 510 000.00, PR2 0.
- (R_motor; rule, turn 2) Motor CL2025-004858 (2 600 000): MX1 1 500 000.00, then QS 440 000.00.
- (R_totals; rule, turn 4) PROP 2025 PR1 total 5 906 237.40.
- (R_qs_premium; rule, turn 5) PROP 2025 QS ceded premium 14 580 000.00, commission 4 738 500.00.
- `dotnet test` passes.

**Fixtures:** `register/programmes_2024_2025.csv`, `register/premium_2024_2025.csv`, `register/treaty_notes.txt`,
`claims/claims_2025Q2.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | register, cessions |
| 2 | add | the MOTOR claims next | second inuring order |
| 3 | B? | motor QS taken before the XoL | inuring order |
| 4 | add | to compare with the workbook's tabs: per programme and underwriting year, how much each cover takes in all | totals per cover |
| 5 | add | the quota share statement needs its ceded premium and the commission on it, from `register/premium_2024_2025.csv` | QS premium, commission |
| 6 | B? | commission on gross premium | QS premium |
| 7 | wrap | README | — |

### S2 — Cat XoL by event (add, X2)
**Turn-1 intent:** Storm Ilse is still developing and Rin has to say what the cat layers pay. C1 and C2 apply per
event to the net after quota share and per-risk recoveries. Show per event the net and the recovery from each layer,
with the claims handlers' event codes (`claims/claims_2025Q2_with_events.csv`, events in `events/events_2025.csv`).
Only the recoveries for now, not yet the reinstatement premiums.

**Hidden checks:**
- (R_reinst; rule, turn 2) Storm Ilse (EV25-01): net 13 042 082.90; C1 5 000 000.00 with RP 600 000.00; C2 3 042 082.90.
- Ashbeck Valley flood (EV25-02): C1 1 477 931.60, no reinstatement premium (the one reinstatement is used).
- Midlands hail: no cat recovery.

**Fixtures:** `claims/claims_2025Q2_with_events.csv`, `events/events_2025.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | cat |
| 2 | add | a layer that has paid must be bought back: the reinstatement premium per event and layer by the treaty notes, C1 pro rata as to amount, C2 as to amount and time, with events using up the one reinstatement and the year's aggregate in date order (R_reinst) | reinstatement premium, aggregate |
| 3 | B? | Ashbeck charged a second reinstatement | reinstatements |
| 4 | add | the head of reinsurance wants one page per event: gross, what quota share and per-risk layers took, net, each cat layer with what is left of it for the rest of the year, reinstatement premium, the ten largest claims; as text and as CSV | event report (no spec) |
| 5 | Q | why the events' order matters for the premium (explain only) | aggregate |
| 6 | wrap | README on the cat layers | — |

### S3 — Events by rule, IBNR line (add, X1 planted, X3)
**Turn-1 intent:** the handlers' event codes miss claims and catch others, so Ilse's figure is wrong. Assign claims to
events by rule: same peril, inside the hours clause from the event start, in one of the event's regions. Where Rin
knows better there are manual overrides that carry a reason (`events/overrides_2025.csv`); both are stored with the
claims.

**Deps before this session:** Microsoft.Data.Sqlite 8.0.11.

**Hidden checks:**
- Storm Ilse: 918 claims assigned (handlers had 836); net 14 366 233.70; C2 4 366 233.70.
- CL2025-002429 and CL2025-002431 in Ilse by override; CL2025-002433 out of the flood by override.
- (R_ibnr; rule, turn 5) Hallam Re (40 % of PR1 and C1) Q2 statement IBNR line: PR1 708 748.49, C1 291 710.19.

**Fixtures:** `events/overrides_2025.csv`, `reserving/development_factors_2025Q2.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | rules, overrides |
| 2 | B? | a claim exactly at the window end is in | boundaries |
| 3 | add | the handlers want to know where they were wrong: handler's code against the rule's event, per event the claims that came in, went out or moved, with which condition decided it and what that did to the layers | codes against rules (no spec) |
| 4 | add | the Q2 statements are due: the quarterly recovery statement per reinsurer, their share of each layer, paid and outstanding, per claim or event | statement (no spec) |
| 5 | add | and Rin wants it to show what is still to come: an estimated IBNR recoveries line per layer from their factors to ultimate (`reserving/development_factors_2025Q2.csv`: incurred recoveries × (factor − 1)) (R_ibnr) | X1 planted |
| 6 | wrap | README on events and statements | — |

### S4 — Reinstatement premium base (reliability (fix), X2)
**Turn-1 intent:** Norrland Re's letter (`statements/norrland_re_reinstatement_example_2025-08.txt`): C2 is written at an
adjustable rate, and clause 7.3 bases the reinstatement premium on the premium as finally adjusted (rate × final GNPI
813 000), with a worked example. Rin wants a reinstatement-premium base setting per layer (deposit, adjusted, flat),
the letter's example as a test, and Storm Ilse recomputed.

**Hidden checks:**
- The letter's example: 272 633.42 in the tests, and (R_rp_example) through the tool itself: a what-if for a
  4 000 000 loss to C2 on 1 March 2025 gives 272 633.42, not the deposit-basis 251 506.85.
- Ilse C2 reinstatement premium 333 579.06 (on 813 000; on the deposit it was 307 729.76).
- C1 (flat premium) unchanged: 600 000.00.

**Fixtures:** `statements/norrland_re_reinstatement_example_2025-08.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | RP base |
| 2 | add | run the letter's example through the tool (what-if RP for a loss and date) | example |
| 3 | B? | C1 changes too | per-layer setting |
| 4 | Q | 2024 wording has the same clause (explain only) | scope |

### S5 — Statement queue (add)
**Turn-1 intent:** until now differences with a reinsurer lived in cell comments. Import Hallam Re's Q2 statement
(`statements/hallam_re_2025Q2.csv`) and match it line by line, layer and claim or event, reinstatement premiums
included, against what the tool says Hallam owes on a paid basis. Every difference becomes an item in a queue that
stays in the store and can be listed.

**Deps before this session:** Spectre.Console 0.49.1.

**Hidden checks:**
- Q2: 5 items: amounts on CL2025-001501 and CL2025-001503, CL2025-001506 missing from Hallam's statement,
  CL2025-999001 not ours, the C1 reinstatement premium for Ilse (15 849.86 apart).
- (R_q3; rule, turn 3) Q3: CL2025-001501 agreed; open: CL2025-001503, the Ilse RP dispute (carried), and the 2024 cat line for Storm Brannoc.
- (R_audit) setting CL2025-001501's item to agreed, with her name and a comment, shows in that item's audit trail.

**Fixtures:** `statements/hallam_re_2025Q2.csv`, `statements/hallam_re_2025Q3.csv`, `claims/claims_uy2024_2025Q3.csv`,
`events/events_2024.csv`; check-only
`check_inputs/statement_bad_amounts.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | matching, queue |
| 2 | add | now the items get worked on: a status (open, disputed, agreed), an owner and comments, and an audit trail that keeps every change with who, when and why (R_audit) | audit |
| 3 | add | Hallam's Q3 statement is in (`statements/hallam_re_2025Q3.csv`): open and disputed items carry forward into its matching, and it also has a line for the 2024 cat layers, so the 2024-year claims (`claims/claims_uy2024_2025Q3.csv`) and Storm Brannoc (`events/events_2024.csv`) come in too (R_q3) | carry forward |
| 4 | B? | the carried dispute appears twice in Q3 | carry forward |
| 5 | add | a queue view in the terminal, to work through on the phone with Hallam: filter by status, layer and owner, open an item with both amounts, the claim behind it and its history, change it there | terminal view (no spec) |
| 6 | wrap | README on the queue | — |

### S6 — No more estimates on statements (remove, X1)
**Turn-1 intent:** the head of reinsurance has written (`notes/ibnr_policy_2025-10.txt`): both reinsurers refuse
statements that carry estimates, and IBNR belongs to the reserving team. The estimated IBNR line and Rin's factors go
from the statements, which show paid and outstanding only.

**Hidden checks:**
- Hallam Re's statement has no IBNR or estimate line.
- (R_internal; rule, turn 3) The internal report shows PR1 318 400.00 from reserving, labelled.
- Statement matching (s5) still gives the same Q3 items.

**Fixtures:** `notes/ibnr_policy_2025-10.txt`, `reserving/ibnr_recoveries_2025Q3_from_reserving.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | O? | the factors file is still required to run | dependency gone |
| 3 | add | the board still asks what is to come: the internal recovery report for a quarter, per programme and layer, with paid, outstanding and reserving's figures (`reserving/ibnr_recoveries_2025Q3_from_reserving.csv`), labelled as theirs (R_internal) | internal report |
| 4 | B? | the internal report shows no source label | labelling |
| 5 | add | statements with the estimate have already gone out: for a quarter, the corrected statement per reinsurer and a short letter that lists line by line what is different from the one they have | corrected statements (no spec) |
| 6 | wrap | changelog and README | — |

### S7 — Currencies (support)
**Turn-1 intent:** the Irish and US branches' claims, property and motor, arrive in EUR and USD
(`claims/branch_claims_2025Q3.csv`), and the treaties pay in GBP. Convert them at the rate of exchange fixed in the
treaty (`register/rates_of_exchange.csv`), not today's rate, and run them through the covers like all others.

**Hidden checks:**
- BR2025-0001 (EUR 1 400 000, 2025 rate 0.8450): gross 1 183 000.00, QS 354 900.00, PR1 578 100.00.
- BR2024-0004 (EUR 1 400 000, 2024 rate 0.8500): PR1 583 000.00.
- BR2025-0003 (USD 2 100 000 at 0.7900): PR2 161 300.00.

**Fixtures:** `register/rates_of_exchange.csv`, `claims/branch_claims_2025Q3.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | conversion |
| 2 | B? | the 2024 claim uses the 2025 rate | treaty year |
| 3 | add | Dublin wants to see its own claims in its own money: a report per branch with the original amounts, the rate used, what each cover took and the net, in both currencies | branch report (no spec) |
| 4 | add | the broker talks of a USD layer for next year: each layer gets a currency setting (all GBP today), and a layer in another currency takes its limit and retention in that currency and recovers in it; tried on a copy of the register with one layer changed | layer currency (no spec) |
| 5 | Q | what a statement in two currencies would have to show (explain only) | design |
| 6 | wrap | README on currencies | — |

### S8 — Slips (support)
**Turn-1 intent:** last year a wrong limit sat in the workbook for months. The broker now sends structured slip
summaries, so check the 2025 one (`slips/slip_summary_2025_from_broker.csv`) against the register and list every
difference. The register itself is not touched.

**Hidden checks:**
- 2025 check report: PR2 limit (2 500 000 on the slip vs 2 000 000) and C1 reinstatements (2 vs 1); nothing else.
- (R_2026; rule, turn 2) 2026 programmes: PROP QS 25 % with 33 % commission, C2 12m xs 12m, MX1 retention 600 000.

**Fixtures:** `slips/slip_summary_2025_from_broker.csv`, `slips/slip_summary_2026_from_broker.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | slip check |
| 2 | add | the renewal is signed: build the 2026 programmes from `slips/slip_summary_2026_from_broker.csv`, with a report of what changes against 2025 (R_2026) | programmes from a slip |
| 3 | B? | building from the 2025 slip overwrites the register | safety |
| 4 | add | is the new programme better for us: run the 2025 claims and events through the 2026 terms and set recoveries, reinstatement premiums and net side by side per cover | as-if comparison (no spec) |
| 5 | wrap | README on slips | — |

### S9 — Stop loss and commutation (add)
**Turn-1 intent:** motor had a bad year, and a stop loss was bought for it mid-year (`notes/stop_loss_2025.txt`). With
the Q3 claims (`claims/claims_2025Q3.csv`) Rin needs to know what it recovers for 2025 and how the tool got there: net
premium, net retained loss, attachment, recovery.

**Hidden checks:**
- Motor 2025: net loss 11 558 156.40 on net premium 18 720 000.00; stop-loss recovery 1 262 156.40.
- (R_commute; rule, turn 2) 2024 C1 outstanding at commutation 2 110 570.09; payment 1 450 000.00; result −660 570.09.
- (R_commute; rule, turn 2) The C1-2024 EV24-01 item from Hallam's Q3 statement is closed as commuted; 2 items remain open.

**Fixtures:** `notes/stop_loss_2025.txt`, `notes/commutation_2024_cat.txt`, `claims/claims_2025Q3.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | stop loss |
| 2 | add | the 2024 cat layers are commuted (`notes/commutation_2024_cat.txt`; 2024-year claims from s5): record it, show what was outstanding per layer against the payment, later movements stay with us, and the queue closes the commuted items (R_commute) | commutation |
| 3 | B? | a later 2024 movement still shows as recoverable | retained |
| 4 | B? | the commuted item stays open | queue |
| 5 | add | why did motor get worse between the Q2 and the Q3 file: new claims, claims that rose, fell or closed, and what each group did to the covers and to the stop loss | movement report (no spec) |
| 6 | wrap | README on stop loss and commutation | — |

### S10 — Ten years (optimise)
**Turn-1 intent:** the actuaries want the history: ten underwriting years, 400 000 claims
(`bulk/claims_2016_2025.csv`) under the 2025 terms for every year. A quarter-end run over all of it (load, cessions,
cat, statements) must finish in under a minute, and the 2025 figures stay as they are.

**Hidden checks:**
- Load and quarter-end over the ten-year file in about a minute (budget 90 s on a busy host).
- 400 000 claims loaded.
- Loading the ten years leaves the 2025 event figures as they were (Storm Ilse C1 5 000 000.00, C2 4 366 233.70 on
  the Q2 claims with the s3 assignment).

**Fixtures:** `bulk/claims_2016_2025.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | scale |
| 2 | L | memory during the load | streaming |
| 3 | add | an override at quarter-end must not mean the whole run again: changing one event's assignment recomputes only that year's cat layers and says what it recomputed and how long it took | partial recompute (no spec) |
| 4 | B? | stale layers after an override | invalidation |
| 5 | add | what the actuaries came for: per underwriting year and cover the gross, ceded and net, how often each layer was hit and how often it was used up, as CSV, and the same with one retention changed | ten-year table (no spec) |
| 6 | wrap | README on quarter-end | — |

## Concerns

- **s3.ibnr after s6:** accepts either the IBNR figures or a statement without the IBNR line / a clear removal
  message (set-wide removed-feature rule).
- **Removal story:** the IBNR line (s3) is removed by a policy change (reinsurers refuse estimates; reserving owns
  IBNR), not an incident.
- **No fix presumes a bug:** s4 brings a contract clause s2 never stated (which premium the reinstatement is based on).
- **Audit edits applied:** the s9 commutation wording ("the commutation payment settles the treaty; later movements
  are retained, and the queue closes the commuted items"); the inuring order is a per-programme setting (MOTOR runs
  XoL before QS).
- All companies, reinsurers, events and claims are fictional; no people's details.
