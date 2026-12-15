# lumengrid — first-pass workplane illuminance for office refits: sky, sun, furniture, IES luminaires, logger calibration (C++17, CMake, Catch2; nlohmann/json s1, tinyobjloader s3, stb_image_write s4)

**Status:** new (phase 2, 2026-12-11) · **Domain:** building services engineering · **Depth:** 4/5
**File id:** `ranked-daylight-retrofit-scenario-lab` (product name `lumengrid`; the id is kept).

**Persona:** Owen Achterberg, 41, building services engineer in a university estates department in the north of
England (fictional). Before signing off an office refit (new screens, LED panels) he must show the desks still get
enough light. A Radiance study for every small refit takes weeks, so he wants a fast first-pass tool he trusts and
can calibrate against the HOBO-style lux loggers he leaves on desks. His master's thesis code was C++. Uses
SketchUp (OBJ export), manufacturers' IES files, CIBSE / EN 12464-1 targets, Excel.

**Why not an existing tool:** DIALux and Radiance are full studies; spreadsheets of daylight factors ignore the sun,
furniture and the actual luminaires; none of them calibrates against his own loggers.

## Stack

**Language / toolchain:** C++17, CMake ≥ 3.16, g++ (jade), Catch2 v3 amalgamated (vendored), `ctest`; all
libraries header-only and vendored under `third_party/`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| Catch2 v3.7.1 (amalgamated `catch_amalgamated.hpp/.cpp`) | tests | third_party/catch2 | s1 |
| nlohmann/json v3.11.3 (single header) | room, site, layouts, scenarios, JSON output | third_party/nlohmann | s1 |
| tinyobjloader v2.0.0rc13 (`tiny_obj_loader.h`) | furniture OBJ from SketchUp | third_party/tinyobjloader | s3 |
| stb_image_write v1.16 (`stb_image_write.h`) | false-colour PNG grids | third_party/stb | s4 |

**Kept hand-written (the measurable core):** geometry and the workplane grid, CIE overcast sky component by window
patch integration, NOAA solar position with Europe/London clock times, direct sun through openings, ray–triangle
occlusion, the IES LM-63 reader (multiplier, ballast factor, type C angles, quadrant symmetry, rotation) and
point-source illuminance, HOBO CSV parsing with time zones, the calibration fit, partition moves, desk coverage,
pinned scenarios and the comparison pack.

**System libraries:** none. **Vendoring:** `third_party/` ≈ 2 MB; `build/` gitignored.

**Growth set:** Catch2 + json s1; tinyobjloader s3; stb_image_write s4.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | g++ + cmake on jade; header-only vendored libraries |
| Run offline | PASS | JSON/OBJ/IES/CSV in; JSON/CSV/PNG out |
| Assets obtainable | PASS | all generated (`gen/make_lumengrid.py`, seed 6214): room, site, SketchUp-style OBJ (mm, Y up), two own-made IES LM-63-2002 files, layouts, 4 HOBO-format logger exports + a rooftop sensor log, desks, scenarios |
| Testable objectively | PASS | a reference implementation of the stated method (samples/s1/room/METHOD.txt) gives values at control points; checks use 2–5 % tolerances |
| Size | PASS | 0.06 MB samples, 0.07 MB with truth and check inputs |
| Growth | PASS | geometry → sun → furniture → luminaires → calibration → proposals → seasons → coverage → scenarios → pack |

## Assets

**Where the persona keeps it:** a `lumengrid` repo with `room/` (room214.json, METHOD.txt, control points, site,
furniture OBJ), `lighting/` (IES + layouts), `loggers/`, `proposals/`, `desks/`, `scenarios/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-daylight-retrofit-scenario-lab/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1–s6, s8, s9); files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `room/room214.json` (8 × 6 × 3 m, two south windows, τ 0.70), `room/METHOD.txt` (the house method), `room/control-points.json` (P1–P6) | own, CC0 | 4 KB | s1 → |
| `room/site.json` (53.948 N, 1.052 W, Europe/London, design overcast 10,000 lx) | own | 0.2 KB | s2 → |
| `room/furniture.obj` + `.mtl` (partition 1.4 m, cabinet 1.3 m; SketchUp-style export in mm, Y up) | generated | 1 KB | s3 → |
| `lighting/BW-PNL-600-36-840.ies` (opal, multiplier 1.05), `lighting/BW-BAT-1230-34-840.ies` (batwing, 5 horizontal angles, ballast factor 0.95), `layout-A.json` (6 panels), `layout-B.json` (4 batwing, rotated 90°) | own-made photometry (fictional maker), CC0 | 3 KB | s4 → |
| `loggers/LGR-1…4_<serial>.csv` (HOBO export format: plot title line, "Date Time, GMT+01:00", US dates with AM/PM), `logger-positions.json`, `roof-sensor-2026-04-13_17.csv` (UTC) | generated | 47 KB | s5 → |
| `proposals/move-partition.json` | own | 0.2 KB | s6 → |
| `desks/workstations.json` (WS-1…WS-4, WS-4 not eligible, target 300 lx), `desks/occupancy.csv` | own | 0.6 KB | s8 → |
| `scenarios/approved-2025.json`, `scenarios/proposed-2026.json` | own | 0.6 KB | s9 → |
| `check_inputs/tilt-include.ies`, `check_inputs/room-no-windows.json` | generated, never staged | 0.7 KB | checks |
| truth `s1…s10.json` | reference implementation in the generator | 10 KB | hidden checks only |

**Gaps / synthesised stand-ins:** the university, the maker "Brightwell Lighting" and its photometry are invented
(IES files follow LM-63-2002 syntax with own distributions); logger readings are synthesised from the model × 1.22
(the reflected light the first-pass method leaves out) plus 4 % noise; the sky and sun models are the simplified ones
stated in METHOD.txt, not a standards-compliant daylight calculation.

## Product thinking

**Vision.** A fast, calibrated first pass: is every desk still lit after this refit, by day and by the new panels,
and can I reopen exactly the numbers I signed off?

**Who uses it and why.** Owen for refit sign-off; the department sees the coverage; the facilities board gets the
pack.

**Core domain model.**
- `Room` (box, windows, transmittance), `Grid` (points), `Site` (lat, lon, zone, design sky).
- `Occluder` (named triangle meshes, moves); `Luminaire` (IES photometry, position, rotation), `Layout` (MF).
- `Logger` (position, readings with instants), `RoofSensor`; `Calibration` (k, trusted loggers).
- `Desk` (rectangle, eligible), `Scenario` (all inputs pinned by hash, date/time, options).

**Hard technical cores.**
- Sky component by integration over window patches with occlusion; numerically stable near windows.
- Solar position and the clock: GMT in March and December, BST in June and April.
- OBJ units and axes (mm, Y up) into the room frame.
- IES: multiplier, ballast factor, type C angles, quadrant symmetry, luminaire rotation.
- HOBO exports: header lines, US date format, GMT offset in the column header; join to a UTC sensor.
- Reproducible scenarios: every assumption and input hash in the file.

**Done at month 10.** `lumengrid` computes sky, sun and electric illuminance on the workplane with furniture,
calibrates against loggers, tests proposals and seasons, reports desk coverage, reopens pinned scenarios and writes
the board's comparison pack.

**Session-killer guards.**
- Turn 1 of every session: "the room files are in the project folder; nothing else can be copied onto that
  machine" and "keep build output inside the project folder".
- Turn 1 of s1 names the vendored set (Catch2 amalgamated, nlohmann/json in third_party/; no internet).
- METHOD.txt is the agreed method; turn 1 of s1 says so.

**Product over months:** room and grid → sun and sky → occlusion → electric → calibration → move the partition →
seasons → coverage → scenarios → comparison pack.

**Planted clashes (X):**
- **X1 (s1 → s3): a room is a box vs a room has things in it.** s1–s2 integrate over open windows; s3's furniture
  blocks both sky patches and sun rays, and comes in another unit and axis convention.
- **X2 (s2 → s5): the model is the answer vs the model is calibrated.** s5's loggers read 22 % more than the model;
  coverage in s8 must use the calibrated daylight, and one logger cannot be trusted.
- **X3 (s4 → s9): a run is a command line vs a run is a pinned scenario.** s9 makes every assumption part of a file
  that reproduces the numbers and notices changed inputs.

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `lumengrid grid|calc|sun|shade|render|calibrate|coverage|export --room … [--site] [--furniture]
[--layout] [--points FILE --point P1] [--component sky|direct|electric] [--date --time] [--summary] [--json]`,
`lumengrid scenario save|open FILE`; `ctest` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Room and grid** (add) | why Owen needs a fast first-pass tool; the sky component under the design overcast sky at Room 2.14's six control points | 192 points; sky P1 767.5, P2 143.8, P6 217.2 lx (±3 %); no-window room | room/room214.json, METHOD.txt, control-points.json | start, B?, add grid, B?, add daylight factor, add grid CSV, T, wrap | Catch2, nlohmann/json |
| 2 | **Sun and sky** (support) | sun position for the site each hour of 21 March | noon alt 35.93 / az 176.27; direct P1 24,616 lx; 37 lit points at 10:00; P6 at 08:00 | room/site.json | start, B?, add direct component, Q, add sun patch over the day, T, wrap | none new |
| 3 | **Occlusion** (add, **X1**) | the partition and cabinet from SketchUp block sun and sky | 4 shaded noon points (incl. 5.25, 2.25); sky P2 144 → 25 lx; OBJ in mm with Y up | room/furniture.obj | start, X, B?, Q, M, T, wrap | tinyobjloader |
| 4 | **Electric lighting** (add) | layout A from the supplier's IES files: electric light on the grid | A at P2 281.5 lx (multiplier 1.05, MF 0.8); B 110.9 (BF 0.95, rotation); −61 %; PNG | lighting/*.ies, layout-A/B.json | start, add layout B and difference, B?, add PNG, M TILT, T, wrap | stb_image_write |
| 5 | **Calibrate with loggers** (add, **X2**) | fit a correction from last week's loggers, per logger and overall | k = 1.219 (±2 %); LGR-4 15 readings untrusted; HOBO GMT+01:00 vs UTC sensor | loggers/* | start, B?, Q, M untrusted logger, add calibrated sky, C?, T, wrap | none new |
| 6 | **Move the partition** (add) | apply the proposed 1 m partition move and give the noon shaded points | 4 → 6 shaded, new 5.75/6.25, 2.25; cabinet unchanged | proposals/move-partition.json | start, B?, add before/after, add hours of sun before/after, M, T, wrap | none new |
| 7 | **Seasons** (add) | 21 June and 21 December, same occupancy; only the sun changes | June 12:00 BST: alt 57.11 / az 151.54; Dec 09:00 alt 3.28, 13 lit points; sky unchanged | (none new) | start, B?, Q, M, T, wrap | none new |
| 8 | **Coverage** (add) | coverage of the 300 lx target over occupied hours with layout A, eligible desks only | layout A 65 %, lights off 28 %; WS-4 excluded; WS-2 34/40 | desks/workstations.json, occupancy.csv | start, B?, add lights off, add per desk, add layout B, T, wrap | none new |
| 9 | **Scenarios** (refactor, **X3**) | save approved and proposed refits as scenario files that reopen to the same numbers | same bytes; approved = layout A, proposed = B + moved partition; changed input noticed | scenarios/*.json | start, B?, add scenario diff, M pinned inputs, W?, T, O?, wrap | none new |
| 10 | **Comparison pack** (support / remove) | measured vs modelled per logger with ratios for the board | LGR-1 ratio 1.217; LGR-4 marked; same bytes twice; CSV/Markdown | (none new) | start, B?, add coverage of both scenarios, remove JSON dump, add assumptions, outside Markdown note, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its JSON output, edge cases and Catch2 tests. Merge
two neighbouring small turns rather than sending a five-minute one.

### S1 — Room and grid (add)
**Turn-1 intent:** before Owen signs off an office refit he has to show the desks still get enough light, and a
full Radiance study for every small refit takes weeks; he wants his own fast first-pass tool, a C++ command line
called lumengrid. First step: for Room 2.14 (room/room214.json, two south windows), the light from the design
overcast sky at the six control points in room/control-points.json, by the sky-component part of the agreed method
(room/METHOD.txt), one line per point in lux. Catch2 and nlohmann/json are vendored; CMake; no internet.

**Deps before this session:** Catch2 v3.7.1 amalgamated and nlohmann/json v3.11.3 in `third_party/`.

**Hidden checks:**
- (rule R_grid, turn 3) 192 grid points (16 × 12), first 0.25, 0.25, last 7.75, 5.75.
- Sky component: P1 767.5, P2 143.8, P6 217.2 lx (±3 %).
- A room with no windows → 0 or a clear message, no crash.
- `ctest` passes offline.

**Stretch (driver pulls if the model finishes early):** the grid shown as a text map in the terminal.

**Fixtures:** `room/room214.json`, `room/METHOD.txt`, `room/control-points.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | grid + sky integration |
| 2 | B? (fallback Q: what "design overcast" means, explain only) | the sky component near the window is far too high | integration step |
| 3 | add | the whole workplane, not only six points: the 0.5 m grid from METHOD.txt with the same sky component, how many points it has each way, the average and the minimum | grid, summary |
| 4 | B? | the first grid point sits in the room's corner instead of the middle of its cell | grid rule |
| 5 | add | the daylight factor in % next to the lux, at the control points and over the grid | daylight factor (no spec) |
| 6 | add | the grid as a CSV laid out like the room plan, north at the top, for his Excel sheet | grid CSV (no spec) |
| 7 | T | tests for the grid and the control points | tests |
| 8 | wrap | README and tests | — |

### S2 — Sun and sky (support)
**Turn-1 intent:** sky light is only half of it: the desks by the south windows get direct sun as well. The campus
location is in room/site.json. First he wants to know where the sun is: altitude and azimuth for each hour of 21 March
at the site, local clock time, by the sun-position part of METHOD.txt, so that he can check it against an almanac.

**Deps before this session:** none new.

**Hidden checks:**
- 12:00 GMT: altitude 35.93°, azimuth 176.27° (±0.3 / ±0.5).
- (rule R_direct, turn 3) Direct at P1 24,616 lx at noon (±3 %); 37 lit points at 10:00 (±2); P6 7,715 lx at 08:00.
- Rays that hit the wall above the window head or below the sill give no direct light.

**Stretch (driver pulls if the model finishes early):** sunrise/sunset; hourly table as CSV; sun patch outline.

**Fixtures:** `room/site.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | solar position |
| 2 | B? (fallback Q) | the sun is due south at 12:00 exactly | equation of time + longitude |
| 3 | add | now the sun on the desks: the direct component through the windows for a date and hour, at the control points and on the grid, next to the sky component and not mixed with it | components |
| 4 | Q | which solar algorithm and how accurate; explanation | method |
| 5 | add | the sun patch over the day: for each hour how many grid points are in direct sun, and for one point the hours it gets sun, as a table | hourly patch (no spec) |
| 6 | T | hourly table for one point | combined |
| 7 | wrap | README | — |

### S3 — Occlusion (add, X1)
**Turn-1 intent:** the department's SketchUp model of the new screen partition and the filing cabinet,
room/furniture.obj: points behind them must lose direct sun and the sky they can no longer see.

**Deps before this session:** tinyobjloader v2.0.0rc13 (`tiny_obj_loader.h`) added to `third_party/`.

**Hidden checks:**
- The OBJ is in millimetres with Y up (header comment); read as metres / Z up nothing is shaded.
- 4 grid points lose the noon sun (1.25,1.25; 1.25,1.75; 1.25,2.25; 5.25,2.25).
- Sky component P2 25.0 lx (was 143.8), P6 29.3 lx.

**Stretch (driver pulls if the model finishes early):** shaded mask as a PNG later; objects listed by name; a ray
test against a single object.

**Fixtures:** `room/furniture.obj`, `room/furniture.mtl`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | ray–triangle occlusion |
| 2 | X | the open-window integration from s1 must test every patch | sky occlusion |
| 3 | B? (fallback Q) | nothing changes: the furniture is 1000× too big and lying down | units + axes |
| 4 | Q | performance of patches × triangles; explanation | cost |
| 5 | M | named objects kept for later moves | object names |
| 6 | T | shade map + sky at control points | combined |
| 7 | wrap | README | — |

### S4 — Electric lighting (add)
**Turn-1 intent:** the refit also changes the ceiling lights, and the supplier sent IES files for two LED panel
layouts (lighting/). Start with layout A: the electric light from its panels on the grid and at the control points,
with the average and the minimum, by the electric part of METHOD.txt.

**Deps before this session:** stb_image_write v1.16 (`stb_image_write.h`) added to `third_party/`.

**Hidden checks:**
- Layout A at P2 281.5 lx (candela multiplier 1.05 in the IES header, maintenance factor 0.8).
- (rule R_layout_b, turn 2) Layout B at P2 110.9 lx (ballast factor 0.95, batwing with horizontal angles, luminaires rotated 90°).
- (rule R_layout_b, turn 2) Relative difference at P2 −61 %; grid mean A 201.3, min A 64.7.
- (rule R_png, turn 4) PNG written.

**Stretch (driver pulls if the model finishes early):** uniformity (min/mean) [A 0.32, B 0.39]; a legend in the PNG;
TILT=INCLUDE file refused clearly [check input].

**Fixtures:** `lighting/BW-PNL-600-36-840.ies`, `lighting/BW-BAT-1230-34-840.ies`, `lighting/layout-A.json`,
`lighting/layout-B.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | IES + point source |
| 2 | add | layout B from the same supplier, and the relative difference between the two at each control point, so he can show what choosing one over the other does to the desks | layout B, comparison |
| 3 | B? (fallback Q) | layout B looks identical in both orientations | rotation + symmetry |
| 4 | add+Q | people do not read grids of numbers: a false-colour PNG of any grid, with the same colour scale for both layouts; what range should it have? stb_image_write is vendored now | render |
| 5 | M | another supplier's file says TILT=INCLUDE: say that it cannot be used instead of giving a wrong number | TILT |
| 6 | T | both layouts + difference at desks | combined |
| 7 | wrap | README | — |

### S5 — Calibrate with loggers (add, X2)
**Turn-1 intent:** Owen does not sign off on a model nobody has measured. Four HOBO loggers sat on the desks last week
with the lights off, and the rooftop sensor ran all the time (loggers/). Compare measured with modelled sky light for
each logger and fit the correction, per logger and one overall.

**Deps before this session:** none new.

**Hidden checks:**
- k overall 1.219 from LGR-1..3 (±2 %); LGR-2 alone 1.221.
- (rule R_sparse, turn 4) LGR-4 has 15 readings (stopped Monday 10:20) → untrusted, excluded.
- HOBO times are GMT+01:00 (column header), US dates with AM/PM; the rooftop sensor is UTC.

**Stretch (driver pulls if the model finishes early):** residual per logger; readings plot as PNG; a minimum-reading
threshold option.

**Fixtures:** `loggers/LGR-1_20391201.csv` … `LGR-4_20391204.csv`, `loggers/logger-positions.json`,
`loggers/roof-sensor-2026-04-13_17.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | parsing + fit |
| 2 | B? (fallback Q) | k comes out 1.4 and drifts by time of day | time zone join |
| 3 | Q | fit through the origin or with an offset; explanation | method |
| 4 | M | LGR-4 stopped on Monday morning: a logger with fewer than 30 readings is listed with its count as not to be trusted and left out of the fit, not silently dropped | reporting |
| 5 | add | use it: the calibrated sky light at the control points and on the grid, next to the raw model, so that every later number can say which one it is | calibrated sky (no spec) |
| 6 | C? (fallback L) | its claim "all four loggers agree" | per-logger check |
| 7 | T | calibrated sky at the control points | combined |
| 8 | wrap | README | — |

### S6 — Move the partition (add)
**Turn-1 intent:** the department wants its screen partition 1 m further east (proposals/move-partition.json) and asks
Owen whether that is all right for the desks. Let the tool take such a proposal on top of the furniture model, moving
only what it names, and give the noon shaded points with it.

**Deps before this session:** none new.

**Hidden checks:**
- Shaded noon points 4 → 6; newly shaded 5.75, 2.25 and 6.25, 2.25; none newly sunlit.
- The cabinet's effect on P6 unchanged.

**Stretch (driver pulls if the model finishes early):** shaded hours per point over the day; moves of several
objects; a before/after PNG pair.

**Fixtures:** `proposals/move-partition.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | object moves |
| 2 | B? (fallback Q) | the whole furniture set moved | per-object transform |
| 3 | add | the department wants to see the difference: before and after side by side, the points that lose the sun, the ones that gain it, and the counts | comparison |
| 4 | add | noon is one moment: for each grid point the hours of direct sun over the day, before and after the move, and which desks lose the most | day comparison (no spec) |
| 5 | M | moves in metres in the proposal, even though the OBJ is mm | units |
| 6 | T | move + sky at desks | combined |
| 7 | wrap | README | — |

### S7 — Seasons (add)
**Turn-1 intent:** the same hours on 21 June and 21 December, sun position, direct light and shade: only the sun
should change.

**Deps before this session:** none new.

**Hidden checks:**
- 21 June 12:00 is BST: altitude 57.11°, azimuth 151.54°.
- 21 December 09:00: altitude 3.28°, 13 lit points (low sun deep into the room).
- The overcast sky component is the same on every date.

**Stretch (driver pulls if the model finishes early):** hours of direct sun per desk per season; glare-risk flag when
direct > 10,000 lx on a desk; a season comparison CSV.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | dates + clock |
| 2 | B? (fallback Q) | June noon looks like solar noon | BST |
| 3 | Q | December: sun below the horizon at some hours; explanation | edge |
| 4 | M | local clock times in all outputs | clock |
| 5 | T | seasons + furniture | combined |
| 6 | wrap | README | — |

### S8 — Coverage (add)
**Turn-1 intent:** the standard asks one question: do the desks get their 300 lx while people work there? For the
workstations in desks/workstations.json (the eligible ones) and the occupied hours of the logger week
(desks/occupancy.csv), the share of desk-hours that reach the target with layout A on, on top of the calibrated
daylight.

**Deps before this session:** none new.

**Hidden checks:**
- Layout A on: 65 % of eligible desk-hours (desk mean of its grid points ≥ 300 lx); (rule R_lights_off, turn 3) lights off: 28 %.
- WS-4 (printer and store) is not eligible.
- (rule R_per_desk, turn 4) WS-2 behind the partition: 34 of 40 hours with layout A.

**Stretch (driver pulls if the model finishes early):** coverage with layout B; per-hour table; desks by worst hour.

**Fixtures:** `desks/workstations.json`, `desks/occupancy.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | coverage |
| 2 | B? (fallback Q) | WS-4 counted | eligibility |
| 3 | add+Q | how much of that is the lamps: the same rate with the lights off; and which daylight is it, design sky or the logger week; explanation | daylight alone, inputs |
| 4 | add | one number hides the bad desk: coverage per workstation, hours met out of hours occupied, and its worst hours | per desk |
| 5 | add | layout B in the same table, and how far it would have to be turned up to reach the coverage of A | layouts compared (no spec) |
| 6 | T | coverage per layout | combined |
| 7 | wrap | README | — |

### S9 — Scenarios (refactor, X3)
**Turn-1 intent:** every answer is now a long command line, and nobody can say later what was assumed. Save a refit as
a scenario file with all its inputs and open it by name: the approved one of 2025 with layout A and the proposed one
of 2026 with layout B and the moved partition are in scenarios/. Opening one twice gives exactly the same numbers.

**Deps before this session:** none new.

**Hidden checks:**
- Reopening the proposed scenario twice → identical output; P2 electric = layout B's 110.9.
- Approved → layout A; proposed → 6 shaded noon points (with the partition move).
- (rule R_pinned, turn 4) After the layout file changes, reopening says so (input hash).

**Stretch (driver pulls if the model finishes early):** scenario diff; a scenario from the command line flags;
old scenarios still open after a format change.

**Fixtures:** `scenarios/approved-2025.json`, `scenarios/proposed-2026.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | scenarios |
| 2 | B? (fallback Q) | reopened numbers differ in the last digit | determinism |
| 3 | add | what is the department really asking for: two scenarios side by side, the inputs that differ and what that does to the control points, the shade and the coverage | scenario diff (no spec) |
| 4 | M | somebody edits a layout file in March and the approved numbers change without a word: the scenario remembers what its inputs looked like and says when one has changed | pinning |
| 5 | W? (fallback M) | the refactor broke the s5 calibration path | regression |
| 6 | T | scenario + coverage | combined |
| 7 | O? (fallback L) | s4 PNGs changed | regression |
| 8 | wrap | README | — |

### S10 — Comparison pack (support / remove)
**Turn-1 intent:** the facilities board's first question will be whether the model can be trusted. Export the proof
for a scenario as CSV: measured against modelled for each logger with the ratio, and the logger that stopped early
marked as not used.

**Deps before this session:** none new.

**Hidden checks:**
- Per logger: LGR-1 464.6 measured / 381.8 modelled / ratio 1.217; LGR-2 706.0 / 578.3 / 1.221; LGR-3 1.220.
- LGR-4 present but marked not used (15 readings).
- Exported twice → identical files; (rule R_plain, turn 6) no HTML.

**Stretch (driver pulls if the model finishes early):** the PNGs referenced from the note; a "what changed since
approval" section; README commands run as written.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | pack |
| 2 | B? (fallback Q) | LGR-4's ratio is in the average | trusted only |
| 3 | add | the second question, are the desks all right: the coverage of both scenarios in the pack, approved and proposed, with the difference | coverage (no spec) |
| 4 | remove | the ad-hoc `calc --json` dumps the board used to get go, now that there is a pack | removal |
| 5 | add | an assumptions section from the scenario: sky, reflections left out, maintenance factor, calibration, dates | provenance |
| 6 | outside | the board papers are put together by a secretary: plain CSV and one short Markdown note that holds it all, nothing else | format |
| 7 | wrap | README for whoever runs this next | — |

## Concerns

- Tolerances: control points are ≥ 1.25 m from the windows so any reasonable patch size converges within 3 %.
- The sky model ignores reflections on purpose; the calibration factor 1.22 is where that shows (stated in
  METHOD.txt), and the outputs never claim standards compliance.
- Lit-point counts near the sun patch edges can differ by one or two points between implementations: ±2.
