# shutdownboard — planned-shutdown planner for a dairy plant: CMMS work orders, LOTO isolations, crews, buffers (C# .NET 8, CsvHelper, Avalonia 11 + Headless from s4, xUnit, CLI + desktop board, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept, product renamed shutdownboard; reworked from room booking to plant shutdown planning to keep it apart from roomswap) · **Domain:** maintenance planning / industrial · **Depth:** 4/5 · **Platform:** CLI core + Avalonia desktop board (checked headless)

**Persona:** Siobhan Kerr, 41, maintenance planner at a fictional dairy-processing plant. Twice a year the plant
stops for 48 hours. She juggles ~45 work orders, eight crews (in-house day/night, E&I, contractors), and the rule that
the steam main isolation stays locked while any job on it is open. Her CMMS exports work orders but cannot sequence
them around isolations, crews and cure times, and the MS Project files she builds by hand go stale the moment a job
slips. She did a C# course and maintains the plant's small .NET label-printing tool. Uses CMMS CSV exports, Excel,
MS Project (MSPDI XML), LOTO isolation registers; Windows at work and a Linux test box.

**Why not an existing tool:** MS Project does not know isolations, crafts or cure buffers and needs re-planning by
hand; the CMMS has no scheduler. She wants her own rules, written down, applied the same way every time.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, xUnit. **Dependencies:** s1 `CsvHelper 33.0.1`, `xunit 2.9.2`,
`xunit.runner.visualstudio 2.8.2`, `Microsoft.NET.Test.Sdk 17.11.1`; s4 `Avalonia 11.2.1`, `Avalonia.Desktop 11.2.1`,
`Avalonia.Themes.Fluent 11.2.1`, `Avalonia.Headless.XUnit 11.2.1`, `Avalonia.Skia 11.2.1`. MS Project XML (MSPDI) via
built-in `System.Xml.Linq` in s10. All packages from a local NuGet feed (offline).

**Kept hand-written (the measurable core):** CSV quirks (preamble lines, lower-case isolation ids, status filter),
precedence and cycle detection, run-down release, the serial planner with crafts/shifts/crews, cooldown and cure
buffers, isolation hold periods, plan comparison, locks, knock-on (push) analysis, MSPDI writer.

**System libraries:** the Avalonia Skia backend loads `libSkiaSharp` from the NuGet native-assets package; on Linux it
needs `libfontconfig1` (present on most images; to be confirmed on jade). Headless rendering needs no X server.
**Size:** NuGet feed ≈ 120 MB (Avalonia); data 0.1 MB.

## Feasibility

**Verdict: PASS (one system-library check)**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | local NuGet feed; .NET 8 on jade |
| Run offline | PASS | local files only |
| GUI checkable | PASS (verify) | Avalonia.Headless renders to PNG and dumps the board model without a display; needs libfontconfig1 |
| Assets obtainable | PASS | generated CMMS export, isolation register, run-down, roster, buffers, notes |
| Testable objectively | PASS | every rule is written in `planning/PLANNING_RULES.md` and `buffers.csv`, including the tie-break, so each plan is unique; reference planner `gen/sbref.py` |
| Size | PASS | 0.1 MB data; NuGet cache outside the repo |

## Assets

**Where the persona keeps it:** next to the project: `cmms/` (`workorders_SD-2026-05.csv`, `isolation_register.csv`),
`production/production_rundown.csv`, `crews/crew_roster.csv`, `planning/` (`PLANNING_RULES.md`, `buffers.csv`,
`plan_options_note.txt`, `contractor_confirmation.txt`, `status_0645.txt`). **Local set:**
`assets/ranked-facility-maintenance-window-planner/` (see ASSETS.md).

**Truth:** isolation/job pairs, area hours, earliest starts (precedence; + run-down), board bars and isolation
shading, the plans for s5/s6/s8 with unresolved jobs, the A/B comparison, knock-on and conflicts, the export.
**Check-only:** `check_inputs/workorders_check.csv` (an unseen export), `workorders_cycle.csv` (a three-job loop).

## Product thinking

**Vision.** Load the CMMS export on Monday, plan the weekend with one command, see it on a board, lock what
contractors confirm, and on the night answer "what does this late job break?" in seconds.

**Who uses it and why.** Siobhan plans; the night-shift planner reads the board and the knock-on report; MS Project
users get the export.

**Core domain model.** Work orders (craft, hours, predecessors, isolations, entry flag, status) → areas with
hand-over times → crews (skills, shifts) → buffers → plan (start, finish, crew) → isolation holds → locks → status
events → export.

**Hard technical cores.** Messy export parsing; topological order and cycle naming; a serial schedule generator
with shift-fitting and a stated tie-break; buffers of two kinds; push-forward knock-on without re-planning; headless
GUI with a dump; MSPDI dates.

**Done at month 10.** All ten sessions; a README for the night-shift planner.

**Prompt guards.**
- Turn 1 of s1 says where the folders are; the rules file holds the planning order and tie-break.
- No prompt asks to fetch anything; NuGet packages come from the local feed.
- Q turns ask for an explanation only.

**Product over months:** export → precedence → run-down → board → crews (clash) → buffers (clash) → options → locks
(clash) → late job → export.

**Planted clashes (X):**
- **X1 (s3 → s5): crews are unlimited.** Earliest starts in s2-s4 assume anyone can do anything at any time. Crews
  with crafts and shifts turn the computation into a planner: jobs must fit a shift and not overlap on a crew; one job
  has no crew at all.
- **X2 (s2 → s6): a successor may start the moment its predecessor ends.** Cooldown after hand-over for entry jobs and
  cure time after coatings break "start = max(pred finish)".
- **X3 (s5 → s8): the planner owns every start time.** A contractor-confirmed lock fixes a start and crew; the planner
  must place everything else around it, and in s9 a late job pushes others but never the lock.

**Fixtures:** see Assets; generator `gen/make_assets.py` (seeded, stdlib), reference planner `gen/sbref.py`.

**Test surface (guessed in `reference_adapter.py`; the model invents the real CLI):** `shutdownboard isolations`,
`hours`, `earliest [--production]`, `order`, `plan [--buffers] [--lock WO@start@crew] [--unresolved] [--save]`,
`compare`, `impact --plan --late WO+min --now T`, `export --mspdi`; the board app with `--headless --dump/--render`.
`dotnet test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Areas and isolations** (add) | load the CMMS export and isolation register; which jobs share each lockout | pairs == truth (lower-case ids); hours per area without CANC/COMP | cmms/workorders_SD-2026-05.csv, cmms/isolation_register.csv, planning/PLANNING_RULES.md | start, B?, Q, add, T, wrap | CsvHelper 33.0.1, xunit 2.9.2 |
| 2 | **Prerequisites** (add) | an order that respects predecessors, or name the loop | earliest starts == truth; unseen export; cycle named | none new | start, B?, M, Q, T, wrap | none new |
| 3 | **Production run-down** (add) | nothing in an area before it is handed over | earliest with hand-over == truth | production/production_rundown.csv | start, B?, Q, T, wrap | none new |
| 4 | **Board window** (add) | areas down the side, time across, bars, isolation shading | dumped bars and shading == truth; PNG renders headless | none new | start, B?, L, Q, T, wrap | Avalonia 11.2.1 + Headless.XUnit |
| 5 | **Crews** (support, **X1**) | only offer a slot when a crew with the craft is free inside one shift | plan == truth; NDT job unresolved with reason | crews/crew_roster.csv | start, X, B?, M, T, wrap | none new |
| 6 | **Cooldown and cure** (add, **X2**) | block areas for cooldown and cure exactly | plan == truth; filler recommissioning no longer fits | planning/buffers.csv | start, X, B?, Q, T, wrap | none new |
| 7 | **Compare sequences** (add) | finish time vs steam-main hold for two orders | A/B numbers == truth | planning/plan_options_note.txt | start, B?, Q, M, T, wrap | none new |
| 8 | **Lock approved jobs** (add, **X3**) | the contractor confirmed the silo reline Sunday 07:00; lock it | plan == truth (floor moves to Saturday, nothing unresolved but NDT) | planning/contractor_confirmation.txt | start, X, B?, M, T, wrap | none new |
| 9 | **Late prerequisite** (reliability) | the pasteuriser drain is an hour late: knock-on, no moving locks | affected == truth; two conflicts (pushed out of shifts) | planning/status_0645.txt | start, B?, L, Q, T, wrap | none new |
| 10 | **Export** (add) | MS Project XML plus unresolved CSV and a handover note | tasks/dates == truth; unresolved unchanged; tests | none new | start, B?, Q, T, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Areas and isolations (add)
**Turn-1 intent:** wants a .NET tool `shutdownboard` for the May shutdown. First: load the CMMS export
(`cmms/workorders_SD-2026-05.csv`, two preamble lines) and the isolation register; show which jobs share each
lockout, and hours per area. Rules in `planning/PLANNING_RULES.md`.

**Deps before this session:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:** (rule) isolation/job pairs == truth with lower-case ids matched; (rule) area hours exclude CANC and
COMP rows. `dotnet test` passes.

**Fixtures:** cmms/workorders_SD-2026-05.csv, cmms/isolation_register.csv, planning/PLANNING_RULES.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parsing |
| 2 | B? (fallback Q) | steam main shows half its jobs | id case |
| 3 | B? (fallback Q) | the cancelled damper job is counted | status |
| 4 | add | hours per area | sums |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S2 — Prerequisites (add)
**Turn-1 intent:** some jobs must follow others (drain before inspect before regasket); give earliest starts that
respect all of it, from the shutdown start, or name the loop.

**Deps before this session:** none new.

**Hidden checks:** (rule) earliest starts == truth (COMP predecessor counts as done); an unseen export; (rule) the
cycle export names WO-200380, WO-200585, WO-200773.

**Fixtures:** none new; check-time `check_inputs/workorders_check.csv`, `check_inputs/workorders_cycle.csv`.

### S3 — Production run-down (add)
**Turn-1 intent:** lines run down at different times (`production/production_rundown.csv`); nothing in an area may
start before it is handed to maintenance.

**Deps before this session:** none new.

**Hidden checks:** (rule) earliest with hand-over == truth; precedence-only view unchanged.

**Fixtures:** production/production_rundown.csv.

### S4 — Board window (add)
**Turn-1 intent:** a window with areas down the side, time across, jobs as bars and isolation periods shaded; it must
also render on the Linux test box without a screen (headless) for her tests.

**Deps before this session:** Avalonia 11.2.1, Avalonia.Desktop, Avalonia.Themes.Fluent, Avalonia.Skia, Avalonia.Headless.XUnit 11.2.1.

**Hidden checks:** dumped bars == truth; (rule) isolation shading first start → last finish; a PNG renders headless.

**Fixtures:** none new.

### S5 — Crews (support, X1)
**Turn-1 intent:** eight crews with different shifts and crafts (`crews/crew_roster.csv`); only offer a slot when a
crew with the craft is free for the whole job inside one shift; plan in the order in the rules file.

**Deps before this session:** none new.

**Hidden checks:** (rule) plan == truth (job, crew, start, finish); (rule) unresolved == NDT survey (no NDT crew) and
the CIP function test (no slot left); NDT named in the reason.

**Fixtures:** crews/crew_roster.csv.

### S6 — Cooldown and cure buffers (add, X2)
**Turn-1 intent:** the pasteuriser needs 4 h cooldown and the dryer 6 h before entry; the floor coating 12 h cure and
the silo reline 16 h (`planning/buffers.csv`). Block exactly those.

**Deps before this session:** none new.

**Hidden checks:** (rule) plan == truth; unresolved == truth (filler recommissioning no longer fits); plan without
buffers unchanged.

**Fixtures:** planning/buffers.csv.

### S7 — Compare sequences (add)
**Turn-1 intent:** two plans (`planning/plan_options_note.txt`): normal order, and steam-main jobs first. Show when
each finishes and how long the steam main stays locked.

**Deps before this session:** none new.

**Hidden checks:** (rule) A: finish 2026-05-18 03:00, steam hold 1860 min; B: same finish, 1380 min; plan A unchanged.

**Fixtures:** planning/plan_options_note.txt.

### S8 — Lock approved jobs (add, X3)
**Turn-1 intent:** the lining contractor confirmed silo 3 reline (WO-104533) on Sunday 07:00 with crew C4
(`planning/contractor_confirmation.txt`); lock it and plan everything else around it.

**Deps before this session:** none new.

**Hidden checks:** (rule) plan == truth (floor grind/coat move to Saturday); unresolved only the NDT survey; plan
without the lock unchanged.

**Fixtures:** planning/contractor_confirmation.txt.

### S9 — Late prerequisite (reliability)
**Turn-1 intent:** at 06:45 the radio log (`planning/status_0645.txt`) says the pasteuriser drain is an hour late;
show which jobs, areas and crews are affected, without moving locked jobs or re-planning the weekend.

**Deps before this session:** none new.

**Hidden checks:** (rule) affected == truth (10 jobs, same crews); (rule) the dryer atomiser change and vent test are
conflicts (pushed past their crews' last shifts); approved plan unchanged.

**Fixtures:** planning/status_0645.txt.

### S10 — Export (add)
**Turn-1 intent:** export the approved plan as MS Project XML and a CSV of unresolved jobs, and write a handover note
for the night-shift planner.

**Deps before this session:** none new.

**Hidden checks:** (rule) MSPDI tasks with WO numbers, starts and finishes == truth; unresolved unchanged; tests pass.

**Fixtures:** none new.

## Concerns

- **Unique plans:** the planning order, quarter-hour grid and crew tie-break are written in `PLANNING_RULES.md`; a
  product that plans differently but validly fails s5-s10. That is intended (the rules are the persona's), and the
  writer must release the order rule at the latest in the s5 M turn.
- **libfontconfig1** for Avalonia/Skia headless on jade is not verified (same as spanwise).
- **Persona** is technical (planner who writes C#); the plant, crews and contractors are fictional.
