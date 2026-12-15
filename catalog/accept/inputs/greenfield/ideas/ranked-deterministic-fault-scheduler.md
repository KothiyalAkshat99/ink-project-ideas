# powercut — power-cut crash testing for a data logger's flash record store (C11, CMake + CTest, Unity from s1, cJSON from s2, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 card `ranked-deterministic-fault-scheduler`,
reworked in phase 1 to `powercut`: product, persona, C11 + CMake, ten sessions as approved; details, assets and checks
added) · **Domain:** embedded firmware reliability · **Depth:** 4/5 · **File id kept:** `ranked-deterministic-fault-scheduler`

**Persona:** Ana Ribeiro, 36, firmware reliability engineer at a small company in Porto that makes battery-powered
environmental data loggers (fictional company, not named). Field units lose records when batteries are swapped
mid-write (ticket LOG-212); the bench rig with a relay cutting 3V3 reproduced it once in three weeks. She writes C
daily for STM32L4 parts with a Winbond W25Q128JV SPI NOR flash, uses gcc, CMake, the Unity test framework, a Saleae
Logic Pro 8 with Logic 2 (CSV exports), and JSON fixtures. Precise, distrusts anything that "usually works", wants
every failure replayable from a file.

**Why not an existing tool:** generic fault-injection frameworks and QEMU flash models do not model NOR
semantics (program only clears bits, page wrap, torn programs) or enumerate every cut point of a workload; littlefs's
own power-loss tests are tied to littlefs. She needs a harness that links the logger's own store code unchanged.

## Stack

**Language / toolchain:** C11 (gcc 12+, `-std=c11 -Wall -Wextra -Werror`), CMake ≥ 3.20, CTest. Third-party code
vendored as source under `third_party/`, no network.

| Library | Why (one line) | From |
|---|---|---|
| Unity v2.6.0 (ThrowTheSwitch, MIT) | unit tests for the flash model and the store (her team's framework) | s1 |
| cJSON v1.7.18 (MIT) | fixtures, schedules, traces, reports | s2 |

**Kept hand-written (the measurable core):** the NOR model (AND programming, in-page wrap, 4 KB erase, busy timing on
an integer µs clock), cut injection at (operation, bytes), mount/continue/verify cycle, the exhaustive sweep, the
Logic 2 CSV reader, the GC/erase-suspend scheduler, delta-debugging shrinker, v1 fixture migration, regression pack
replay with digests.

**Growth set:** s1 Unity vendored (the s1 message says so; nothing else, no internet); s2 the tester adds cJSON.

**Size:** sources < 1 MB; build dir ≈ 5 MB, gitignored. Ana's `bench/` folder (≈ 65 KB) sits next to the project,
gitignored.

## Feasibility

**Verdict: GO**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | gcc + cmake on jade; Unity and cJSON vendored as C sources |
| Run offline | PASS | JSON/CSV in, text/JSON/binary image out |
| Assets obtainable | PASS | all own work (seed 20251003): her flash notes, the firmware 1.4 store sources (C, with the latent bug), fixtures, Logic 2-style captures, workloads, traces, v1 fixtures |
| Testable objectively | PASS | flash images are fully determined: sha256 of the 64 KB image; sweep counts and GC timings from a Python model of the same rules; the generator's model was cross-checked against the real `logstore.c` compiled with gcc (identical images) |
| Size | PASS | committed 0.11 MB |
| Growth | PASS | clashes below |

## Assets

**Where the persona keeps it:** `bench/` next to the project: `docs/flash_notes.md` (her rules), `store/` (logger
firmware 1.4: `logstore.c/.h`, `bsp_flash.h`, `FORMAT.md`), `fixtures/`, `schedules/`, `captures/`, `workloads/`,
`tickets/`, `field/` (unit 0417 trace + `fw-1.4/` copy of the shipped store), `fixtures_v1/`, `ci/`.
**Local set:** `assets/ranked-deterministic-fault-scheduler/` (samples ≈ 65 KB, truth 4 KB, check_inputs 1 KB).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `docs/flash_notes.md`, `fixtures/fixture1.json` (5 timed ops incl. a program over a programmed byte and one that wraps in its page) | own work | 3 KB | s1 |
| `store/` (firmware 1.4 store, write-position bug), `fixtures/store_demo.json` (10 records) | own work | 8 KB | s2 |
| `schedules/cut_once.json` | own work | <1 KB | s3 |
| `captures/bench_cut_2025-10-03_spi.csv` (Logic 2 SPI analyser export), `..._digital.csv` (VDD_OK), `schedules/torn_header.json` | own work | 4 KB | s4 |
| `workloads/field_day_200.json` (200 records, 4–60 byte payloads) | own work | 14 KB | s5 |
| `tickets/LOG-212_records_lost_after_battery_swap.md` | own work | 1 KB | s6 |
| `schedules/gc_erase.json`, `schedules/gc_rules.md` | own work | 2 KB | s7 |
| `field/unit_0417_trace.json` (300 events), `field/fw-1.4/` | own work | 26 KB | s8 |
| `fixtures_v1/` (4 files + README_v1.txt) | own work | 2 KB | s9 |
| `ci/ci_job.md` | own work | 1 KB | s10 |

**Truth:** `truth/truth.json` (`checks.json` = same minus the shrunk trace). **check_inputs/ (never staged):** a v1
fixture with an unknown op type; the shrunk 3-event trace.

## Product thinking

**Vision.** Every power cut the logger can suffer, tried in seconds on the desktop, with each failure saved as a
replayable file and the fix proven by the same sweep.

**Who uses it and why.** Ana before every firmware release; her colleague who owns the store; CI on every merge;
field service when a unit comes back with a short log.

**Core domain model.** `Flash` (64 KB, AND programs, in-page wrap, erase, busy-until on a µs clock), `Op` (program /
erase / read with issue time), `CutPoint` (op, bytes), `Workload`, `Run` (mount → appends → cut → mount → continue →
mount → verify acked vs recovered), `SweepReport`, `Schedule` (append / cut / reboot events), `GcPlan`, `Case`
(regression: schedule + store + expected records + digest).

**Hard technical cores.** Exact NOR semantics (AND, wrap); cut counting conventions; linking an unchanged C store
against a simulated HAL (and two store versions in one build from s8); the verification rule (recovered = acknowledged);
deriving a torn byte count from analyser timestamps; erase suspend on a discrete clock; ddmin shrinking; stable
digests.

**Done at month 10.** `powercut run|store|cut|capture|sweep|gc|shrink|replay|migrate` plus `regression/` replayed in
CI 20× with identical digests; README for the team.

**Prompt guards.** s1 turn 1 says Unity is vendored, no internet; s2 says cJSON was added. The store's on-flash format
must not change (s2, s6). Q turns ask for explanations only.

**Product over months:** NOR model → port the store → one cut → torn programs from a real capture → exhaustive sweep
→ fix the store → background erase → shrinking a field trace → old fixtures → regression pack for CI.

**Planted clashes (X):**
- **X1 (s1–s3 → s4/s5): a cut is between operations.** s3 cuts at whole operations; s4's capture and s5's sweep need
  cuts inside a program (bytes 0..n−1) and the continue-after-reboot step, so the run loop must be restartable at
  any byte.
- **X2 (s2 → s5/s6): the store is trusted.** The ported store is as shipped; the sweep finds 8,314 failing cut points
  of 9,130 (writes after a torn record land on dirty bytes). The fix must keep the format byte-identical (same image
  for an uninterrupted run).
- **X3 (s1–s6 → s7/s8): one clock, one store.** Background erase needs a scheduler with suspend on the same virtual
  clock; s8 needs the old store and the fixed one in the same build to shrink a field trace on fw 1.4.

**Test surface:** (assumed) `powercut run FIXTURE [--image OUT]`, `powercut store WORKLOAD`, `powercut cut SCHEDULE`,
`powercut capture SPI.csv DIGITAL.csv --workload W`, `powercut sweep WORKLOAD [--store fw14]`, `powercut gc PLAN
--mode blocking|background`, `powercut shrink TRACE -o OUT [--store fw14]`, `powercut replay TRACE|DIR [--store fw14]`,
`powercut migrate DIR -o OUT`; `ctest` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Virtual flash + clock** (add) | a tool to put the logger's flash code through power cuts at her desk; first a simulated NOR after her notes, run fixture1, log it, save the image | image sha matches; bytes at 0x100 = 00 00 02 08 (AND + page wrap); clock ends at 46,200 µs | bench/docs/flash_notes.md, bench/fixtures/fixture1.json | start, B?, Q, add, add, T, wrap | Unity |
| 2 | **Record store** (add) | port the firmware store's flash calls onto the simulator unchanged, append the demo records, reboot, read back | 10 records; 30 page programs; image identical to what fw 1.4 writes | bench/store/logstore.c, bench/store/FORMAT.md, bench/fixtures/store_demo.json | start, B?, Q, add, add, M, wrap | tester adds cJSON |
| 3 | **One power cut** (add) | cut power once at a chosen operation, reboot, recover; committed records survive, the torn one vanishes | cut_once: 6 records back (seq 0–5); image after the cut | bench/schedules/cut_once.json | start, B?, Q, add, add, T, wrap | none new |
| 4 | **Torn page programs** (add) | work out from the Logic 2 capture which program the bench cut hit and how many bytes made it, and recover from that state | capture → op 25, 12 of 33 bytes, 8 records back; torn header (3 bytes; rule, turn 4) → 3 records, no crash | bench/captures/bench_cut_2025-10-03_spi.csv, bench/captures/bench_cut_2025-10-03_digital.csv, bench/schedules/torn_header.json | start (X1), B?, Q, add, add, M, wrap | none new |
| 5 | **Exhaustive sweep** (reliability) | cut at every operation and split point of the 200-record workload, reboot, carry on, count the cut points and list the failing ones | 9,130 cut points; 8,314 failures on the store as shipped; same report twice | bench/workloads/field_day_200.json | start (X1, X2), B?, Q, add, add, L, wrap | none new |
| 6 | **Fix the store** (refactor) | fix the store so the sweep is clean, without changing the on-flash format | 0 failures of 9,130; uninterrupted image identical to fw 1.4's; ctest green | bench/tickets/LOG-212_records_lost_after_battery_swap.md | start (X2), B?, Q, add, add, T, wrap | none new |
| 7 | **Background erase** (add) | GC erases sectors; with erase suspend the sensor task must not lose samples | blocking: 3 samples dropped, worst latency 35,716 µs; suspend: 0 dropped, worst 478 µs, last erase done 1,546,870 µs | bench/schedules/gc_erase.json, bench/schedules/gc_rules.md | start (X3), B?, Q, add, add, M, wrap | none new |
| 8 | **Shrinking** (add) | shrink the 300-event field trace to the smallest one that still fails on fw 1.4 | 3 events (torn append + two appends); the trace fails on fw 1.4 and passes on the fixed store | bench/field/unit_0417_trace.json, bench/field/fw-1.4/logstore.c | start (X3), B?, Q, add, add, L, wrap | none new |
| 9 | **Fixture versions** (support) | migrate the old bench script's fixtures (renamed ops, t_ms, hex strings, seed from file name) | bench_b_s7 → seed 7, same image; wrap_check → seed 1; erase_twice ends at 90,204 µs; unknown op refused | bench/fixtures_v1/README_v1.txt | start, B?, Q, support, add, T, wrap | none new |
| 10 | **Regression pack** (support) | package the minimal failing cases in `regression/` as the CI job expects and replay the pack with one command on a chosen store | pack passes on the fixed store, fails on fw 1.4; two replays byte-identical | bench/ci/ci_job.md | start, B?, Q, add, add, M, support, wrap | none new |

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Virtual flash + clock (add)
**Turn-1 intent:** she wants `powercut`, a C tool that puts the logger's flash code through power cuts on her desk:
field units lose records when a battery is swapped mid-write (ticket LOG-212) and the relay bench has caught it once
in three weeks. First piece: a simulated SPI NOR flash that behaves as in `bench/docs/flash_notes.md` (chip and
timing only, no power cuts yet). Run the five timed operations of `bench/fixtures/fixture1.json` on it, log each one
with start and end, and save the final 64 KB image. Unity is vendored; no internet.

**Deps before this session:** Unity v2.6.0 (third_party/unity).

**Hidden checks:** image sha256 as truth; bytes at 0x100..0x103 = 00 00 02 08 (0x5A AND 0x3C, then the wrapped
program); 0x1FC..0x1FF = 01 02 03 04; second op starts at 108 µs (busy); clock ends at 46,200 µs.

**Fixtures:** bench/docs/flash_notes.md, bench/fixtures/fixture1.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | NOR model |
| 2 | B? (fallback Q) | the bytes at 0x100 show 3C instead of 18 | AND |
| 3 | Q | why the op at 50 µs starts at 108 (explain only) | — |
| 4 | add | the log says when a program wrapped inside its page, and which bytes landed back at the page start | wrap (R_wrap_log) |
| 5 | add | look into a saved image without running anything: a hex dump of any address range, and per sector how many bytes are still erased | (no spec) |
| 6 | T | Unity tests for AND, wrap, erase, timing | — |
| 7 | wrap | README | — |

### S2 — Record store (add)
**Turn-1 intent:** here is the logger's record store from firmware 1.4 (`bench/store/`: `logstore.c/.h`,
`bsp_flash.h`, `FORMAT.md`). Implement the three `bsp_flash_*` calls on the simulator, compile the store unchanged,
append the ten records in `fixtures/store_demo.json`, reboot (mount) and list what comes back. cJSON is now vendored.

**Hidden checks:** 10 records, seq 0–9; 30 program operations; image identical to the reference (the port must not
touch the format).

**Fixtures:** bench/store/logstore.c, bench/store/logstore.h, bench/store/bsp_flash.h, bench/store/FORMAT.md,
bench/fixtures/store_demo.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | HAL port |
| 2 | B? (fallback Q) | the store was "tidied" while porting | unchanged code |
| 3 | Q | what the commit byte is for (explain only) | — |
| 4 | add | what each append costs the flash: program operations and bytes per record, and the total number of operations of the run | ops (R_op_count) |
| 5 | add | read a saved flash image on its own, walking it by `FORMAT.md`: every record with address, length and sequence number, and whether its commit byte and CRC are good, so an image off a real unit can be checked too | (no spec) |
| 6 | M | a payload of 65 bytes | LS_TOO_BIG |
| 7 | wrap | — | — |

### S3 — One power cut (add)
**Turn-1 intent:** cut power once at a chosen operation (`schedules/cut_once.json`: op and bytes, counted as in
`flash_notes.md`), save the flash as it was right after the cut, reboot, mount, and check that everything committed
before survives and the torn record is gone.

**Hidden checks:** 6 records back (seq 0–5); the image after the cut has exactly 10 bytes of op 19.

**Fixtures:** bench/schedules/cut_once.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | cut |
| 2 | B? (fallback Q) | record 7 shows up after the cut | acked set |
| 3 | Q | what "acknowledged" means here (explain only) | — |
| 4 | add | imitate the relay rig: a given number of cuts at random points of a workload, drawn from a seed; one line per cut (operation, bytes, records back), and the same seed gives the same cuts | (no spec) |
| 5 | add | show what the torn record looks like in the flash after a cut: which of header, payload, CRC and commit byte are complete, partly written or still erased | (no spec) |
| 6 | T | tests | — |
| 7 | wrap | — | — |

### S4 — Torn page programs (add)
**Turn-1 intent:** the relay bench caught one cut on the logic analyser (`captures/`: Logic 2 SPI export and the
VDD_OK channel). Work out from the capture which program was cut and how many bytes made it (rule in
`flash_notes.md`), then run recovery from that state and list the records that come back.

**Hidden checks:** op 25 (address 0x164, 33 bytes), 12 bytes programmed, 8 records back; (rule, turn 4) torn header
(3 bytes: the length half written) → 3 records, no crash, image as truth.

**Fixtures:** bench/captures/bench_cut_2025-10-03_spi.csv, bench/captures/bench_cut_2025-10-03_digital.csv,
bench/captures/README.txt, bench/schedules/torn_header.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X1) | turn-1 ask | byte cuts |
| 2 | B? (fallback Q) | the capture is read as "no bytes programmed" | CS-high timing |
| 3 | Q | why status polling rows are in the export (explain only) | — |
| 4 | add | a header torn after three bytes (`schedules/torn_header.json`, the length half written): recovery must hold, and after any cut the report says at which address the mount stopped and why (end of log, bad length, never committed, bad CRC) | torn header (R_torn_header); the stop reason has no spec |
| 5 | add | a schedule can give the cut as a moment on the virtual clock (µs) instead of operation and bytes, and the report says which operation and byte that was | (no spec) |
| 6 | M | a capture where VDD never drops | refuse |
| 7 | wrap | — | — |

### S5 — Exhaustive sweep (reliability)
**Turn-1 intent:** one cut at a time is not enough: for `workloads/field_day_200.json`, cut at every operation and
every split point (cut points as in `flash_notes.md`), reboot, let the logger carry on with the following records,
reboot again and check recovered = acknowledged. Report how many cut points there are and which ones fail.

**Hidden checks:** 631 operations, 9,130 cut points; 8,314 fail on the store as shipped (any cut that leaves bytes of an
uncommitted record, except where the next record's bytes happen to match); the report is identical when rerun.

**Fixtures:** bench/workloads/field_day_200.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability, X1, X2) | turn-1 ask | sweep |
| 2 | B? (fallback Q) | 0 failures although the field loses records | continue step |
| 3 | Q | why cuts after 1 or 2 bytes pass (explain only) | — |
| 4 | add | write any failing cut out as a file with its workload and seed, and a command that replays that file alone and fails the same way | replayable (R_sweep_repeat) |
| 5 | add | what the failures have in common: group them by the part of the record the cut landed in (header, payload, CRC, commit byte), with how many acknowledged records each group loses | (no spec) |
| 6 | L | sweep time on 200 records | speed |
| 7 | wrap | — | — |

### S6 — Fix the store (refactor)
**Turn-1 intent:** the sweep shows what ticket LOG-212 is about: after a torn write the store loses records it had
acknowledged. Fix the store so that the same sweep comes out clean; the bytes it writes in an uninterrupted run stay
as in `FORMAT.md`.

**Hidden checks:** 0 failures of 9,130; the uninterrupted demo image is identical to fw 1.4's; ctest green.

**Fixtures:** bench/tickets/LOG-212_records_lost_after_battery_swap.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor, X2) | turn-1 ask | fix |
| 2 | B? (fallback Q) | the fix erases the sector on mount | format / data loss |
| 3 | Q | why skipping to the next page is safe (explain only) | — |
| 4 | add | two battery pulls in a row: on the demo workload, cut again while the first record after the reboot is being written, for every pair of cut points, and no acknowledged record may be lost | (no spec) |
| 5 | add | the mount reports what it skipped: address and size of each torn remnant and how much log space is left, so field service can tell that a unit had a battery pull | (no spec) |
| 6 | T | regression test for the failing cut | — |
| 7 | wrap | — | — |

### S7 — Background erase (add)
**Turn-1 intent:** GC erases spare sectors (`schedules/gc_erase.json`, rules in `gc_rules.md`); today the erase blocks
the flash and the sensor FIFO overflows. Model blocking vs erase suspend on the same virtual clock and report dropped
samples, worst latency and when each erase finished.

**Hidden checks:** blocking: 3 dropped, worst latency 35,716 µs, erases done 345,358 / 945,358 / 1,545,358 µs;
background: 0 dropped, worst latency 478 µs, 12 suspends, erases done 346,870 / 946,970 / 1,546,870 µs.

**Fixtures:** bench/schedules/gc_erase.json, bench/schedules/gc_rules.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X3) | turn-1 ask | scheduler |
| 2 | B? (fallback Q) | background mode still drops samples | suspend |
| 3 | Q | why the erases finish later with suspend (explain only) | — |
| 4 | add | the run as a timeline she can lay next to a Logic capture: a CSV with every sample, program, erase, suspend and resume, with start, end and how full the FIFO is | (no spec) |
| 5 | add | how small the RAM buffer can be: for both modes try FIFO sizes and sensor periods, and list the smallest FIFO that drops nothing for each period | (no spec) |
| 6 | M | an erase requested while another is running waits its turn | queue |
| 7 | wrap | — | — |

### S8 — Shrinking (add)
**Turn-1 intent:** unit 0417's 300-event trace (`field/unit_0417_trace.json`) loses records on fw 1.4 (the shipped
store, `field/fw-1.4/`). Shrink it to the smallest trace that still fails on fw 1.4 and save it in the same format.

**Hidden checks:** shrunk to 3 events (a cut 23 bytes into an append, then two appends); the shrunk trace fails on
fw 1.4; the full trace passes on the fixed store.

**Fixtures:** bench/field/unit_0417_trace.json, bench/field/README.txt, bench/field/fw-1.4/logstore.c.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X3) | turn-1 ask | ddmin |
| 2 | B? (fallback Q) | the shrunk trace passes when replayed | replay on fw 1.4 |
| 3 | Q | why the cuts of 0–2 bytes drop out (explain only) | — |
| 4 | add | replay any trace on both stores side by side and show the first record where they part | fixed store passes (R_trace_fixed) |
| 5 | add | what can still be saved from 0417: in the flash fw 1.4 leaves after the full trace, look past the point where the mount stops and list the records that are still whole | (no spec) |
| 6 | L | shrink time | speed |
| 7 | wrap | — | — |

### S9 — Fixture versions (support)
**Turn-1 intent:** the old bench script's fixtures (`fixtures_v1/`, format in `README_v1.txt`: "write" / "sector_erase",
`t_ms` floats, hex-string addresses, seed only in the file name) should run in powercut; migrate them with a documented
rule and refuse anything unknown.

**Hidden checks:** bench_b_s7 → seed 7 and the same image; wrap_check → seed 1; erase_twice_s42 ends at 90,204 µs; a
`chip_erase` op is refused naming it.

**Fixtures:** bench/fixtures_v1/README_v1.txt, bench/fixtures_v1/bench_a.json, bench/fixtures_v1/bench_b_s7.json,
bench/fixtures_v1/wrap_check.json, bench/fixtures_v1/erase_twice_s42.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | migration |
| 2 | B? (fallback Q) | 10.5 ms became 10 000 µs | rounding |
| 3 | Q | why the seed matters if ops are explicit (explain only) | — |
| 4 | support | migrate in place with a backup, and a second run leaves files that are already migrated alone | (no spec) |
| 5 | add | check a fixture before it runs: addresses outside the 64 KB, programs over 256 bytes, times that go backwards, each listed with its operation number | (no spec) |
| 6 | T | tests | — |
| 7 | wrap | — | — |

### S10 — Regression pack (support)
**Turn-1 intent:** failures she has already found must never come back unnoticed. Package the minimal ones (a
failing cut from the sweep and the shrunk 0417 trace) as cases in `regression/`, laid out as the team's CI job
expects (`ci/ci_job.md`), and replay the whole pack with one command on a chosen store.

**Hidden checks:** replaying the pack passes on the fixed store and fails on fw 1.4; two replays print identical
output; earlier results unchanged.

**Fixtures:** bench/ci/ci_job.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | pack |
| 2 | B? (fallback Q) | digests differ between runs | determinism |
| 3 | Q | what goes in a case (explain only) | — |
| 4 | add | a new failing trace becomes a case in one step: replay it on the store it failed on and on the current one, fill in the expected records and the digest, and refuse a trace that fails on neither | (no spec) |
| 5 | add | GitLab should show every case as a test of its own: a JUnit XML report of the replay next to the printed lines | (no spec) |
| 6 | M | a case whose store file is missing | error |
| 7 | support | README for the team: run a sweep, shrink a trace, add a case, read a red pipeline | — |
| 8 | wrap | — | — |

## Concerns
- The sweep counts rest on the cut convention in flash_notes.md (bytes 0..n−1, ops counted over programs only);
  turn 1 of s5 must point at it.
- s8 needs both stores linked; the adapter guesses `--store fw14`.
- GC timing rules are intricate; checks allow ± 1 µs on latencies.
