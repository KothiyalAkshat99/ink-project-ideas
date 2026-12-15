# datumshift — GDA94 → GDA2020 transformation preview and audit for a water utility's asset layers (C11, CMake, vendored cJSON + cmocka from s1, CLI + C library, offline, no web)

**Status:** phase 2 (enriched 2026-12-11 from the approved Phase 1 proposal; file id kept) · **Domain:** geodesy / GIS
data migration · **Depth:** 4/5 · **Platform:** command line + C library (`libdatumshift`, header `datumshift.h`)

**Persona:** Callum Nguyen, 46, spatial systems developer at a regional water utility on the NSW Mid North Coast
(utility and towns fictional). The utility is moving its 2.1 million asset features (mains, valves, hydrants, property
connections) from GDA94 to GDA2020. The nightly asset ETL that feeds the SCADA historian and the work-order system is a
C program he has maintained for twelve years; the transformation has to live inside it, not in a desktop GIS. He knows
geodesy well enough to distrust black boxes: he checks against the state's survey control marks (from SCIMS) and the
ICSM technical manual, and the GIS team's QGIS trial export is the thing his numbers will be compared with. Senior C
developer, terse, wants every formula visible and every number reproducible.

**Why not an existing tool:** PROJ would do the maths, but the ETL box is a locked-down server where a new shared
library and its data directory need a change request; and none of the GIS tools produce the per-feature audit the asset
team signs off: shift vectors, grid-vs-conformal differences, rounding noise vs real moves, notes that survive re-runs,
and an exceptions file with both coordinate sets.

## Stack

**Language / toolchain:** C11 (gcc 13+ or clang), CMake ≥ 3.20 with the default Unix Makefiles generator (Phase 1 said
Ninja; jade has no `ninja`, and nothing in the product depends on the generator), libm only. Tests with cmocka via
`ctest`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| cJSON 1.7.18 (MIT) | GeoJSON reading/writing for the s1–s8 layers | `third_party/cJSON/` | s1 |
| cmocka 1.1.7 (Apache-2.0) | unit tests (`ctest`) | `third_party/cmocka/` (built by CMake, no install) | s1 |

**Kept hand-written (the measurable core):** GRS80 geodetic ↔ geocentric, the 7-parameter conformal transformation
(EPSG:8048, coordinate-frame convention), Transverse Mercator by the Krüger n-series (n⁶ or better) for MGA zones, the
NTv2 `.gsb` reader with bilinear interpolation (longitude shifts positive west), polygon area with holes, the layer
checks, the classification rule, the review-note sidecar, and (s9) a streaming GeoJSON tokenizer for the bulk file. No
PROJ, no GDAL: the s1 ask says so (the ETL box cannot take new runtime dependencies).

**Offline:** both libraries are in `third_party/` before s1 (the tester copies the release sources; the s1 ask says
they are there). Build: `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4`; tests `ctest
--test-dir build`. `build/` is gitignored; Callum's `gis/` folder sits next to the project, gitignored. No prompt asks to
install or download anything.

**Size:** sources < 1 MB; `third_party/` ≈ 1.5 MB; `gis/` 0.9 MB, plus the 265 MB bulk file staged for s9–s10.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | C11 + CMake + vendored sources; no system libraries beyond libc/libm |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | fictional network generated (`gen/dsgen.py`, stdlib); real ICSM NTv2 grid cut (CC BY 4.0, 42 KB) committed |
| Testable objectively | PASS | QA reference `gen/geodesy.py` agrees with PROJ 9.8 to nanometres (Helmert, TM) and 0.06 mm (grid) |
| Size | PASS | 1.0 MB committed; ≤ 266 MB staged (s9–s10) |
| jade | PASS | gcc, cmake present; no ninja needed, no system packages |

## Assets

**Where the persona keeps it:** `gis/` next to the project: the three main asset layers and the reservoir sites as the
corporate GIS exports them (GeoJSON with GDAL's legacy `crs` member), `control/` (state survey marks), `incoming/` (the
week's layers from contractors and other teams, several with CRS problems), `grids/` (the regional cut of the ICSM
grid), `trial/` (the GIS team's QGIS trial), `review/` (the asset team's dispute), `reexport/` (the corrected mains), and
`bulk/` (the property connections, s9).

| File (in `gis/`) | What it is | First session |
|---|---|---|
| `water_mains.geojson`, `valves.geojson`, `hydrants.geojson` | 900 mains, 596 valves (short `EPSG:28356` CRS form; one intake valve 40 km west), 353 hydrants at 2 decimals | s1 |
| `control/control_marks.csv` | 6 survey marks, GDA94 lat/long as signed DMS (`-31 28 55.66800`), ellipsoidal heights | s2 |
| `reservoir_sites.geojson` | 6 site polygons (one with a hole, one clockwise) | s4 |
| `incoming/*.geojson` | no-CRS meters, AGD66-offset pump stations, lon/lat hydrants that claim MGA, GDA94 geographic flow meters, GDA2020 bores | s5 (meters already in s1) |
| `grids/GDA94_GDA2020_conformal_and_distortion_MNC.gsb` | real ICSM conformal + distortion grid, cut to the region | s6 |
| `trial/valves_gda2020_desktop_trial.geojson` | the QGIS trial export at 2 decimals | s7 |
| `review/asset_team_dispute_2026-11.txt` | the dispute about WM-000417 | s8 |
| `reexport/water_mains_2026-11-28.geojson`, `bulk/property_connections.geojson` | corrected mains (3 fixed, 1 removed, 1 added, reordered); 2.1 M connections (265 MB) | s9 |

Check-time only (`check_inputs/`, never staged): `etl_probe.c`. Truth (`truth/`, never staged): mark coordinates,
per-feature shifts and grid differences, areas, layer verdicts, class counts, diff, probe output.

## Product thinking

**Vision.** One C library and CLI that the ETL calls nightly and that Callum runs to show the asset team exactly how
each feature moves, which numbers are real moves and which are rounding, and what is held as an exception.

**Who uses it.** Callum; the ETL (through the library); the asset systems team (notes, sign-off); the GIS manager
(exceptions summary).

**Core domain model.** `Crs` (EPSG code, kind: projected MGA zone / geographic, datum), `Layer` (name, declared CRS,
precision, features keyed by `asset_id`), `Method` (helmert | grid), `Result` (per feature per method: source and target
coordinates, shift), `Verdict` (transformed / paused + reason / skipped), `Class` (noise / method / moved), `Note`,
`Decision`, `RunRecord` (input sha256, method, grid sha256 → reproducible results).

**Hard technical cores.**
- 7-parameter transformation in the coordinate-frame convention (a sign slip in the rotations is ~1.5 m wrong), in 3D
  with ellipsoidal heights (GDA2020 heights here are 9.8 cm lower).
- Krüger series TM to 1 mm across the zone; inverse by iteration.
- NTv2: header parsing, west-positive longitudes, row order from the south-east corner, bilinear interpolation, refusal
  outside the grid.
- CRS sanity: GeoJSON's legacy `crs` member in two spellings, missing CRS, coordinates that contradict the declaration
  (degrees in an MGA layer; the ≈ 217 m AGD66 offset against the mains a layer connects to).
- Precision-aware comparison (2-decimal trial vs 3-decimal layers).
- Streaming 265 MB of GeoJSON in under a minute and under 1 GB of memory.
- A stable public C API for the ETL.

**Planted clashes (X).**
- **X1 (s1 → s5 → s10): a missing CRS is a default.** s1's rule assumes GDA94/MGA56 for a layer without `crs`. s5 turns
  that into a pause in the batch, and s10 removes the default everywhere (single-layer reports too): the assumption
  must be a visible, removable policy, not a fallback buried in the parser.
- **X2 (s4 → s6): a feature has one new position.** s4 overwrites coordinates with the conformal result. s6 needs the
  grid result and the conformal result side by side per feature, separately reviewable: results keyed by method.
- **X3 (s1–s8 → s9): load the whole layer.** cJSON trees are fine for 900 mains; the 2.1 M-feature bulk file (265 MB)
  needs a streaming tokenizer and constant memory, and earlier comparisons must stay byte-reproducible (run records keyed
  by input hashes).

**Done at month 10.** `datumshift` reads and checks layers, transforms by conformal or grid in 2D/3D, projects MGA,
reports shifts and areas, pauses bad layers in batch runs, compares methods and trial exports with a precision rule,
keeps notes and decisions by asset id, diffs re-exports, streams the bulk file within a minute, exports exceptions with
both coordinate sets, and ships `datumshift.h` + `libdatumshift` with a README for the ETL team.

**Prompt guards.** Turn 1 of s1 says the layers are in `gis/` next to the project and that cJSON and cmocka are in
`third_party/` (no internet, nothing else, no PROJ/GDAL). No prompt asks to install anything or to visit a website. Q
turns ask for explanations only. The persona gives the classification rule and the ETL API in words.

**Test surface.** `datumshift info LAYER`, `mark MARKS NAME`, `fwd|inv --zone Z`, `point --method M [--grid G] E N`,
`shifts LAYER --method M [--grid G] -o CSV`, `areas`, `batch DIR`, `compare LAYER --grid G`, `trial LAYER TRIAL --grid G`,
`note|notes`, `diff OLD NEW`, `run BULK --grid G`, `decide`, `exceptions`; library `ds_open`, `ds_mga94_to_mga2020`,
`ds_close` (+ status codes `DS_OK`, `DS_OUTSIDE_GRID`). `ctest` passes.

## Roadmap

| # | Session theme (kind) | Turn-1 intent | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **What's in the layers** (add) | CRS, count, bbox, precision per layer | 900/596/353; short CRS form; hydrants 2 decimals; (rule) no-CRS layer assumed and said so | gis/water_mains.geojson, gis/valves.geojson, gis/hydrants.geojson | cJSON, cmocka |
| 2 | **One control point** (add) | one mark GDA94 → GDA2020, 7 parameters, 1 mm | three marks to 1e-8°; signed DMS; (rule) heights in 3D | gis/control/control_marks.csv | — |
| 3 | **MGA zones** (add) | lat/long to MGA and back for a given zone, to 1 mm, no datum change yet | mark MGA2020; inverse; (rule) first main helmert point; (rule) zone edge | — | — |
| 4 | **Before and after** (add) | per-feature shift CSV for the mains, valves and hydrants | mains/valves/hydrants shift CSVs; (rule) areas with hole + clockwise ring | gis/reservoir_sites.geojson | — |
| 5 | **Bad CRS declarations** (reliability) | batch: pause bad layers with a reason, do the rest | no CRS; lon/lat in MGA; (rule) AGD66 offset; good layers still run, GDA2020 skipped | gis/incoming/ | — |
| 6 | **Grid vs Helmert** (add) | NTv2 grid next to the conformal result, per feature | grid−Helmert CSV; grid point (west-positive sign); (rule) outside grid; Helmert unchanged | gis/grids/…MNC.gsb | — |
| 7 | **Rounding noise** (support) | compare with the QGIS trial; noise vs real | 550 noise; moved ids; (rule) 42 conformal-only; missing partner | gis/trial/valves_gda2020_desktop_trial.geojson | — |
| 8 | **Reviewer notes** (add) | note on WM-000417 survives re-runs | note after re-run; exit 0; (rule) unknown id refused | gis/review/asset_team_dispute_2026-11.txt | — |
| 9 | **Corrected input, 2.1 M features** (optimise) | compare the corrected re-export with the earlier one, only real changes | diff by asset id; (rule) same bytes twice; (rule) 2,100,000 within 75 s and 1 GB | gis/reexport/…, gis/bulk/property_connections.geojson | — |
| 10 | **Exceptions for sign-off** (handover) | public C API in `datumshift.h`, three calls, same numbers as the CLI | ETL probe compiles and matches; (rule) exceptions file; (rule) no-CRS refused everywhere | — | — |

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — What's in the layers (add)
**Turn-1 intent:** wants a C tool and library `datumshift` for the GDA2020 move, built to drop into the nightly ETL.
First: read each exported layer in `gis/` (mains, valves, hydrants) and print its declared CRS, feature count,
bounding box and coordinate precision. cJSON and cmocka are in `third_party/`; no PROJ or GDAL, nothing else, no
internet: the ETL server takes no new runtime dependencies.
**Deps:** cJSON 1.7.18, cmocka 1.1.7 vendored.
**Fixtures:** gis/water_mains.geojson, gis/valves.geojson, gis/hydrants.geojson (later sessions' folders are already
in `gis/`).
**Hidden checks:** mains 900 features, EPSG 28356, west/north bbox to the mm; valves 596 with the short `EPSG:28356`
form and the intake in the bbox; hydrants 353 at 2 decimals; (rule) `incoming/meters_import.geojson` (no CRS) is
assumed GDA94/MGA56 and the info says so.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | cJSON, legacy `crs` member |
| 2 | B? (fallback Q) | the valves come out with no CRS; their file writes it differently | short EPSG form |
| 3 | add | a layer that declares nothing (the meters import): assume GDA94 MGA56 for now, but say so | default policy (X1 setup) |
| 4 | add | the valves and hydrants carry a `main_id`: check the three layers against each other, list ids used twice and valves or hydrants whose main is not in the mains layer | cross-layer check (no spec) |
| 5 | Q | how precision is worked out when coordinates have trailing zeros dropped (explain only) | precision rule |
| 6 | T | cmocka tests for the info | — |
| 7 | wrap | README | — |

### S2 — One control point (add)
**Turn-1 intent:** transform a survey mark from `gis/control/control_marks.csv` from GDA94 to GDA2020 with the
published 7-parameter conformal transformation (ICSM; the coordinate-frame convention), latitude/longitude to 1 mm,
reading the sheet's signed DMS.
**Fixtures:** gis/control/control_marks.csv.
**Hidden checks:** SS 141207, PM 62931, SS 140944 latitude and longitude within 1e-8° of truth (the `-31 28 55.66800`
sign applies to the whole angle); (rule) heights through the 3D transformation (−9.8 cm).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | geodetic ↔ ECEF, Helmert |
| 2 | B? (fallback Q) | the first mark lands about 100 km north of where it should be | DMS sign |
| 3 | add | heights too, they matter for the reservoirs | 3D |
| 4 | add | the whole sheet in one go: a GDA2020 copy of `control_marks.csv` in the same columns and the same DMS style, to lay beside the survey office printout | batch over marks, DMS writer with carries (no spec) |
| 5 | Q | position-vector vs coordinate-frame rotation, which one and why (explain only) | convention |
| 6 | wrap | README | — |

### S3 — MGA zones (add)
**Turn-1 intent:** the asset layers hold MGA zone 56 eastings and northings, not latitude and longitude, so the
transformation cannot touch them yet. First the projection on its own: turn a latitude/longitude into MGA
easting/northing for a given zone and back again, to the millimetre. No datum change in this step.
**Hidden checks:** SS 141207's GDA2020 MGA E/N to 1 mm; inverse of (480000, 6510000) to 1e-8°; (rule, turn 2) the
first main's start transformed by Helmert in MGA to 1 mm; (rule, turn 3) a point 2.85° west of the central meridian to
1 mm.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | Krüger forward/inverse |
| 2 | add | join it to the transformation: an MGA GDA94 point in, the MGA GDA2020 point out, one command | composition |
| 3 | B? | the Tamworth-side test point is 4 cm out | series order |
| 4 | add | prove it on the real data: run every coordinate of the mains, valves and hydrants out and back and report per layer the worst and mean round-trip error in mm and the asset id of the worst | round-trip audit over layers (no spec) |
| 5 | T | round-trip tests across the zone | — |
| 6 | wrap | README | — |

### S4 — Before and after (add)
**Turn-1 intent:** the asset team wants to see how far everything moves before they agree to the change. Run a whole
layer (mains, valves, hydrants) through the conformal transformation and write a CSV with each feature's shift in
metres east and north, keyed by asset id; a feature's first coordinate stands for it.
**Fixtures:** gis/reservoir_sites.geojson.
**Hidden checks:** shift CSVs for mains, valves and the 2-decimal hydrants equal truth ±1.5 mm; (rule, turn 2)
reservoir areas: RS-002 minus its tank, RS-003 positive although clockwise, change below a millimetre squared.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | layer pass, CSV writer |
| 2 | add+M | the property team asks about the land titles: the reservoir sites' areas before and after | polygon area, holes |
| 3 | B? | Bellbird site area includes the tank | holes |
| 4 | add | write the moved layer itself: a GDA2020 GeoJSON with its CRS declared (EPSG:7856), the attributes untouched and each layer's own number of decimals, so he can load it in QGIS | GeoJSON writer (no spec) |
| 5 | add | a summary per layer: least, mean and greatest shift, and the features whose shift is furthest from the layer's mean | outlier report; the intake valve 40 km west stands out (no spec) |
| 6 | wrap | README | — |

### S5 — Bad CRS declarations (reliability)
**Turn-1 intent:** the week's `gis/incoming/` folder goes through as a batch like the ETL: layers with no CRS or with a
CRS their coordinates contradict are paused with a reason, the rest are done; GDA2020 layers are left alone.
**Fixtures:** gis/incoming/ (meters_import, pump_stations, hydrants_new_subdivision, flow_meters, bores).
**Hidden checks:** meters_import paused (no CRS); hydrants_new_subdivision paused (degrees in an MGA layer); (rule)
pump_stations paused for the ≈ 217 m AGD66 offset to the mains they connect to; flow_meters (EPSG:4283) transformed,
bores (EPSG:7856) skipped.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | verdicts per layer |
| 2 | add+M | the pump stations look 200 m off their mains: catch that kind of thing | offset test (rule) |
| 3 | B? | the flow meters were held back with the bad ones | geographic layer handling |
| 4 | reliability | the batch dies half way on a broken file | per-layer isolation |
| 5 | wrap | README | — |

### S6 — Grid vs Helmert (add)
**Turn-1 intent:** the official GDA2020 transformation for the region is the ICSM conformal + distortion grid (the cut
in `gis/grids/`); compute it next to the conformal-only result, for one point or a whole layer, both kept per feature
and reviewable separately.
**Fixtures:** gis/grids/GDA94_GDA2020_conformal_and_distortion_MNC.gsb.
**Hidden checks:** mains grid−Helmert CSV equals truth (11–20 cm); valve V-000001's grid point to 1 mm (west-positive
longitude shift); (rule) the intake valve reported as outside the grid; the conformal report unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | NTv2 reader, bilinear |
| 2 | B? | the grid moves things east of the conformal result; the manual says west here | sign convention |
| 3 | add | the intake valve is off the regional grid: say so, don't fall back | refusal |
| 4 | add | he does not trust a grid he cannot look into: print what the `.gsb` holds (sub-grids, extent, spacing, version, datums) and, per asset layer, how many features lie inside it and which do not | grid info and coverage per layer (no spec) |
| 5 | Q | where the distortion comes from (explain only) | — |
| 6 | wrap | README | — |

### S7 — Rounding noise (support)
**Turn-1 intent:** the GIS team's QGIS trial (`gis/trial/…`, 2 decimals) must be compared with his result per valve.
His rule: a difference within half a unit of the coarser stored precision (0.005 m in E and N) is noise, not a move;
report the rest.
**Fixtures:** gis/trial/valves_gda2020_desktop_trial.geojson.
**Hidden checks:** 550 noise; the three moved valves listed; (rule) 42 valves that match the conformal-only result
classed as the trial's method, not moves; the intake valve without a trial partner does not crash it.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | precision-aware compare |
| 2 | add+M | some differences look like the conformal result: call those "method" | classification |
| 3 | add | the GIS team wants the list back so they can fix their export: a CSV of every valve that is not noise, with his position, theirs, the distance, the class, and for the moved ones the main it belongs to | findings file for the GIS team (no spec) |
| 4 | Q | why half a unit and not a full unit (explain only) | rounding |
| 5 | wrap | README | — |

### S8 — Reviewer notes (add)
**Turn-1 intent:** the asset team disputes WM-000417's new alignment (`gis/review/asset_team_dispute_2026-11.txt`):
attach their note to the feature by asset id; it must survive re-runs.
**Fixtures:** gis/review/asset_team_dispute_2026-11.txt.
**Hidden checks:** the note is listed after a re-run; adding it exits 0; (rule) a note on WM-999999 is refused naming it.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sidecar keyed by asset id |
| 2 | add | refuse a note on an id that isn't in the layer | validation |
| 3 | reliability | a note file half-written when the ETL is killed | atomic write |
| 4 | wrap | README | — |

### S9 — Corrected input, 2.1 million features (optimise)
**Turn-1 intent:** the GIS team re-exported the mains with a fix (`gis/reexport/water_mains_2026-11-28.geojson`), and
he must tell the asset team what that does to the GDA2020 preview they have already seen. Compare the results of the
old and the new export and list only the mains that really changed, were removed or were added.
**Fixtures:** gis/reexport/water_mains_2026-11-28.geojson, gis/bulk/property_connections.geojson.
**Hidden checks:** diff by asset id lists WM-000088/512/777 changed, WM-000233 removed, WM-000901 added and nothing
else; (rule, turn 3) the same shifts file twice; (rule, turn 4) 2,100,000 transformed within 75 s and 1024 MB.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | diff of results |
| 2 | B? | the diff lists every main because the order changed | key by asset id |
| 3 | reliability | last month's sign-off must be repeatable: keep a run record (hashes of the input and the grid, method) with each result, run a recorded comparison again to the same bytes, and say which input changed when it cannot | run records |
| 4 | optimise | the property connections have arrived (`gis/bulk/property_connections.geojson`, 2.1 million features): the grid run has one minute and 1 GB of memory on the ETL box | streaming tokenizer, constant memory |
| 5 | add | which reviewer notes sit on a main that the re-export changed or removed: list them so the asset team looks again | notes joined to the diff (no spec) |
| 6 | wrap | README | — |

### S10 — Exceptions for sign-off (handover)
**Turn-1 intent:** the ETL team is ready to call the library from the nightly job. Give them the public header
`datumshift.h` with three calls: `ds_open(grid_path, &ctx)`, `ds_mga94_to_mga2020(ctx, zone, e, n, &e2, &n2)`
returning `DS_OK` or `DS_OUTSIDE_GRID`, and `ds_close(ctx)`. The grid result, the same numbers as the command line.
**Fixtures:** none new (check-time probe `etl_probe.c`).
**Hidden checks:** the probe compiles against the header and library and prints the grid results for two marks to the
mm and OUTSIDE for the intake; (rule, turn 2) the exceptions file holds WM-000417 (approved) and WM-000088 (rejected)
with GDA94 and GDA2020 coordinates; (rule, turn 3) a no-CRS layer is refused in single-layer reports too.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (handover) | turn-1 ask | public API |
| 2 | add | the asset team has decided on its disputes: record approve or reject per asset id, and export those exceptions with the GDA94 and GDA2020 coordinates side by side | decisions, export |
| 3 | remove | the old assume-GDA94 default goes, everywhere | X1 |
| 4 | add | one page for the GIS manager before he signs: features moved per layer, layers paused and why, features outside the grid, exceptions approved and rejected | sign-off summary (no spec) |
| 5 | B? | the probe says OUTSIDE for a point in town | API/grid path |
| 6 | wrap | README for the ETL team | — |

## Concerns

- **Web:** none. The teammate's starter line (loopback serving, HTTP fixtures) was dropped.
- **Region change:** Phase 1 put the utility in Queensland; the national grid has no distortion there, so the
  grid-vs-conformal sessions would compare identical numbers. The utility moved to the NSW Mid North Coast (11–20 cm
  distortion). Persona, language, stack and sessions are otherwise as approved.
- **Ninja → Makefiles:** jade has no `ninja`; CMake's default generator is used. If the operator installs ninja, nothing
  changes.
- **Shared comparator quirk:** `gf.checks`' number tokenizer splits space-separated decimals ("472022.307 6516927.774")
  into pieces; every numeric spec here has a regex fallback (`any_of`). Other cards printing coordinates have the same
  exposure.
- **Bulk staging:** the 265 MB file is generated on the controller (`gen/bigconn.py`, sha256 in MANIFEST) and staged
  for s9 (under the 300 MB cap even if staged every session); the ETL-box budget (75 s, 1 GB) assumes a normal check host.
- **Persona realism:** utility, towns, marks and asset ids are fictional; SCIMS, QGIS and the ICSM manual are named as
  the real tools/sources he uses.
