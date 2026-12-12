# collateralloc — daily collateral allocation planner for a mortgage bank's treasury (Java 21, Maven, Lanterna, ojAlgo, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#7`, audit v3 verdict MINOR, edits applied)
· **Domain:** treasury / collateral management / optimisation · **Depth:** 4/5 · **Card id:** `collateralloc`

**Persona:** Kaisa Lehtonen, 41, collateral management engineer in the treasury of a Finnish mortgage bank (fictional,
unnamed). Every morning two people allocate the bank's bonds to the Eurosystem credit pool, bilateral repos with two
banks and the margin calls under one of those agreements. Ritva, who has done it for nineteen years, retires at the end
of the year; her rules live in her head and a page of notes, and after the last issuer downgrade nobody could say before
lunch what it meant for the day's plan. Kaisa writes the treasury's Java services; she wants a planner the desk can run
at 08:00, that explains every "not eligible", keeps yesterday's allocation unless moving pays, and answers what-ifs.

**Why not an existing tool:** custody and vendor optimisers are commercial and sit with the custodian; FINOS CDM is a data
standard, not a planner; ojAlgo is a solver library. Nothing open takes the Eurosystem haircut table, two bilateral
agreements and yesterday's plan and produces this morning's allocation with reasons.

## Stack

**Language / toolchain:** Java 21 (Temurin), Maven 3.9.9 offline, JUnit 5; one shaded jar `target/collateralloc.jar`
with subcommands (picocli) and a TUI (`collateralloc tui`, Lanterna) from s3.

| Library | Why (one line) | From |
|---|---|---|
| info.picocli:picocli 4.7.6 | CLI | s1 |
| org.apache.commons:commons-csv 1.12.0 | inventory, obligations, schedules | s1 |
| org.junit.jupiter:junit-jupiter 5.11.3 (test) | tests | s1 |
| com.googlecode.lanterna:lanterna 3.1.2 | the desk's TUI | s3 |
| org.ojalgo:ojalgo 53.3.0 | the optimiser: an LP (continuous nominal allocations) | s6 |

**Kept hand-written (the measurable core):** haircut lookup by category, credit quality step, residual-maturity
bucket and coupon type; the bilateral eligibility rules and their dated versions (a small rule language from s5);
the greedy allocator by Ritva's rules; daily state and substitution counting; the LP model (cost, linearised
substitution penalty |x − x_yesterday|, concentration limits as linear constraints); the what-if diff; warm start and
decomposition.

**Model note (audit):** the optimiser is an **LP via ojAlgo**: continuous nominal allocations, the substitution penalty
linearised with x = y + p − m, concentration limits as linear constraints. No integers; integrality would only come in
for minimum-transfer lots, if those are ever added.

**System libraries:** none. **Size:** shaded jar ≈ 9 MB; her files 0.6 MB plus the 260 KB source PDF.

## Feasibility

**Verdict: PASS (JVM toolchain not on jade)**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS with JDK | Temurin 21 + Maven with a pre-filled ~/.m2 (not on jade: `jade_ok: false`) |
| Run offline | PASS | CSV/text in, CSV/text out, a TUI in the terminal |
| Assets obtainable | PASS | real Eurosystem haircut Table 2 (consolidated Guideline (EU) 2016/65 as of 6 May 2024, fetched once); everything else generated |
| Testable objectively | PASS | haircuts and capacities exact; greedy totals exact by Ritva's written rules; LP objective against the generator's own simplex (gap tolerance) |
| Size | PASS | 0.6 MB samples + 0.26 MB PDF, all committed |
| Growth | PASS | feasibility → greedy → TUI → daily state → dated schedules → LP → a limits fix → what-ifs → retiring the greedy → speed |

## Assets

**Where the persona keeps it:** a project folder with `inventory/`, `obligations/`, `schedules/`, `state/`, `notes/`,
`scale/`, as exported each morning from the bank's securities system and the agreements file.
**Local set:** `assets/collateralloc/` (this repo).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `schedules/eurosystem_table2_2023-06-29.csv`, `schedules/eurosystem_categories.csv` | Eurosystem valuation haircuts for marketable assets in categories I–IV (credit quality steps 1–2 and 3, eight residual-maturity buckets, fixed/floating and zero coupon), transcribed from Guideline (EU) 2016/65 (ECB/2015/35) Annex Table 2, in force from 29 June 2023; issuer type → category per Table 1 | EU legal text, reuse permitted with acknowledgement | 3 KB | s1– |
| `schedules/nordhavn_schedule_2024-03-01.txt`, `kvarnby_schedule_2024-09-01.txt` | the two bilateral agreements' eligibility, haircuts and concentration limits | generated | 1 KB | s1– |
| `inventory/positions_2025-10-06.csv` | 93 positions: fictional issuers in every category, credit quality steps 1–4, fixed/floating/zero, a USD bond, the bank's own unsecured issue (close link), two pledged covered bonds | generated | 9 KB | s1– |
| `obligations/obligations_2025-10-06.csv` | Eurosystem credit 860 M, two Nordhavn repos, a Kvarnby repo and a Kvarnby CSA margin call | generated | 1 KB | s1– |
| `notes/allocation_rules_from_ritva.txt` | Ritva's morning rules (order, cheapest-to-deliver key, rounding, buckets) | written | 1 KB | s2 |
| `state/allocation_2025-10-03.csv` | Friday's allocation | generated | 2 KB | s2, s6– |
| `inventory/positions_2025-10-07.csv`, `obligations/obligations_2025-10-07.csv` | Tuesday: one bond sold, one bought, prices moved, Eurosystem need up to 905 M | generated | 10 KB | s4 |
| `notes/nordhavn_amendment_2025-10-08.txt` | Nordhavn's schedule from 15 October (covered bonds in, under 7 years, new haircuts) | written | 1 KB | s5 |
| `notes/internal_audit_2025-11-04.txt` | agreement excerpts: limits on haircut-adjusted value | written | 1 KB | s7 |
| `notes/optimiser_review_2026-01-12.txt` | 60 recorded days: the optimiser never worse | written | 1 KB | s9 |
| `scale/positions_5000.csv`, `scale/obligations_40.csv` | 5 000 positions × 40 obligations | generated | 480 KB | s10 |
| `check_inputs/` | an impossible obligation; old settings with `allocator=greedy`, `sticky=true`; never staged | generated | 1 KB | hunts, s9 |
| `gen/src/celex_02015o0035-20240506_en_txt.pdf` | the consolidated Guideline text the table was typed from | EUR-Lex consolidated text (via Suomen Pankki's copy) | 260 KB | provenance |
| `truth/collateralloc.json` | haircut examples, capacities, greedy and sticky totals, day-2 changes, dated capacities, LP objectives, limit shares, what-if outcome | reference engine | 5 KB | all checks |

## Product thinking

**Vision.** At 08:00 the desk loads the morning files and gets a plan that meets every obligation at the lowest cost,
moves as few bonds as it should, respects every agreement, and can say in one line why any bond can't go anywhere.

**Who uses it and why.** Kaisa builds and runs it; the two allocators (one after January) work in the TUI; treasury
management asks the what-ifs; internal audit reads the limit reports.

**Core domain model.**
- `Position` (ISIN, issuer, issuer type, credit quality step, coupon type, maturity, currency, nominal, dirty price,
  opportunity cost, status, close link).
- `Obligation` (id, kind, counterparty, schedule, required value, priority, due time).
- `Schedule` (dated versions: eligibility rules, haircut table, concentration limits), `Haircut` lookup.
- `Allocation` (date, obligation, ISIN, nominal; pinned/locked), `Plan`, `Scenario` (base, change, diff).

**Hard technical cores.** Bucket arithmetic on calendar anniversaries; the right table per obligation and per date;
reasons for ineligibility that name the rule; greedy by a written rule set, deterministic to the euro; an LP with a
linearised penalty and limits written as linear rows; warm start from yesterday and decomposition by obligation family.

**Done at month 10.** `collateralloc` plans each morning with ojAlgo under every agreement and the Eurosystem table in
force that day, keeps its state day to day, shows the plan in a TUI with pins, locks and explanations, runs what-ifs
against the base plan, and solves the bank's full book in seconds from yesterday's solution.

**Prompt guards.** Turn 1 of every session says where the files are; Maven offline only; no network. Prompts quote what
Kaisa sees (an obligation line, a TUI row, a reason), never truth.

**Planted clashes (X):**
- **X1 (s2 → s9): greedy and sticky.** In s2 Kaisa writes Ritva's greedy rules into code and, because the desk hates
  re-booking bonds, asks for a sticky setting: never move yesterday's bond unless the obligation is short. In s9 the
  optimiser's substitution penalty does that job better on 60 recorded days; both the greedy allocator and the sticky
  setting are retired, with settings and saved scenarios migrated.
- **X2 (s1 → s7): concentration base.** The s1 agreements say "no single issuer above 25 % of the collateral" without
  saying which value; the s7 audit excerpts say haircut-adjusted value.
- **X3 (s1 → s5): one schedule per counterparty.** Nordhavn amends its schedule from a date; plans either side must use
  the right one.

**Test surface (GUESSES until built):** `java -jar target/collateralloc.jar` with `feasibility`, `explain ISIN [--obligation
O]`, `plan --date D --inventory F --obligations F [--yesterday F] [--allocator greedy|optimiser] [--sticky]
[--pin ISIN:O] [--out F]`, `state save|show`, `schedules check --date D`, `compare`, `whatif downgrade ISSUER --cqs N`,
`limits report`, `tui`; `mvn -o -q test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Inventory, schedules, feasibility** (add) | load positions, obligations, the Eurosystem table and two agreements; haircut per position and obligation; capacity per obligation; "not eligible" with the rule | covered 2056 bond ECB 10.0 / Kvarnby 12.0; CQS-3 sovereign ECB 8.5; zero 2056 ECB 9.0; own issue (close link), USD bond, CQS 4 named; ECB capacity 2 213 554 808.00 | `inventory/positions_2025-10-06.csv`, `obligations/…`, `schedules/…` | B bucket edge, B zero coupon column, add pledged positions | picocli, commons-csv, JUnit |
| 2 | **Morning greedy and sticky** (add, X1 planted) | Ritva's rules as the allocator; plan with cost; Friday's plan as yesterday; sticky setting | greedy cost 4 105.22/day, 48 lines, ECB 860 000 171.34; sticky cost 4 223.45, 6 lines changed | `notes/allocation_rules_from_ritva.txt`, `state/allocation_2025-10-03.csv` | B rounding, B tie order, add sticky | none new |
| 3 | **The desk's TUI** (add) | Lanterna grid by obligation, pin/lock, explain view | pinned bond appears in its obligation; explain names the rule | `state/allocation_2025-10-03.csv` | B terminal resize, Q keyboard map | Lanterna |
| 4 | **Day to day** (add) | saved state; Tuesday starts from Monday; substitutions counted and listed | sold XS0931048994 replaced in ECB-CREDIT; 9 lines changed; cost 4 314.44 | `inventory/positions_2025-10-07.csv`, `obligations/obligations_2025-10-07.csv` | B sold bond still allocated, add substitution report | none new |
| 5 | **Dated schedules** (support, X3) | schedules as dated files in a small rule language; Nordhavn's amendment from 15 October | Nordhavn capacity 403 308 256.50 on 14 Oct, 587 717 223.00 on 15 Oct; covered XS7881417822 not eligible → 3.5 % | `notes/nordhavn_amendment_2025-10-08.txt` | B date boundary, Q rule syntax | none new |
| 6 | **Optimiser** (add) | ojAlgo LP: cost + substitution penalty (20 EUR per EUR m moved), limits; comparison report vs greedy | objective 9 744.77 (limits on haircut value; 9 773.30 market, 9 816.98 nominal accepted); no limits 4 675.91 vs greedy 5 505.24 | `state/allocation_2025-10-03.csv` | B penalty sign, L solve time | ojAlgo |
| 7 | **Limits on the right value** (reliability (fix), X2) | audit excerpts: limits on haircut-adjusted value; recompute, report, re-run saved scenarios | greedy Monday plan breaches Nordhavn: Nordic Infrastructure Bank 60.95 %, Merovia 26.97 %; optimiser 9 744.77 | `notes/internal_audit_2025-11-04.txt` | B aggregate across both Nordhavn repos, add breach report | none new |
| 8 | **What-ifs** (add) | downgrade, haircut add-on, new obligation; diff against base | Merovia to step 3: ECB 1.5 → 8.5 on XS5162409021, out of Nordhavn and Kvarnby; plan infeasible (Nordhavn limits) and says so | `inventory/positions_2025-10-06.csv` | B diff of unchanged lines, add scenario save | none new |
| 9 | **Retire the greedy** (remove, X1) | the optimiser review: remove the greedy allocator and the sticky setting; migrate settings and scenarios | `--allocator greedy` refused with a message; old settings load with a warning; optimiser objective unchanged | `notes/optimiser_review_2026-01-12.txt` | B old scenario crash, wrap docs | none new |
| 10 | **Seconds, not minutes** (optimise) | warm start from yesterday, decomposition by obligation family; 5 000 × 40 | warm ≤ 30 s; warm objective equals cold (0.1 %) | `scale/positions_5000.csv`, `scale/obligations_40.csv` | L memory, B decomposition misses shared bonds | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** JVM card: each turn is a 10–15 minute job (a whole feature with its subcommand, output and JUnit tests on
her real files); never a single flag.

### S1 — Inventory, schedules, feasibility (add)
**Turn-1 intent:** Kaisa wants `collateralloc`, a Java 21 CLI built with Maven offline, to load the morning files:
positions (`inventory/positions_2025-10-06.csv`), obligations (`obligations/obligations_2025-10-06.csv`), the Eurosystem
haircut table (`schedules/eurosystem_table2_2023-06-29.csv` with `eurosystem_categories.csv`) and the two bilateral
agreements as written (`schedules/nordhavn_schedule_2024-03-01.txt`, `kvarnby_schedule_2024-09-01.txt`). For every
position and obligation: eligible or not with the rule that says so, the haircut, the value after haircut; per
obligation the capacity if it had the whole free inventory to itself. Pledged positions are not available. Residual
maturity buckets by calendar anniversaries of the plan date.

**Deps before this session:** picocli 4.7.6, commons-csv 1.12.0, junit-jupiter 5.11.3.

**Hidden checks:**
- XS1310619280 (covered bond, 2056): Eurosystem 10.0 %, Kvarnby 12.0 %, Nordhavn not eligible.
- XS2722174229 (step-3 sovereign, 2030): Eurosystem 8.5 %; Nordhavn and Kvarnby not eligible (step 1–2 only).
- XS6709259564 (zero coupon, 2056): Eurosystem 9.0 % (zero-coupon column).
- Not eligible at the Eurosystem with the reason: XS0018061183 (close link), XS2972869098 (USD), XS0452860496 (step 4).
- Capacity: ECB-CREDIT 2 213 554 808.00; Nordhavn 403 308 256.50.
- (hunt) an obligation of 5 bn (`check_inputs/obligations_impossible.csv`) is reported infeasible, no crash.
- mvn test passes.

**Fixtures:** `inventory/positions_2025-10-06.csv`, `obligations/obligations_2025-10-06.csv`,
`schedules/eurosystem_table2_2023-06-29.csv`, `schedules/eurosystem_categories.csv`,
`schedules/nordhavn_schedule_2024-03-01.txt`, `schedules/kvarnby_schedule_2024-09-01.txt`; check-only
`check_inputs/obligations_impossible.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | eligibility, haircuts |
| 2 | B? | a bond maturing exactly five years after the plan date is in the 3–5 bucket | bucket edge |
| 3 | B? | the zero-coupon sovereign gets the fixed-coupon haircut | coupon column |
| 4 | add | `explain ISIN` for every obligation | reasons |
| 5 | wrap | README | — |

### S2 — Morning greedy and sticky (add, X1 planted)
**Turn-1 intent:** Ritva wrote her rules down (`notes/allocation_rules_from_ritva.txt`): obligations by priority,
cheapest-to-deliver by opportunity cost per euro after haircut, ties by ISIN, steps of 1,000 nominal rounding up. Make
that the allocator: a plan per obligation with nominal, value and daily cost (market value × bps / 10 000 / 360), any
shortfall named. The desk hates re-booking: with Friday's plan (`state/allocation_2025-10-03.csv`) as yesterday, a
sticky setting keeps every bond where it was if it is still eligible, and only tops up an obligation that is short.

**Hidden checks:**
- Greedy: daily cost 4 105.22; 48 allocation lines; ECB-CREDIT value 860 000 171.34; no shortfall.
- (R_sticky) sticky from Friday: cost 4 223.45, 6 lines differ from Friday.

**Fixtures:** `notes/allocation_rules_from_ritva.txt`, `state/allocation_2025-10-03.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | greedy |
| 2 | B? | equal keys come out in a different order every run | ties |
| 3 | add | the sticky setting | X1 planted |
| 4 | B? | MARGIN-KVB over-delivered by a whole bond | rounding |

### S3 — The desk's TUI (add)
**Turn-1 intent:** the allocators work in a terminal: a Lanterna TUI with the plan as a grid by obligation (bond,
nominal, value, haircut, cost), keys to pin a bond to an obligation or lock a line before re-planning, and an explain
pane for the selected bond ("not eligible for REPO-NHB-1: credit quality step 3"). Everything the TUI does is also a CLI
command so it can be scripted.

**Deps before this session:** lanterna 3.1.2.

**Hidden checks:**
- Pinning XS2722174229 to ECB-CREDIT puts it in ECB-CREDIT's lines.
- `explain XS2722174229 --obligation REPO-NHB-1` names the credit-quality rule.

**Fixtures:** `state/allocation_2025-10-03.csv` (Friday's plan, opened in the grid; no new files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | TUI |
| 2 | B? | the grid breaks when the terminal is narrow | layout |
| 3 | Q | which keys (explain only) | design |

### S4 — Day to day (add)
**Turn-1 intent:** plans are saved per day; Tuesday (`inventory/positions_2025-10-07.csv`,
`obligations/obligations_2025-10-07.csv`) starts from Monday's saved plan: a sold bond leaves, a new purchase is
available, prices moved, the Eurosystem need rose to 905 M. Count and list substitutions (lines that changed) per
obligation.

**Hidden checks:**
- XS0931048994 (sold Monday evening) is gone; its ECB-CREDIT share is replaced.
- Tuesday's sticky plan from Monday: 9 lines changed, daily cost 4 314.44.

**Fixtures:** `inventory/positions_2025-10-07.csv`, `obligations/obligations_2025-10-07.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | state |
| 2 | B? | the sold bond is still allocated | inventory change |
| 3 | add | substitution report | output |

### S5 — Dated schedules (support, X3)
**Turn-1 intent:** Nordhavn sent an amendment (`notes/nordhavn_amendment_2025-10-08.txt`): from 15 October covered
bonds are eligible, maturity under 7 years, new haircuts. Agreements become dated schedule files in a small rule
language (eligibility conditions, haircut table, limits, effective date), the Eurosystem table included; a plan uses
the version in force on its date.

**Hidden checks:**
- Nordhavn capacity 403 308 256.50 on 2025-10-14 and 587 717 223.00 on 2025-10-15.
- XS7881417822 (covered bond): not eligible for Nordhavn on the 14th, 3.5 % on the 15th.

**Fixtures:** `notes/nordhavn_amendment_2025-10-08.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | dated rules |
| 2 | B? | the 15th still uses the old table | boundary |
| 3 | Q | rule-language syntax (explain only) | design |

### S6 — Optimiser (add)
**Turn-1 intent:** an exact optimiser next to the greedy one, with ojAlgo: an LP over continuous nominal allocations
minimising daily funding cost plus a substitution penalty of 20 EUR per EUR million moved from yesterday's plan (|x −
x_yesterday| linearised), every obligation met, inventory respected, the agreements' concentration limits as linear
constraints. A comparison report: greedy vs optimiser cost, bonds moved, limits.

**Deps before this session:** ojalgo 53.3.0.

**Hidden checks:**
- Monday with Friday as yesterday: objective 9 744.77 (limits on haircut-adjusted value; 9 773.30 on market value or
  9 816.98 on nominal also accepted here), within 0.1 %.
- Without limits: 4 675.91; the greedy plan's objective 5 505.24 is in the comparison.

**Fixtures:** `state/allocation_2025-10-03.csv` (yesterday for the penalty; no new files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | LP |
| 2 | B? | the penalty rewards moving bonds | sign |
| 3 | L | the solve takes a minute | model size |
| 4 | add | comparison report | output |

### S7 — Limits on the right value (reliability (fix), X2)
**Turn-1 intent:** internal audit's finding (`notes/internal_audit_2025-11-04.txt`) quotes both agreements: limits apply
to haircut-adjusted value, Nordhavn's across all its transactions, Kvarnby's per transaction. Apply them that way in
the optimiser and in a limits report for any plan, and re-run saved scenarios.

**Hidden checks:**
- Limits report on Monday's greedy plan: Nordhavn breaches for Nordic Infrastructure Bank 60.95 % and Republic of
  Merovia 26.97 %.
- Optimiser objective 9 744.77.

**Fixtures:** `notes/internal_audit_2025-11-04.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | limits |
| 2 | B? | the two Nordhavn repos are limited separately | aggregation |
| 3 | add | re-run of saved scenarios with a diff | scenarios |

### S8 — What-ifs (add)
**Turn-1 intent:** "what does a downgrade mean before lunch": scenarios in the TUI and CLI: an issuer's credit quality
step changes (haircut rows move, eligibility may go), a haircut add-on, a new obligation; each re-plans from the base and
shows the diff.

**Hidden checks:**
- Merovia to step 3: XS5162409021's Eurosystem haircut 1.5 → 8.5 %, no longer eligible at Nordhavn or Kvarnby.
- The scenario is infeasible under Nordhavn's limits and says so, naming the Nordhavn repos.

**Fixtures:** `inventory/positions_2025-10-06.csv` (the base day; no new files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | scenarios |
| 2 | B? | unchanged lines shown as changed | diff |
| 3 | add | save and reload scenarios | persistence |

### S9 — Retire the greedy (remove, X1)
**Turn-1 intent:** the desk's review (`notes/optimiser_review_2026-01-12.txt`): over 60 days the optimiser never lost
to the greedy and its penalty keeps yesterday's bonds better than the sticky rule. Remove the greedy allocator and the
sticky setting entirely; settings and saved scenarios that name them are migrated with a warning.

**Hidden checks:**
- `plan --allocator greedy` is refused with a message pointing at the optimiser.
- Old settings (`check_inputs/settings_with_sticky_greedy.properties`) load with a warning; the plan uses the optimiser
  (9 744.77).

**Fixtures:** `notes/optimiser_review_2026-01-12.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | B? | an old scenario file crashes on load | migration |
| 3 | wrap | README and changelog | — |

### S10 — Seconds, not minutes (optimise)
**Turn-1 intent:** the full book: `scale/positions_5000.csv` and `scale/obligations_40.csv`. Warm start from
yesterday's solution and decomposition by obligation family where families share no bonds; the warm solve within 30
seconds and at least five times faster than cold, with the same objective.

**Hidden checks:**
- Warm solve ≤ 30 s.
- Warm objective equals the cold objective within 0.1 %.

**Fixtures:** `scale/positions_5000.csv`, `scale/obligations_40.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | speed |
| 2 | B? | decomposition splits families that share bonds | correctness |
| 3 | L | memory of the model | size |

## Concerns

- **Removal story:** the greedy allocator and the sticky setting (s2) are superseded by a better feature (s6's
  optimiser), on 60 days of evidence; no incident.
- **No fix presumes a bug:** s7 brings agreement excerpts that settle a base s1 never stated.
- **LP truth** comes from the generator's own two-phase simplex; checks allow 0.1 % gap, and s6 accepts the three
  readings of the s1 limit wording.
- **TUI** is driven through the same CLI commands in checks; the Lanterna screen itself is not checked headless.
- JVM toolchain (set-wide): `jade_ok: false`.
