# stationrun — end-of-line test station runner for a contract manufacturer (C11, CMake + CTest, no libraries, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#19`, audit v3 verdict MINOR, edit
applied) · **Domain:** electronics manufacturing test · **Depth:** 4/5 · **Card id:** `stationrun`

**Persona:** Dominik Sauer, 41, test engineer at a contract manufacturer (fictional, unnamed) that builds industrial
sensor boards for five customers on line SMT-2 with three end-of-line stations. He writes C for the line's fixtures and
reads SCPI transcripts for fun. In April Kelbrook Controls returned a board that failed VREF at their incoming
inspection; the station had passed it, and nobody could say which limits it had been tested against, because someone
had widened VREF on the station's limits file during a shortage and set it back later. The station software is a
vendor's old sequencer with editable text limits and no history. Dominik is writing a replacement. Practical, terse,
wants every number traceable.

**Why not an existing tool:** OpenHTF, OpenTAP, TofuPilot's framework and librehtf are frameworks for writing tests in
Python or C#; none is a C station program with a retest-attempt policy, golden-unit gating, fixture counters and
limits-version reporting, and the line PCs run nothing but a C binary.

## Stack

**Language / toolchain:** C11, CMake ≥ 3.20 + CTest (`cmake -S . -B build && cmake --build build && ctest --test-dir
build`). One binary `stationrun`; a library for the plan, drivers, executor, records and reports.

| Library | Why | From |
|---|---|---|
| none | libc + POSIX only: termios for the instrument ptys and the operator screen, `select`, `clock_gettime` | s1 |

**Operator screen without ncurses:** jade has no ncurses headers and no sudo, so the screen is plain ANSI escape
sequences over termios (cursor moves, colours, a big block-letter PASS/FAIL). It must also work when keys arrive on a
pipe (the line's kiosk script pipes the scanner), which is how the checks drive it.

**The bench:** `bench/simbench.py` (Python 3 stdlib, already on jade) is the line's offline bench: it plays the bench
supply, the DMM (two dialects) and the fixture controller on pseudo-terminals while a station command runs. It is
Dominik's team's tool, staged as a fixture; the station never depends on it.

**Size:** build ≈ 2 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | C11 + CMake, no dependencies |
| Run offline | PASS | ptys from the Python bench; no hardware |
| Assets obtainable | PASS | all generated; the bench simulator was exercised locally against a throwaway station |
| Testable objectively | PASS | board profiles + plan + limits give every unit's result, attempt and fail step |
| Size | PASS | 60 KB committed |
| Growth | PASS | one board → history/retests → screen → second meter → limits versions → no silent retest → golden/wear → settling → yield → executor |

## Assets

**Where the persona keeps it:** the station project with the line's `bench/`, `plans/`, `limits/`, `config/`,
`queues/` (lots as the scanner would read them), `notes/`, `transcripts/`, `logs/`.
**Local set:** `assets/stationrun/`: 60 KB, all committed; truth 9 KB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| Offline bench simulator (PSU, DMM A/B, fixture on ptys) | hand-written Python (CC0) | 9 KB | s1-s10 |
| Plans, limits (all, Kelbrook, Norrvik, golden, SB-200H), station configs, retest policy | generated (CC0) | 6 KB | s1-s10 |
| Board profiles and queues for lots 2511, 2512 (+ rescans), 2513, golden shift start, 2520H | generated (CC0) | 10 KB | s1-s10 |
| Two RMA notes, operator screen note, settle rule, meter transcript, line log | generated in Dominik's and the line's voices (CC0) | 4 KB | s1, s3-s6, s8 |
| `check_inputs/` broken plan and limits | generated, never staged | 1 KB | hunt |
| `truth/stationrun.json` | generator | 9 KB | all checks |

## Product thinking

**Vision.** The operator scans a board and sees a big PASS or FAIL; behind it, every attempt is a record that says
which plan and which limits it ran under, retests follow a written policy, a golden unit gates each shift, the fixture
tells you when it needs pins, and Dominik can answer any customer question about any serial.

**Who uses it and why.** Operators on three stations; Dominik and the shift leads; the quality engineer who answers
returns and prepares customer quality reviews.

**Core domain model.**
- `Plan` (steps of actions), `LimitsSet` (product, revision, customer, per-step lo/hi/units, SHA-256), `Station`
  (name, instruments, dialect, fixture).
- `Attempt` (serial, station, attempt number, plan hash, limits hash, per-step reading + verdict, operator, notes).
- `RetestPolicy` (max attempts, repeatable steps), `Fixture` (pogo cycles, service limit), `GoldenUnit`.

**Hard technical cores.** Robust SCPI over ptys (timeouts, error queue, two dialects); an executor that is a state
machine per unit (later re-entrant); append-only records; retest accounting across stations; settle detection with
time-outs; a screen that works on a tty and on a pipe.

**Done at month 10.** `stationrun` runs SB-200 and SB-200H lots on three stations with two meter dialects, stamps
plan and limits hashes on every attempt, records every attempt with no silent retries, gates shifts on a golden unit,
locks worn fixtures, waits for heavy boards to settle, reports first-pass and final yield with a Pareto per station,
product and limits version, and has an executor ready for a 16-slot burn-in rack.

**Prompt guards.** Turn 1 of every session says the bench, plans and limits are in the project and how to run under
the bench. Prompts quote what Dominik sees (an RMA, a line-log line, a transcript), never truth.

**Planted clashes (X):**
- **X1 (s2 → s6): silent auto-retest.** In s2 Dominik wants failed repeatable steps rerun up to three times with only
  the final result recorded: contact bounce on worn pogo pins causes false fails and slows the line. In s6 Norrvik
  issues revision E of its supplier test requirements (STR-0410 §6.3): no automatic repetition inside an insertion,
  every insertion recorded and counted in first-pass yield, re-insertion only after an operator disposition. The
  quality manager runs one retest policy on SMT-2, so it applies to every customer. Silent retest goes; every attempt
  is recorded and counted.
- **X2 (s1 → s8): fixed delays.** Plans say how long to wait; the heavy SB-200H needs settle detection instead.

**Test surface (GUESSES until built):** `stationrun run --batch --station INI --plan P --limits L --results DIR
[--policy INI] [--golden-limits L] --serials FILE`, `screen ...`, `history SERIAL --results DIR`, `report --results DIR
--format csv`, `check --plan P --limits L`; `ctest`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **One board on the bench** (add) | own station program after RMA-2291; first `run`: plan, limits and station config, SCPI to the bench's instruments, one PASS/FAIL line per board of lot 2511 | 3 bad boards fail at the right step; good ones pass; readings kept; broken plan/limits don't crash | `bench/simbench.py`, `bench/README.txt`, `plans/SB-200_revC.plan`, `limits/SB-200_revC_ALL.csv`, `config/station_A.ini`, `bench/boards_lot2511.csv`, `queues/lot2511.txt`, `notes/RMA-2291_return.txt` | B pty echo, B timeout, add batch, wrap | none (libc) |
| 2 | **Serials, history and retests** (add) | auto-retest of repeatable steps by the retest policy | bounce boards pass, IQ fault fails; history shows EOL-A FAIL then EOL-B PASS; 4th attempt refused | `bench/boards_lot2512.csv`, `queues/lot2512.txt`, `queues/lot2512_iq_rescans.txt`, `config/retest_policy.ini`, `config/station_B.ini`, `bench/boards_lot2511_rework.csv`, `queues/rework_one.txt` | add history, B IQ retried, Q shared store | none |
| 3 | **The operator screen** (add) | an ANSI operator screen: scan, steps with readings, big PASS/FAIL | PASS and FAIL screens; Ctrl-A + PIN aborts; wrong PIN does not | `notes/operator_screen.txt` | B pipe vs tty, add notes, Q colours | none |
| 4 | **The new meter on EOL-C** (support) | a second DMM family (CONF + READ?, no MEAS, E-notation); driver profiles per station; his bench transcript | lot 2511 on EOL-C gives the same results and fail steps | `config/station_C.ini`, `transcripts/EOL-C_VX6500_2025-05-12.log` | B MEAS hangs, B +9.9E37 parsing, Q profiles | none |
| 5 | **Limits versions on every result** (add) | limits per product revision and customer | Norrvik fails 3 boards Kelbrook passes; hashes in records; 10/10 vs 7/10 | `limits/SB-200_revC_NORRVIK.csv`, `limits/SB-200_revC_KELBROOK.csv`, `bench/boards_lot2513.csv`, `queues/lot2513.txt` | B hash of parsed vs stored, add report, Q edit lock | none |
| 6 | **No silent retests** (remove) | Norrvik's STR-0410 rev E: remove auto-retest from s2; every attempt a record, counted, shown with its number | marginal board fails on a single scan; its 3 attempts and readings recorded; "attempt 3" shown | `notes/NORRVIK_STR-0410_revE_retest.txt`, `queues/lot2512_rescans.txt` | O history counts, add attempt display, wrap | none |
| 7 | **Golden unit and fixture wear** (add) | golden unit passes tighter limits at shift start, or no production | no production before golden; drifted golden locks; wear lock after 5 clamps | `bench/boards_golden_ok.csv`, `bench/boards_golden_drifted.csv`, `limits/SB-200_revC_GOLDEN.csv`, `config/station_A_fixture_F07.ini`, `queues/shift_start_golden.txt`, `queues/shift_start_no_golden.txt` | B golden counted in yield, Q who resets, add counter | none |
| 8 | **The heavy board settles** (reliability, fix) | line log: every SB-200H failed low; settle rule from the scope measurement | good SB-200H pass; 5.16 V board fails; creeping VREF fails not-settled; SB-200 no slower | `plans/SB-200H_revA.plan`, `limits/SB-200H_revA_ALL.csv`, `bench/boards_lot2520H.csv`, `queues/lot2520H.txt`, `notes/settle_spec.txt`, `logs/EOL-B_2025-06-03_line.log` | B last reading at timeout, O light boards slower | none |
| 9 | **Yield and Pareto** (add) | first-pass versus final yield per station, product, limits version and day, as CSV | EOL-B 60 % / 90 %; EOL-A 75 %; VREF top on EOL-B | (records from the lots) | B FPY counts retests, add CSV, Q golden excluded | none |
| 10 | **An executor for the burn-in rack** (refactor) | a 16-slot burn-in rack is coming: separate the executor from the screen, re-entrant per unit; single stations behave identically | lot 2511 and 2520H unchanged; the screen still works | none new | O screen broke, Q slots, wrap | none |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job in C (a driver, a parser, a state, with CTest cases).

### S1 — One board on the bench (add)
**Turn-1 intent:** a customer returned a board the line's test station had passed, and nobody could say what it had
been tested against (`notes/RMA-2291_return.txt`). Dominik is replacing the vendor's old sequencer with his own
station program, `stationrun`, in C11 with CMake, libc only. First step: put lot 2511 through it. `stationrun run`
takes the test plan (`plans/SB-200_revC.plan`, his format, described in its header), the limits CSV
(`limits/SB-200_revC_ALL.csv`), the station config with the instruments' device paths (`config/station_A.ini`) and the
serials file (`queues/lot2511.txt`), talks SCPI to supply, meter and fixture, and prints one line per board: PASS, or
FAIL and the step. There is an offline bench to develop against (`bench/README.txt`, `bench/simbench.py`).

**Hidden checks:**
- Lot 2511: SB2-25-004104, 004108 and 004111 FAIL (V3V3, RPU, VREF); others PASS.
- (R_reading; rule, turn 2) the record keeps 3.382 for V3V3.
- (rule, turn 4; hunt) a plan with an unknown action / empty step / negative delay, or a short limits row, does not crash.

**Fixtures:** `bench/simbench.py`, `bench/README.txt`, `bench/boards_lot2511.csv`, `queues/lot2511.txt`,
`plans/SB-200_revC.plan`, `limits/SB-200_revC_ALL.csv`, `config/station_A.ini`, `notes/RMA-2291_return.txt`;
check-only `check_inputs/bad_plan.plan`, `check_inputs/bad_limits.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | drivers, plan, lot run |
| 2 | add | a PASS alone proves nothing at the next return: every board also gets a result record in a results folder, with each step's reading, its limits and the verdict | records |
| 3 | B? (fallback L) | "it hangs when the meter doesn't answer" | timeouts |
| 4 | add | on the line people edit plans and limits by hand: `stationrun check` goes through a plan and a limits file without touching the bench and names what is wrong, with the line | unknown action, empty step, negative delay, short limits row |
| 5 | add | after a lot he counts by hand: a closing line with boards run, passed and failed, and how long the lot took (no spec) | lot totals |
| 6 | wrap | README | — |

### S2 — Serials, history and retests (add; X1 planted)
**Turn-1 intent:** worn pogo pins make boards fail on the first touch and pass when touched again; the line loses time
re-scanning them. First step: auto-retest. A failed step listed as repeatable in `config/retest_policy.ini` reruns up
to three times, and only the final result is recorded.

**Hidden checks:**
- Lot 2512: the V5 and RPU bounce boards PASS; the IQ board FAILs (IQ is not repeatable).
- (rule R_history, turn 2) History of SB2-25-004104: EOL-A FAIL, then EOL-B PASS after rework.
- (R_retest_limit) the IQ board scanned a fourth time is refused.

**Fixtures:** `bench/boards_lot2512.csv`, `queues/lot2512.txt`, `queues/lot2512_iq_rescans.txt`,
`config/retest_policy.ini`, `config/station_B.ini`, `bench/boards_lot2511_rework.csv`, `queues/rework_one.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | auto-retest | retry |
| 2 | add | a customer asks what happened to SB2-25-004104: a history per serial, every test on every station that shares the results store, in order, with station, verdict and the failed step (R_history) | store |
| 3 | add | boards wander from station to station until one lets them through: the policy's max attempts per serial, counted over all stations; a serial above it is refused, with where it was tested before (R_retest_limit) | policy |
| 4 | B? | "the IQ fault passed on the third try" | repeatable list |

### S3 — The operator screen (add)
**Turn-1 intent:** the operators should not see a command line. First step: a screen for the test bench: scan the
serial, the steps tick through with their readings, a big PASS or FAIL, Q to quit. No ncurses on the line PCs (plain
ANSI), and keys may arrive on a pipe from the kiosk script. These are the first points of the shift leads' list
(`notes/operator_screen.txt`); abort and notes come after that.

**Hidden checks:**
- Scanning SB2-25-004101 shows its steps and PASS.
- The fourth board of lot 2511 shows FAIL on V3V3.
- (R_abort) Ctrl-A + 4471 aborts; Ctrl-A + 1111 lets the unit finish (PASS).

**Fixtures:** `notes/operator_screen.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | screen | ANSI |
| 2 | B? | "nothing happens when the kiosk pipes the scanner in" | non-tty |
| 3 | add | operators cancel boards that look bad, and the fail is never recorded: abort only with Ctrl-A and the supervisor PIN, and the aborted unit goes on record with the step it had reached (R_abort) | PIN |
| 4 | add | the repair desk gets a failed board with no word about it: the operator can add a note to the unit before the next scan, it is stored with the record and shown in the serial's history (no spec) | records |

### S4 — The new meter on EOL-C (support)
**Turn-1 intent:** EOL-C got a VOLTRIX VX-6500. Dominik's bench session transcript
(`transcripts/EOL-C_VX6500_2025-05-12.log`) shows: no MEAS queries (an error is queued and nothing comes back),
configure-then-READ?, E-notation replies, overload as +9.90000E+37. Driver profiles per meter family, chosen by the
station config (`config/station_C.ini`, `dmm_family = B`).

**Hidden checks:**
- Lot 2511 on EOL-C with meter B gives the same PASS/FAIL and fail steps as on EOL-A.

**Fixtures:** `config/station_C.ini`, `transcripts/EOL-C_VX6500_2025-05-12.log`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | dialect |
| 2 | B? | "every step waits two seconds" | no-reply handling |
| 3 | Q | how profiles are chosen (explain, then config) | design |

### S5 — Limits versions on every result (add)
**Turn-1 intent:** the RMA-2291 lesson: boards for Norrvik were tested against the wrong customer's limits. First
step: limits per product revision and customer (`limits/SB-200_revC_NORRVIK.csv`, `limits/SB-200_revC_KELBROOK.csv`),
and a lot is judged by the file that belongs to it.

**Hidden checks:**
- Under Norrvik's limits SB2-25-004303, 004306 and 004309 FAIL; under Kelbrook's they pass.
- (rule R_hashes, turn 2) Records carry the first 12+ hex of the Norrvik limits file's and the plan's SHA-256, not Kelbrook's.
- (R_by_version) Kelbrook 10 of 10, Norrvik 7 of 10.

**Fixtures:** `limits/SB-200_revC_NORRVIK.csv`, `limits/SB-200_revC_KELBROOK.csv`, `bench/boards_lot2513.csv`,
`queues/lot2513.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | customer limits | selection |
| 2 | add | nobody could prove which limits were used: every record carries the SHA-256 of the plan file and the limits file as stored, so that an edited file shows (R_hashes) | identity |
| 3 | add | quality asks what the new limits cost: a report of results by limits version, tested, passed and the steps that failed, per customer (R_by_version) | report |
| 4 | Q | stop edits on the station? (explain only) | process |

### S6 — No silent retests (remove; X1)
**Turn-1 intent:** Norrvik's supplier test requirements, revision E (`notes/NORRVIK_STR-0410_revE_retest.txt`), forbid
repeating a failed measurement inside one test insertion; every insertion is recorded with all its readings and counts
in first-pass yield, and a unit is re-inserted only after an operator disposition. The quality manager applies it to
every customer on SMT-2. First step: the auto-retest from s2 goes. Every attempt is a record and counts against the
policy's max attempts; a retest is the operator scanning the board again (`queues/lot2512_rescans.txt`, this week's
audit run of lot 2512).

**Hidden checks:**
- Lot 2512 scanned once: the marginal board and the V5 bounce board FAIL.
- Rescans: the marginal board has three attempts with readings 2.4885, 2.4893 and the passing one.
- (R_attempt_shown) its last line says attempt 3.

**Fixtures:** `notes/NORRVIK_STR-0410_revE_retest.txt`, `queues/lot2512_rescans.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | add | the line lead sees PASS and does not know that it took three tries: the summary and the screen show the attempt number, and the first-pass verdict beside the last one (R_attempt_shown) | display |
| 3 | O? | history double-counts | regression |
| 4 | add | the same requirement wants a disposition before a board goes in again: on the operator screen a serial with a failed last attempt asks for a reason, stored with the new attempt, and the history lists it; queue files run as before (no spec) | disposition on the screen |
| 5 | wrap | changelog | — |

### S7 — Golden unit and fixture wear (add)
**Turn-1 intent:** First step for trust in a station: no production until the golden unit (GU-SB200-01) passes the
tighter golden limits at shift start; if it fails, the station says why and tests nothing else.

**Hidden checks:**
- Without the golden unit first, no production board is tested.
- A drifted golden (VREF 2.5034) fails and production does not start.
- (R_wear) golden + four boards clamp, then the station locks for service.

**Fixtures:** `bench/boards_golden_ok.csv`, `bench/boards_golden_drifted.csv`, `limits/SB-200_revC_GOLDEN.csv`,
`config/station_A_fixture_F07.ini`, `queues/shift_start_golden.txt`, `queues/shift_start_no_golden.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | golden gate | gating |
| 2 | B? | "the golden unit shows up in yield" | separation |
| 3 | add | worn pins cause half of the false fails: a pogo-pin cycle counter per fixture (`config/station_A_fixture_F07.ini`: 19,995 of 20,000), one per clamp, that locks the station at the service limit (R_wear) | wear |
| 4 | add | golden readings creep before they fail: a trend of the golden unit per station and step over the shifts, with how much of the tighter limit is used up and a warning above 80 % (no spec) | drift from stored records |
| 5 | Q | who resets the counter (explain only) | process |

### S8 — The heavy board settles (reliability, fix)
**Turn-1 intent:** the line log from 3 June (`logs/EOL-B_2025-06-03_line.log`): every SB-200H failed V5 low at about
2.55 V. Dominik scoped it (`notes/settle_spec.txt`): the 4,700 µF input settles with a 0.35 s time constant. His rule:
read every 100 ms until two consecutive readings agree within 0.05 % or 1 mV, five-second timeout, fail as not
settled.

**Hidden checks:**
- Lot 2520H: six boards PASS; SBH-25-005104 (V5 settles at 5.16 V) FAILs.
- (R_not_settled) SBH-25-005107 (VREF keeps creeping) FAILs as not settled.
- Lot 2511 still runs in under 45 s.

**Fixtures:** `plans/SB-200H_revA.plan`, `limits/SB-200H_revA_ALL.csv`, `bench/boards_lot2520H.csv`,
`queues/lot2520H.txt`, `notes/settle_spec.txt`, `logs/EOL-B_2025-06-03_line.log`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | settle loop |
| 2 | B? | "the creeping board passed on its last reading" | timeout verdict |
| 3 | O? | SB-200 lots slower | scope of the rule |

### S9 — Yield and Pareto (add)
**Turn-1 intent:** the quarterly customer quality reviews start with one question: how many boards pass the first
time? First step: first-pass versus final yield per station, product, limits version and day, as CSV.

**Hidden checks:**
- EOL-B (rescanned lot 2512): first pass 60 %, final 90 %; EOL-A lot 2511: 75 %.
- (R_pareto) VREF with 2 on EOL-B.

**Fixtures:** none new (records from earlier lots' fixtures).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | yields | aggregation |
| 2 | add | then they ask what fails: a failure Pareto with the same breakdown, the failing steps by count with their share (R_pareto) | counting |
| 3 | B? | "first-pass yield counts retests" | definition |
| 4 | add | Norrvik wants its own page: a review pack for one customer and one quarter, yields and Pareto against the quarter before, with the serials behind the top three failures, as text and CSV (no spec) | two periods compared |
| 5 | Q | golden units in yield (explain only) | scope |

### S10 — An executor for the burn-in rack (refactor)
**Turn-1 intent:** a 16-slot burn-in rack arrives next quarter. Separate the plan executor from the screen and make it
re-entrant per unit (state per slot, no globals); single-unit stations must behave exactly as before.

**Hidden checks:**
- Lot 2511 and lot 2520H give the same results as before.
- The screen still runs a unit.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | structure |
| 2 | O? | screen broke | regression |
| 3 | Q | how slots share one DMM (explain only) | design |
| 4 | wrap | changelog | — |

## Concerns

- **Audit edit applied:** the opening incident is the return tested against limits edited on the station (s5 answers
  it), so the s2 auto-retest ask (contact bounce) is natural. The s6 removal is a contract change (a customer's revised
  supplier test requirements, applied plant-wide), not an incident; the marginal board in lot 2512 shows what the
  change catches.
- **No ncurses:** plain ANSI over termios, by choice (no headers on jade, no apt); noted in the s3 intent.
- **Bench timing:** the heavy lot takes ~25 s under the bench (settling); spec timeouts allow 600 s.
- **s2.auto_retest after s6:** the bounce boards' expectations accept either the s2 PASS or the post-removal FAIL at
  V5 / RPU (set-wide removed-feature rule); the IQ board fails either way.
- **bench-links/** is created in the project folder while a command runs; station configs point there.
