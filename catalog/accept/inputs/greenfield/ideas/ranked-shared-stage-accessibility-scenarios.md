# sightcheck — sightlines and step-free routes for temporary event seating (C# / .NET 8, xUnit; SkiaSharp s3, QuikGraph s6; offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of
`ranked-shared-stage-accessibility-scenarios`; the file id is kept, the product is `sightcheck`) · **Domain:** live
events / temporary structures / access · **Depth:** 3/5 · **Platform:** CLI (CSV/JSON/text outputs, PNG renders)

**Persona:** Femi Adeyemi, 41, technical production manager at a touring festival production company (invented) that
puts temporary staging, riser seating and wheelchair platforms into sports halls and marquees. Licensing officers now
ask for evidence that wheelchair positions get a real view of the stage and a usable route during the get-in. The CAD
drawings don't answer "can the person in bay W2 see the stage lip over standing row 3?". He writes C# because the
company's kit-inventory tool is .NET. Works with venue CAD (exported to a JSON he defines, in millimetres), deck and
riser specs, get-in timing sheets in CSV, and the usual stadium sightline method (C-values).

**Why not an existing tool:** CAD packages draw sections but do not compute C-values per row against people standing
in front, nor check that a route stays step-free while a truss lift sits in the side door from 13:00 to 16:30.
Seating-bowl design software is built for stadiums, not a 2-day get-in in a sports hall.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, xUnit, `dotnet test`. Packages restored offline from a local NuGet
folder (`nuget.config` pointing at `./packages-offline`).

**Kept hand-written (the measurable core):** the layout reader (mm → m), C-value and obstruction clearance, corridor
widths with furniture, time windows, turn words, tolerance analysis, scenario save/load, statement text. QuikGraph
supplies only the shortest-path search from s6.

**System libraries:** none (SkiaSharp.NativeAssets.Linux.NoDependencies bundles its native library; no fontconfig).

**Vendoring:** the tester copies the session's .nupkg files into `packages-offline/` before s1, s3 and s6.

**Growth set:** s1 xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1; s3 SkiaSharp
2.88.9 + SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9; s6 QuikGraph 2.5.0. System.Text.Json is in the box.

**Size:** NuGet folder ≈ 40 MB s1–s2, ≈ 60 MB from s3; build output ≈ 30 MB. Femi's `venue/` folder: 30 KB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | all packages are plain .nupkg files; .NET 8 SDK on jade |
| Run offline | PASS | local files only; PNG via SkiaSharp's bundled native library |
| Assets obtainable | PASS | `gen/stagegen.py` (stdlib, no randomness) writes the layouts and computes the truth |
| Testable objectively | PASS | C-values closed form; routes by Dijkstra on the stated rules; windows and tolerances exact |
| Size | PASS | 0.05 MB committed |
| Growth | PASS | X1 (a route is fixed), X2 (the layout is the furniture plan), X3 (a measured width is a number) land on real asks |

## Assets

**Where the persona keeps it:** `venue/` next to the project (gitignored): `hall_a_rev01.json` (first CAD export:
stage, three riser rows, two doors), `hall_a_rev02.json` (full access layout), `hall_a_rev03_survey.json` (after the
site visit, with width tolerances), `sightline_notes.md` (his method and a hand calc of R2), `getin_timing.csv`,
`foh_options.json`, `fire_door_test.txt` (duty manager's email), `scenarios.txt`, `access_statement_format.txt`,
`README_femi.txt` (units, axes, rules).

**Local set:** `assets/ranked-shared-stage-accessibility-scenarios/` (this repo): 31 files, 0.05 MB.

**Truth:** summary of rev 01; routes; C-values (hall and hidden marquee); timed routes (two timing sheets); FOH
widths, bay views and routes; spoken steps for W1 and W2; routes with D1 closed; tolerance status; scenario outputs.

**Gaps:** corridor graph, not free-space planning; one focal point per seat; no crowd or evacuation model.

## Product thinking

**Vision.** Femi loads a venue export, sees every row's and bay's C-value for each stage height, checks that each
wheelchair bay has a step-free route at every hour of the get-in and with any door shut, compares furniture options,
keeps named scenarios that rebuild exactly, and sends the licensing officer a plain-text statement and a plan PNG.

**Who uses it and why.**
- Femi, when a venue drawing or the get-in plan changes.
- Stewards, who read out the route from the statement.
- The licensing officer, who receives the statement as evidence (not a certificate).

**Core domain model.**
- `Layout` (stage + height options, standing rows, riser rows, bays, doors, nodes, corridors; mm in, m out).
- `Position` (eye point, who is in front, standing or seated), `Sightline` (C, obstruction clearance, band).
- `Corridor` (width, tolerance, ramp rise/length, furniture overlap), `Window` (element, [from, until)).
- `Route` (door, nodes, length, narrowest point, steps with turns), `Scenario` (layout + stage + desk + timing).

**Hard technical cores.**
- C-value against the right person in front (standing for bays), front rows n/a, obstruction in a bay's strip.
- Graph search with time-dependent closures and a door chosen by the search, not by habit.
- Furniture footprints taking width off corridors; ramp gradients.
- Tolerance analysis that reports "depends on C11" instead of a guess.
- Deterministic rebuilds of scenarios and PNGs.

**Done at month 10.** `sightcheck` reads venue exports, computes C-values and obstruction clearances, finds step-free
routes over time and with closures, compares furniture options, writes read-out routes, handles tolerances, keeps
scenarios and writes the access statement with a plan PNG; README for the next production.

**Prompt guards.**
- Turn 1 says the files are in `venue/` next to the project, in millimetres, and that the packages are in
  `packages-offline/` (no internet).
- Rules (eye heights, bands, widths, windows, turns) are in `venue/README_femi.txt` and `sightline_notes.md`; prompts
  point there.
- Q turns ask for an explanation only, no changes. No claim of regulatory compliance.
- Renders are PNG files; no viewer, no web.

**Product over months:** venue model → routes → sightlines → get-in timing (clash) → FOH options (clash) → read-out
route → closures → tolerances (clash) → scenarios → statement.

**Planted clashes (X):**
- **X1 (s2 → s4): a bay has one route.** s2 stores the route per bay. During the get-in D2 is blocked until 16:30 and
  the north aisle 15:00–15:45: the route becomes a function of time, the door changes, and at some times there may be
  none.
- **X2 (s2 → s5): the layout's widths are the corridors' widths.** A FOH desk in the cross aisle takes 1.2 m off a
  1.8 m strip and the cross aisle drops out; option B leaves all widths alone but sits in W1's sightline. Furniture
  becomes part of both the route and the sightline model.
- **X3 (s2 → s8): a measured width is a number.** The survey gives C11 as 1250 ± 100 mm. The route to W2 is fine at
  1350 and gone at 1150: answers gain a status and the corridor they depend on.

**Fixtures:** `gen/stagegen.py` writes the folder and the truth.

**Test surface:**
- `sightcheck summary LAYOUT [--json]`.
- `sightcheck cvalues LAYOUT --stage 1.0,1.2 [--position ID] [--foh F --option X] [--json]`.
- `sightcheck routes LAYOUT [--timing CSV --at HH:MM] [--closed D1] [--foh F --option X] [--tolerance] [--json]`.
- `sightcheck widths LAYOUT [--foh F --option X] [--json]`; `sightcheck route LAYOUT --from D1 --to W1 --steps [--json]`.
- `sightcheck scenario save NAME ...`, `sightcheck scenario build NAME [--cvalues|--routes --at T|--render] --out DIR`.
- `sightcheck statement ... --out DIR` (text + PNG).
- `dotnet test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Venue model** (support) | load the sports hall export and print the dimensions back so he knows it read right | stage 12 × 6 m, rows 0.85 m treads at 0.9/1.2/1.5 m, doors 1.8 and 2.4 m (mm → m) | venue/hall_a_rev01.json, venue/README_femi.txt | start, Q, B?, M, T, wrap | xunit, test SDK |
| 2 | **Seating and paths** (add) | bays and corridors: each bay's step-free route to a door with the narrowest point | both bays from D2 (17.0 m, 24.0 m); D3 (1:10 ramp) never offered | venue/hall_a_rev02.json | start, B?, Q, M, T, wrap | none new |
| 3 | **Sightlines** (add) | C-value per row and bay for a 1.0 m and a 1.2 m stage; R2 done by hand | all within 2 mm; R1 and W2 fail, W1 93 → 161; R2 = 166; hidden marquee | venue/sightline_notes.md | start, B?, Q, M, T, wrap | SkiaSharp + NativeAssets.Linux.NoDependencies |
| 4 | **Get-in timing** (add, **X1**) | routes must follow the get-in timing sheet | D1 routes until 16:30, D2 at 16:30; W2 via the south at 15:15; hidden NONE | venue/getin_timing.csv | start, X, B?, Q, M, wrap | none new |
| 5 | **FOH desk options** (add, **X2**) | two FOH desk places: effect on corridor widths and the bays' views | A: cross aisle 0.6 m, W2 from D1; B: W1 clearance 6 / 62 mm | venue/foh_options.json | start, X, B?, Q, M, wrap | none new |
| 6 | **Spoken route** (add) | route from the main entrance to W1 as landmark steps a steward can read out | W1: left, right, straight, right; W2: right, left, left | (rev 02) | start, B?, Q, M, T, wrap | QuikGraph |
| 7 | **Blocked entry** (add) | main entrance closed for the fire-door test: alternate route or say there isn't one | 18:10 both from D2; at 15:10 NONE for both | venue/fire_door_test.txt | start, B?, Q, M, T, wrap | none new |
| 8 | **Uncertain measurements** (support, **X3**) | a width is a guess (±10 cm): if it changes the answer, say so | W2 depends on C11; W1 ok (C6 cannot change it) | venue/hall_a_rev03_survey.json | start, X, B?, support, Q, wrap | none new |
| 9 | **Scenarios** (refactor) | save proposed and approved so both rebuild exactly, renders included | proposed/approved C-values and routes exact; PNG same bytes twice | venue/scenarios.txt | start, B?, Q, M, T, wrap | none new |
| 10 | **Access statement** (support) | the access statement for the licensing officer as text + plan PNG, identical on rerun | W1 161 good, W2 −367 fail, bar counter, 16:30; same bytes; no "compliant" | venue/access_statement_format.txt | start, add, B?, Q, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Venue model (support)
**Turn-1 intent:** wants a C# CLI `sightcheck` for the sightline and access evidence licensing officers keep asking
for. Start by loading `venue/hall_a_rev01.json` (his CAD export: stage, three riser rows, two doors) and printing
the dimensions back in metres so he can see it read right. Conventions in `venue/README_femi.txt`. xUnit packages are
in `packages-offline/`, no internet.

**Deps before this session:** .NET 8 SDK; xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:**
- Stage 12.0 × 6.0 m at 1.0 m; R1–R3 12.0 m long, tread 0.85, floors 0.9/1.2/1.5 m; D1 1.8 × 2.1, D2 2.4 × 3.0
  (unmissable: millimetres converted).
- `dotnet test` passes.

**Stretch:** `--json`; refuse a file whose `units` is not mm or m; warn on rows that overlap.

**Fixtures:** venue/hall_a_rev01.json, venue/README_femi.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | reader + model |
| 2 | Q | why the export is in millimetres and what to keep internally (explain only) | units |
| 3 | B? (fallback M) | door heights printed as 2100 m | unit handling |
| 4 | M | rows printed front to back with their floor heights | output |
| 5 | add | venue drawings arrive with mistakes: a check of the export that names rows overlapping each other or the stage, a row floor lower than the one in front, doors without a size, and units that are neither mm nor m | layout check (no spec) |
| 6 | T | a test with a hand-written two-row layout | fixtures |
| 7 | wrap | README | — |

### S2 — Seating and paths (add)
**Turn-1 intent:** the full export (`venue/hall_a_rev02.json`) has the two wheelchair bays, the corridor graph and a
third door. For each bay, find a step-free route to a door (rules in the README: 1200 mm clear, ramps 1:12 or
shallower) and show the narrowest corridor on it.

**Deps before this session:** none new.

**Hidden checks:**
- W1 from D2 via N4, N5 and the ramp (17.0 m, narrowest 1.2 m); W2 from D2 via the cross aisle (24.0 m, 1.25 m)
  (unmissable).
- D3 never appears (its external ramp is 1:10 although it is the nearest door to W2).

**Stretch:** all usable doors per bay with lengths; ramp gradients listed.

**Fixtures:** venue/hall_a_rev02.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | graph + rules |
| 2 | B? (fallback Q) | the fire exit is offered for W2 | gradient rule |
| 3 | Q | why use the corridor length field for the ramp, not the node distance (explain only) | data |
| 4 | M | route printed as landmarks, not node ids | output |
| 5 | add | the venue will ask why not the other doors: per bay, every door with its best step-free route and length, and for a door that cannot be used the corridor or ramp that rules it out, with its width or gradient | all doors with reasons (no spec) |
| 6 | T | test: a corridor of exactly 1200 mm is usable | boundary |
| 7 | wrap | README | — |

### S3 — Sightlines (add)
**Turn-1 intent:** the C-value for every riser row and bay to the stage lip, for a 1.0 m and a 1.2 m stage; his method
and a hand calc for R2 are in `venue/sightline_notes.md`.

**Deps before this session:** SkiaSharp 2.88.9, SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9.

**Hidden checks:**
- All C-values within 2 mm with bands (unmissable): R1 fails (−149/−31, standing row in front), R2–R6 good, W1 93
  (acceptable) → 161 (good), W2 fails (−435/−367).
- R2 at 1.0 m = 166 as by hand.
- A hidden marquee layout (no standing floor, rear platform bay) is right too.

**Stretch:** the stage height at which W1 becomes good; section PNGs.

**Fixtures:** venue/sightline_notes.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | C-value |
| 2 | B? (fallback M) | bays computed against seated people in front | gig rule |
| 3 | Q | why R1 fails whatever the stage height (explain only) | domain |
| 4 | add | a section drawing as PNG per position (SkiaSharp is in `packages-offline/`): stage lip, the person in front, the eye and the sightline over them, with C and its band written on it; officers believe a picture | section PNG (no spec) |
| 5 | add | the producer wants the stage as low as possible: for each position the lowest stage height that reaches each band, or a word that no height does | inverse of the C-value, R1 and W2 (no spec) |
| 6 | T | test against the hand calc | regression |
| 7 | wrap | README | — |

### S4 — Get-in timing (add, X1)
**Turn-1 intent:** during the get-in the side door is blocked by the truss lift until 16:30 and other bits are blocked
for a while (`venue/getin_timing.csv`). Routes must follow the timing sheet: give each bay's route at a given time.

**Deps before this session:** none new.

**Hidden checks:**
- At 14:15 and 16:00 both from D1; at 15:15 W2 goes the long way round the south (48.0 m); at 16:30 both from D2
  (window end exclusive) (unmissable).
- A hidden day-2 sheet with a time when W2 has no route: NONE, not a guess.

**Stretch:** the times of day at which a bay's route changes; a timeline per bay.

**Fixtures:** venue/getin_timing.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | time-dependent routes |
| 2 | X | the stored route per bay from s2 is now a function of time | clash |
| 3 | B? (fallback Q) | at 16:30 D2 still counted as blocked | window end |
| 4 | Q | what a steward should do at 15:15 (explain only) | domain |
| 5 | M | route changes listed for the whole day | output |
| 6 | wrap | README | — |

### S5 — FOH desk options (add, X2)
**Turn-1 intent:** two ways to place the FOH desk (`venue/foh_options.json`). Show the effect of each on corridor
widths and on the bays' views.

**Deps before this session:** none new.

**Hidden checks:**
- Option A takes C8 and C9 to 0.6 m; nothing else changes; W2's route moves to D1 (unmissable).
- Option B changes no width but sits in W1's sightline: clearance 6 mm at 1.0 m, 62 mm at 1.2 m.

**Stretch:** a side-by-side comparison; the desk position range that keeps both bays good.

**Fixtures:** venue/foh_options.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | furniture |
| 2 | X | widths and sightlines were layout-only; furniture now changes both | clash |
| 3 | B? (fallback Q) | the desk is subtracted from every corridor it is near, not only those it overlaps | geometry |
| 4 | Q | which option he should take and why (explain only) | judgement |
| 5 | M | differences only, not the full tables | output |
| 6 | add | neither place is good: along the hall's centre line, where can the desk stand so that no corridor drops below 1200 mm and neither bay's view gets worse, as ranges he can give the sound engineer | search over desk positions (no spec) |
| 7 | wrap | README | — |

### S6 — Spoken route (add)
**Turn-1 intent:** write the route from the main entrance to bay W1 as ordered landmark steps a steward could read
out (left/right/straight as in the README); QuikGraph is now in `packages-offline/` for the graph.

**Deps before this session:** QuikGraph 2.5.0.

**Hidden checks:**
- D1 → W1: start, left at the bar counter, right at the merchandise table, straight at the side door, right at the
  cross aisle, arrive (unmissable).
- D1 → W2: right, left, left.

**Stretch:** distances between steps; the ramp named as a ramp.

**Fixtures:** (rev 02).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | turns |
| 2 | B? (fallback M) | left and right swapped (y axis taken as pointing down) | axes |
| 3 | Q | why QuikGraph now and not before (explain only) | design |
| 4 | add | stewards also have to bring people out again: the way back from a bay to the door, with left and right as seen walking that way, whole metres per step and the ramp called a ramp, in both directions | return route (no spec) |
| 5 | T | test with a U-turn | edge case |
| 6 | wrap | README | — |

### S7 — Blocked entry (add)
**Turn-1 intent:** the venue will shut the main entrance for the fire-door test (`venue/fire_door_test.txt`). Give
each bay's alternate route, or say there isn't one.

**Deps before this session:** none new.

**Hidden checks:**
- At 18:10 with D1 closed both bays from D2 (unmissable).
- If the test moves to 15:10 (D2 still blocked by the truss lift) both bays NONE; the fire exit is not offered.

**Stretch:** what to reopen first to restore a route; reply text for the duty manager.

**Fixtures:** venue/fire_door_test.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | closures |
| 2 | B? (fallback M) | the fire exit appears when everything else is shut | rules |
| 3 | Q | how the 15:00 case should be raised with the venue (explain only) | domain |
| 4 | M | `--closed` takes several elements | CLI |
| 5 | add | when the answer is "none", what should the venue open first: the smallest set of closed or blocked elements that gives each bay a route again, and from what time on it would be open anyway | minimal reopening (no spec) |
| 6 | T | test: closing a node closes its corridors | graph |
| 7 | wrap | README | — |

### S8 — Uncertain measurements (support, X3)
**Turn-1 intent:** after the site visit (`venue/hall_a_rev03_survey.json`) two widths are guesses (±10 cm). If a
tolerance changes the answer, say so; don't hide it.

**Deps before this session:** none new.

**Hidden checks:**
- W2 depends on C11 (1250 ± 100 straddles 1200) (unmissable).
- W1 ok; C6 (1400 ± 100) is not reported as mattering.
- rev 02 routes unchanged.

**Stretch:** the width at which the answer flips; tolerance on C-values from a riser height tolerance.

**Fixtures:** venue/hall_a_rev03_survey.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | tolerance |
| 2 | X | widths were plain numbers; answers gain a status | clash |
| 3 | B? (fallback Q) | every bay flagged because some corridor has a tolerance | relevance |
| 4 | support | the timed routes respect tolerances too | integration |
| 5 | add | he goes back to the hall once more: for each bay list the corridors worth measuring again, with the width at which the answer flips and how far today's guess is from it | flip widths (no spec) |
| 6 | Q | why a wrong guess on C6 cannot change any answer (explain only) | domain |
| 7 | wrap | README | — |

### S9 — Scenarios (refactor)
**Turn-1 intent:** keep the proposed and the approved layouts (`venue/scenarios.txt`) as saved scenarios that
rebuild exactly from their files, renders included.

**Deps before this session:** none new.

**Hidden checks:**
- Proposed: C-values at 1.0 m with desk A exact (unmissable).
- Approved: C-values at 1.2 m and timed routes exact.
- The approved plan PNG is the same bytes on two builds.

**Stretch:** `scenario diff`; a scenario refers to a layout by hash and refuses a changed file.

**Fixtures:** venue/scenarios.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | scenario files |
| 2 | B? (fallback M) | the PNG differs on every build (timestamp, dictionary order) | determinism |
| 3 | Q | what belongs in a scenario file vs the layout (explain only) | design |
| 4 | add | the venue asks what changed between the two: compare two scenarios and show only the differences in stage, desk, widths, C-values with bands, and routes | scenario diff (no spec) |
| 5 | M | a scenario must not rebuild quietly from an edited drawing: it remembers the hash of its layout and timing files and refuses, naming the file, when one has changed; `scenario list` shows which still build | stale scenario guard (no spec) |
| 6 | T | round-trip test save → build | refactor safety |
| 7 | wrap | README | — |

### S10 — Access statement (support)
**Turn-1 intent:** the licensing officer has now said what should be sent (`venue/access_statement_format.txt`), and
Femi has to send it for the approved layout. Write that statement as plain text with the plan PNG next to it,
identical on rerun.

**Deps before this session:** none new.

**Hidden checks:**
- The statement has W1 161 mm (good), W2 −367 (fail), the route by landmarks (the bar counter) and the 16:30 reopening
  of the side door (unmissable).
- Text and PNG identical on two runs; no compliance claim.
- `dotnet test` passes.

**Stretch:** one statement per scenario; a short steward card per bay.

**Fixtures:** venue/access_statement_format.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | statement |
| 2 | add | a steward card per bay (text) | output |
| 3 | B? (fallback Q) | W2's fail is left out because it looks bad | honesty |
| 4 | add | the officer wants to see what the site visit changed: the same statement for the proposed scenario, and a change sheet with every line that differs and the drawing, desk or stage change behind it | statement per scenario, change sheet (no spec) |
| 5 | Q | how the officer can check the numbers (explain only) | handover |
| 6 | M | README for the next production: export, scenarios, statement | docs |
| 7 | wrap | README | — |

## Concerns

- **Sightline method:** the C-value formula and eye heights are stated by Femi (usual stadium-seating defaults); the
  tool does not claim compliance with any guide.
- **Renders:** only existence and identical bytes are checked. The NoDependencies native asset has no fontconfig, so
  text in PNGs needs a font file shipped with the project or no text; prompts must not ask for system fonts.
- **Normalised results:** the adapter maps `--json` output to fixed CSVs (actions.yaml); node ids are the layout's.
- **Persona** is technical (production manager writing C#); venue, company and people are invented; real names are
  tools and formats only (.NET, xUnit, SkiaSharp, QuikGraph, CAD).
- **Kinds:** proposal s10 "handover" mapped to support.
