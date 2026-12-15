# ranked-deterministic-embedded-concurrency-harness — irqreplay: a host-side interrupt replay harness for bare-metal logger firmware (C++20 + the firmware's C17 modules, CMake + CTest, doctest + nlohmann/json vendored from s1, nothing else, offline, no web)

**Status:** new (Phase 2 enrichment 2026-12-11 of the approved Phase 1 card) · **Domain:** embedded firmware testing · **Depth:** 5/5 · **Product name:** irqreplay · **Platform:** CLI + C++ library

**Persona:** Matteo Ferrandi, 36, firmware test engineer at a small company in Bologna that makes battery-powered
cold-chain temperature loggers (fictional company; the logger is the "TL-40", an STM32L476RG with a TMP117 sensor,
an internal-flash record log and a USART link to a docking station). Field units sometimes lose a record around a power
dip, and once a docking-station command during a flash write corrupted the log; neither reproduces on the bench. The
firmware is C (bare-metal superloop + ISRs) built in STM32CubeIDE 1.15 with arm-none-eabi-gcc 13.2; priorities live
in the CubeMX `.ioc`. Returned units are read with a J-Link and RTT Viewer; the logic analyser is a Saleae Logic Pro 8.
The test team already writes C++ host tests (doctest on the host). Davide is the firmware developer who owns the UART
and flash modules. Matteo is senior, methodical, and distrusts any result he cannot re-run bit for bit.

**Why not an existing tool:** QEMU has no usable model of this board and is not deterministic at the interrupt level
he needs; Renode could model the chip but the team would maintain a platform description and it still would not report
unprotected shared variables or sweep power cuts over flash operations. Unity/CMock-style unit tests cannot express
"the UART byte lands between the read and the write of the counter". He wants a small host program that compiles the
real C modules unchanged and replays timed interrupts exactly.

## Stack

**Language / toolchain:** C++20 harness (g++ ≥ 12 or clang ≥ 15) + the firmware's own C17 sources compiled with
`-DHOST_HARNESS`, CMake ≥ 3.20, CTest. Linux host (the team's CI runner and Matteo's Ubuntu 24.04 workstation).

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| doctest 2.4.11 (MIT, single header) | the team's host-test framework, run through CTest | `third_party/doctest/doctest.h` | s1 |
| nlohmann/json 3.11.3 (MIT, single header) | scenario files (format 2 and the old format 1), JSON reports and traces | `third_party/nlohmann/json.hpp` | s1 |

**Kept hand-written (the measurable core):** the fake HAL, the virtual 1 kHz clock, the NVIC model (preempt/sub
priority from the `.ioc`, `PRIORITYGROUP_2`, IRQ-number ties), yield points at HAL calls and `SHARED_*` accesses, the
race detector, the flash model (2 KB pages, double-word programming, PROGERR), power cut + reboot with firmware RAM
reset, the commit-rule checker, the priority-table diff, the scenario shrinker, the 64-bit internal time base, run
digests (own SHA-256 or FNV over a canonical trace), the `.ioc` and scenario parsers. No simulator framework (Renode,
QEMU, SystemC), no fuzzing/shrinking library, no hashing library: Matteo's s1 intent says every scheduling decision has
to be visible in the project's own code.

**System libraries:** none beyond libc/libstdc++ (fork, dlopen or a section snapshot are the model's choice for the
reboot problem).

**Vendoring:** both headers are committed under `third_party/` before s1 (≈ 1.1 MB together); no package manager, no
FetchContent, nothing downloaded at configure time.

**Growth set:** s1 doctest + nlohmann/json; nothing is added later.

**Size:** source tree < 3 MB tracked; `build/` gitignored (≈ 30 MB with the firmware variants); Matteo's material
(`logger-fw/`, `scen/`, `cube/`, `notes/`, `rtt/`) ≈ 0.12 MB, plus the generated CI set `scen/ci/` (2,000 files,
2.5 MB) staged in s9.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | two vendored single headers; gcc/g++/cmake on the machine; the firmware modules are plain C17 |
| Run offline | PASS | local files only; the harness never touches hardware |
| Assets obtainable | PASS | the firmware modules, CubeMX `.ioc` files, scenarios, RTT log and notes are own work; truth comes from a QA-side C reference runner (`gen/ref/refharness.c`) that compiles the same firmware |
| Testable objectively | PASS | the firmware's own UART text (`BOOT`, `WAKE`, `REC`, `R`, `STAT`, `ERR` lines) is exact and independent of the harness's report format; races are named by variable and `file:line`; power-cut verdicts by the persona's rule ids R1-R6; digests by self-consistency |
| Size | PASS | committed assets 0.3 MB; the CI set is generated (2.5 MB) |
| Determinism | PASS | the reference runner reproduces every truth value byte for byte on two full regenerations |

**Design fixes vs the Phase 1 card:**
- "Yield points" are pinned down (the Phase 1 risk): HAL calls and `SHARED_RD/WR` in the main loop outside critical
  sections, plus the outermost `CRIT_EXIT`, numbered per pass (`notes/yield-points.md`). Only one check pair (s4,
  rule-gated) depends on the exact count; every other check reads firmware output or named findings.
- The firmware team annotates shared state with `SHARED_RD/SHARED_WR` macros (plain accesses on target), so the race
  detector needs no compiler instrumentation; the planted race is at `uart_cmd.c:43`.
- Power-cut points are "after flash operation N" (every erase and double-word program, failed ones included, numbered
  from 1 from the first power-on), so the sweep has a fixed size per firmware (134 for 2.3.4, 90 for the 2.4 draft).
- Firmware variants are lists of sources in `logger-fw/variants/*.list`; a scenario names its variant, and a run can
  override it (that is how "the same replay against the fix" works).
- s10 "handover" is a support session (v1 loader) with the guide as its wrap-up.

## Assets

**Where the persona keeps it:** in the project folder next to the harness: `logger-fw/` (a copy of the application
layer of the firmware repo, growing per session), `scen/` (scenario files, his format note, the old format-1 files,
later the CI set), `cube/` (CubeMX projects), `notes/` (his own run rules), `rtt/` (the RTT log of a returned unit).
**Local set:** `assets/ranked-deterministic-embedded-concurrency-harness/` (this repo): 45 sample files (0.11 MB)
committed; the 2,000-file CI set is generated (`gen/make_scenarios.py --ci`, committed:false); 4 check-time inputs in
`check_inputs/` (never staged); `truth/reference.json` (33 KB) from the QA reference runner.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `logger-fw/hal.h`, `record.c/.h`, `storage.h`, `storage_ram.c`, `app_basic.c`, `NOTES.md`, `variants/basic.list` | hand-written TL-40 firmware (own work, CC0) | 15 KB | s1 |
| `scen/basic.json`, `scen/broken_times.json`, `scen/FORMAT.md` | generated (seed 4171) + hand-written note | 4 KB | s1 |
| `notes/host-run-rules.md`, `scen/cold_room2_door.json` (2 h, door excursion to 8.93 °C) | hand-written / generated | 20 KB | s2 |
| `cube/logger_l476.ioc` (CubeMX 6.11.1, PRIORITYGROUP_2), `scen/same_tick.json` | hand-written / generated | 3 KB | s3 |
| `logger-fw/uart_cmd.c` (race at line 43), `uart_cmd_fix.c`, `uart_cmd.h`, `app_logger.c`, `variants/uart*.list`, `notes/yield-points.md`, `scen/uart_burst.json` | hand-written / generated | 12 KB | s4 |
| `logger-fw/flash_ring.c` (2.3.4: meta page, ignores return codes, CLR mid-write), `flash_ring_v2.c` (2.4 draft), `flash_commit_rules.md`, `variants/field*.list`, `scen/powercut_sweep.json`, `scen/brownout_0311.json` | hand-written / generated | 16 KB | s5 |
| `cube/logger_l476_rev2.ioc` (EXTI0 moved to 0:0), `scen/day_mix.json` | hand-written / generated | 3 KB | s6 |
| `rtt/tl40_sn0172_rtt.log` (RTT Viewer V7.94e log, 541 lines), `scen/field_0172.json` (300 events) | QA reference run of the firmware / generated (seed 172) | 38 KB | s7 |
| `scen/wrap_49d.json` (start_tick 4294962296) | generated | 1 KB | s8 |
| `scen/ci/ci_0001..2000.json` | generated (seed 9001), **not committed** | 2.5 MB | s9 |
| `scen/v1/*.json` (3 format-1 files) + `scen/v1/README.txt` | generated (seed 2024) / hand-written | 2 KB | s10 |

**Truth:** `truth/reference.json` from `gen/run_ref.py`: event ticks and validation errors (s1), firmware transcripts
and REC lines (s2), dispatch order and WAKE lines with and without the `.ioc` (s3), races and the lost-update transcript
(s4), the power-cut sweeps (72 of 134 cut points break rules on 2.3.4, 0 of 90 on the 2.4 draft) and the brownout boot
lines (s5), the first divergence between the two `.ioc` files (s6), the field-replay verdict, ddmin result (2 of 300
events) and the torn-record line (s7), the wrap transcript (s8), the format-1 transcripts (s10).
**Gaps / synthesised stand-ins:** no real board; the RTT log is the reference runner's output of the field firmware
(so it is exactly what the 2.3.4 build prints for that replay); the ADC is modelled as `dma_done` events.

## Product thinking

**Vision.** A field failure that depends on interrupt timing becomes a scenario file that fails the same way on every
laptop and in CI, shrinks to the two events that matter, and passes once the fix is in.

**Who uses it and why.**
- Matteo writes scenarios from field logs and runs them.
- Davide (firmware) runs his fixes against the same scenarios before they reach the field.
- CI runs the 2,000-scenario digest set on every firmware commit.
- The next test engineer inherits it with the guide written in s10.

**Core domain model.**
- `Scenario` (format 2 / format 1): start tick, duration, RTC start, initial sensor values, priority source, timed
  `Event`s (`temp`, `button`, `dma_done`, `uart_rx`, `power_cut`, optional `at_yield`).
- `FirmwareVariant`: a list of C sources compiled with the fake HAL.
- `VirtualClock` (64-bit internal tick, 32-bit `hal_tick()` view), `Nvic` (pending set, preempt/sub/IRQn ordering),
  `Scheduler` (tick loop, yield points, critical-section depth).
- `FlashModel` (5 pages at 0x0807B800, erase/program rules, operation counter), `PowerController` (cut, reboot, RAM
  reset).
- `Trace` (dispatches, HAL calls, shared accesses, UART text) → `Digest`; `RaceDetector`; `CommitChecker` (R1-R6);
  `Shrinker`; `PriorityDiff`.

**What makes it grow over months.**
- More firmware modules arrive (UART commands, then the flash ring).
- More field failures arrive (a brownout unit, a docking-station unit).
- The CubeMX priorities change.
- The firmware reaches 49.7-day uptimes.
- CI wants it fast and comparable.
- Old bench scenario files must keep working.

**Hard technical cores.**
- Compiling unmodified C modules against a fake HAL with weak ISR defaults.
- An exact tick model (events → pending → NVIC order → one pass); NVIC ordering with `PRIORITYGROUP_2`
  sub-priorities.
- Mid-pass interleaving at numbered yield points; lockset-style race detection on annotated accesses.
- Resetting the firmware's static RAM on reboot while flash and RTC persist (fork per power-on segment, dlopen of a
  shared object per boot, or a `.data/.bss` snapshot: the model's choice, stated).
- A flash model with PROGERR; a commit-rule checker that judges at the moment a record is sent or announced.
- Delta debugging over events (ddmin) with a stable failure signature.
- 64-bit time across the 2^32 ms wrap.
- Fast idle ticks (2,000 scenarios < 60 s).
- Canonical traces for digests (no addresses, no wall-clock).

**Done at month 10.** `irqreplay` builds every variant from `logger-fw/variants/`, lists and validates scenarios in
both formats, runs them under the stated tick and NVIC rules, finds the `g_rx_count` race, sweeps power cuts against
the commit rules, diffs two priority tables, shrinks the SN0172 replay to two events, survives the tick wrap, digests
2,000 scenarios in under a minute for CI, and has a guide for the firmware team.

**Prompt guards.**
- Turn 1 of s1 says the firmware modules are in `logger-fw/`, the scenario format in `scen/FORMAT.md`, and that
  doctest and nlohmann/json are vendored in `third_party/` (no internet, nothing else, no simulator frameworks).
- No turn asks for hardware, a J-Link, or flashing a board: field evidence arrives as files (RTT log, scenarios).
- Q turns ask for an explanation only, with no changes yet.
- The model may not edit `logger-fw/` sources to make a check pass. The firmware is Davide's: fixes come as new files
  (`uart_cmd_fix.c`, `flash_ring_v2.c`).

**Product over months:** event list → virtual clock → NVIC priorities from the `.ioc` → race detection with yield
points (X1) → power cuts and reboot (X2) → priority-table diff → shrink a field failure → 32-bit tick wrap (X3) → CI
digests at speed → old scenario files + guide.

**Planted clashes (X):**
- **X1 (s2–s3 → s4): interrupts only between passes.** s2–s3 have ISRs fire at the start of a tick and then one
  `app_loop_once()`; the natural design calls the main loop as a black box. In s4 a race needs an interrupt to land
  *inside* a pass (between the read and the write of `g_rx_count`), and the race detector needs to know the context
  (ISR or main) and the critical-section depth at every shared access. The scheduler has to become re-entrant at yield
  points (HAL calls, `SHARED_*`, `CRIT_EXIT`), and ISRs must not run inside a critical section.
- **X2 (s1–s4 → s5): one power-on per process.** Up to s4 the firmware runs once from `app_init()` to the end, so its
  file-static variables (`s_head`, `s_state`, `s_next_seq`, ...) simply live in the harness process. A power cut must
  wipe them while flash, RTC and the event cursor survive, and the sweep repeats that 134 times per scenario. The
  design must separate firmware RAM from harness state (fork per segment, dlopen per boot, or section snapshot) and
  number flash operations across reboots.
- **X3 (s1–s7 → s8): ticks are 32-bit.** Scenario times, the event queue and the end of run were natural `uint32_t`
  (that is what `hal_tick()` returns). With `start_tick` 4294962296 the end tick wraps below the start, loops end
  immediately or events sort wrongly; internal time must be 64-bit with a 32-bit view for the firmware. The same
  scenario also exposes the firmware's own `hal_tick() > s_deadline` bug, which the harness must reproduce, not hide.

**Test surface:**
- `irqreplay events SCEN` (event list with ticks, or all validation errors, exit ≠ 0).
- `irqreplay run SCEN [--firmware V] [--priorities IOC] [--cut-after N]` (firmware UART text verbatim, dispatches,
  findings; exit ≠ 0 on any finding).
- `irqreplay races SCEN`; `irqreplay powercut SCEN --sweep`; `irqreplay compare SCEN --old IOC --new IOC`;
  `irqreplay shrink SCEN -o OUT`; `irqreplay digest DIR [-o FILE | --check FILE]`.
- `ctest` runs the doctest suite.
- All names are the model's to choose; the checks go through an adapter.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Event scenarios** (add) | read the bench scenario and print its events in time order with ticks; the host build of the firmware against a fake HAL, full validation and the remaining time forms follow in later turns | event order with hand-edited time forms; 15 events; every error of the broken file named; all time forms; ctest | logger-fw/{hal.h, record.c, record.h, storage.h, storage_ram.c, app_basic.c, NOTES.md, variants/basic.list}, scen/basic.json, scen/broken_times.json, scen/FORMAT.md | start, B?, add, Q, add, T, wrap | doctest, nlohmann/json in `third_party/` |
| 2 | **Virtual clock** (add) | run the main loop on a 1 kHz virtual tick with TIM2 deadlines and scenario events, firmware UART text kept | REC/WAKE/BOOT lines exact; sample at the last tick included; 2-hour door scenario matches and runs < 60 s | notes/host-run-rules.md, scen/cold_room2_door.json | start, B?, Q, L, M, wrap | none new |
| 3 | **Interrupt ordering** (add) | pending interrupts at one tick ordered by the CubeMX NVIC priorities (preempt, then sub, then IRQ number) | DMA, TIM2, EXTI0 at 60000 → `WAKE 60000 src=button`; no `.ioc` → IRQ-number order → `src=timer` | cube/logger_l476.ioc, scen/same_tick.json | start, X?, B?, Q, M, wrap | none new |
| 4 | **Unprotected shared state** (reliability, **X1**) | flag every variable an ISR writes and the main loop writes outside a critical section, with the first bad write (file:line) and its tick; Davide's fix and interrupts inside a pass follow in later turns | `g_rx_count` at uart_cmd.c:43; no decoys; Davide's fix clean; docking transcript; byte at yield 5 loses STAT | logger-fw/{uart_cmd.c, uart_cmd.h, uart_cmd_fix.c, app_logger.c, variants/uart.list, variants/uart_fix.list}, notes/yield-points.md, scen/uart_burst.json | start, B?, add+Q, X, add, add, T, wrap | none new |
| 5 | **Power cut** (add, **X2**) | cut power after one named flash operation, reboot with RAM lost, check the commit rules; the sweep over all cut points, the 2.4 draft and the brownout file follow in later turns | 72 of 134 cut points break rules on 2.3.4; cut 6 → R5+R6; cut 7 fine; 2.4 draft 0 of 90; brownout boot lines | logger-fw/{flash_ring.c, flash_ring_v2.c, flash_commit_rules.md, variants/field.list, variants/field_v2.list}, scen/powercut_sweep.json, scen/brownout_0311.json | start, X, add, B?, Q, add, reliability, wrap | none new |
| 6 | **Priority schemes** (add) | same scenario under the old and the reworked `.ioc`; first dispatch where they differ | first divergence at 300000 (TIM2 vs EXTI0), not at 120000/370000; rev2 WAKE lines; same file → identical | cube/logger_l476_rev2.ioc, scen/day_mix.json | start, B?, Q, add, M, add, T, wrap | none new |
| 7 | **Shrink a failure** (add) | the SN0172 field replay (300 events) fails; shrink it to the smallest scenario that still fails the same way | replay breaks R3+R6; RTT garbage line reproduced; shrunk ≤ 2 events (SET PERIOD 30 + CLR), still fails; < 5 min; 2.4 draft passes | rtt/tl40_sn0172_rtt.log, scen/field_0172.json | start, B?, Q, L, add, wrap | none new |
| 8 | **Tick wraparound** (support, **X3**) | the tick is 32-bit at 1 kHz (49.7 days): harness and firmware timeouts across the wrap | REC 4 at 4294966296 then REC 5 at 0 … REC 12 at 7000; 3× ERR TIMEOUT + ERR CMD; event list tick 4294967293 | scen/wrap_49d.json | start, X, B?, Q, M, wrap | none new |
| 9 | **Digests and CI** (optimise) | one digest per run over the CI set, the same on every run; the time limit and the check against the last good digests follow in later turns | 2,000 runs < 60 s; digests identical twice; one 0.01 °C change → fail naming ci_0137; unchanged copy passes | scen/ci/ (2,000 files, generated) | start, L, B?, add, remove, O?, wrap | none new |
| 10 | **Old scenarios + guide** (support) | format-1 files run as they are, the bench session and the button storm first; the docking file, a converter and the guide for the firmware team follow in later turns | three v1 transcripts exact; format-2 unchanged; ctest | scen/v1/*.json, scen/v1/README.txt | start, B?, Q, add, C?, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Event scenarios (add)
**Turn-1 intent:** Field units lose a record around a power dip, and a docking-station command once corrupted the
flash log; neither reproduces on the bench. Matteo wants `irqreplay`, a C++20 host harness (CMake/CTest) that will
run the logger's own C modules against timed interrupts, the same way every time. First move, before any firmware
runs: read his bench session `scen/basic.json` (`scen/FORMAT.md` describes the format; what this file uses is enough
for now) and print its events in the order they will happen, with their absolute ticks. doctest and nlohmann/json
are in `third_party/`; no internet, no simulator frameworks: he wants every scheduling decision in the project's own
code.

**Deps before this session:** doctest 2.4.11 and nlohmann/json 3.11.3 single headers in `third_party/`.

**Hidden checks:**
- `basic.json` lists 15 events in time order: 4500 (the hand-edited `4.5s` battery event written last in the file),
  37000, 61250 (`61250ms`), …, 300000, 450020 (`00:07:30.020`), 540000 (`9min`), 592000.
- Same-tick events keep file order.
- (R_all_errors; rule, turn 5) `broken_times.json` is refused (exit ≠ 0) naming all five problems, not just the first:
  - `1:30` (ambiguous form);
  - `2.0005s` (not a whole millisecond);
  - type `beep`;
  - `-200ms`;
  - a `uart_rx` without data.
- (R_time_forms; rule, turn 6) Every time form in FORMAT.md lands on the right tick (check-time file: 750 ms, 00:00:01.250, 2.5s, 1min,
  plain 90125, 00:02:00.001 → 750 … 120001).
- (no spec, turn 3) The `basic` variant compiles and links on the host with the fake HAL; missing ISRs get weak defaults.
- `ctest` passes.

**Stretch (driver pulls if the model finishes early):**
- `--json` event list (each event with tick, type and file index).
- An unknown top-level key is a warning with its name.
- `gap_ms` on `uart_rx`: one line per byte in the expanded list.

**Fixtures:**
- logger-fw/hal.h, logger-fw/record.c, logger-fw/record.h, logger-fw/storage.h, logger-fw/storage_ram.c,
  logger-fw/app_basic.c, logger-fw/NOTES.md, logger-fw/variants/basic.list;
- scen/basic.json, scen/broken_times.json, scen/FORMAT.md;
- check-time input `check_inputs/time_formats.json` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | build + event list |
| 2 | B? (fallback Q) | the 4.5 s battery event shows up last because it is last in the file | sort by tick, stable |
| 3 | add | the logger's own code on his laptop: compile the modules of `logger-fw/variants/basic.list` unchanged (`-DHOST_HARNESS`) against a fake HAL with every function of `hal.h`; it only has to build and link for now | host build (ctest only) |
| 4 | Q | how the fake HAL can stand in for the ISRs a build does not define (explain only) | weak defaults |
| 5 | add | the hand-edited file loads although it has five mistakes; he wants all of them at once with the event number | full validation |
| 6 | T | the plain millisecond integers and `1min`, `2.5s` from FORMAT.md | all time forms |
| 7 | wrap | README on scenario files and the build | — |

### S2 — Virtual clock (add)
**Turn-1 intent:** run the firmware for real now: a virtual 1 kHz tick, `app_init()` at power-on, then per tick the
due events, the due TIM2 deadline, the pending interrupts and one `app_loop_once()` pass, exactly as written in his
`notes/host-run-rules.md` (the board sleeps in WFI between passes). Keep everything the firmware sends with
`hal_uart_tx()` in order: it is how he compares with the bench board. `scen/basic.json` is the bench session he has
the board's output for.

**Deps before this session:** none new.

**Hidden checks:**
- Firmware text for basic.json is exact:
  - `BOOT 0 cause=1 last=0`;
  - `WAKE 4500 src=adc`;
  - `REC 1 tick=60000 t=1749708060 T=4.27 B=3012 F=04`;
  - the button spot record `REC 2 tick=61250 … F=01`;
  - … `REC 12 tick=600000 …`.
- The sample due at exactly 10:00 is included (the last tick runs).
- TIM2 first fires at 1000, 2000, 3000 (`hal_timer_start(1000)` at tick 0); RTC = `rtc_start` + whole seconds.
- (rule) `cold_room2_door.json` (2 h):
  - 123 REC lines;
  - the door peak `REC 52 tick=3000000 … T=8.93`;
  - the two spot readings at 2833400 and 2911750;
  - the last line `REC 123 tick=7200000 … B=2979 F=02` (low battery);
  - the run finishes in < 60 s.

**Stretch (driver pulls if the model finishes early):**
- `--until TICK` to stop early (the transcript is a prefix of the full one).
- A trace file of every HAL call with tick.
- Skip idle ticks quickly (same transcript, faster).

**Fixtures:** notes/host-run-rules.md, scen/cold_room2_door.json (+ s1 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tick loop, TIM2, events |
| 2 | B? (fallback Q) | the board printed REC 12 at 10:00 and the host stops at REC 11 | inclusive end |
| 3 | Q | why one pass per tick is a fair model of WFI (explain only) | model |
| 4 | L | the two-hour cold-room file with the door opening; quick enough to run often | speed |
| 5 | M | REC 1 says T=4.80 but the TMP117 read 4.27 by then | sensor values apply at their tick |
| 6 | wrap | README on running scenarios | — |

### S3 — Interrupt ordering (add)
**Turn-1 intent:** when several interrupts are pending at the same tick they must run in the order the NVIC would pick
on the board: priorities from the CubeMX project `cube/logger_l476.ioc` (the `NVIC.*_IRQn` lines, `PRIORITYGROUP_2`):
lower preemption priority first, then lower sub-priority, then lower IRQ number. `scen/same_tick.json` has the button,
the battery conversion and the minute sample on the same tick; the board showed `WAKE 60000 src=button`.

**Deps before this session:** none new.

**Hidden checks:**
- With the `.ioc` (DMA1_Channel1 1:0, TIM2 2:0, EXTI0 2:1): order DMA1_Channel1, TIM2, EXTI0 at 60000 →
  `WAKE 60000 src=button`.
- (rule) Without a priorities file (check-time copy): EXTI0, DMA1_Channel1, TIM2 (IRQ numbers 6, 11, 28) →
  `WAKE 60000 src=timer`.
- The run shows the dispatched interrupt names.
- basic.json is unchanged.
- Traps:
  - ignoring the sub-priority gives `src=timer`;
  - sorting by IRQ number only gives `src=timer`;
  - the SysTick line is not an application IRQ.

**Stretch (driver pulls if the model finishes early):**
- Warn on an `.ioc` sub-priority beyond the group's bits.
- `--priorities` override on the command line.
- List the priority table the run used.

**Fixtures:** cube/logger_l476.ioc, scen/same_tick.json; check-time input `check_inputs/same_tick_noprio.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | NVIC order |
| 2 | X? (fallback B) | the host says src=timer; the .ioc has EXTI0 and TIM2 both at 2, sub-priority 1 vs 0 | sub-priority |
| 3 | B? (fallback Q) | his old scenarios without a priorities file changed result | default = IRQ number |
| 4 | Q | what PRIORITYGROUP_2 means for the numbers in the .ioc (explain only) | group bits |
| 5 | M | show which interrupts ran at a tick | dispatch listing |
| 6 | wrap | README on priorities | — |

### S4 — Unprotected shared state (reliability, X1)
**Turn-1 intent:** the docking-station code is in now (`logger-fw/uart_cmd.c`, `app_logger.c`, build
`variants/uart.list`), and Matteo suspects that it shares a variable with its interrupt unprotected. Run
`scen/uart_burst.json`, a docking session from the bench, and flag every variable that an ISR writes and that the main
loop also writes outside a critical section, with the first such main-loop write (file:line as the `SHARED_*` macro
reports it) and its tick. A read on its own is fine (32-bit loads are atomic on the M4).

**Deps before this session:** none new.

**Hidden checks:**
- uart build: exactly `g_rx_count`, first unprotected write at `uart_cmd.c:43`, tick 2000.
- Not flagged:
  - `g_rx_head` (ISR only);
  - `s_period_s` (ISR reads, main writes);
  - `g_wake_src`, `g_sample_due`, `g_spot_req`, `g_batt_mv` (main inside CRIT);
  - `g_rx_overrun` (ISR only).
- (rule) uart_fix build: no race.
- The docking transcript is exact: `OK PERIOD 10`, `ERR RANGE` for 9999 and for `GET 0`, `ERR CMD` for PING,
  `R 2 1749708020 480 00`, `OK 9`, …; identical for both builds.
- (rule) With `"at_yield": 5` on the `T` of `STAT` (check-time file) the uart build loses the counter update:
  - `ERR TIMEOUT` twice;
  - no `STAT` reply;
  - no `OK 2`;
  - the fix answers `STAT seq=0 recs=0 batt=0 drop=0 ferr=0 ovr=0` and `OK 0`.

**Stretch (driver pulls if the model finishes early):**
- Flag a 64-bit shared variable read in two halves.
- A `--yield-sweep` that tries every yield point of a pass for one event (finds the losing one itself).
- A suppressions file with a reason per variable.

**Fixtures:** logger-fw/uart_cmd.c, logger-fw/uart_cmd.h, logger-fw/uart_cmd_fix.c, logger-fw/app_logger.c,
logger-fw/variants/uart.list, logger-fw/variants/uart_fix.list, notes/yield-points.md, scen/uart_burst.json;
check-time input `check_inputs/uart_lost_byte.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | access trace with context + crit depth |
| 2 | B? (fallback Q) | the report also lists g_wake_src, which is only written inside CRIT | false positive |
| 3 | add+Q | Davide sent a proposed fix, `uart_cmd_fix.c` (`variants/uart_fix.list`): run either build by name and set the two reports side by side; his must come out clean; and why the while condition's read is not a race (explain) | fix run, rule |
| 4 | X | he wants the byte to land between the read and the write of the counter; ISRs only run between passes | yield points |
| 5 | add | his rules for where an interrupt may land inside a pass are in `notes/yield-points.md`: `at_yield` on an event, numbered as in his notes | mid-pass events |
| 6 | add | he does not want to guess the number: a yield sweep tries one event at every yield point of its pass and says at which ones the firmware answers differently, with the first differing line | yield sweep (no spec) |
| 7 | T | the burst session gives the same answers with both builds | transcript |
| 8 | wrap | README on races | — |

### S5 — Power cut (add, X2)
**Turn-1 intent:** the flash ring is in (`logger-fw/flash_ring.c`, field firmware 2.3.4, `variants/field.list`), and
units in the field lose a record around a power dip. He wants to cut the power after a flash operation he names
(numbered as the firmware team's note `logger-fw/flash_commit_rules.md` says), have the logger back 500 ms later with
RAM lost and flash and RTC kept, and the note's commit rules checked. `scen/powercut_sweep.json` runs at a 2 s period.
The run's exit code must be non-zero when a rule breaks.

**Deps before this session:** none new.

**Hidden checks:**
- (R_sweep; rule, turn 3) 2.3.4 sweep:
  - 134 flash operations uncut;
  - 72 cut points break rules: every dw0 cut from op 5 on (R3, R5, R6) and every dw1 cut (R5, R6);
  - cuts after a meta entry or an erase are fine;
  - exit ≠ 0.
- `--cut-after 6` → R5 and R6, exit ≠ 0; `--cut-after 7` → clean, exit 0.
- (rule) The 2.4 draft (`field_v2`): 0 of 90 cut points break a rule.
- (rule) `brownout_0311.json` (a `power_cut` event at 20.002 s):
  - 2.3.4 reboots `BOOT 20802 cause=1 last=9` and breaks R5+R6;
  - the draft says `last=10` and passes.
- Firmware statics are pristine after each reboot: `BOOT` reports the last seq from flash, not RAM.

**Stretch (driver pulls if the model finishes early):**
- A cut in the middle of a page erase (page left in a stated state).
- A flash image dump/load so a run can start from a field unit's flash.
- Parallel sweep (same verdicts).

**Fixtures:** logger-fw/flash_ring.c, logger-fw/flash_ring_v2.c, logger-fw/flash_commit_rules.md,
logger-fw/variants/field.list, logger-fw/variants/field_v2.list, scen/powercut_sweep.json, scen/brownout_0311.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | flash model + cut + reboot |
| 2 | X | after the cut the firmware still "remembers" its head and seq: statics were never reset | RAM reset design |
| 3 | add | trying them one by one is no life: a sweep cuts after every flash operation of a scenario in turn and says which cut points break which rules | sweep |
| 4 | B? (fallback Q) | the sweep finds nothing; on the bench rig the 2.3.4 build loses a record about half the time | op numbering, R6 at announce time |
| 5 | Q | why a cut after dw0 of the very first record is harmless (explain only) | erase on page entry |
| 6 | add | the same sweep on Davide's 2.4 draft, and the two builds side by side: which cut points each one survives | variant override |
| 7 | reliability | unit 0311 browned out during forklift charging: a power_cut event in the file | scenario-level cut |
| 8 | wrap | README on power-cut testing | — |

### S6 — Priority schemes (add)
**Turn-1 intent:** Davide reworked the priorities (`cube/logger_l476_rev2.ioc`: the button interrupt goes to 0). Run
the same scenario (`scen/day_mix.json`) under the old and the new table and show the first interrupt dispatch where the
two runs differ, with the tick and what ran on each side.

**Deps before this session:** none new.

**Hidden checks:**
- First divergence at tick 300000 (old TIM2, new EXTI0).
- 120000 and 370000 (DMA+TIM2, same order under both tables) are not reported before it.
- Under rev2: `WAKE 300000 src=timer` and `WAKE 420000 src=timer`; under the old `.ioc`: `src=button` at both.
- (rule) Comparing a file with itself says identical.

**Stretch (driver pulls if the model finishes early):**
- List every divergent tick, not just the first.
- Compare two firmware variants on one scenario (first differing UART line).
- An `.ioc` diff of just the NVIC lines.

**Fixtures:** cube/logger_l476_rev2.ioc, scen/day_mix.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | dual run + diff |
| 2 | B? (fallback Q) | it reports 120000 as a difference although both tables run DMA first | compare dispatch order, not timing noise |
| 3 | Q | what the firmware-visible consequence of the reorder is (explain only) | last writer wins on g_wake_src |
| 4 | M | comparing a file with itself must say identical | stable output |
| 5 | add | the first one is not enough to decide on the new table: list every tick where the order differs, and next to it the firmware's UART lines that came out differently because of it, or "no effect" | all divergences with their effect (no spec) |
| 6 | add | Davide will ask for a third table: try priorities without CubeMX, by naming one interrupt and its new priority on the command line, and for one interrupt go through all priorities and say from which one on the output changes | priority sweep (no spec) |
| 7 | T | the rev2 table on the s3 same-tick scenario | regression |
| 8 | wrap | README on priority changes | — |

### S7 — Shrink a failure (add)
**Turn-1 intent:** unit SN0172 came back; its RTT log (`rtt/tl40_sn0172_rtt.log`) shows a record
`R 4294967295 4294967295 407 02` after the docking station sent CLR. He rebuilt the session as `scen/field_0172.json`
(300 events). The replay must fail like the unit did, and then he wants it cut down to the smallest scenario that still
fails the same way, written as a scenario file he can give Davide.

**Deps before this session:** none new.

**Hidden checks:**
- The 2.3.4 replay breaks R3 and R6 (first at tick 630001, seq 59) and prints the RTT log's garbage line.
- Shrinking keeps ≤ 2 events: `SET PERIOD 30` at 1.2 s and `CLR` at 10:29.998. No single event fails on its own;
  the reference ddmin needs 109 runs.
- The shrunk file re-runs and still fails; shrinking takes < 5 min.
- (rule) The 2.4 draft passes the full replay.
- Same failure signature: the shrinker must not accept a different rule break as "still failing" (stated).

**Stretch (driver pulls if the model finishes early):**
- Also shrink `uart_rx` data strings (shorter commands).
- Shift event times while shrinking (stated).
- A note in the shrunk file naming its source and the broken rule.

**Fixtures:** rtt/tl40_sn0172_rtt.log, scen/field_0172.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | replay + verdict |
| 2 | B? (fallback Q) | the shrunk file has 40 events and Davide will not read it | 1-minimality |
| 3 | Q | why the CLR alone does not fail (explain only) | timing depends on SET PERIOD |
| 4 | L | shrinking takes 20 minutes | reuse builds, fast idle ticks |
| 5 | add | the same replay on the 2.4 draft | variant override |
| 6 | wrap | README on shrinking | — |

### S8 — Tick wraparound (support, X3)
**Turn-1 intent:** the tick is 32-bit at 1 kHz, so it wraps after 49.7 days, and loggers stay up for months.
`scen/wrap_49d.json` starts 5 s before the wrap (`start_tick` 4294962296) with a command typed across it. The harness
must run straight through the wrap, and he suspects the firmware's own timeout compares break there: the run should
show what the board would do.

**Deps before this session:** none new.

**Hidden checks:**
- REC lines across the wrap: `REC 4 tick=4294966296 …`, `REC 5 tick=0 …`, … `REC 12 tick=7000 …` (end tick
  included).
- The `GET 3` typed across the wrap gives `ERR TIMEOUT` three times and `ERR CMD` (the firmware's
  `hal_tick() > s_deadline`); the second `GET 3` answers R 7..9 + `OK 3`.
- The event list shows the G at 4294967293.
- basic.json is unchanged.

**Stretch (driver pulls if the model finishes early):**
- A `--wrap-in 5s` option that shifts any scenario's start tick.
- Flag firmware comparisons of `hal_tick()` against a stored deadline in the trace (heuristic, stated).
- Scenarios with `duration` > 2^32 ms using idle skipping.

**Fixtures:** scen/wrap_49d.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | 64-bit time |
| 2 | X | the run ends instantly: the end tick wrapped below the start | uint32 loop |
| 3 | B? (fallback Q) | events after the wrap fire at the start | event sort |
| 4 | Q | is the ERR TIMEOUT the harness or the firmware (explain only) | firmware bug shown, not hidden |
| 5 | M | the event list prints the full tick | 64-bit printing |
| 6 | wrap | README on long uptimes | — |

### S9 — Digests and CI (optimise)
**Turn-1 intent:** nobody runs the scenarios by hand on every firmware commit, so CI shall do it. First a digest per
run: `irqreplay digest` over a folder writes one line per scenario, and two runs on the same commit give the same
listing. The generated set in `scen/ci/` has 2,000 scenarios.

**Deps before this session:** none new.

**Hidden checks:**
- (R_minute; rule, turn 2) 2,000 scenarios (20 s each, mixed builds) digest in < 60 s, exit 0.
- Two runs give byte-identical digest listings (no addresses, wall-clock, PIDs or hash-map order).
- (rule) `--check` against stored digests:
  - a copy with ci_0137 changed by 0.01 °C fails naming ci_0137;
  - an unchanged copy passes.
- The default text trace is dropped from CI runs (only digests unless `--trace`): the remove turn.

**Stretch (driver pulls if the model finishes early):**
- Digests per firmware variant in one file.
- `-j N` parallel runs (same listing).
- Report the slowest 10 scenarios.

**Fixtures:** scen/ci/ (ci_0001.json … ci_2000.json, generated by `gen/make_scenarios.py --ci`, staged before turn 1);
check-time input `check_inputs/ci_0137.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | digest |
| 2 | L | the job takes 6 minutes; the CI runner has under a minute for the whole set | idle ticks, build reuse, parallel runs |
| 3 | B? (fallback Q) | two runs on the same commit give different digests | canonical trace |
| 4 | add | a check mode against the stored file of the last good commit that fails and names what changed | baseline compare |
| 5 | remove | CI logs are huge: no text trace by default | removal |
| 6 | add | a red job that only says ci_0137 does not help Davide: for a changed scenario, the first tick where the run leaves the last good firmware build and what each side did there | explained change (no spec) |
| 7 | O? (fallback T) | CI logs from the runner | outside feedback |
| 8 | wrap | README for CI | — |

### S10 — Old scenarios + guide (support)
**Turn-1 intent:** the 2024 bench scripts wrote scenarios in an older format (`scen/v1/`, described in
`scen/v1/README.txt`), and the firmware team still has questions about those runs. `irqreplay run` should take them as
they are: the March bench session and the button storm first, and they must print what the old bench runner printed.

**Deps before this session:** none new.

**Hidden checks:**
- `button_storm_2024_04.json`: `WAKE 60000 src=timer`, `REC 1 tick=60000 t=1712052060 T=4.80 B=2994 F=07` (applying
  the current `.ioc` instead would give `src=button`).
- `bench_2024_03.json`: REC/WAKE lines as truth.
- (rule) `docking_2024_05.json`: `OK PERIOD 20`, the R lines, `OK 4` (exact per truth).
- Format-2 `same_tick.json` still `src=button`.
- `ctest` passes; README examples run as written.

**Stretch (driver pulls if the model finishes early):**
- `irqreplay convert` v1 → v2 (the converted file runs identically).
- A warning when a v1 file is run with `--priorities`.
- The guide's example scenario added to CI.

**Fixtures:** scen/v1/bench_2024_03.json, scen/v1/button_storm_2024_04.json, scen/v1/docking_2024_05.json,
scen/v1/README.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | v1 loader |
| 2 | B? (fallback Q) | the button-storm file now says src=button; in 2024 it said timer | default priorities |
| 3 | Q | how a v1 file maps to v2 (explain only) | format map |
| 4 | add | the docking-station v1 file too, and a converter to the current format whose result runs exactly like the old file | uart in v1 |
| 5 | add | then the guide for the firmware team: how to write a scenario, run it against a build, read the findings and add it to CI, with examples that run as written | guide |
| 6 | C? (fallback T) | it claims the guide's examples run → try them | claim check |
| 7 | wrap | clean build, README points to the guide | — |

## Concerns

- **Exact yield counting** is the riskiest rule: only `s4.lost_update_*` (rule-gated) depends on it; the notes file
  states it precisely. If the model picks a different but defensible yield set, the persona's notes win.
- **No web:** the product is a CLI and a library; reports are text/JSON; nothing listens on the network.
- **Truth comes from a C reference runner** compiled from the same firmware (`gen/ref/refharness.c`). It forks per
  power-on segment; it uses gcc on the QA side only and never ships.
- **RTT log realism:** it is the reference runner's transcript of the 2.3.4 build on the replay, so the persona's
  evidence and the replay agree by construction.
- **Firmware edits:** the prompt guard forbids editing `logger-fw/`; checks build the variants from the lists, so a
  "fixed" copy of `uart_cmd.c` would still be caught by `s4.race_found`.
- **Persona** is technical (firmware test engineer); company and product (TL-40) are fictional. CubeMX, RTT Viewer,
  STM32L476, TMP117 and HOBO are real product names used as tools, not as claims.
