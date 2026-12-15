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
| 1 | **Inventory, schedules, feasibility** (add) | load the morning's positions and the Eurosystem table; haircut and value after haircut per bond | covered 2056 bond ECB 10.0 / Kvarnby 12.0; CQS-3 sovereign ECB 8.5; zero 2056 ECB 9.0; own issue (close link), USD bond, CQS 4 named; ECB capacity 2 213 554 808.00 | `inventory/positions_2025-10-06.csv`, `obligations/…`, `schedules/…` | add the two agreements, B bucket edge, add `explain ISIN`, B zero coupon column, add capacity | picocli, commons-csv, JUnit |
| 2 | **Morning greedy and sticky** (add, X1 planted) | Ritva's rules as the allocator: a plan per obligation with cost and shortfalls; later turns: the sticky setting, the ranking behind each choice | greedy cost 4 105.22/day, 48 lines, ECB 860 000 171.34; sticky cost 4 223.45, 6 lines changed | `notes/allocation_rules_from_ritva.txt`, `state/allocation_2025-10-03.csv` | B tie order, add sticky, B rounding, add the ranking behind the plan | none new |
| 3 | **The desk's TUI** (add) | Lanterna grid by obligation with an explain pane, read only; later turns: pin and lock with a re-plan, a key script with a screen dump | pinned bond appears in its obligation; explain names the rule | `state/allocation_2025-10-03.csv` | add pin/lock and re-plan, B narrow terminal, add key script and screen dump, Q keyboard map | Lanterna |
| 4 | **Day to day** (add) | plans saved per day; Tuesday planned from Monday's; later turns: the substitution report, the movement list for the back office | sold XS0931048994 replaced in ECB-CREDIT; 9 lines changed; cost 4 314.44 | `inventory/positions_2025-10-07.csv`, `obligations/obligations_2025-10-07.csv` | B sold bond still allocated, add substitution report, add movement list | none new |
| 5 | **Dated schedules** (support, X3) | Nordhavn's amendment applied by plan date; later turns: agreements as dated files in a small rule language, a what-changes report between two versions | Nordhavn capacity 403 308 256.50 on 14 Oct, 587 717 223.00 on 15 Oct; covered XS7881417822 not eligible → 3.5 % | `notes/nordhavn_amendment_2025-10-08.txt` | B date boundary, M rule files instead of code, add what changes between two versions, Q rule syntax | none new |
| 6 | **Optimiser** (add) | ojAlgo LP beside the greedy: daily cost plus 20 EUR per EUR m moved; later turns: concentration limits, the comparison with the greedy | objective 9 744.77 (limits on haircut value; 9 773.30 market, 9 816.98 nominal accepted); no limits 4 675.91 vs greedy 5 505.24 | `state/allocation_2025-10-03.csv` | B penalty sign, add concentration limits, L solve time, add comparison report | ojAlgo |
| 7 | **Limits on the right value** (reliability (fix), X2) | the optimiser's limits on the basis audit quotes; later turns: a limits report for any plan, the saved days re-run | greedy Monday plan breaches Nordhavn: Nordic Infrastructure Bank 60.95 %, Merovia 26.97 %; optimiser 9 744.77 | `notes/internal_audit_2025-11-04.txt` | B aggregate across both Nordhavn repos, add limits report, add saved plans re-run | none new |
| 8 | **What-ifs** (add) | a downgrade scenario re-planned with the optimiser and shown against the base; later turns: haircut add-ons and new obligations, saved scenarios, the TUI | Merovia to step 3: ECB 1.5 → 8.5 on XS5162409021, out of Nordhavn and Kvarnby; plan infeasible (Nordhavn limits) and says so | `inventory/positions_2025-10-06.csv` | B diff of unchanged lines, add haircut add-on and new obligation, add saved scenarios, add scenarios in the TUI | none new |
| 9 | **Retire the greedy** (remove, X1) | remove the greedy allocator and the sticky setting; later turns: old settings and scenarios migrated, a new yardstick for the comparison report | `--allocator greedy` refused with a message; old settings load with a warning; optimiser objective unchanged | `notes/optimiser_review_2026-01-12.txt` | add migration of settings and scenarios, B old scenario crash, M comparison without the greedy, wrap docs | none new |
| 10 | **Seconds, not minutes** (optimise) | warm start from yesterday, decomposition by obligation family; 5 000 × 40 | warm ≤ 30 s; warm objective equals cold (0.1 %) | `scale/positions_5000.csv`, `scale/obligations_40.csv` | L memory, B decomposition misses shared bonds | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** JVM card: each turn is a 10–15 minute job (a whole feature with its subcommand, output and JUnit tests on
her real files); never a single flag.

### S1 — Inventory, schedules, feasibility (add)
**Turn-1 intent:** every morning two people allocate the bank's bonds to the Eurosystem pool, the repos and the margin
calls by hand, and Ritva, the one who knows all the rules, retires at the end of the year. So Kaisa wants
`collateralloc`, a Java 21 CLI the desk can run at 08:00. First step, the Eurosystem only: load this morning's
positions (`inventory/positions_2025-10-06.csv`) and the Eurosystem haircut table
(`schedules/eurosystem_table2_2023-06-29.csv` with `eurosystem_categories.csv`) and show for each bond the haircut and
the value after haircut, or that the table does not take it. Maven runs offline; picocli, commons-csv and JUnit 5 are
in the local repository.

**Deps before this session:** picocli 4.7.6, commons-csv 1.12.0, junit-jupiter 5.11.3.

**Hidden checks:**
- (R_agreements, turn 2) XS1310619280 (covered bond, 2056): Eurosystem 10.0 %, Kvarnby 12.0 %, Nordhavn not eligible.
- (R_agreements, turn 2) XS2722174229 (step-3 sovereign, 2030): Eurosystem 8.5 %; Nordhavn and Kvarnby not eligible (step 1–2 only).
- XS6709259564 (zero coupon, 2056): Eurosystem 9.0 % (zero-coupon column).
- (R_explain, turn 4) Not eligible at the Eurosystem with the reason: XS0018061183 (close link), XS2972869098 (USD), XS0452860496 (step 4).
- (R_capacity, turn 6) Capacity: ECB-CREDIT 2 213 554 808.00; Nordhavn 403 308 256.50.
- (hunt, after R_capacity) an obligation of 5 bn (`check_inputs/obligations_impossible.csv`) is reported infeasible, no crash.
- mvn test passes.

**Fixtures:** `inventory/positions_2025-10-06.csv`, `obligations/obligations_2025-10-06.csv`,
`schedules/eurosystem_table2_2023-06-29.csv`, `schedules/eurosystem_categories.csv`,
`schedules/nordhavn_schedule_2024-03-01.txt`, `schedules/kvarnby_schedule_2024-09-01.txt`; check-only
`check_inputs/obligations_impossible.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | Eurosystem haircuts |
| 2 | add | the two bilateral agreements next to the Eurosystem, as written (`schedules/nordhavn_schedule_2024-03-01.txt`, `schedules/kvarnby_schedule_2024-09-01.txt`): haircut and value per bond for each obligation in `obligations/obligations_2025-10-06.csv` | agreements, obligations |
| 3 | B? | a bond maturing exactly five years after the plan date is in the 3–5 bucket | bucket edge |
| 4 | add | `explain ISIN`: one bond against every obligation, with the rule behind each "not eligible"; the Eurosystem takes neither the bank's own issue (close link) nor a bond that is not in euro, which the table file does not say | reasons |
| 5 | B? | the zero-coupon sovereign gets the fixed-coupon haircut | coupon column |
| 6 | add | per obligation, the capacity if it had the whole free inventory to itself, next to what it needs; pledged positions do not count | capacity, shortfall |
| 7 | wrap | README | — |

### S2 — Morning greedy and sticky (add, X1 planted)
**Turn-1 intent:** Ritva has written down how she allocates in the morning (`notes/allocation_rules_from_ritva.txt`),
and the desk wants the machine to make the first plan of the day her way. Make her rules the allocator for every
obligation of the morning, under the Eurosystem table and the Nordhavn and Kvarnby agreements in `schedules/` (the
Eurosystem takes no own issue and only euro bonds): a plan with nominal, value and daily cost per line (market value ×
bps / 10 000 / 360), the total cost, and any shortfall named.

**Hidden checks:**
- Greedy: daily cost 4 105.22; 48 allocation lines; ECB-CREDIT value 860 000 171.34; no shortfall.
- (R_sticky) sticky from Friday: cost 4 223.45, 6 lines differ from Friday.

**Fixtures:** `notes/allocation_rules_from_ritva.txt`, `state/allocation_2025-10-03.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | greedy |
| 2 | B? | equal keys come out in a different order every run | ties |
| 3 | add | the desk hates re-booking bonds: with Friday's plan (`state/allocation_2025-10-03.csv`) as yesterday, a sticky setting keeps every bond where it was while it is still eligible and only tops up an obligation that is short (R_sticky) | X1 planted |
| 4 | B? | MARGIN-KVB over-delivered by a whole bond | rounding |
| 5 | add | Ritva wants to hold the plan against her own head: for one obligation, the bonds in the order the allocator looked at them, with cost per euro of value, what was taken, and for each bond passed over the reason (already used up by which obligation, pledged, not eligible and by which rule) | the ranking behind a plan (no spec) |

### S3 — The desk's TUI (add)
**Turn-1 intent:** the two allocators work in a terminal and will not read plan files, so the planner gets a screen: a
Lanterna TUI that opens the day's plan as a grid by obligation, with bond, nominal, value, haircut and cost, and for
the selected bond a pane that says why it cannot go to the other obligations, the same line `explain ISIN --obligation
REPO-NHB-1` gives at the prompt ("not eligible for REPO-NHB-1: credit quality step 3"). Look only for now; nothing on
the screen changes the plan yet. Lanterna is in the local repository.

**Deps before this session:** lanterna 3.1.2.

**Hidden checks:**
- (R_pin, turn 2; on the screen R_tui_dump, turn 4) Pinning XS2722174229 to ECB-CREDIT puts it in ECB-CREDIT's lines.
- `explain XS2722174229 --obligation REPO-NHB-1` names the credit-quality rule.

**Fixtures:** `state/allocation_2025-10-03.csv` (Friday's plan, opened in the grid; no new files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | TUI |
| 2 | add | the allocators know things the rules do not: keys to pin a bond to an obligation or lock a line, then re-plan around them and see the cost before and after; the same from the command line (`plan --pin ISIN:OBLIGATION`) so it can be scripted (R_pin) | pins and locks in the allocator |
| 3 | B? | the grid breaks when the terminal is narrow | layout |
| 4 | add | before the desk relies on it there must be tests of the screen itself: the TUI also runs from a key script without a terminal, pins and re-plans and opens the pane as a person would, and dumps its screen as text (R_tui_dump) | scripted run |
| 5 | Q | which keys (explain only) | design |

### S4 — Day to day (add)
**Turn-1 intent:** so far every plan starts from a file somebody saved by hand. Now each day's plan is kept, and the
next morning starts from it: on Tuesday (`inventory/positions_2025-10-07.csv`,
`obligations/obligations_2025-10-07.csv`) the desk loads the new files and plans from Monday's saved plan, with the
sticky setting on as they run it every day. One bond was sold on Monday evening, one is new, and the Eurosystem needs
905 M.

**Hidden checks:**
- XS0931048994 (sold Monday evening) is gone; its ECB-CREDIT share is replaced.
- Tuesday's sticky plan from Monday: 9 lines changed, daily cost 4 314.44.

**Fixtures:** `inventory/positions_2025-10-07.csv`, `obligations/obligations_2025-10-07.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | state |
| 2 | B? | the sold bond is still allocated | inventory change |
| 3 | add | the counterparties charge for substitutions and the desk counts them by hand: per obligation the lines that changed since yesterday, what left, what came in and why (sold, no longer eligible, need went up, price moved), with the count per obligation and in total | substitution report |
| 4 | add | the back office has to move the bonds: from the two plans a list of what is delivered and what comes back per obligation, in the order it can be done, so that no bond is sent out before it has come back from its old place, with the obligations that are due first at the top and a clear line when two moves wait for each other | ordering the moves (no spec) |

### S5 — Dated schedules (support, X3)
**Turn-1 intent:** Nordhavn sent an amendment to its agreement (`notes/nordhavn_amendment_2025-10-08.txt`), in force
from 15 October, and the desk already plans ahead for that week. A plan, an `explain` and the capacity per obligation
must use the terms in force on their own date: the old schedule up to the 14th, the amended one from the 15th. Nothing
changes for the other agreement or the Eurosystem.

**Hidden checks:**
- Nordhavn capacity 403 308 256.50 on 2025-10-14 and 587 717 223.00 on 2025-10-15.
- XS7881417822 (covered bond): not eligible for Nordhavn on the 14th, 3.5 % on the 15th.

**Fixtures:** `notes/nordhavn_amendment_2025-10-08.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | dated rules |
| 2 | B? | the 15th still uses the old table | boundary |
| 3 | M | the next letter should not need a Java developer: agreements become dated schedule files in a small rule language (who is eligible, the haircut table, limits, in force from), with Nordhavn's two versions, Kvarnby's and the Eurosystem table moved into it and the hard-coded ones gone; a mistake in a file is reported with its line before anything is planned, and Monday's plan stays the same to the cent | rule language, conversion (no spec of its own; the earlier checks still run) |
| 4 | add | before the 15th treasury management asks what the letter is worth: compare two versions of a schedule on the current inventory, with the bonds that become eligible or drop out, the haircuts that move, and the capacity and cost for that counterparty before and after | version comparison (no spec) |
| 5 | Q | rule-language syntax (explain only) | design |

### S6 — Optimiser (add)
**Turn-1 intent:** the greedy plan is the cheapest first step for each obligation in turn, which is not the cheapest
plan for the bank. Add an exact optimiser next to it with ojAlgo: nominal per bond and obligation as continuous
amounts, every obligation met, no bond used beyond what is free, and the least daily cost plus a charge of 20 EUR per
EUR million moved away from yesterday's plan (`state/allocation_2025-10-03.csv`), because moving bonds costs the desk
work. Print that objective with the plan. The agreements' concentration limits are not in it yet.

**Deps before this session:** ojalgo 53.3.0.

**Hidden checks:**
- (R_limits, turn 3) Monday with Friday as yesterday: objective 9 744.77 (limits on haircut-adjusted value; 9 773.30 on market value or
  9 816.98 on nominal also accepted here), within 0.1 %.
- Without limits (from turn 1): 4 675.91; the greedy plan's objective 5 505.24 is in the comparison.

**Fixtures:** `state/allocation_2025-10-03.csv` (yesterday for the penalty; no new files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | LP |
| 2 | B? | the penalty rewards moving bonds | sign |
| 3 | add | both agreements limit how much of the collateral may come from one issuer or one type, and the plan breaks that today: put the limits of both agreements into the optimiser, with a switch to plan without them so the desk sees what they cost, and when no plan can meet them say which limit and which obligation (R_limits) | limits as linear rows, infeasible plans |
| 4 | L | the solve takes a minute | model size |
| 5 | add | the desk does not trust a solver it cannot check: one report for a day with greedy and optimiser side by side, cost, penalty and objective, bonds moved, limits used and broken, and the lines that differ with what each change saves | comparison report (no spec) |

### S7 — Limits on the right value (reliability (fix), X2)
**Turn-1 intent:** internal audit has read both agreements closely (`notes/internal_audit_2025-11-04.txt`), and the
planner may be measuring the concentration limits on the wrong value. Make the optimiser apply the Nordhavn and
Kvarnby limits on the basis the two excerpts give, and print with the plan which value each limit was measured on.
What to do with plans already made comes after that.

**Hidden checks:**
- (R_breach, turn 3) Limits report on Monday's greedy plan: Nordhavn breaches for Nordic Infrastructure Bank 60.95 % and Republic of
  Merovia 26.97 %.
- Optimiser objective 9 744.77.

**Fixtures:** `notes/internal_audit_2025-11-04.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | limits |
| 2 | B? | the two Nordhavn repos are limited separately | aggregation |
| 3 | add | audit wants to see it for any plan, also the greedy and the hand-made ones: a limits report with, per agreement, the share of each issuer or type, the limit, the room left, and the breaches first (R_breach) | limits report |
| 4 | add | finding 3 stays open until the past is dealt with: go over the days already saved, report which plans broke a limit on the right basis, re-run those days and show per day the lines and the cost that change, without touching the saved originals | re-run of saved days (no spec) |

### S8 — What-ifs (add)
**Turn-1 intent:** after the last issuer downgrade nobody could say before lunch what it meant for the day's plan. Let
the desk ask: `whatif downgrade "Republic of Merovia" --cqs 3` on Monday's book (`inventory/positions_2025-10-06.csv`)
takes that issuer at its new credit quality step, plans again with the optimiser and the agreements' limits, and shows
the difference from the base plan, bond by bond where the haircut or the eligibility moves. If an obligation can no
longer be met, say which.

**Hidden checks:**
- Merovia to step 3: XS5162409021's Eurosystem haircut 1.5 → 8.5 %, no longer eligible at Nordhavn or Kvarnby.
- The scenario is infeasible under Nordhavn's limits and says so, naming the Nordhavn repos.

**Fixtures:** `inventory/positions_2025-10-06.csv` (the base day; no new files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | scenarios |
| 2 | B? | unchanged lines shown as changed | diff |
| 3 | add | a downgrade rarely comes alone: two more kinds of change, a haircut add-on for an issuer or a type of bond and a new obligation with its own schedule and amount, and several changes combined in one scenario, with the cost of each shown on its own and together | combined scenarios (no spec) |
| 4 | add | treasury management asks the same four questions every month: save a scenario under a name, list them, and run all saved ones against another day's book in one table with cost, shortfalls and lines moved | persistence, batch run (no spec) |
| 5 | add | the allocators want it on their screen: choose a saved scenario in the TUI and see base and scenario side by side, changed lines marked, and go back to the base plan untouched | scenario view (no spec) |

### S9 — Retire the greedy (remove, X1)
**Turn-1 intent:** the desk has compared 60 recorded days (`notes/optimiser_review_2026-01-12.txt`) and agreed to
retire the greedy allocator and the sticky setting. Take both out, code, options, TUI and help, so the optimiser with
its limits is the only way to plan; whoever still asks for the greedy or the sticky setting is told what replaced it.

**Hidden checks:**
- `plan --allocator greedy` is refused with a message pointing at the optimiser.
- (R_migrate, turn 2) Old settings (`check_inputs/settings_with_sticky_greedy.properties`) load with a warning; the plan uses the optimiser
  (9 744.77).

**Fixtures:** `notes/optimiser_review_2026-01-12.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | add | the desk's settings files and saved scenarios still name them, and nobody will edit those by hand: read the old ones, plan with the optimiser and warn which entry was ignored, and one command that rewrites them all, keeps a copy and lists what it changed (R_migrate) | migration |
| 3 | B? | an old scenario file crashes on load | migration |
| 4 | M | the comparison report lost the greedy as its yardstick: compare the day's plan instead with leaving yesterday's plan as it is and only filling what is short, so treasury management still sees every month what planning saved | a new baseline that is a report only, not an allocator (no spec) |
| 5 | wrap | README and changelog | — |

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
