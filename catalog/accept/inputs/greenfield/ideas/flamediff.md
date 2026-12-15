# flamediff — offline profiler for a robot vacuum's main MCU (Rust, ELF/DWARF symbolization, sample dumps, build diffs, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#20`; audit `audit_next50/rows_14_26.md`
#20 verdict KEEP, with the audit's minor fixes applied:
- the stack capture is defined: a Cortex-M7 running Thumb-2, built with frame pointers; the on-device sampler records
  the PC plus the return addresses from the frame-pointer chain;
- H6 is filled in: a 2 GB v2 dump under a 256 MB peak RSS, measured, not `ulimit -v`;
- the "why not" names inferno and Orbuculum;
- the test ELFs are pre-built and committed. They come from a Python ELF32/DWARF 4 writer, because no ARM
  cross-compiler is on jade, and GNU addr2line reads them the same way the truth does.)

**Domain:** dev · file → report · **Depth:** 5/5 · **Card id:** `flamediff` · **Hard milestones:** H18@s3,
H13@s5, H3@s7, H6@s9

**Persona:** Chen Yu, 25, they/them, junior performance engineer at a fictional Shenzhen robot-vacuum maker. They
joined a year ago from a computer-engineering master's. They sit between the firmware team (C on the main MCU,
which handles motors, lidar, path planning and SLAM-lite) and the test teams who complain that "1.5.0 feels slow".
They write decent Rust and know perf on Linux. They are still learning what ARM firmware puts in an ELF.

Their weak spot is that they trust the first symbol that matches. They do not yet know about the Thumb bit,
mapping symbols, or why a return address can point into the next function, and inlining surprises them (s1, s5).
Like most people coming from desktop tools, they read whole files into memory (s3, s9).

**Place shapes the product:**
- **The factory up the road.** The end-of-line station at the Dongguan plant soaks every 50th unit overnight and over
  weekends and dumps the profile over UART. Those dumps are the big ones: 10 M samples (s3) and 2 GB (s9).
- **The chip shortage.** Rev C boards got a second-source MCU that runs from its flash alias, so field-return dumps
  carry 0x0000xxxx addresses (s6). Repairs come back through the after-sales centre as ring snapshots.
- **Shenzhen local time.** The main board's phase log is in UTC+8 local time, while the MCU dump carries a UTC epoch
  (s4).

**Why not an existing tool:**
- **perf + inferno** (collapse, flamegraph, diff-folded) needs perf's own input. There is no perf on an RTOS MCU.
- **samply** and **not-perf** target Linux processes.
- **Orbuculum** gives PC histograms from SWO live on a probe, with no call stacks and no offline vendor dumps.
- **pprof -base** needs pprof profiles.

None of these reads this firmware's own VPRF ring-buffer dumps, maps 1.4.2 → 1.6.0 builds by function identity
when helpers become inlined, or handles rev C aliasing.

## Stack

**Language / toolchain:** Rust 1.100 (stable), Cargo, `cargo build --offline --release`, `cargo test --offline`. One
binary, `flamediff`.

| Crate (pinned, vendored with `cargo vendor`) | Why (one line) | From |
|---|---|---|
| gimli 0.31.1 (`default-features = false`, features `read`, `std`; no dependencies) | DWARF 4 parsing: `.debug_info` DIE trees (inline chains) and `.debug_line` | s2 |

The ELF32 header, sections, symbol table and build-id note are read by hand (a few hundred lines; part of s1).
The dump formats, folding, tables, diffs and the store are hand-written.

**System libraries:** none. **Size:** target ≈ 120 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | gimli vendored, no further dependencies |
| Run offline | PASS | files in, text out |
| Assets obtainable | PASS | all generated: five firmware ELFs (ELF32 ARM, EABI5, DWARF 4, 99–105 functions each) written by `gen/fwmodel.py`, dumps from the same model, plus 2 big dumps from `--big` |
| Testable objectively | PASS | exact integer counts; truth comes from the sampler's own frames. An independent decoder plus GNU addr2line on the shipped ELFs reproduced every truth value (folded, tops, diffs, lines, phases, ring snapshots, v2, store) |
| Size | PASS | 6.5 MB committed; the two soak dumps (about 2.3 GB) are `committed:false` |
| Growth | PASS | v1 fold → diffs + lines → soak cache → phases → inlining → field returns → v2 → removal → 2 GB stream → store |

## Assets

**Where the persona keeps it:** `elf/`, `dumps/`, `notes/`, `soak/` (s3, s9), `rma/` (s6), `store/` and `field/` (s10).
**Local set:** `assets/flamediff/` (6.5 MB committed), truth about 0.1 MB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `elf/vac_main_{1.4.2,1.5.0,1.6.0,2.0.0,2.0.1}.elf`: Thumb function symbols, `$t`/`$d` mapping symbols, FILE and OBJECT symbols, GNU build-id, DWARF 4 info/line/abbrev/str; inlined helpers from 1.6.0 | generated (CC0) | 33 KB each | s1- |
| `dumps/stall_test_1.4.2.vprf` (40,000 samples, about 1.1 % in the noreturn emergency stop), `notes/dump_format_v1.txt`, `notes/folded_and_top.txt` | generated (CC0) | 0.9 MB | s1 |
| `dumps/nav_soak_1.4.2.vprf`, `dumps/nav_soak_1.5.0.vprf` (50,000 each; the 1.5.0 heap regression), `notes/build_diff.txt` | generated (CC0) | 2.2 MB | s2 |
| `soak/factory_soak_1.5.0.vprf` (10,000,000 samples, v1), `notes/factory_soak.txt` | generated, **not committed** | 175 MB | s3 |
| `dumps/carpet_run_1.5.0.vprf` + `.phases.log` (UTC+8 local times), `notes/phases.txt` | generated (CC0) | 1.3 MB | s4 |
| `dumps/release_1.6.0.vprf` (60,000), `notes/inlining_1.6.0.txt` | generated (CC0) | 1.3 MB | s5 |
| `rma/unit_0412_revA.vprf`, `unit_0533_revC.vprf`, `unit_0610_revC.vprf` (torn last record), `unit_0702_revB.vprf` (unknown build), `notes/field_returns.txt` | generated (CC0) | 0.26 MB | s6 |
| `dumps/release_2.0.0.vprf` (v2, 60,000, phase records, one overflow of 417), `notes/dump_format_v2.txt` | generated (CC0) | 0.6 MB | s7- |
| `notes/isr_folding_decision.txt` | generated (CC0) | 1 KB | s8 |
| `soak/weekend_soak_2.0.0.vprf` (v2, 2.0 GiB, 233 M samples), `notes/weekend_soak.txt` | generated, **not committed** | 2.1 GB | s9 |
| `store/…` (the five ELFs under release engineers' names), `field/dock_{17,22,31,40}_*.vprf` (v1 and v2, four builds), `notes/symbol_store.txt` | generated (CC0) | 0.8 MB | s10 |
| `check_inputs/garbage.vprf`, `depth_overflow.vprf`, `future_v3.vprf` | generated, never staged | <1 KB | hunts |
| `truth/flamediff.json` | generator | about 0.1 MB | all checks |

## Product thinking

**Vision.** Any profile from any unit and build can be read offline: dumps from the factory, the test floor or a
repair bench. Builds compare by function even when the compiler inlines differently. The numbers are exact enough
to settle "did 1.5.0 make the planner slower" arguments.

**Who uses it and why.** Chen Yu and the perf team run it. Firmware engineers read folded stacks and per-line views.
Test leads read diffs. After-sales reads field-return summaries.

**Core domain model.**
- `Elf` (sections, symbols, build-id) and `Dwarf` (line rows, subprogram and inline trees).
- `Symbolizer`, which turns an address into an inline chain, behind a cache.
- `Dump` (v1 and v2 readers, ring snapshot, alias rule) and `Sample`.
- `Profile` (folded, self/total, per-line, per-phase) and `Diff`.
- `Store` (build-id index).

**Hard technical cores.**
- A symbolication cache with a lookup bound (s3).
- Inline chains and call-site attribution (s5).
- Two dump formats with per-task stack reuse, where v1 stays exact (s7).
- Streaming 2 GB in 256 MB (s9).

**Done at month 10.** `flamediff fold|top|lines|phases|diff` work on v1 and v2 dumps, station or ring, revs A to C,
with ELFs given by path or found in the store. Inlined frames are shown, the soak dumps run on the shared box, and
the ISR-folding option is gone.

**Prompt guards.** Turn 1 asks for Rust with crates from the vendored set only, and no network. Prompts quote what
Chen Yu sees (a test lead's complaint, a hex frame, an out-of-memory kill), never truth values.

**Planted clashes (X):**
- **X1 (s2 → s8): ISR folding.** Chen Yu asks for an option that folds every interrupt sample into `isr;[ISR]`
  because interrupt handlers clutter the diffs. In s8 the team lead removes it, because it hid a real regression:
  the 2.0.0 lidar DMA handler grew threefold.
- **X2 (s1 → s5): symbols vs debug info.** Symbol-table names are right until 1.6.0 inlines the helpers. Then
  pid_step "gets slower".
- **X3 (s1 → s3/s9): read the whole file.** This works for 1 MB dumps, then the factory sends 175 MB and 2 GB.

**Test surface (GUESSES until built):**
- `flamediff fold DUMP --elf ELF|--store DIR [--stats]`
- `flamediff top DUMP --elf ELF [--by function|line] [-n N]`
- `flamediff lines DUMP --elf ELF --function F`
- `flamediff phases DUMP --elf ELF [--log LOG]`
- `flamediff diff BASE NEW --base-elf E1 --new-elf E2`
- `cargo test --offline`

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Folded stacks from a v1 dump** (add) | the MCU's own sample dumps made readable: VPRF v1 + ELF symbols → folded stacks for the stall test | 84 stacks exact; emergency-stop stack exact (return address in the next function); no `$t`/`$d`; top 12 | `elf/vac_main_1.4.2.elf`, `dumps/stall_test_1.4.2.vprf`, `notes/dump_format_v1.txt`, `notes/folded_and_top.txt` | B Thumb bit, B ret-1, B mapping symbols | none |
| 2 | **Build diffs and hot lines** (add; X1 planted) | diff 1.4.2 vs 1.5.0 by function name; the rest of the note later | diff rows + order (heap_push first); top 10 lines; `isr;[ISR]` fold | `dumps/nav_soak_*.vprf`, `elf/vac_main_1.5.0.elf`, `notes/build_diff.txt` | B match by address, Q delta definition | gimli 0.31.1 |
| 3 | **The factory soak** (optimise, **H18**) | 10 M samples; folded + top identical; `--stats` with dwarf_lookups | folded/top exact; samples = 10,000,000; lookups ≤ 1,785 distinct addresses | `soak/factory_soak_1.5.0.vprf` (generated), `notes/factory_soak.txt` | B hours, W cache keyed wrong, O counts drift | none |
| 4 | **Cleaning phases** (add) | per-phase top 5 from the main board's local-time log | 6 phases × 5 rows exact; boot phase; diff unchanged | `dumps/carpet_run_1.5.0.*`, `notes/phases.txt` | B UTC+8 offset, B boundary | none |
| 5 | **Inlined frames** (add, **H13**) | 1.6.0: inline chains as frames in the folded stacks | 86 stacks exact; 3 per-line views; diff 1.5.0 → 1.6.0 rows; 1.4.2 unchanged | `dumps/release_1.6.0.vprf`, `elf/vac_main_1.6.0.elf`, `notes/inlining_1.6.0.txt` | C pid_step slower, B nested inline, B call line vs header line | none |
| 6 | **Field returns** (reliability) | ring snapshots from repaired units; the rev A one first | 3 snapshots exact; torn = 1; unknown build refused with id | `rma/`, `notes/field_returns.txt` | B crash, B wrap, B wrong ELF accepted | none |
| 7 | **Dump format v2 next to v1** (support, **H3**) | folded stacks from a v2 dump; v1 dumps, rev C rings included, read as before | v2 stacks, phases, lost = 417; three v1 dumps unchanged | `dumps/release_2.0.0.vprf`, `elf/vac_main_2.0.0.elf`, `notes/dump_format_v2.txt` | B reuse per task, O v1 ring broke | none |
| 8 | **ISR folding out** (remove) | remove the option; clear error | option refused; plain and v2 output unchanged | `notes/isr_folding_decision.txt` | O scripts still pass it | none |
| 9 | **The weekend soak** (optimise, **H6**) | 2 GB v2 dump in a 256 MB job | folded and top exact, both ≤ 256 MB peak RSS; samples = 233,550,000 | `soak/weekend_soak_2.0.0.vprf` (generated), `notes/weekend_soak.txt` | B OOM, B record across buffer edge, B reuse lost at boundary | none |
| 10 | **A symbol store** (refactor) | `--store`: build-id index over a folder tree | four field dumps (v1/v2, four builds) exact; unknown build refused; `--elf` still works | `store/`, `field/`, `notes/symbol_store.txt` | B match by file name, Q cache the index | none |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a reader, a report, a symbolizer change, with cargo tests).

### S1 — Folded stacks from a v1 dump (add)
**Turn-1 intent:** Chen Yu sits between the robot vacuum's firmware team and the testers who say a build "feels slow".
The main MCU samples itself, but its dumps are raw addresses and no Linux profiler reads them. They want `flamediff`,
a Rust tool (std only for now, no network), that turns a dump plus the build's ELF into something the team can look
at. First step: folded stacks for the flame graph scripts, from the 1.4.2 stall test (`dumps/stall_test_1.4.2.vprf`,
`elf/vac_main_1.4.2.elf`). The dump format is in `notes/dump_format_v1.txt`, the output in the folded stacks part of
`notes/folded_and_top.txt`; only that part for now.

**Hidden checks:** all 84 folded stacks are exact. The emergency-stop stack (`motor;motor_task;motor_check_stall;motor_emergency_stop`)
is exact: its return address is the first byte of `pwm_set_duty`, so the lookup must use the address minus 1.
No `$t` or `$d` frames appear. (rule, turn 4) The top 12 rows (self, self_pct, total) are exact.

**Fixtures:** `elf/vac_main_1.4.2.elf`, `dumps/stall_test_1.4.2.vprf`, `notes/dump_format_v1.txt`, `notes/folded_and_top.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | ELF + v1 reader + fold | exact stacks |
| 2 | B? | "everything is hex" (Thumb bit on symbols) | symbol values |
| 3 | B? | "the stall shows up under pwm_set_duty" | return address − 1 |
| 4 | add | the team lead wants numbers, not only a picture: the top table from `notes/folded_and_top.txt` for the same dump | self and total counted per sample, percentages, order |
| 5 | add | "is it the motor task or navigation?": samples and share per task for a dump, one line each (no spec) | task table, `isr` as its own line |
| 6 | Q | how the flame graph scripts want the output (explain only) | judgement |

### S2 — Build diffs and hot lines (add; X1 planted)
**Turn-1 intent:** The nav team says 1.5.0 plans paths more slowly than 1.4.2 and wants proof. There is one nav soak
dump per build from the same floor (`dumps/nav_soak_1.4.2.vprf`, `dumps/nav_soak_1.5.0.vprf`, ELFs in `elf/`). First
step: compare the two builds by function name, since the addresses moved, with the table that `notes/build_diff.txt`
describes first. The note's other two wishes can wait.

**Hidden checks:** diff rows for six functions are exact (within 0.01) and heap_push, costmap_inflate and median5
lead. (rule, turn 2) The top 10 lines are exact. (rule, turn 3) The folded-interrupt output is exact.

**Fixtures:** `dumps/nav_soak_1.4.2.vprf`, `dumps/nav_soak_1.5.0.vprf`, `elf/vac_main_1.5.0.elf`, `notes/build_diff.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | diff by name | moved addresses |
| 2 | add | the team lead sees heap_push and asks where in it: the hottest source lines of a dump from the DWARF line table, as the note says (gimli is vendored) (R_lines) | line table |
| 3 | add | the interrupt handlers make every folded file twice as long: the note's option that folds every isr sample into one `isr;[ISR]` stack (R_isr) | planted |
| 4 | B? | "costmap_inflate is missing from the diff" | function only in one build |

### S3 — The factory soak (optimise, HARD H18)
**Turn-1 intent:** The first factory soak dump arrives (`notes/factory_soak.txt`, `soak/factory_soak_1.5.0.vprf`): 10
M samples, which takes hours today. Make it fast, with identical numbers in the folded stacks and the top table, and
add a `--stats` line with samples and dwarf_lookups.

**Hard part:** symbolication of about 50 M addresses (PC plus return addresses) against DWARF. Without a cache, each
address walks the line table and the DIE tree. The cache must be keyed on the right address: the PC as-is, and the
return address minus 1 after stripping the Thumb bit. The counted lookups must stay at or below the 1,785 distinct
addresses in the dump, and the output must not change.
- Likely failure modes, as Chen Yu sees them:
  - "still running after lunch";
  - "fast now, but the emergency-stop stack moved to pwm_set_duty" (cache keyed on the raw return address);
  - "the soak's top table disagrees with the small dumps' rules".
- **Check:** the folded stacks and top table are exact, samples = 10,000,000, and dwarf_lookups is between 1 and
  1,785 (the product's own counter, asked for in turn 1).

**Hidden checks:** as in Hard part.

**Fixtures:** `soak/factory_soak_1.5.0.vprf` (generated by `gen/build_all.py --big`), `notes/factory_soak.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | cache + stats | bound |
| 2 | W? | "the stall stack moved" | cache key |
| 3 | O? | "the 1.4.2 diff changed" | regression |

### S4 — Cleaning phases (add)
**Turn-1 intent:** Per-phase top functions (`notes/phases.txt`) from the main board's phase log, which is in
Shenzhen local time with milliseconds, matched against the dump's UTC epoch and ticks.

**Hidden checks:** the per-phase tables are exact, including "boot". The diff is unchanged.

**Fixtures:** `dumps/carpet_run_1.5.0.vprf`, `dumps/carpet_run_1.5.0.phases.log`, `notes/phases.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | phases | time mapping |
| 2 | B? | "carpet_boost looks like zigzag" (UTC+8 ignored) | offset |
| 3 | Q | per-phase diffs later? (explain only) | judgement |

### S5 — Inlined frames (add, HARD H13)
**Turn-1 intent:** The 1.6.0 release dump (`dumps/release_1.6.0.vprf`) says pid_step and lidar_scan_filter got much
slower, and the firmware team says nothing changed in them, only that small helpers moved into headers as static
inline. Chen Yu suspects the tool. First step: the folded stacks show inlined functions as frames of their own,
written `name[inlined]`, following the inline chains in the debug info (`notes/inlining_1.6.0.txt`, only the folded
stacks part for now).

**Hard part:** inline chains from `DW_TAG_inlined_subroutine` (abstract origin, low/high pc, call_file/call_line,
nesting, as in vec2_norm → fast_sqrt) must be applied to the PC and to each return address minus 1. A call made
from inside an inlined helper (ring_push → memcpy_fast) must keep the helper as a frame. Per-line attribution uses
the call line of each inlined call in the caller's file, not the header line.
- Likely failure modes: "pid_step is still 3× slower in 1.6.0" (no inline expansion); "fast_sqrt appears under
  grid_astar but not under vec2_norm" (nesting flattened); "lidar_scan_filter's busiest line is math_util.h:57"
  (header line used for the caller).
- **Check:** all 86 folded stacks are exact. The per-line views of lidar_scan_filter, pid_step and vec2_norm are
  exact. The 1.5.0 → 1.6.0 diff rows for six functions are exact. The 1.4.2 output is unchanged.

**Hidden checks:** as in Hard part; the per-line views (rule, turn 4) and the diff rows (rule, turn 5) wait for their asks.

**Fixtures:** `dumps/release_1.6.0.vprf`, `elf/vac_main_1.6.0.elf`, `notes/inlining_1.6.0.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | inline chains | frames |
| 2 | C? | "pid_step got slower" claim | attribution |
| 3 | B? | "nested helpers flattened" | nesting |
| 4 | add | the firmware team asks which line of lidar_scan_filter is busy: the note's per-line view of one function, the line of the call for the outer frames (R_per_line) | call lines |
| 5 | add | the nav team wants 1.5.0 against 1.6.0: in the top table and in diffs an inlined function counts under its plain name (R_plain_name) | comparison across inlining |

### S6 — Field returns (reliability)
**Turn-1 intent:** After-sales forwards the profile buffers of four repaired units (`rma/`). They are ring snapshots,
not station dumps. First step: the rev A board, `rma/unit_0412_revA.vprf`, gives correct folded stacks like any other
dump. The other three units each have something of their own and come after that.

**Hidden checks:** (unit 0412 from turn 1; rev C rule, turn 2; torn record rule, turn 3; refusal rule, turn 4) the folded stacks of three snapshots are exact (wrapped ring; rev C alias; torn last record). The
stats report torn = 1. The unknown build is refused with exit ≠ 0 and its build id.

**Fixtures:** `rma/unit_0412_revA.vprf`, `rma/unit_0533_revC.vprf`, `rma/unit_0610_revC.vprf`, `rma/unit_0702_revB.vprf`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | ring snapshot of unit 0412 | wrap |
| 2 | support | the two rev C boards come out as raw hex: their addresses need the alias rule in `notes/field_returns.txt`, and unit 0533 must read like the rest (R_rev_c) | alias rule |
| 3 | support | unit 0610 crashes the tool: it was caught while the firmware was still writing a sample; the good samples count and `--stats` says how many records were torn (R_torn) | torn record |
| 4 | add | unit 0702 gives nonsense, it runs an engineering build nobody has: refuse a dump whose build does not match the ELF and name the build id (R_wrong_build) | build id |
| 5 | add | after-sales does not read stacks: one summary line per unit for the whole `rma/` folder, with board revision, build, time covered, samples, torn records and whether an ELF matched (no spec) | batch over the same readers |

### S7 — Dump format v2 next to v1 (support, HARD H3)
**Turn-1 intent:** Firmware 2.x writes a denser dump, VPRF v2 (`notes/dump_format_v2.txt`), and the first one is here
(`dumps/release_2.0.0.vprf`, `elf/vac_main_2.0.0.elf`). First step: its folded stacks, with the same commands as
before. v1 dumps from the field, the rev C ring snapshots included, must read exactly as they do now. What the new
phase and overflow records are good for comes later.

**Hard part:** two formats behind one reader. v2's `reuse` needs the previous stack of the same task, not of the
previous sample. Return addresses have no Thumb bit to strip but still need the minus 1. Phases come from the dump
instead of a log, and overflow adjusts ticks and counts lost samples. Every v1 variant (station, ring, rev C, torn)
must stay byte-identical.
- Likely failure modes: "2.0.0 stacks mix motor and lidar frames" (reuse taken from the previous sample of any
  task); "the 2.0.0 emergency path lands in the next function" (minus 1 dropped with the Thumb bit); "the rev C
  dump from last week is hex again".
- **Check:** the v2 folded stacks, phases and lost = 417 are exact. The v1 release, rev C ring and stall dumps are
  unchanged.

**Hidden checks:** as in Hard part; the phases (rule, turn 4) and the lost count (rule, turn 5) wait for their asks.

**Fixtures:** `dumps/release_2.0.0.vprf`, `elf/vac_main_2.0.0.elf`, `notes/dump_format_v2.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | v2 reader | format |
| 2 | B? | "stacks mix tasks" | reuse |
| 3 | O? | "rev C hex again" | v1 intact |
| 4 | add | the test lead wants the 2.0.0 phases and there is no log this time: the per-phase table takes them from the dump's own phase records (R_v2_phases) | phases without a log |
| 5 | add | "can we trust this dump?": `--stats` reports the samples lost to overflow, as the note says (R_lost), and a line per gap says when it was and in which phase (gap lines: no spec) | overflow, tick adjustment |

### S8 — ISR folding out (remove)
**Turn-1 intent:** The team lead's decision (`notes/isr_folding_decision.txt`): the `isr;[ISR]` option hid the 2.0.0
lidar DMA regression for two weeks. Remove it, and give scripts that still pass it a clear error.

**Hidden checks:** the option is refused with exit ≠ 0. Plain 1.5.0 and v2 folded output is unchanged.

**Fixtures:** `notes/isr_folding_decision.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | option out | removal |
| 2 | O? | "the nav team's script broke" (explain) | judgement |

### S9 — The weekend soak (optimise, HARD H6)
**Turn-1 intent:** A 2 GB v2 weekend soak dump (`notes/weekend_soak.txt`) must give folded stacks and the top table by
the same rules as any other dump (inlined helpers under their plain name in the table) on the shared box, where a job
gets 256 MB.

**Hard part:** the dump holds 233 M samples. Reading it whole needs 2 GB. A streaming reader has to handle records
that cross buffer boundaries, carry per-task reuse state across buffers, and aggregate without keeping samples.
- Likely failure modes: "killed by the box after 20 seconds"; "a few hundred stacks differ" (record split at a
  buffer edge decoded wrong); "the motor stacks have lidar frames after the first 64 MB" (reuse state reset per
  buffer).
- **Check:** the folded stacks and top 10 are exact, each run's peak RSS is ≤ 256 MB (harness rusage), and samples
  = 233,550,000.

**Hidden checks:** as in Hard part.

**Fixtures:** `soak/weekend_soak_2.0.0.vprf` (generated by `--big`), `notes/weekend_soak.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | streaming | memory |
| 2 | B? | "differs near 64 MB" | boundary |
| 3 | O? | "small v2 dump changed" | regression |

### S10 — A symbol store (refactor)
**Turn-1 intent:** Five builds are in the field, with more coming (`notes/symbol_store.txt`). Instead of `--elf`,
point at the store, a folder tree of ELFs with arbitrary names, and let the dump's build id pick the ELF. Unknown
builds are refused with the id.

**Hidden checks:** four field dumps (v1 and v2, four builds) are exact via the store. The unknown build is refused.
`--elf` still works.

**Fixtures:** `store/`, `field/`, `notes/symbol_store.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | store index | build id |
| 2 | Q | cache the index or scan each run (explain, decide) | judgement |
| 3 | O? | "--elf broke" | compatibility |

## Concerns

- **Generated ELFs, not compiler output.** `gen/fwmodel.py` writes ELF32 ARM with DWARF 4 directly, and the `.text`
  bytes are filler. The product never disassembles, and the frame-pointer chain is already walked on the device.
  GNU readelf parses the files cleanly, and GNU addr2line `-f -i` on every sampled address reproduced the truth.
  The DWARF covers what symbolizers use (CU ranges, subprograms, abstract inline instances, inlined_subroutine with
  call_file/call_line, line programs). It has no `.debug_aranges` or `.debug_ranges`, so a symbolizer that needs
  aranges must fall back to CU ranges, as gimli-based code does.
- **The big dumps repeat chunks.** The 10 M sample soak is 50 chunks from 5 distinct 200 k-sample chunks, and the 2 GB
  soak is 1,557 copies of 6 distinct chunks. Truth is exact by construction. Ticks continue across chunks (v1 ticks
  rewritten; v2 deltas). During carding the whole 10 M dump was re-decoded and matched the truth exactly. The first 8 MB of the 2 GB
  dump (912,672 records) decoded cleanly, and every one of its addresses symbolized.
- **The lookup count is self-reported** (H18). Output equality is the guarantee, and the bound is the signal.
- **Removal (s8):** `s2.fold_isr` accepts either the folded stacks or, from s8, a refusal of `--fold-isr` with no `[ISR]` stack (`any_of`, matched on stdout+stderr so a nonzero exit is fine).
