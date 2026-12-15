# strait — ship-transit simulator for the Strait of Istanbul: one-way rules, daylight-only dangerous cargo, pilots and tugs, currents, scenarios (C++20, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#24`; replacement row from the audit:
the original bead-spring MD engine is covered by LAMMPS/HOOMD, so the row became a Bosphorus transit simulator,
keeping C++, Istanbul and a researcher) · **Domain:** maritime transportation / discrete-event simulation (sci ·
simulator, traffic physics) · **Depth:** 4/5 · **Card id:** `strait`

**Persona:** Elif Karaca (she), 33, postdoc in maritime transportation in a university faculty's traffic group in
Tuzla, on the Asian shore of Istanbul (the group, its professor and its advisor are fictional). Her PhD was queueing
models of the Turkish Straits; the group now wants a simulator to test rule changes (the one-way threshold, pilot
pools, closures) for a paper and for talks with the VTS. She writes careful, readable C++ (she learnt it in her MSc and
used it for her thesis models) and has the regulation in her head. Her weak spots: she debugs by printing the whole
future-event list, so her first event list is a sorted list she can print, which is fine for a day and hopeless for
a year; and she thinks in the wall-clock times the VTS logs show, taking "Istanbul is UTC+3" for granted, though the
group's historic data reach back to 2015 when Turkey still changed clocks (and once moved the change for an
election).

**Why not an existing tool:** general DES libraries (SimPy, SimGrid, OMNeT++) are frameworks, not a model of the
Straits rules; commercial port and VTS simulators (and the full-mission bridge simulators of maritime schools) are
closed and model ship handling, not queueing policy; the only open model of Bosphorus transit scheduling is a
textbook chapter in Java. The group needs its own rules, exactly, with reproducible runs.

**How Istanbul shapes the product:** the southward surface current makes southbound and northbound transits
asymmetric by month; the 1998 Turkish Straits regulation gives the one-way rule for large ships and daylight-only
passage for dangerous cargo; Europe/Istanbul's clock history (the 2015 change moved to 8 November, permanent +03
from September 2016) decides what every printed time and every "same local day" means; the pilot stations at
Rumeli Feneri and Ahırkapı; vessel names in Turkish (İ, ş, ç, ğ) in the VTS lists.

## Stack

**Language / toolchain:** C++20 with g++ 13, CMake ≥ 3.20 with Ninja, CTest. One executable `strait`, a library
target for the model, doctest tests. `std::thread` for replications (s6). No other libraries.

| Library (pinned) | Why (one line) | From |
|---|---|---|
| doctest 2.4.11 (single header, vendored in `third_party/`) | unit tests | s1 |

**Kept hand-written (the measurable core):** the event list and dispatcher, transit times with currents, the one-way
rule, pools, the NOAA sunrise/sunset, the Europe/Istanbul offsets (from the system tz database through `std::chrono`
or from the rules in her notes), the year-end report, checkpoints, the generator (a fixed, documented PRNG), the
replication pool, the INI and CSV readers.

**System libraries:** none (the system tz database is used if the build uses `std::chrono::zoned_time`).
**Size:** build dir ≈ 30 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | g++ 13, CMake 3.28, Ninja on jade; one vendored header |
| Run offline | PASS | CSV and INI in, CSV and text out |
| Assets obtainable | PASS | IANA tz database excerpt (public domain); all traffic generated |
| Testable objectively | PASS | a minute-stepped reference simulator defines every start; H4/H5 compare the product to itself |
| Size | PASS | 3.7 MB committed (the 2025 year list is 3.1 MB) |
| Growth | PASS | a day → pools → daylight and time zones → scenarios → restart → threads → removal → a year → closures → VTS v2 |

## Assets

**Where the persona keeps it:** `arrivals/`, `senaryolar/`, `data/`, `notes/` in the project folder.
**Local set:** `assets/strait/` (see `ASSETS.md`).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| Europe/Istanbul zone and EU rules, tzdata 2025b | IANA tz database, public domain | 3 KB | s3 |
| Sections, monthly current table | written for the card (schematic, not measured) | 1 KB | s1– |
| Arrival lists: 12 March 2025 (126 ships), the daylight set 2015–2017 (337 ships), January 2025 (3,469), 2025 (41,830) | generated | 3.3 MB | s1, s3, s4, s8 |
| January 2025 as VTS v2 export (same traffic, UTC, decimetres, IMDG classes) | generated | 0.26 MB | s10 |
| Scenarios (`temel`, `kilavuzlu`, `kilavuzlu_yolcu`, `gunisigi`, `temel_kilavuzlu`, `esik150`), traffic rates, January closures | written for the card | 4 KB | s1–s9 |
| Elif's notes: rules, pilots/tugs, meeting, daylight + NOAA formulas, comparison, HPC mail, Kaptan Nuri, closures, VTS v2 | written for the card | 15 KB | s1–s10 |
| `check_inputs/bad/` (unknown entrance; a 3-knot ship) | generated, never staged | 1 KB | s1 hunts |
| `truth/` (per-ship starts/exits, summaries, daylight windows, year end) | reference simulator | 0.5 MB | all checks |

## Product thinking

**Vision.** A rule change for the Bosphorus is argued with numbers the whole group trusts: the same arrival list,
the rules exactly as written, every ship's start and exit in Istanbul time, and runs that reproduce on any machine,
any thread count and after any interruption.

**Who uses it and why.** Elif daily; Burak (PhD student) for his scenarios; Prof. Demir for the paper and the VTS
meetings; the cluster for replication batches.

**Core domain model.**
- `Section` (length, monthly current), `Ship` (id, name, arrival, entrance, LOA, speed, cargo, type),
  `Scenario` (separation, one-way threshold, pools, rules on/off).
- `Event` (time, kind, ship), `EventList`, `Dispatcher`, `PilotPool` per station, `TugPool`, `Closure`.
- `DaylightWindow` (local date → sunrise, sunset), `Clock` (UTC ↔ Europe/Istanbul).
- `RunResult` (per ship: start, exit, wait), `Summary` per group, `YearEnd`, `Checkpoint`, `Replication`.

**Hard technical cores.** Exact rule semantics (no head-of-line blocking, starts in one minute affecting the next
candidates); time zones with history; checkpoints that capture the generator's state and pools; deterministic
parallel replications; an event list that is both fast for a year and printable in order.

**Done at month 10.** `strait` runs any VTS list (v1 or v2) under any scenario with closures, prints exact per-ship
results in Istanbul time, compares scenarios, generates seeded traffic, restarts from checkpoints and runs
replications on all cores with identical results.

**Prompt guards.** Turn 1 of every session names the files and the build commands. Prompts quote what Elif sees (a
ship's printed start, a cluster mail, a stats line), never truth values.

**Planted clashes (X):**
- **X1 (s2 → s7): passenger priority.** Added after a meeting with the terminal operator; the group's advisor shows it
  is not in the regulation, and it is removed from code, scenario files and outputs.
- **X2 (s1 → s3): local time is +03.** True for the 2025 data; wrong for the 2015–2016 data.
- **X3 (s1 → s8): the printable sorted event list.** Fine for a day, too slow for a year; `--trace` must survive the
  redesign.
- **X4 (s4 → s5, s6): the generator's state.** A seeded generator that lives in a global or draws lazily breaks
  checkpoints and thread-count determinism.

**Test surface (GUESSES until built):** `strait run --scenario F --arrivals F [--closures F] --ships out.csv
[--summary-csv] [--year-end-csv] [--stats] [--trace]`, `strait run ... --generate FROM..TO --seed N
--checkpoint-every N --checkpoint-dir D [--resume]`, `strait daylight --csv DATE...`, `strait compare A B
--arrivals F -o report.md`, `strait gen --seed N --from D --to D -o F`, `strait reps ... --reps N --threads N -o F`;
test hook `STRAIT_KILL_AFTER_EVENTS=k`; `ctest`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **One day in March** (add) | DES for one day by her written rules; per-ship CSV. Later turns: summary per group, event log, pending-event list | starts/exits exact; summary; odd inputs | `arrivals/gun_2025-03-12.csv`, `senaryolar/temel.ini`, `data/bogaz_kesimleri.csv`, `data/akinti_aylik.csv`, `notes/kurallar.md` | add summary, B head-of-line blocking, add event log, add pending-event list | doctest |
| 2 | **Pilots and tugs** (add; X1 planted) | pilots and tugs as conditions for a start; later turns: passenger priority option, pool use over the day | starts with pools exact; priority moves 68 starts | `senaryolar/kilavuzlu.ini`, `senaryolar/kilavuzlu_yolcu.ini`, `notes/kilavuz_romorkor.md`, `notes/toplanti_2025-04-02.md` | start, add, add, B?, wrap | none new |
| 3 | **Daylight, and which time it is** (support, **H9**) | daylight rule with Istanbul time as it was then, `daylight` command; later turns: the year-end report, what the rule costs per month | windows exact with offsets; 2015–2017 starts exact; year end | `arrivals/gunisigi_2015-2017.csv`, `senaryolar/gunisigi.ini`, `notes/gun_isigi.md`, `notes/tz_istanbul_tzdata2025b.txt` | start, B?, add, add, wrap | none new |
| 4 | **Two scenarios, seeded traffic** (add) | one arrival list under two scenarios, compared per group; later turns: seeded traffic, where the difference comes from | January summaries for 200 m and 150 m; generator count; same seed same bytes | `arrivals/ocak_2025.csv`, `senaryolar/temel_kilavuzlu.ini`, `senaryolar/esik150.ini`, `data/trafik_oranlari.csv`, `notes/senaryo_karsilastirma.md` | start, add, Q, add, wrap | none new |
| 5 | **The preempted cluster job** (reliability, **H4**) | checkpoints every N events, `--resume`, a kill hook for tests; later turns: use the 30 seconds after SIGTERM, look into a checkpoint | resumed = uninterrupted at 3 kill points; file resume = truth | `notes/hpc_kesinti_2025-07-14.txt` | start, B?, add, B?, add, wrap | none new |
| 6 | **Replications on eight threads** (optimise, **H5**) | replications on a worker pool, the same file for any thread count; later turns: means with confidence intervals, scenarios compared replication by replication | 8 threads = 1 thread; two runs identical; replications differ | none new | start, B?, add, O?, add, wrap | none new |
| 7 | **No passenger priority** (remove; X1) | remove the option everywhere | priority scenario runs without it or is refused; help clean | `notes/kaptan_nuri_2025-09-09.txt` | start, O?, add, wrap | none new |
| 8 | **A year of traffic** (refactor, **H18**) | the event queue redesigned for a year of traffic, `--stats`; later turns: `--trace` in time order again, the year by month | year summary = reference; comparisons ≤ 400 per ship | `arrivals/yil_2025.csv` | start, add, O?, add, wrap | none new |
| 9 | **Closures** (add) | closure list; no starts while closed | January starts with closures exact; summary | `data/kapanislar_2025-01.csv`, `notes/kapanislar.md` | start, B?, add, wrap | none new |
| 10 | **The VTS export v2** (support) | read v2 (UTC, dm, IMDG, direction words); v1 kept | v2 January = v1 January exactly | `arrivals/vts_2025-01_v2.csv`, `notes/vts_v2_format.md` | start, B?, add, B?, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps.

**Turn size:** each turn is a 10–15 minute job.

### S1 — One day in March (add)
**Turn-1 intent:** Elif's group tests traffic rules for the Bosphorus (the one-way threshold, pilot pools, closures)
for a paper and for talks with the VTS, and has only spreadsheets to do it with, so she is writing `strait`, a
discrete-event simulator in C++. First, one day: run the arrivals of 12 March (`arrivals/gun_2025-03-12.csv`) under
`senaryolar/temel.ini` by the rules she wrote down in `notes/kurallar.md`, with the sections and currents in `data/`,
and write one CSV row per ship with its start, exit and wait in Istanbul time. The summary in the notes comes later.
CMake; doctest is vendored; no internet.

**Hidden checks:** per-ship starts and exits exact; (R_summary, turn 2) summary within 0.011; (hunt) unknown entrance; a 3-knot ship.

**Fixtures:** `arrivals/gun_2025-03-12.csv`, `senaryolar/temel.ini`, `data/bogaz_kesimleri.csv`,
`data/akinti_aylik.csv`, `notes/kurallar.md`; check-only `check_inputs/bad/bad_entrance.csv`,
`check_inputs/bad/slow_ship.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | DES + rules + per-ship output | starts |
| 2 | add | the summary per group, as in her notes: ships, mean and max wait | R_summary |
| 3 | B? | "a tanker waiting for the one-way rule held up the small ships behind it" | no head-of-line blocking |
| 4 | add | an event log, one line per event in local time (`--log`), to follow a day from start to end | R_log |
| 5 | add | when a start looks wrong she wants to see what was still to come: `--trace` prints the pending event list, in time order | X3 planted (no spec) |

### S2 — Pilots and tugs (add; X1 planted)
**Turn-1 intent:** the pilots' association told her group how it really works, and the model has neither pilots nor
tugs. Add both as in `notes/kilavuz_romorkor.md` (stations at both ends, pilots who drive back after the exit, one tug
pool) with the pool sizes from `senaryolar/kilavuzlu.ini`; a ship that needs one and finds none waits, in the per-ship
CSV as well as in the summary per group (`notes/kurallar.md`). Scenarios without pools keep their results.

**Hidden checks:** starts with pools exact; summary; (R_prio, turn 2) priority run (also accepts the post-s7 states).

**Fixtures:** `senaryolar/kilavuzlu.ini`, `senaryolar/kilavuzlu_yolcu.ini`, `notes/kilavuz_romorkor.md`,
`notes/toplanti_2025-04-02.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | pools | starts |
| 2 | add | the meeting note (`notes/toplanti_2025-04-02.md`) asks for an option that lets passenger ships go first (`senaryolar/kilavuzlu_yolcu.ini`), and for the paper what it does: which ships start earlier, which later, and by how much (R_prio) | R_prio |
| 3 | add | pool use in summary: busy minutes and the busiest hour per station and for the tugs, how many ships waited only for a pilot or a tug, and for how long (R_pool) | R_pool |
| 4 | B? | a pilot is free again at the station where the ship left the strait | pilots return to their own station |
| 5 | wrap | README: scenarios with pools | — |

### S3 — Daylight, and which time it is (support, H9)
**Turn-1 intent:** the daylight rule for dangerous cargo with the NOAA formulas in `notes/gun_isigi.md`, switched on
per scenario, and a `daylight` command that prints the window of a date, so that she can check it against an almanac.
Her set for it goes back to autumn 2015, autumn 2016 and the 2016/17 year end (`arrivals/gunisigi_2015-2017.csv`,
`senaryolar/gunisigi.ini`), and every time must print in Istanbul time as it was then
(`notes/tz_istanbul_tzdata2025b.txt`). The year-end report in that note comes later.

**Hard part:** every printed time and every "same local day" depends on the Europe/Istanbul offset at that instant,
which was +02/+03 with EU rules until 2015, +03 until 8 November 2015 (the change moved for the election), EU rules
again until 7 September 2016 and +03 since; the daylight window is a UTC fact but the day it belongs to is local; the
year-end report has to cut the queue at local midnight. Likely failures as Elif sees them: starts in early November
2015 and after 30 October 2016 printed with +02:00 (EU rule) or all of 2015 with +03:00 (fixed offset); a window for
8 November 2015 an hour off; ships waiting into 1 January 2017 missing from the report or counted in both years.
**Check:** daylight windows for eight dates exactly; every ship's start and exit in the 2015–2017 set exactly
(offsets included); the year-end CSV exactly (R_year_end, turn 3).

**Fixtures:** `arrivals/gunisigi_2015-2017.csv`, `senaryolar/gunisigi.ini`, `notes/gun_isigi.md`,
`notes/tz_istanbul_tzdata2025b.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | daylight + time zone | H9 |
| 2 | B? | "a ship on 5 Nov 2015 starts at 06:44+02:00, before sunrise" | offsets |
| 3 | add | the year-end report of `notes/gun_isigi.md`: the transits started in each local year and the ships still waiting at midnight on 31 December, with their minutes up to then (R_year_end) | year end |
| 4 | add | what the rule costs: the same arrivals with and without it, per month the extra waiting for dangerous ships and for the others behind them, the length of the window, and the days on which a dangerous ship could not go at all | effect per month (no spec) |
| 5 | wrap | README: daylight and local time | — |

### S4 — Two scenarios, seeded traffic (add)
**Turn-1 intent:** for the paper she needs the same ships under two rules, next to each other: January 2025
(`arrivals/ocak_2025.csv`) under `temel_kilavuzlu.ini` and under `esik150.ini`, compared per group as the first part
of `notes/senaryo_karsilastirma.md` describes. The seeded traffic in that note is for later.

**Hidden checks:** both summaries within 0.011; report shows both means; (R_generator, turn 2) generator count within 5σ; same seed same bytes.

**Fixtures:** `arrivals/ocak_2025.csv`, `senaryolar/temel_kilavuzlu.ini`, `senaryolar/esik150.ini`,
`data/trafik_oranlari.csv`, `notes/senaryo_karsilastirma.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | compare | summaries |
| 2 | add | one January is not enough: traffic without an arrival list, a seeded generator from `data/trafik_oranlari.csv` as her note describes it, which every command can use instead of a file, and which can write the list it drew (R_generator) | seed |
| 3 | Q | which differences matter for the paper (explain) | judgement |
| 4 | add | the reviewers will ask where the difference comes from: per ship the two starts next to each other, the twenty that lose most and what each of them waited for (one-way rule, separation, pilot, tug), and the hours of the day when the two scenarios drift apart | difference per ship (no spec) |
| 5 | wrap | README: comparing scenarios | — |

### S5 — The preempted cluster job (reliability, H4)
**Turn-1 intent:** the cluster preempted her 10-year batch after 3 h 41 min and it has to start from zero
(`notes/hpc_kesinti_2025-07-14.txt`). `strait` should write a checkpoint every N events and go on from it with
`--resume`, for an arrival list as well as for the seeded traffic drawn from `data/trafik_oranlari.csv`, and the
result must be the same as without the interruption. She tests restarts on her laptop, so she also needs a hook in the
environment that kills the process right after event k.

**Hard part:** a checkpoint must hold everything that decides the future: pending events in their order, waiting
ships, pilots per station, tugs, the one-way and separation state, the closure position and the generator's state
(lazy drawing must resume at the same draw); writing must be atomic (a kill during the write leaves the last good
checkpoint); resuming must not replay or skip the event the kill came after. Likely failures as Elif sees them: the
resumed run's ships after the restart differ (generator reseeded); an event happens twice at the checkpoint
boundary; a kill before the first checkpoint leaves nothing to resume from. **Check:** the three-month generated run
killed after events 1, 6,000 and 13,457 and resumed equals the uninterrupted run byte for byte (same-as, tol 0); a
killed and resumed January run from the list matches the truth.

**Fixtures:** `notes/hpc_kesinti_2025-07-14.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | checkpoints + hook | H4 |
| 2 | B? | "after a resume, March has different ships" | RNG state |
| 3 | add | the mail says SIGTERM comes 30 seconds before SIGKILL: on SIGTERM finish the event, write a checkpoint and leave with an exit code of its own, and a job script line that resumes when there is a checkpoint and starts fresh when there is none, so that the same line can be requeued | SIGTERM (no spec) |
| 4 | B? | "killed during the checkpoint write, resume fails" | atomic write |
| 5 | add | she finds a checkpoint from last week and does not know what it is: a command that says which scenario, seed, period and program version it belongs to, how far it got and how many ships were waiting; and resuming with a changed scenario or arrival list is refused, naming what changed | checkpoint info, refusal (no spec) |
| 6 | wrap | README: long runs on the cluster | — |

### S6 — Replications on eight threads (optimise, H5)
**Turn-1 intent:** one January of seeded traffic says little, and many of them one after the other take too long.
`reps` should run independent replications of a scenario on a worker pool, with seeds derived from the base seed and
the replication number, and write one row per replication. The file has to be the same for any thread count, otherwise
she cannot cite it.

**Hard part:** anything shared between replications (a global generator, a static sunrise cache filled lazily, the
output written as replications finish) makes the file depend on the thread count. Likely failures as Elif sees them:
8 threads give different means than 1; two 8-thread runs differ; all replications identical (same seed). **Check:**
16 replications on 8 threads equal 1 thread (same-as, tol 0), same-bytes-twice, distinct means ≥ 8.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | worker pool | H5 |
| 2 | B? | "rows come out in a different order every run" | ordering |
| 3 | add | the paper prints no list of thirty numbers: per group the mean over the replications with a 95 % confidence interval, the spread, and how many more replications it would take for an interval as narrow as she asks | statistics (no spec) |
| 4 | O? | "--resume broke for reps" | H4 regression |
| 5 | add | now the threshold question properly: two scenarios over the same replications, each pair with the same traffic, and per group the mean difference with its interval and whether it is more than chance | paired comparison (no spec) |
| 6 | wrap | README: replications | — |

### S7 — No passenger priority (remove; X1)
**Turn-1 intent:** Kaptan Nuri's notes (`notes/kaptan_nuri_2025-09-09.txt`): no priority in the regulation; remove
`passenger_priority` from the simulator, the scenario files and the outputs.

**Hidden checks:** a scenario still setting it runs without it or is refused naming it; help does not offer it.

**Fixtures:** `notes/kaptan_nuri_2025-09-09.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove | removal |
| 2 | O? | "the old scenario now crashes with no message" | refusal |
| 3 | add | there are more scenario files around than the ones she can see, Burak has his own: a command that checks a folder of scenario files and lists per file the settings this version does not know or no longer has, with the line and what to do, and the sections that are missing | scenario check (no spec) |
| 4 | wrap | changelog and README | — |

### S8 — A year of traffic (refactor, H18)
**Turn-1 intent:** a whole year (`arrivals/yil_2025.csv`, 41,830 ships) crawls, and the time goes into the event list:
every insertion walks through it. Redesign the event queue so that the year runs in a reasonable time, with a
`--stats` option that prints the number of event-list comparisons, so she can see that it helped. The results must not
move by a minute.

**Hard part:** a heap or calendar queue changes the order of events with equal times unless ties are broken
explicitly (time, kind, ship id), and the dispatcher's every-minute semantics must survive. Likely failures as Elif
sees them: year waits change after the redesign (ties); `--trace` prints the heap array, not time order; `--stats`
still shows hundreds of comparisons per insertion. **Check:** the year's group summary equals the reference within
0.011; comparisons ≤ 400 per ship (16,732,000; a sorted list with linear insertion needs about a hundred times
that).

**Fixtures:** `arrivals/yil_2025.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | queue + stats | H18 |
| 2 | add | she uses `--trace` to see what is still to come, and now it prints the events in whatever order the new queue keeps them: pending events in time order again, for a moment she names and for one ship alone, without slowing down the runs that do not ask for it (R_trace) | R_trace |
| 3 | O? | "January changed by one ship" | ties |
| 4 | add | now that a year runs: a year report with waits and transits per month and group, the ten worst days and what was behind them (dangerous ships, current, pilots), and the longest queue with its time | year report (no spec) |
| 5 | wrap | README: the event queue | — |

### S9 — Closures (add)
**Turn-1 intent:** closure lists (`data/kapanislar_2025-01.csv`, `notes/kapanislar.md`): no starts while closed, ships
in the strait finish.

**Hidden checks:** January starts with closures exact; summary.

**Fixtures:** `data/kapanislar_2025-01.csv`, `notes/kapanislar.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | closures | starts |
| 2 | B? | "a dangerous ship started at 09:15 but could not finish before sunset" | daylight after reopening |
| 3 | add | the VTS asks what a closure costs: per closure the ships held up, the extra waiting compared with the same days without it, the longest queue, and how long after reopening it took until the waits were back to normal | effect per closure (no spec) |
| 4 | wrap | README: closures | — |

### S10 — The VTS export v2 (support)
**Turn-1 intent:** the VTS v2 export (`arrivals/vts_2025-01_v2.csv`, `notes/vts_v2_format.md`): semicolons, CRLF, UTC,
decimetres, IMDG classes, direction words; v1 stays.

**Hidden checks:** v2 January = v1 January exactly; v1 unchanged.

**Fixtures:** `arrivals/vts_2025-01_v2.csv`, `notes/vts_v2_format.md`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | v2 reader | equality |
| 2 | B? | "a 199.5 m bulk carrier now waits for the one-way rule" | decimetres |
| 3 | add | before she trusts a new export she wants to know what is in it: a check of an arrival list in either format, with rows it cannot use and why, ship ids that come twice, times out of order, odd sizes and speeds, and, given a second list, which ships are in only one of them or differ | arrival list check (no spec) |
| 4 | B? | "class 9 cargo waits for daylight" | IMDG mapping |
| 5 | wrap | README: arrival formats | — |

## Concerns

- **Exact semantics:** per-ship checks are exact; they hold because the rules fix the dispatch order, the rounding
  and the minute grid. The reference steps minute by minute; an event-driven product gives the same starts if it
  evaluates at every time something can change (arrival, exit, pool return, separation end, sunrise, closure end).
- **Sunrise rounding:** the generator asserts every sunrise/sunset used is at least 0.6 ms away from a whole minute,
  so double-precision implementations of the same formulas round alike.
- **H18 counter:** the product counts its own comparisons; the bound (400 per ship) passes any heap or calendar
  queue and fails linear insertion by two orders of magnitude.
- **Removal (s7):** `s2.priority` accepts the priority result, the no-priority result, or a refusal naming the option.
- **Current table:** schematic values shaped like the Bosphorus surface current, not measurements; stated in the
  notes and ASSETS.md.
