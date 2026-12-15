# linetwin — calibrating a learning-factory line model against its station event logs (C# / .NET 8, CsvHelper + xUnit from s1, MathNet.Numerics from s6, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal) · **Domain:** manufacturing / discrete-event simulation /
industrial data · **Depth:** 4/5 · **Card id:** `ranked-modular-digital-twin-reconciliation` (product name linetwin)

**Persona:** Jonas Brenner, 34, lab engineer at a university of applied sciences in Bavaria (fictional), running its
learning factory: a Festo CP Lab line with six modules (ST10 magazine, ST20 drilling, ST30 camera inspection, ST40
press, ST50 buffer, ST60 output) on a carrier conveyor, plus an MES that releases orders for three front-cover
variants. The PLCs report every carrier event over OPC UA to a logger he wrote in C#, one CSV per day. Students do a
"digital twin" exercise, but the model in the commercial simulator drifted from the real line years ago and nobody can
say why. He is a mechatronics engineer who has written C# for ten years, thinks in stations and carriers, and wants
numbers he can defend in front of a class. Practical, methodical, a little sceptical of statistics he cannot see.

**Why not an existing tool:** the commercial simulator has no import for his logs and its calibration is manual; a
spreadsheet cannot handle blocking on the conveyor; Python notebooks from a previous assistant are unreadable for the
next one. The lab's tooling is all .NET, the logger already exists in C#, and the students use Visual Studio.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, one solution `LineTwin.sln`: `LineTwin.Core` (log reading, paths,
simulator, metrics, alignment, fitting), `LineTwin.Cli` (console app `linetwin`), `LineTwin.Tests` (xUnit). From s9 the
simulator moves into its own project `LineTwin.Sim`. NuGet restores from a local folder `packages/` only.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| CsvHelper 33.0.1 (MS-PL / Apache-2.0) | the logger CSV (semicolons) and the MES export (Windows-1252) | `.nupkg` in `packages/` | s1 |
| xunit 2.9.2 + runner 2.8.2 + Microsoft.NET.Test.Sdk 17.11.1 | tests | `.nupkg` | s1 |
| MathNet.Numerics 5.0.0 (MIT) | distribution fitting (normal/lognormal MLE), random variates with a seed | `.nupkg` | s6 |

**Kept hand-written (the measurable core):** path reconstruction, the event-queue simulator (FIFO, blocking after
service, conveyor segments, pass-through stations), the metrics over a shift window, clock alignment from transport
times, the what-if comparison, log-likelihood model choice, held-out prediction, revisions. System.Text.Json (in the
SDK) for the line file and revisions.

**System libraries:** none. **Growth set:** s1 CsvHelper + xUnit; s6 MathNet.Numerics (turn 1 says it was put in
`packages/`). **Size:** packages ≈ 25 MB, bin/obj ≈ 60 MB (gitignored); Jonas's logs and MES files 4.6 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 on jade; four NuGet packages restored from a local folder |
| Run offline | PASS | CSV/JSON in, text/CSV/Markdown out |
| Assets obtainable | PASS | logs produced by a reference discrete-event model of the line (`gen/linesim.py`) with hidden true station behaviour (slow lognormal press, skewed camera, 4 % NOK), real logger layout, PLC clock offset and drift, a logger dropout; MES exports in Windows-1252 with German headers |
| Testable objectively | PASS | the fixed-time model is deterministic under the rules stated in the s2 ask, so its numbers are exact; real-log statistics are exact from the files; fits are MLE; prediction checked against a 30-replication reference with a wide tolerance |
| Size | PASS | 4.6 MB of logs, committed |
| Growth | PASS | one semester of lab work: a day, a model, a comparison, clock trouble, what-if, a week of data, a dropout, the open-day double shift, revisions, the students' pack |

## Assets

**Where the persona keeps it:** `logs/` (one CSV per day; `logs/s4/`, `logs/week44/`, `logs/s7/`, `logs/s8/`), `mes/`
(MES order exports), `line/cp-lab-line.json` (his model). **Local set:**
`catalog/accept/inputs/greenfield/assets/ranked-modular-digital-twin-reconciliation/`. **Placement:** `samples/logs`,
`samples/mes`, `samples/line` copied into the project folder before the session that first names each file; earlier
files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| day log 2026-10-14 (9 204 rows), logger README, MES export (cp1252, `dd.mm.yyyy`) | generated (`gen/build_all.py`, seed 1014), own work CC0 | 0.6 MB | s1–s3, s5, s9, s10 |
| line model JSON (his stopwatch guesses: press 14.0 s, drilling 10.0 s) | generated | 1 KB | s2+ |
| 2026-10-20 log with press clock +5.3 s and camera drift 40 ppm, note | generated (seed 1020) | 0.5 MB | s4 |
| week 44 logs and MES exports (5 days) | generated (seeds 1026–1030) | 2.9 MB | s6–s8 |
| 2026-11-04 log with a 40-minute camera logger dropout | generated (seed 1104) | 0.6 MB | s7 |
| 2026-11-12 double-shift log (834 parts, from 06:00), README | generated (seed 1112) | 1.2 MB | s8 |
| truth `truth/linetwin.json` | generator | 30 KB | hidden checks |

## Product thinking

**Vision.** One command tells Jonas where his line model is wrong, by how much, and whether a change would fix it, with
every number traceable to log rows.

**Who uses it and why.** Jonas to maintain the model; students in the digital-twin lab (read-only, from the exercise
folder); the second lab engineer for the open day.

**Core domain model.**
- `Event` (PLC time, station, ARRIVE/START/END/LEAVE, carrier, part, order, result) and `PartPath`.
- `Order` (MES: number, variant, quantity, release, due).
- `Line` (stations with cycle time or distribution, segment capacity after each, transport time, which variants a
  station processes).
- `Run` (simulated events) and `Metrics` over a shift window: per station processed, utilisation, mean wait, mean
  blocked, mean processing; line parts out, mean flow, last out.
- `ClockModel` per PLC (offset + drift), `Fit` per station, `Revision` (line + provenance + seed).

**Hard technical cores.** Path rebuilding with pass-through stations and NOK parts; an event-queue simulator with
blocking after service and conveyor segments; exact utilisation over a window; offset/drift estimation from transport
times (two-sided: arrival lag and departure lead); which outputs change when one parameter changes (blocking travels
upstream); MLE and log-likelihood comparison; excluding a logger gap without dropping parts; a held-out comparison
with replications; reproducible revisions across a refactor.

**Done at month 10.** `linetwin` reads any day's logs, simulates and compares, aligns clocks, fits and predicts, keeps
revisions, and exports the report and the students' exercise; the README explains each rule.

**Session-killer guards.** Turn 1 of every session: the logs are in `logs/` and `mes/` in the project folder; nothing
else can be copied onto the machine; keep builds and test files inside the project; NuGet only from `packages/`.
Prompts quote what Jonas sees (a row in the CSV, the HMI clock, his pivot table), never truth.

**Planted clashes (X):**
- **X1 (s1 → s4): log time is truth vs PLC clocks lie.** s1–s3 treat the timestamp column as the time; in s4 two PLCs
  are off. Every path, wait and utilisation must go through a clock model, and the "raw" figures from s1 must stay
  available for days without trouble.
- **X2 (s2 → s6): fixed cycle times vs distributions.** The s2 simulator's station has one number; s6 needs a
  distribution with a seed, while the fixed-time model (revision 1) must still reproduce exactly (s9).
- **X3 (s3 → s7): every event present vs gaps.** Metrics in s3 assume START/END pairs for every part; in s7 a station
  has a hole: paths, fits and summaries must carry "unknown" without dropping the part or the station.

**Test surface:** `linetwin path LOG --orders MES --part ID`, `linetwin summary LOG --orders MES`, `linetwin simulate
LINE --orders MES [--at HH:MM:SS] [--set ST=SEC] [--fit LOG...] [--seed N] [--revision R]`, `linetwin compare LINE
--orders MES --log LOG [--align] [--csv OUT]`, `linetwin align LOG --orders MES`, `linetwin whatif LINE --orders MES
--station ST --cycle S`, `linetwin fit LOG...`, `linetwin predict --fit LOG... --orders MES --actual LOG --line LINE`,
`linetwin rev list|show|replay`, `linetwin export ... --out DIR` (GUESSES until built); `dotnet test` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the logs** (add) | the simulator model drifted from the real line and nobody can say why; first each part's path and flow time from yesterday's log and the MES export (per order turn 3, per station turn 4) | part 261014-0058 path and 163.6 s flow; 392 parts, 20 NOK; cp1252 + German dates; NOK per order; pass-through | `logs/events_2026-10-14.csv`, README, `mes/orders_2026-10-14.csv` | B dates, order summary, pass-through | CsvHelper, xUnit |
| 2 | **Simulate the line** (add) | fixed-time simulation with blocking, transport, release times | 392 out, last 11:01:53.5, flow 224.112 s, deterministic; snapshot 340/327/11/2 | `line/cp-lab-line.json` | B blocking, snapshot, station table, Q queue | none new |
| 3 | **Real line against the model** (add) | residuals per station, worst named | press 46.1 % vs 38.1 %; drilling over drilled parts; flow 307.2 vs 224.1; CSV | no new files | B pass-through mean, flow, Q measure, CSV | none new |
| 4 | **PLC clocks** (support, X1) | offsets and drift from transport times | press +5.3 s; camera 40 ppm; aligned press wait 25.2 s; 348 violations | `logs/s4/events_2026-10-20.csv`, note, MES | B drift, Q method, violations | none new |
| 5 | **Change one station** (add) | what-if with changed/unchanged list | ST50/ST60 unchanged; magazine wait 104.0 s; flow 226.3 s; file untouched | no new files | C upstream, Q why, override | none new |
| 6 | **Fit the stations** (add, X2) | MLE fits, normal vs lognormal | press 16.911 / 3.364 s lognormal; camera lognormal; drilling 11.010 s; seeded runs | `logs/week44/*` (5), `mes/week44/*` (5) | B one file, Q likelihood, seeded | MathNet.Numerics |
| 7 | **The camera logger dropout** (reliability, X3) | report the gap, exclude it from fits, keep parts | 10:12–10:52; camera from 262 inspections, 7.477 s; 62 parts | `logs/s7/events_2026-11-04.csv`, MES | B 0 s inspection, gap list, O week fit | none new |
| 8 | **A held-out double shift** (add) | fit Mon–Wed, predict Thursday's double shift: flow time and bottleneck (against the real log turn 3) | press bottleneck; actual flow 288.8 s; predicted ≈ 295 s ± 15 %; 834 parts from 06:00 | `logs/s8/events_2026-11-12.csv`, README, MES | B 08:00 start, add comparison with the real log, Q replications | none new |
| 9 | **Model revisions** (refactor) | model revisions, listed and replayed exactly (simulator project turn 2, provenance turn 3) | rev 1 replays 224.112 s and same bytes; provenance; tests | no new files | refactor simulator project, add provenance, O rounding, Q layering | none new |
| 10 | **The students' pack** (support) | reconciliation report as Markdown + CSV (exercise folder turn 3, README turn 4) | report names the press with the same numbers; exercise folder | no new files | B rounding, exercise, README | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + xUnit test); merge small neighbours.

### S1 — Read the logs (add)
**Turn-1 intent:** the students' digital-twin exercise rests on a simulator model that drifted from the real line
years ago and nobody can say why, so Jonas wants his own C# tool, `linetwin`, that can show where the learning factory
and a model of it disagree. First step: read yesterday's logger CSV (semicolons, PLC local time with milliseconds;
README in `logs/`) and the MES export (`mes/`, Windows-1252, German headers, dates `14.10.2026 08:06`), and rebuild
each part's path through ST10–ST60 with times and its flow time from MES release to leaving ST60, with the day's count
of parts and of NOK at the end; grey covers (FC-110-GR) pass ST20 without START/END; ST30 writes OK/NOK. CsvHelper and
xUnit are in `packages/`.

**Deps before this session:** CsvHelper 33.0.1, xunit 2.9.2 (+ runner, test SDK).

**Hidden checks:** part 261014-0058 ends at ST60 at 08:45:43.550, press 08:45:07.867–08:45:28.795, flow 163.55 s;
392 parts, 20 NOK; the cp1252 export reads (exit 0); (R_order_summary, turn 3) order 40003 with 2 NOK; (R_passthrough, turn 4) ST20
290 processed, 102 passed through; tests pass.

**Stretch:** parts still in the line at the end of the log listed [none on 14 October]; carrier reuse per hour.

**Fixtures:** `logs/events_2026-10-14.csv`, `logs/README_logger.txt`, `mes/orders_2026-10-14.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parsing, paths |
| 2 | B? (fallback Q) | the MES dates come out in the wrong month | German dates |
| 3 | add | per order, parts out and NOK | order summary |
| 4 | add | per station, processed versus passed through | pass-through |
| 5 | wrap | README for the logger columns | — |

### S2 — Simulate the line (add)
**Turn-1 intent:** simulate the same MES orders through `line/cp-lab-line.json` with its fixed cycle times. Rules, as
the line works: one carrier per station; FIFO; a station starts as soon as it is free and the part has arrived; after
END the carrier leaves only when the conveyor segment to the next station has room (capacity in the JSON counts
carriers travelling and waiting there); transport 4.0 s; grey covers pass ST20 without processing; parts released
into the magazine at the MES release time in order; ST60 never blocks. Parts released = out + in the line + waiting in
the magazine. Same input, same output.

**Deps before this session:** none new.

**Hidden checks:** 392 out; last part leaves 11:01:53.5; mean flow 224.112 s (±0.05); same bytes twice;
(R_snapshot) at 10:36:40: 340 released, 327 out, 11 in the line, 2 waiting; (R_station_table) press 38.1 %, magazine
wait 94.495 s.

**Stretch:** an event trace for one part from the model, same format as S1 [261014-0058 leaves ST60 at 08:45:13.5].

**Fixtures:** `line/cp-lab-line.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | simulator |
| 2 | B? | a finished part moves on while the next segment is full | blocking |
| 3 | add | snapshot at a given time that adds up | conservation |
| 4 | add | utilisation over 08:00–12:00 and mean waits | station table |
| 5 | Q | why the magazine queue is so long; explanation only | queueing |

### S3 — Real line against the model (add)
**Turn-1 intent:** per station, real against model: utilisation over the 08:00–12:00 run, mean processing (START→END)
and mean waiting (ARRIVE→START); name the station where the model is most wrong by utilisation difference.

**Deps before this session:** none new.

**Hidden checks:** ST40 named; real 46.1 % vs 38.1 %; real press mean 16.949 s; drilling mean 10.991 s over the 290
drilled parts; (R_flow_compare) 307.229 s vs 224.112 s; (R_csv_out) a residual CSV; plain simulation unchanged.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | residuals |
| 2 | B? (fallback C) | drilling mean includes grey covers | pass-through |
| 3 | add | mean flow real vs model | flow |
| 4 | Q | utilisation or waiting for the students; explanation only | measures |
| 5 | add | residuals as CSV | CSV |

### S4 — PLC clocks (support, X1)
**Turn-1 intent:** on 20 October the press PLC was ahead (Kai saw about 5 s on its HMI) and the camera PLC drifts
since its 06:00 power-on (note in `logs/s4/`); estimate each PLC's offset, and the camera's drift, from the transport
times between modules (physically 4.0–4.4 s), align the events, then compare; days without trouble stay as they are.

**Deps before this session:** none new.

**Hidden checks:** press offset 5.3 s (±0.15); camera 40 ppm (±12) or 0.86 s by noon; aligned press wait 25.233 s
(±0.3) and utilisation 40.2 %; 14 October gets no press correction; (R_violations) 348 rows arrive before they left.

**Fixtures:** `logs/s4/events_2026-10-20.csv`, `logs/s4/note_clocks.txt`, `mes/orders_2026-10-20.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | alignment |
| 2 | B? | negative camera transport times in the morning after alignment | drift vs offset |
| 3 | Q | why transport times and not the MES; explanation only | method |
| 4 | add | rows that arrive before they left | violations |

### S5 — Change one station (add)
**Turn-1 intent:** change only the drilling cycle (10.0 → 12.5 s) without editing the line file; list the outputs that
moved and the ones that stayed exactly the same, comparing the two runs output by output.

**Deps before this session:** none new.

**Hidden checks:** ST50/ST60 named unchanged; magazine wait 103.989 s (it moves: blocking travels upstream); drilling
25.2 %; flow 226.281 s; line file untouched (normal run still 224.112 s); `--set ST20=12.5` agrees.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | what-if |
| 2 | C? | "only downstream changes", but the magazine moved | upstream blocking |
| 3 | Q | why the magazine moves; explanation only | explanation |
| 4 | T | the same change as a one-off override | override |

### S6 — Fit the stations (add, X2)
**Turn-1 intent:** fit each station's processing time from the five week-44 logs (MathNet.Numerics now in `packages/`):
mean, standard deviation, and normal versus lognormal by log-likelihood; drilling only over drilled parts.

**Deps before this session:** MathNet.Numerics 5.0.0.

**Hidden checks:** press mean 16.911 s, sd 3.364 s (MLE; the n−1 value 3.365 is inside the tolerance), lognormal;
camera lognormal; drilling 11.010 s; (R_use_fit) seeded run repeats byte for byte.

**Fixtures:** `logs/week44/events_2026-10-26.csv` … `events_2026-10-30.csv`, `mes/week44/orders_2026-10-26.csv` …
`orders_2026-10-30.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | fitting |
| 2 | B? | the press sd is too small (only one file read) | all files |
| 3 | Q | lognormal really better or just more flexible; explanation only | likelihood |
| 4 | add | simulate with the fits and a seed | seeded runs |

### S7 — The camera logger dropout (reliability, X3)
**Turn-1 intent:** on 4 November the camera's logger dropped out for about 40 minutes while parts kept flowing; report
the gap, keep those camera times unknown, fit only on complete inspections, and never stop on a part with missing
events.

**Deps before this session:** none new.

**Hidden checks:** gap 10:12:05–10:52:41 reported; camera fit n 262, mean 7.477 s; part 261104-0254 still shown;
week fits unchanged; (R_gap_list) 62 parts with missing camera events.

**Fixtures:** `logs/s7/events_2026-11-04.csv`, `mes/orders_2026-11-04.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | gaps |
| 2 | B? | a 0 s inspection appears in the camera fit | half-logged parts |
| 3 | add | list the parts with missing camera events | gap list |
| 4 | O? | the week-44 press fit moved | regression |

### S8 — A held-out double shift (add)
**Turn-1 intent:** the real test of a model is a day it has not seen. Fit on Monday to Wednesday of week 44 only and
predict Thursday 12 November's double shift from its MES export: the flow time and which station will be the
bottleneck. `logs/s8/` has a README about that day. The real log stays closed until the prediction is on the table.

**Deps before this session:** none new.

**Hidden checks:** press named bottleneck; (R_actual, turn 3) actual mean flow 288.827 s; predicted 294.6 s ±15 % (30-replication
reference); 834 parts including those released before 08:00; (R_press_util, turn 3) actual press 48.7 %.

**Fixtures:** `logs/s8/events_2026-11-12.csv`, `logs/s8/README_thursday.txt`, `mes/orders_2026-11-12.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | prediction |
| 2 | B? | the 06:00–08:00 parts are missing | shift window |
| 3 | add | now open the log (`logs/s8/events_2026-11-12.csv`): predicted against actual, mean flow time and the utilisation of every station, the press first, whether the bottleneck was the predicted one, and whether the real day lies inside the range the replications gave | R_actual, R_press_util: utilisation |
| 4 | Q | how many replications; explanation only | replications |

### S9 — Model revisions (refactor)
**Turn-1 intent:** the model has changed since October, with the fits and the week of data, and a number in an old
report no longer says which version it came from. Keep model revisions: the line file from October is revision 1 and
the fitted model the next one, they can be listed, and replaying revision 1 must give exactly the October numbers.

**Hidden checks:** revision 1 replays to 224.112 s, same bytes twice; `rev list` works; (R_provenance, turn 3) revision 1 names
the line file / data sheets; plain simulation unchanged; tests pass after the split.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | revisions |
| 2 | refactor | a colleague wants to use the simulator without the log reader and the fits: move it into its own project in the solution, with its own tests, and nothing in any output may change | project split |
| 3 | add | each parameter of a revision says where it came from (data sheet, stopwatch, fit on which logs), and two revisions can be compared: what changed, why, and what it did to the flow time | R_provenance: provenance; comparison (no spec) |
| 4 | O? | after the split the fixed-time run is 0.5 s different | regression |
| 5 | Q | what goes in the simulator project; explanation only | layering |

### S10 — The students' pack (support)
**Turn-1 intent:** the semester ends and what the model taught them should not stay in a terminal window. Export the
reconciliation report for 14 October, Markdown with the tables next to it as CSV: the real line against the model per
station, with the same numbers the tool prints.

**Hidden checks:** report names ST40 with the same real press time (16.949 s); (R_exercise, turn 3) an exercise folder;
comparison unchanged; tests pass.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | the report rounds the press time differently | one number everywhere |
| 3 | add | next semester's students should find the mistake themselves: an exercise folder with the line file as it was before the press was corrected, the logs, a task sheet and an empty answer sheet, and nothing in it that gives the answer away | R_exercise: exercise |
| 4 | wrap | README for the other lab engineer | — |

## Concerns

- The s2 numbers are exact only under the rules in the s2 ask (blocking after service, segment capacity counts
  travelling and waiting carriers, release order). A model that implements blocking before service fails s2 and
  must be steered by the persona's B turn.
- s8 prediction is stochastic; ±15 % on mean flow covers the 30-replication spread of a correct model.
- s6 family checks only for the press and camera (log-likelihood margins 48 and 21); the other stations are too close
  to call and are not checked.
- Festo and CP Lab are named as the line Jonas runs; the university, people and part numbers are fictional.
