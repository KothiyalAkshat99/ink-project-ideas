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
| 1 | **Areas and isolations** (add) | a planner that follows her own rules; first load the CMMS export and the isolation register: which jobs share each lockout | pairs == truth (lower-case ids); hours per area without CANC/COMP | cmms/workorders_SD-2026-05.csv, cmms/isolation_register.csv, planning/PLANNING_RULES.md | start, B?, Q, add, T, wrap | CsvHelper 33.0.1, xunit 2.9.2 |
| 2 | **Prerequisites** (add) | earliest start and finish of every job, waiting for its predecessors | earliest starts == truth; unseen export; cycle named | none new | start, B?, add, add, T, wrap | none new |
| 3 | **Production run-down** (add) | nothing in an area before it is handed to maintenance | earliest with hand-over == truth | production/production_rundown.csv | start, B?, add, add, Q, T, wrap | none new |
| 4 | **Board window** (add) | a board: areas down the side, time across, jobs as bars; also draws headless | dumped bars and shading == truth; PNG renders headless | none new | start, B?, add, add, add, T, wrap | Avalonia 11.2.1 + Headless.XUnit |
| 5 | **Crews** (support, **X1**) | a plan that gives each job a crew and a start, by the crew rule and planning order of the rules file | plan == truth; NDT job unresolved with reason | crews/crew_roster.csv | start, X, B?, add, add, add, T, wrap | none new |
| 6 | **Cooldown and cure** (add, **X2**) | the plan keeps the cooldown and cure hours of buffers.csv free | plan == truth; filler recommissioning no longer fits | planning/buffers.csv | start, X, B?, add, add, Q, T, wrap | none new |
| 7 | **Compare sequences** (add) | two planning orders side by side: finish, steam-main hold, jobs without a slot | A/B numbers == truth | planning/plan_options_note.txt | start, B?, add, add, M, T, wrap | none new |
| 8 | **Lock approved jobs** (add, **X3**) | lock one job to a start and crew; plan the rest around it | plan == truth (floor moves to Saturday, nothing unresolved but NDT) | planning/contractor_confirmation.txt | start, X, B?, add, add, add, T, wrap | none new |
| 9 | **Late prerequisite** (reliability) | a late job: which jobs, areas and crews move, and to when, without re-planning | affected == truth; two conflicts (pushed out of shifts) | planning/status_0645.txt | start, B?, add, add, add, T, wrap | none new |
| 10 | **Export** (add) | the approved plan as MS Project XML, one task per planned job | tasks/dates == truth; unresolved unchanged; tests | none new | start, B?, add, add, add, T, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Areas and isolations (add)
**Turn-1 intent:** Siobhan plans the dairy plant's 48-hour shutdown by hand in MS Project, and the plan goes stale the
moment a job slips. The steam main has to stay locked as long as any job on it is open, and the CMMS knows nothing
about that. She wants a .NET tool, `shutdownboard`, that plans by her own rules, starting with the May shutdown.
First: load the CMMS export (`cmms/workorders_SD-2026-05.csv`) and the isolation register
(`cmms/isolation_register.csv`) and show which jobs share each lockout. Which work orders count is the first rule in
`planning/PLANNING_RULES.md`; the rest of that file is about scheduling and can wait.

**Deps before this session:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:** isolation/job pairs == truth with lower-case ids matched; (rule, turn 4) area hours exclude CANC and
COMP rows. `dotnet test` passes.

**Fixtures:** cmms/workorders_SD-2026-05.csv, cmms/isolation_register.csv, planning/PLANNING_RULES.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parsing |
| 2 | B? (fallback Q) | steam main shows half its jobs | id case |
| 3 | B? (fallback Q) | the cancelled damper job is listed under the dryer lockout | status |
| 4 | add | hours per area: how many jobs and how many estimated hours each area has, to see where the weekend is tight | sums |
| 5 | add | the utilities supervisor and the shift electrician each want their own list: their isolations with lock box and the jobs on each, from the register (no spec) | list per isolating authority |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S2 — Prerequisites (add)
**Turn-1 intent:** The export lists each job's predecessors, but nothing puts them in order: the pasteuriser is
drained, then opened, then regasketed. First step: the earliest start and finish of every planned job when it waits
for all its predecessors, counted from the start of the shutdown, as `planning/PLANNING_RULES.md` says for
predecessors. Hand-over times and crews in that file come later.

**Deps before this session:** none new.

**Hidden checks:** (rule) earliest starts == truth (COMP predecessor counts as done); an unseen export; (rule, turn 3) the
cycle export names WO-200380, WO-200585, WO-200773.

**Fixtures:** none new; check-time `check_inputs/workorders_check.csv`, `check_inputs/workorders_cycle.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | precedence |
| 2 | B? (fallback Q) | the silo reline waits for the epoxy order that was completed weeks ago | COMP predecessor |
| 3 | add | the planned orders are typed by hand and two jobs can end up waiting for each other: a check of an export before planning that names the jobs of every loop and lists predecessors that are missing from the export or cancelled (R_cycle) | cycle naming, dangling references |
| 4 | add | the morning meeting asks which jobs decide the finish: the longest chain from the start to the last finish, and for every other job how many hours it can slip before it delays the end (no spec) | backward pass, slack |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S3 — Production run-down (add)
**Turn-1 intent:** Production does not stop everywhere at once: the dryer runs hours longer than filling line 2
(`production/production_rundown.csv`). The earliest starts have to know that nothing in an area begins before it is
handed to maintenance. She still needs the view without the run-down next to it.

**Deps before this session:** none new.

**Hidden checks:** (rule) earliest with hand-over == truth; precedence-only view unchanged.

**Fixtures:** production/production_rundown.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | two lower bounds |
| 2 | B? (fallback Q) | the dryer jobs start when the CIP is done, not at the hand-over | which column |
| 3 | add | she has to tell each supervisor what the run-down costs: per job whether the hand-over or a predecessor sets its start and how many hours later it is than without the run-down, with a total per area (no spec) | cause of each start |
| 4 | add | production likes to ask for a few more hours: try another hand-over time for one area without touching the file, and see which jobs move, in other areas too, and whether the last finish moves (no spec) | what-if run, propagation across areas |
| 5 | Q | is it worth asking for the dryer earlier, or does another area decide the end (explain only) | judgement |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S4 — Board window (add)
**Turn-1 intent:** Lists do not show her where the weekend clashes; she wants to see it. First step: a board window
with the areas down the side, time across and every job as a bar at its earliest start after hand-over. It also has to
draw without a screen (headless, to a PNG), because her tests run on a Linux box.

**Deps before this session:** Avalonia 11.2.1, Avalonia.Desktop, Avalonia.Themes.Fluent, Avalonia.Skia, Avalonia.Headless.XUnit 11.2.1.

**Hidden checks:** dumped bars == truth; (rule, turn 3) isolation shading first start → last finish; a PNG renders headless.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | layout, headless render |
| 2 | B? (fallback Q) | overlapping jobs in the pasteuriser area hide each other | lanes in a row |
| 3 | add | the utilities supervisor only cares when something is locked: shade on the board how long each isolation point is locked, by the last rule in PLANNING_RULES.md (R_shade) | intervals over jobs |
| 4 | add | she clicks on a job: its details at the side, and what it waits for and what waits for it, directly and further on, stands out on the board (no spec) | selection, graph walk both ways |
| 5 | add | the night planner only needs his night: zoom and scroll along the time, show only chosen crafts or one isolation, and save exactly that view as a PNG for the wall (no spec) | view state, same drawing on screen and in the file |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S5 — Crews (support, X1)
**Turn-1 intent:** Earliest starts assume anyone can do any job at any hour. She has eight crews with their own crafts
and shifts (`crews/crew_roster.csv`). First step: a real plan that gives each job a crew and a start, by the crew rule
and the planning order in `planning/PLANNING_RULES.md`. The jobs that find no crew or no slot she will look at after
that.

**Deps before this session:** none new.

**Hidden checks:** plan == truth (job, crew, start, finish; not gated, turn 1 names the crew rule and
the planning order); (rule, turn 3) unresolved == NDT survey (no NDT crew) and
the CIP function test (no slot left); NDT named in the reason.

**Fixtures:** crews/crew_roster.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | **clash X1**: crafts, shifts, no overlap per crew |
| 2 | B? (fallback Q) | a job starts at 17:00 and runs past the crew's shift end | fits one shift |
| 3 | add | two jobs are missing from the plan: a list of every job without a slot with its reason, no crew with the craft, no slot before the end, or waiting for such a job (R_unres) | unresolved jobs and what hangs on them |
| 4 | add | each crew leader wants his own sheet: per crew and shift the jobs in order with area, isolations and lock boxes, the gaps between them, and planned against available hours (no spec) | plan seen per crew |
| 5 | add | the board still shows the old earliest starts: let it show this plan, with the crew on each bar and a second view with crews down the side (no spec) | board reads the plan, two groupings |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S6 — Cooldown and cure buffers (add, X2)
**Turn-1 intent:** The HSE permit note and the coating suppliers add waiting time the plan ignores: nobody enters the
dryer chamber straight after hand-over, and nobody walks on a fresh floor (`planning/buffers.csv`). First step: a plan
that keeps those hours free, exactly the ones listed and no others, together with the jobs that no longer find a slot.
The plan without buffers stays available.

**Deps before this session:** none new.

**Hidden checks:** (rule) plan == truth; unresolved == truth (filler recommissioning no longer fits); plan without
buffers unchanged.

**Fixtures:** planning/buffers.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | **clash X2**: a successor no longer starts when its predecessor ends |
| 2 | B? (fallback Q) | a dryer job that needs no entry waits six hours too | entry flag |
| 3 | add | HSE wants the entry permits before the weekend: a permit list of all entry jobs with area, crew, hand-over, the first moment entry is allowed, the planned start and the isolations that must be on, in time order, and a warning where two entries overlap in one area (no spec) | plan, buffers and isolations joined |
| 4 | add | she has to defend the buffers to production: for each line of the file which jobs it moves, by how many hours, and which jobs it pushes out of the weekend, found by planning with and without that line (no spec) | plans compared per buffer |
| 5 | Q | would a coating that cures in six hours save the filler (explain, then decide) | judgement |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S7 — Compare sequences (add)
**Turn-1 intent:** Production wants steam back early, engineering wants everything finished early, and she has to show
both what it costs (`planning/plan_options_note.txt`). First step: plan the weekend in both orders of the note and put
them side by side, when each finishes, how long the steam main stays locked and how many jobs find no slot.

**Deps before this session:** none new.

**Hidden checks:** (rule) A: finish 2026-05-18 03:00, steam hold 1860 min; B: same finish, 1380 min; plan A unchanged.

**Fixtures:** planning/plan_options_note.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | two orders, one planner |
| 2 | B? (fallback Q) | the steam hold counts only the hours worked, not from first to last | interval |
| 3 | add | the totals are not enough for the engineers: which jobs start at another time or go to another crew in plan B, how far they move, and what each crew gains or loses in waiting time (no spec) | job-level difference of two plans |
| 4 | add | the electricians ask the same for their feeders: try every isolation point of the register in first place, not just steam, and show for each the finish, how long it stays locked and what that does to the steam main (no spec) | planning order as a parameter, sweep |
| 5 | M | Monday's meeting looks at pictures: the two plans above each other on the board with the moved jobs marked, also as a PNG (no spec) | two plans in one view |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S8 — Lock approved jobs (add, X3)
**Turn-1 intent:** The lining contractor has confirmed the silo 3 reline (WO-104533) for Sunday 17 May 07:00 with crew
C4 (`planning/contractor_confirmation.txt`), and the planner would still move it. First step: she can lock a job to a
start and a crew, and the rest of the weekend is planned around it, the list of jobs without a slot too. Without a
lock the plan is the same as before.

**Deps before this session:** none new.

**Hidden checks:** (rule) plan == truth (floor grind/coat move to Saturday); unresolved only the NDT survey; plan
without the lock unchanged.

**Fixtures:** planning/contractor_confirmation.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | **clash X3**: the planner no longer owns every start |
| 2 | B? (fallback Q) | another coating job sits on crew C4 during the locked hours | locked crew time |
| 3 | add | more contractors will confirm: locks are kept with the plan, with who confirmed and when, several at once, can be listed and released, and show on the board (no spec) | saved state, several locks |
| 4 | add | she typed a wrong hour and got a plan that cannot work: a lock that breaks a rule is refused with the rule and the job it collides with, such as a predecessor not finished, outside the crew's shift, before hand-over or on top of another lock (no spec) | every rule checked for a fixed start |
| 5 | add | a contractor asks what else she could offer: for one job every start and crew that would work around the existing locks, and what each choice does to the finish and the jobs without a slot (no spec) | search over starts |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S9 — Late prerequisite (reliability)
**Turn-1 intent:** It is Saturday 06:45 and the radio log (`planning/status_0645.txt`) says the pasteuriser drain runs
an hour late. She does not want a new plan for the weekend. First step: for a late job and the time now, show which
jobs, areas and crews move and to when. Every job keeps its crew and moves only as far as it must; what has started or
is locked stays where it is.

**Deps before this session:** none new.

**Hidden checks:** (rule) affected == truth (10 jobs, same crews); (rule, turn 3) the dryer atomiser change and vent test are
conflicts (pushed past their crews' last shifts); approved plan unchanged.

**Fixtures:** planning/status_0645.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | push-forward |
| 2 | B? (fallback Q) | a job that already had two hours to spare is shown as moved | slack absorbs the delay |
| 3 | add | some jobs no longer fit at all: list those pushed past their crew's last shift as conflicts, with what they wait for and how many minutes are missing (R_conflict) | conflicts named, no quiet crew change |
| 4 | add | a conflict needs an answer at seven in the morning: for each one what could save it, another crew with the craft and a gap, or overtime on the same crew and how much, without moving anything else (no spec) | search in the remaining gaps |
| 5 | add | reports come in all weekend: keep a log of late, early and finished jobs with their times, and work out the state of the plan from all of them, so the night planner sees at any time what is late and by how much (no spec) | several events, plan against actual |
| 6 | T | tests | tests |
| 7 | wrap | README | — |

### S10 — Export (add)
**Turn-1 intent:** Everyone else at the plant reads MS Project, and she is done with retyping plans into it. First
step: export the approved plan as an MS Project XML file that opens with one task per planned job, the WO number in
the name, and the planned start and finish.

**Deps before this session:** none new.

**Hidden checks:** (rule) MSPDI tasks with WO numbers, starts and finishes == truth; unresolved unchanged; tests pass.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | MSPDI dates |
| 2 | B? (fallback Q) | MS Project moves the night jobs to eight in the morning | calendar, constraints |
| 3 | add | the bars open but hang loose: the file also carries the predecessors as links and the crews as resources with their assignments, and the dates stay as planned (no spec) | links and resources in the same file |
| 4 | add | people will change dates in MS Project and send the file back: read an MS Project XML and list what differs from the approved plan, dates moved, jobs missing or new, and which changes break one of her rules (no spec) | read back, rules on foreign dates |
| 5 | add | the night planner takes over at 18:00: a handover note made from the plan for a given time, with jobs running and due per crew, isolations locked and their boxes, locks, and the jobs without a slot with their reasons, those also as CSV (no spec) | state of the plan at one moment |
| 6 | T | tests | tests |
| 7 | wrap | README for the night planner | — |

## Concerns

- **Unique plans:** the planning order, quarter-hour grid and crew tie-break are written in `PLANNING_RULES.md`; a
  product that plans differently but validly fails s5-s10. That is intended (the rules are the persona's), and the
  s5 turn 1 therefore names the planning order.
- **libfontconfig1** for Avalonia/Skia headless on jade is not verified (same as spanwise).
- **Persona** is technical (planner who writes C#); the plant, crews and contractors are fictional.
