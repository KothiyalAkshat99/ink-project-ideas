# settletrace — where each outgoing payment spent its time, from ERP approval to beneficiary credit (C# / .NET 8, CsvHelper + xUnit from s1, Spectre.Console s2, NodaTime s4, YamlDotNet s8, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal) · **Domain:** treasury operations / payments / ISO 20022 ·
**Depth:** 3/5 · **Card id:** `ranked-settlement-duration-waterfall` (product name settletrace)

**Persona:** Ifeoma Nwosu, 37, payments operations analyst in the treasury team of a mid-size UK general insurer
(fictional: Fenwright General Insurance). The insurer pays claims suppliers in GBP by Faster Payments, in EUR by SEPA
and SEPA Instant from its Irish entity, and in USD/CAD over SWIFT gpi. Suppliers chase late money and she rebuilds each
trail by hand: a Microsoft Dynamics 365 Finance vendor payment export, then the bank's host-to-host files (pain.001
going out, pain.002 status reports, camt.054 debit notifications, camt.053 statements) in Notepad++, then the gpi
tracker. She learned C# maintaining the team's bank-file upload utility and has Visual Studio with the internal NuGet
feed. Precise, impatient with hand-waving, answers to a treasury manager who wants numbers he can rerun.

**Why not an existing tool:** the bank portal shows one message at a time; the ERP has no idea what the bank did; the
TMS vendor's "payment tracking" module is a six-figure project. Her team's tooling is .NET and IT supports it on the
locked-down desktop.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, one solution `SettleTrace.sln`: `SettleTrace.Core` (readers, timeline,
waterfall, policy, cohorts), `SettleTrace.Cli` (console app `settletrace`), `SettleTrace.Tests` (xUnit). NuGet restores
from a local folder `packages/` only. XML through System.Xml.Linq (in the SDK).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| CsvHelper 33.0.1 (MS-PL / Apache-2.0) | the D365 export (UTF-8 with BOM, CRLF, quoted names), gpi CSV, ledger | `.nupkg` in `packages/` | s1 |
| xunit 2.9.2 + runner 2.8.2 + Microsoft.NET.Test.Sdk 17.11.1 | tests | `.nupkg` | s1 |
| Spectre.Console 0.49.1 (MIT) | tables and the bar waterfall in the terminal | `.nupkg` | s2 |
| NodaTime 3.2.0 (Apache-2.0) | Europe/London, offsets, instants across the clock change | `.nupkg` (with its tzdb) | s4 |
| YamlDotNet 16.1.3 (MIT) | the treasury timestamp policy file | `.nupkg` | s8 |

**Kept hand-written (the measurable core):** joining events by end-to-end id and UETR across five file types, the
five-phase waterfall that adds up, hold extraction, instalment and charge matching, route medians, open items at a
cut-off, policy rules, a fast month reader, the hashed bridge.

**System libraries:** none. **Size:** packages ≈ 30 MB, bin/obj ≈ 60 MB (gitignored). Bank files 2.2 MB committed for
s1–s8; the s9 month (112 MB, 1 034 files) is generated and staged only.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 on jade; six NuGet packages restored from a local folder |
| Run offline | PASS | files in, terminal/CSV/Markdown out |
| Assets obtainable | PASS | ISO 20022 pain.001.001.09, pain.002.001.10, camt.054.001.08, camt.053.001.08, a D365 export and a gpi tracker CSV generated from one seeded payment model with fictional banks (XINS…, XBRW…), valid IBAN check digits |
| Testable objectively | PASS | every duration is an integer number of seconds computed from instants; open items, holds, policy changes, cohort counts are exact |
| Size | PASS | s9 month 112 MB staged (under 300 MB), not committed |
| Growth | PASS | one payment → waterfall → holds → time zones → money matching → routes → open items → policy → scale → audit pack |

## Assets

**Where the persona keeps it:** `trail/<period>/` drop folders exported from the bank channel and the ERP, `notes/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-settlement-duration-waterfall/`. **Placement:**
`samples/trail/sN` and `samples/notes/*` copied into the project as `trail/sN` and `notes/` before the session that
names them; earlier folders stay. s9: `python3 -I gen/build_all.py --big` writes `samples/trail/s9` (staged only).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| 16 March: 41 payments, 36 files (ERP, pain.001 per run, pain.002, camt.054, gpi) | generated, seed 316, CC0 | 0.19 MB | s1, s2 (and regression later) |
| `notes/phases.txt` (her phase definitions), `notes/bridge_questions.txt` | hand-written in the generator | 2 KB | s2, s10 |
| 18 March with three screening holds (one rejected) | seed 318 | 0.18 MB | s3 |
| 27–31 March across the BST change | seed 327 | 0.24 MB | s4 |
| April instalments, charges, camt.053 USD statement, AP ledger extract | seed 404 | 0.31 MB | s5 |
| May: 600 payments on four routes, 571 files | seed 505 | 2.8 MB | s6, s10 |
| 26–30 June with one truncated camt.054 | seed 630 | 0.30 MB | s7 |
| 14–15 July with late ERP approvals, date-only bookings, `policy.yaml` | seed 707 | 0.23 MB | s8 |
| August: 60 000 payments (1.2 % cancelled), 1 034 files | seed 808, `--big` | 112 MB (not committed) | s9 |
| truth `truth/settletrace.json`, `truth/s9_cohorts.json` | generator | 20 KB | hidden checks |

## Product thinking

**Vision.** "Where did this payment sit?" answered in one command with every second accounted for and every number
traceable to a file.

**Who uses it and why.** Ifeoma for supplier chasers and month-end; the treasury manager for the bridge; audit reads
the bridge pack.

**Core domain model.**
- `Payment` (invoice, end-to-end id, UETR, route, amount, currency, entity).
- `Event` (instant, kind, source file, raw local text): ERP approved, pain.001 released, pain.002 ACCP/PDNG/ACSP/RJCT/ACSC, camt.054 booked, gpi ACSP/ACCC.
- `Waterfall` (approval, bank acceptance, hold, clearing, beneficiary credit; total; flags).
- `LedgerLine`, `StatementEntry` (payment or charge), `Policy` (rules P1, P2), `Cohort` (week, released, cancelled, medians), `BridgePack` (inputs with SHA-256, policy, figures).

**Hard technical cores.** Default-namespace ISO 20022 XML; joins by end-to-end id and UETR; phases that add up when
holds overlap clearing; three clock conventions and the March clock change; instalments with the same invoice;
statement charges as separate entries; medians with even counts; as-of cut-offs over files that run past them;
truncated XML; policy rules with audit; 60 000 payments in under 20 s; byte-identical exports.

**Done at month 10.** `settletrace` answers any supplier chaser from the drop folder, the May bridge reruns to the same
bytes, the README explains phases, policy and the rerun.

**Session-killer guards.** Turn 1 of every session: the files are in `trail/` and `notes/` in the project folder;
nothing else can be copied onto the machine; NuGet only from `packages/`. Prompts quote what Ifeoma sees (a row of the
export, an XML element, a supplier email), never truth.

**Planted clashes (X):**
- **X1 (s2 → s4): a time is a string vs a time is an instant.** s1–s3 data are all GMT so subtracting local clock
  faces works; s4 crosses the BST change with three conventions. Every stored time must become an instant without
  breaking the earlier results.
- **X2 (s2 → s3): four phases vs a hold inside clearing.** The s2 waterfall measures clearing from acceptance to debit;
  a screening hold sits inside that window and must come out of clearing so the phases still add up.
- **X3 (s1 → s7/s8): the files are the truth vs the files can be wrong.** A truncated XML and timestamps the policy
  overrides; the tool must name what it skipped or changed, never silently drop a payment.

**Test surface:** `settletrace timeline DIR --id ID`, `settletrace waterfall DIR --id ID [--policy P]`,
`settletrace waterfall DIR --all --csv OUT`, `settletrace list DIR [--held]`, `settletrace reconcile DIR --ledger CSV`,
`settletrace routes DIR --a R --b R`, `settletrace open DIR --as-of "yyyy-mm-dd HH:MM"`,
`settletrace policy DIR --policy P`, `settletrace cohort DIR`, `settletrace bridge DIR --policy P --out DIR`
(GUESSES until built); `dotnet test` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **One payment's trail** (add) | every event of SUP-20419 with its source file | five file types named in order; 10:12:40 → 16:18:43; UETR lookup; 23 FPS / 6 gpi | `trail/s1/` | B namespaces, UETR, day list, README | CsvHelper, xUnit |
| 2 | **The waterfall** (add, X2 start) | five phases that add up | 30:06:03 total; 3:17:20 / 0:07:15 / 2:16:25 / 24:25:03; SEPA 22:05:08; CSV | `notes/phases.txt` | B one clock, CSV, SEPA, Q display | Spectre.Console |
| 3 | **Screening holds** (add, X2) | hold phase from PDNG→ACSP with reason | 3:12:31 hold, clearing 0:37:05; overnight 26:04:09; RJCT; held list | `trail/s3/` | B hold subtraction, rejected, list | none new |
| 4 | **Clocks and order** (support, X1) | instants across ERP local / bank offset / gpi UTC | 63:39:48 not 64:39:48; 83:11:44; London display | `trail/s4/` | B BST, display zone, Q storage | NodaTime |
| 5 | **Instalments and fees** (add) | match to ledger and statement | SUP-20911 flagged; 31 200.00; charges 96.00; net 4 980.00 | `trail/s5/` | B instalments, charges, net | none new |
| 6 | **Route comparison** (add) | median phases per route, deciding phase | clearing named; 24:21:36; 17:41:01; gpi vs FPS | `trail/s6/` | C approval, second pair, Q median | none new |
| 7 | **Open items and bad files** (reliability, X3) | open at cut-off; truncated XML named | 8 open; file named; exit 0; credited not open; totals | `trail/s7/` | B as of, totals, unknown debit | none new |
| 8 | **Disputed timestamps** (add, X3) | policy rule P1 applied on request, with both times and the rule id; rule P2 and the report of all changed payments follow in later turns | P1 10 min; P2; both times; report of 7 | `trail/s8/` | start, B negative approval, add P2, add report, Q audit, add effect of the policy, wrap | YamlDotNet |
| 9 | **Month cohorts fast** (optimise) | August's released payments by ISO week of approval, with count and median; the 20-second limit and the cancelled payments follow in later turns | ≤20 s; 15 901 / 11 409; 2:51:39; cancelled | `trail/s9/` (staged) | start, L under 20 s, O regression, add cancelled, Q profile, add what changed between weeks, wrap | none new |
| 10 | **Reproducible bridge** (support) | export the May bridge with route medians and the deciding phase; file hashes with identical reruns, the policy section and the how-to follow in later turns | same bytes; SHA-256; policy v3; SEPA median | `notes/bridge_questions.txt` | start, add hashes, B determinism, add policy section, Q resent file, add check of a bridge, wrap with how-to | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + xUnit test); merge small neighbours.

### S1 — One payment's trail (add)
**Turn-1 intent:** Suppliers chase late money, and Ifeoma rebuilds each payment's trail by hand from the ERP export,
the bank's XML files in Notepad++ and the gpi tracker. She wants her own C# tool, `settletrace`, to show where a
payment's time went, from approval to the beneficiary's account, in numbers her treasury manager can rerun. First:
read the 16 March drop folder (`trail/s1/`: D365 vendor payment export, pain.001 files per payment run, pain.002
status reports, camt.054 debit notifications, the gpi tracker CSV) and print every event for invoice SUP-20419 in
time order with the file it came from. CsvHelper and xUnit are in `packages/`.

**Deps before this session:** CsvHelper 33.0.1, xunit 2.9.2 (+ runner, test SDK).

**Hidden checks:** all five files named (D365 export, `pain001_GB01_20260316_133000.xml`, `pain002_20260316_134651.xml`,
`camt054_GB01_USD_20260316_160500.xml`, gpi export) in time order ending with ACCC; 10:12:40 and 16:18:43 shown;
(R_by_uetr) lookup by UETR; (R_day_list) 41 payments, 23 FPS and 6 gpi; tests pass.

**Stretch:** payments with no bank events yet; duplicates across runs [none on 16 March].

**Fixtures:** `trail/s1/` (36 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parsing, joining |
| 2 | B? (fallback Q) | the XML files give no events at all | default namespaces |
| 3 | add | look up by UETR | UETR |
| 4 | add | the day's payments with route and last status | day list |
| 5 | wrap | README | — |

### S2 — The waterfall (add)
**Turn-1 intent:** split each payment's time into her five phases (`notes/phases.txt`: approval, bank acceptance, hold,
clearing, beneficiary credit) and show each duration; the phases must add up to approval-to-credit to the second.
Spectre.Console is in `packages/` for tables and bars.

**Deps before this session:** Spectre.Console 0.49.1.

**Hidden checks:** SUP-20419 total 108 363 s (30:06:03); approval 3:17:20; acceptance 0:07:15; clearing 2:16:25;
credit 24:25:03; (R_all_csv) all 41 payments as CSV with SUP-26596's 13 346 s; (R_sepa) SUP-29883 clearing 22:05:08
and total 29:02:03.

**Fixtures:** `notes/phases.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | phases |
| 2 | B? | phases add up to a different total | one clock |
| 3 | add | all payments as CSV | CSV |
| 4 | add | a SEPA payment with a next-morning debit | SEPA |
| 5 | Q | bars or table; explanation only | display |

### S3 — Screening holds (add, X2)
**Turn-1 intent:** sanctions screening holds sit inside clearing today, and the bank gets blamed for them. They appear
in pain.002 as PDNG with a reason and as ACSP once released. Make the hold its own phase with the reason, out of
clearing. The 18 March folder (`trail/s3/`) has some.

**Hidden checks:** SUP-20488 hold 3:12:31 and reason shown; its clearing 0:37:05; SUP-20491 hold 26:04:09 and total
50:09:01; (R_rejected) SUP-20502 rejected without crash; (R_hold_list) all three held listed; 16 March unchanged.

**Fixtures:** `trail/s3/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | hold phase |
| 2 | B? | clearing still contains the hold | subtraction |
| 3 | add | one held payment was never released: the bank rejected it (RJCT), so it has no credit and must say so, also in the day list and the CSV | RJCT (R_rejected) |
| 4 | add | list of held payments, with hold time, reason, whether it ran overnight, and how it ended; and for several days' folders together the hold time per reason | list (R_hold_list) |
| 5 | wrap | README on holds | — |

### S4 — Clocks and order (support, X1)
**Turn-1 intent:** the ERP export is London local time without offset, the bank writes +00:00/+01:00, the gpi export
is UTC; the 27–31 March folder crosses the 29 March clock change and her durations are an hour out. Use instants;
NodaTime is in `packages/`.

**Deps before this session:** NodaTime 3.2.0.

**Hidden checks:** SUP-20533 approval 63:39:48 (not 64:39:48); SUP-20540 total 83:11:44 and credit phase right;
(R_london_display) gpi credit shown as 04:09:47 with +01:00; 16 March unchanged.

**Fixtures:** `trail/s4/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | instants |
| 2 | B? (fallback C) | the Friday payment has an hour too much approval | BST |
| 3 | add | show London time with offset | display |
| 4 | Q | UTC or London in the CSV; explanation only | storage |

### S5 — Instalments and fees (add)
**Turn-1 intent:** some invoices are paid in two goes and the bank charges separately; match payments by invoice to the
AP ledger extract and the April USD camt.053 statement, and flag where ledger and money disagree.

**Hidden checks:** SUP-20911 flagged (ledger Closed=Yes, 6 000.00 of 12 000.00 paid); SUP-20877 instalments 31 200.00;
(R_statement_charges) 96.00 of charges in four entries; (R_net_received) SUP-20902 net 4 980.00 (20.00 deducted on
the gpi route).

**Fixtures:** `trail/s5/` (with `camt053_GB01_USD_202604.xml`, `ledger_AP_open_2026-04.csv`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | matching |
| 2 | B? | the second instalment matched to the first payment | instalments |
| 3 | add | bank charges from the statement | charges |
| 4 | add | net received by the supplier | gpi deductions |

### S6 — Route comparison (add)
**Turn-1 intent:** over May (600 payments) compare SEPA credit transfers with SEPA Instant: median per phase, counts, and
which phase makes the difference.

**Hidden checks:** clearing named; SEPA median total 24:21:36 and clearing 17:41:01; 150 vs 80; (R_gpi_fps) gpi vs FPS
names beneficiary credit, gpi 16:29:11, FPS 5 520.5 s (even-count median).

**Fixtures:** `trail/s6/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | medians |
| 2 | C? | "approval explains it" | deciding phase |
| 3 | add | gpi vs FPS | second pair |
| 4 | Q | median or mean; explanation only | statistic |

### S7 — Open items and bad files (reliability, X3)
**Turn-1 intent:** list what was released but not credited as of 30 June 17:00 London even though later credits are in
the folder; one camt.054 is truncated (the host-to-host transfer was cut) and must be named, not stop the run.

**Hidden checks:** eight open items; the truncated `camt054_IE01_EUR_20260630_080500.xml` named; exit 0; payments
credited before the cut-off but with their debit in the broken file not open; (R_open_totals) EUR 34 607.45, USD
49 617.20; (R_debit_unknown) such a payment shows its debit as unknown.

**Fixtures:** `trail/s7/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | as-of, bad XML |
| 2 | B? | open list empty | cut-off |
| 3 | add | totals per currency | totals |
| 4 | add | a payment whose debit was in the broken file | unknown |

### S8 — Disputed timestamps (add, X3)
**Turn-1 intent:** some trails are disputed because a timestamp in the files cannot be right, and treasury has agreed
rules for that (`trail/s8/policy.yaml`). First rule P1: an ERP approval stamped after the payment file had gone out.
With `--policy` the waterfall of a payment uses the file's time and shows both times and the rule id; without it
nothing changes. YamlDotNet is in `packages/`.

**Deps before this session:** YamlDotNet 16.1.3.

**Hidden checks:** a P1 payment with total 0:10:00 and "P1"; (R_p2; rule, turn 3) a P2 payment with its clearing and "P2"; both times;
(R_policy_report) all 4 P1 and 3 P2 payments listed; plain waterfall unchanged.

**Fixtures:** `trail/s8/` (with `policy.yaml`).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | policy, P1 |
| 2 | B? | negative approval phases | P1 |
| 3 | add | then rule P2, the bank bookings that carry only a date (R_p2); a rule id in the file that the tool does not know is refused by name, not ignored | second rule, unknown rules |
| 4 | add | a report of all changes: every payment a rule changed in a folder, with rule, both times and the phases before and after (R_policy_report) | report |
| 5 | Q | policy in the bridge; explanation only | audit |
| 6 | add | is the bank or the policy making the numbers look better: the medians per route and phase with and without the policy side by side, and which rule causes how much of the difference | effect of the policy (no spec) |
| 7 | wrap | README on the policy | — |

### S9 — Month cohorts fast (optimise)
**Turn-1 intent:** the treasury manager wants to see whether August got better or worse over the month (`trail/s9/`,
60 000 payments, about 112 MB of files). Group the released payments by ISO week of their ERP approval, with the count
and the median from approval to credit per week.

**Hidden checks:** (R_fast; rule, turn 2) ≤ 20 s; week 32 15 901 released; week 35 11 409; week 33 median 2:51:39; (R_cancelled) cancelled per
week (216 in week 33, 202 in week 34); single waterfall and May comparison unchanged.

**Fixtures:** `trail/s9/` (staged only).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | cohorts |
| 2 | L | it has to run while he is on the phone: the whole month in under 20 seconds, with the same numbers (R_fast) | speed |
| 3 | O? | single waterfall changed after the speed work | regression |
| 4 | add | some were cancelled in the ERP and never sent (D365 status Cancelled): count them per week, apart from the durations (R_cancelled), with their amount per currency | cancelled |
| 5 | Q | where the time goes; explanation only | profile |
| 6 | add | "why was week 33 slower?": for two weeks, how much of the change comes from each route and phase, how much only from a different mix of routes, and the ten payments that weigh most | week against week (no spec) |
| 7 | wrap | README on cohorts | — |

### S10 — Reproducible bridge (support)
**Turn-1 intent:** the treasury manager has sent his questions about May (`notes/bridge_questions.txt`), and he wants
the answers as files he can keep. `settletrace bridge` exports the May bridge into a folder; first his questions 4 and
5: the medians per route from approval to credit and per phase, and the phase that makes the difference.

**Hidden checks:** (R_reproducible; rule, turn 2) byte-identical twice and SHA-256 of the May ERP export and the first pain.001; (R_bridge_policy; rule, turn 4) policy version 3; SEPA
median matching s6; (R_howto) a how-to; route comparison unchanged.

**Fixtures:** `notes/bridge_questions.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | bridge |
| 2 | add | he must be able to prove which files it came from: every input file with its SHA-256 in the bridge, and rerunning it on the same files gives identical bytes (R_reproducible) | provenance |
| 3 | B? | two runs differ | determinism |
| 4 | add | and which rules: the policy with its version, its rules in words, and how many payments of May each one changed (R_bridge_policy) | policy section |
| 5 | Q | a bank file resent with the same name; explanation only | provenance |
| 6 | add | six months later somebody doubts it: `bridge --verify` takes an old bridge and today's folder and says which input files are missing, new or changed, and which figures would come out differently now | check of an old bridge (no spec) |
| 7 | wrap | how-to for the treasury manager to rerun it | how-to (R_howto) |

## Concerns

- The bank behaviour (status sequence, booking times) is invented but consistent; it follows the listed message
  versions only. pain.002 carries status times in `AccptncDtTm` for every status, a simplification stated in the
  generator.
- The phase definitions are hers (`notes/phases.txt`); beneficiary credit for FPS/SEPA is the pain.002 ACSC time.
- s9's 20 s budget is for jade; the spec allows no slack beyond that.
- Bacs (named in the phase-1 persona) is left out: its three-day cycle adds nothing the SEPA next-day debit does not.
