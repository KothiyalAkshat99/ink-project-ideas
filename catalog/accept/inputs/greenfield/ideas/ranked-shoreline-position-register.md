# shoreshift — shoreline change rates with uncertainty from dated shorelines, DSAS-style, without ArcGIS (Python 3.12, shapely 2 + pyshp from s1, numpy from s3, pytest, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal, reworked there from a vague "register" into a DSAS-shaped
transect tool) · **Domain:** coastal geomorphology / GIS · **Depth:** 3/5 · **Card id:**
`ranked-shoreline-position-register` (product name shoreshift)

**Persona:** Rangi Parata, 41, coastal monitoring technician at a regional council on the east coast of New Zealand's
North Island (council, beaches and surveys fictional). He digitises historical shorelines from 1940s–2010s aerial
photo mosaics in QGIS, walks the dune toe with an RTK rover, and has to answer "how fast is this beach retreating,
and are we sure" for the district plan. The council has no ArcGIS licence for DSAS; the QGIS plugins he tried drop the
uncertainty. Geography MSc, writes Python scripts for QGIS, careful about NZGD2000 / NZTM2000 and vertical datums
(NZVD2016 vs the old Moturiki 1953). Precise, cites methods, distrusts numbers he cannot reproduce.

**Why not an existing tool:** DSAS needs ArcGIS Pro; QGIS shoreline plugins compute rates without per-survey
uncertainty or datum checks; spreadsheets cannot cast transects.

## Stack

**Language / toolchain:** Python 3.12, package `shoreshift` (src layout) with a CLI (`python -m shoreshift`), pytest.
Wheels only from `wheels/` (`pip install --no-index`). No GDAL, no pyproj: inputs are already NZTM2000 metres and the
datum check is hand-written.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| shapely 2.0.6 (BSD-3-Clause) | line intersections, lengths | wheel (bundles GEOS) | s1 |
| pyshp 2.3.1 (MIT) | read shapefiles without GDAL | wheel | s1 |
| numpy 2.1.3 (BSD-3-Clause) | regression and arrays (installed with shapely; used directly from s3) | wheel | s1 |
| pytest 8.3.3 (MIT) | tests | wheel | s1 |

**Kept hand-written (the measurable core):** baseline stationing and transect casting (normals, smoothing), crossing
choice, decimal years, NSM / EPR / LRR / LR2, uncertainty propagation (ECI, LCI95, WLR, WCI95), the significance test,
datum rules, coverage reporting, run records, the export.

**Size:** wheels ≈ 40 MB, venv ≈ 120 MB (gitignored); fixtures 0.4 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | four wheels |
| Run offline | PASS | shapefile / GeoJSON in, CSV / GeoJSON / SVG out |
| Assets obtainable | PASS | synthetic shorelines from a seeded coastline model with planted retreat, written as real ESRI shapefiles (.shp/.shx/.dbf/.prj/.cpg) and GeoJSON in NZTM2000; one file declares NZMG, one RTK walk Moturiki 1953 heights |
| Testable objectively | PASS | every rule is stated in an ask; truth comes from an independent numpy implementation (`gen/coast.py`) on the coordinates exactly as written; values checked to 1 cm and 1 mm/yr through `check_inputs/csvpick.py` |
| Size | PASS | 0.4 MB |
| Growth | PASS | load → transects → rates → uncertainty → curved coast → datums → significance → partial surveys → reproducibility → export |

## Assets

**Where the persona keeps it:** `shorelines/<area>/` (one shapefile per survey, the RTK GeoJSON), `baselines/`,
`notes/` (survey errors, t table, the council's datum rules), `incoming/` (later deliveries). **Local set:**
`catalog/accept/inputs/greenfield/assets/ranked-shoreline-position-register/`. **Placement:** `samples/<dir>/<file>`
copied into the project as `<dir>/<file>` before the session that names it. **QA measurers (never staged):**
`check_inputs/csvpick.py` (one cell of a CSV), `exportcheck.py` (the planners' folder).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `shorelines/waiorongo/` sl_1943 … sl_2007 (6 shapefiles; 1975 `.prj` says NZMG; 2007 VDATUM Moturiki 1953), `rtk_2023-10-05.geojson` (MultiLineString with a 300 m gap) | generated (seed 2193), CC0 | 200 KB | s1+ |
| `baselines/waiorongo_baseline.geojson` (2062 m, zigzag at the river mouth, gentle bend) | generated | 1 KB | s2+ |
| `notes/survey_errors.csv` (georef, digitising, pixel, proxy per survey), `notes/t_table_975.csv` | generated | 2 KB | s4+ |
| `notes/datum_rules.txt` | hand-written | 1 KB | s6 |
| `shorelines/kauri_bay/` (7 shapefiles), `baselines/kauri_bay_baseline.geojson` (bay retreating 0.55 m/yr, rock headland stable) | generated | 170 KB | s7 |
| `incoming/sl_1985-01-30.*` (covers the western half only) | generated | 15 KB | s8 |
| `incoming/sl_1961-01-22_v2.*` (re-digitised 1961) | generated (seed 1961) | 30 KB | s9 |
| truth `truth/shoreshift.json` | `gen/coast.py` | 200 KB | hidden checks |

## Product thinking

**Vision.** Every rate in the district plan comes with its band, its inputs' hashes and a method a hearing commissioner
can follow, and it can be reproduced next year.

**Who uses it and why.** Rangi runs it after each survey; the planners take the export into the plan maps; a
consultant peer-reviewer re-runs a record.

**Core domain model.** `Shoreline` (survey date, parts, CRS, vertical datum, proxy, uncertainty), `Survey` (error
components, total U), `Baseline` (polyline, land side), `Transect` (id, station, start, end), `Crossing` (transect,
survey, distance, count), `RateRow` (n, NSM, EPR, ECI, LRR, LCI95, LR2, WLR, WCI95, significant, coverage),
`Exclusion` (file, reason), `RunRecord` (inputs + hashes, settings, outputs hash).

**Hard technical cores.** Stationing along a polyline and right-hand normals; chord smoothing; multiple crossings and
a stated choice; multi-part lines with gaps; decimal years; DSAS sign conventions; error propagation and Student-t
bands; weighted regression; declared-CRS parsing from `.prj` WKT and GeoJSON `crs`; partial coverage without
interpolation; reproducible records.

**Done at month 10.** Four council areas run through shoreshift; the district plan's coastal hazard maps cite its
method note; each published table has a run record.

**Session-killer guards.** Turn 1 of every session: the files are in the folders above; wheels only from `wheels/`;
no GDAL / pyproj. Every rule is stated where it first appears: land on the right of the baseline; transects T001…
every 25 m, 600 m; one CSV row per crossing; negative = retreat; decimal year = year + (day of year − 1) / days in
year; EPR from the oldest and newest crossing; U = quadrature sum of the four components; ECI = √(U₁² + U₂²) / Δt;
LCI95 = t(0.975, n − 2) × SE(slope) from his table; smoothing = normal to the chord ± 100 m; several crossings →
seaward-most; significant = |LRR| > LCI95; datum rules from `notes/datum_rules.txt`. Prompts quote what Rangi sees (a
transect in QGIS, a planner's question), never truth.

**Planted clashes (X):**
- **X1 (s2 → s5): straight-coast geometry vs a real river mouth.** Segment normals and "the" crossing break at the
  zigzag and the recurved spit; smoothing must not move straight-coast results.
- **X2 (s1 → s6): load everything vs trust nothing.** s1 lists every file; s6 must hold two of them back and the
  rates must change accordingly.
- **X3 (s3 → s8/s9): one set of inputs vs inputs that change.** Partial coverage (s8) and a replaced file (s9) must
  be visible in the output and in the run record, not silently absorbed.

**Test surface:** `shoreshift load DIR`, `shoreshift transects DIR --baseline B [--smoothing D] --out CSV`,
`shoreshift rates DIR --baseline B [--errors E --ttable T] [--smoothing D] --out CSV [--json] [--record R]`,
`shoreshift rerun R`, `shoreshift uncertainty E`, `shoreshift significant DIR … [--out CSV]`, `shoreshift export DIR
… --out FOLDER` (GUESSES until built); `pytest`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Load the shorelines** (add, X2) | list dates, CRS, datum, U | 7 dates; 1975 NZMG; 6.7 / 1.5 m; Moturiki; order | `shorelines/waiorongo/` | B GeoJSON missing, order, stats | shapely, pyshp, numpy, pytest |
| 2 | **Baseline and transects** (add, X1) | 25 m transects, crossings CSV | 84; T020 190.713; T050 173.721; T037 no 2023 | `baselines/waiorongo_baseline.geojson` | B seaward, ends, gaps | none new |
| 3 | **Movement and rates** (add) | NSM, EPR, LRR | T020 LRR −0.2524; T050 EPR −0.3595; T037 to 2007 | no new files | B sign, JSON, LR2 | none new |
| 4 | **Uncertainty** (add) | ECI, LCI95 | T037 ECI 0.1072; T020 LCI95 0.0363; WLR | `notes/survey_errors.csv`, `notes/t_table_975.csv` | B endpoints, WLR, totals | none new |
| 5 | **Curvy coast** (support, X1) | smoothing + seaward-most | T080 151.733; T082 145.102; pairs T062/63, T065/66 → none | no new files | B first-in-file, pairs, counts | none new |
| 6 | **Wrong datum** (reliability, X2) | hold back bad files | 1975, 2007 out; T050 n 5, LRR −0.3192; reasons | `notes/datum_rules.txt` | B numbers look fine, reasons, Q reproject | none new |
| 7 | **Which bits are really eroding** (add) | significance | T001–T030 only; headland none; 30 | `shorelines/kauri_bay/`, `baselines/kauri_bay_baseline.geojson` | B headland, CSV, Q 90 % | none new |
| 8 | **Missing years** (support, X3) | partial 1985 | T020 n 6 LRR −0.2528; T060 n 5, no 1985 row | `incoming/sl_1985-01-30.*` | B extended line, coverage, O Kauri | none new |
| 9 | **Re-digitised line** (refactor, X3) | run records with hashes | SHA-256 of 1961; rerun reproduces; v2 LRR −0.2489; swap detected | `incoming/sl_1961-01-22_v2.*` | B names only, detection, Q archive | none new |
| 10 | **For the planners** (support) | CSV + GeoJSON + SVG + note | 84 rows / lines; EPSG:2193; LRR; same bytes; note | no new files | B no CRS, note, Q PDF | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + pytest); merge small neighbours.

### S1 — Load the shorelines (add, X2)
**Turn-1 intent:** wants a Python CLI `shoreshift` (wheels in `wheels/`: shapely, pyshp, numpy, pytest). Seven
shorelines of Waiorongo Spit in `shorelines/waiorongo/`: six shapefiles (attributes SURV_DATE, SOURCE, UNC_M,
VDATUM, PROXY) and the 2023 RTK walk as GeoJSON; list each survey date, declared CRS (from the `.prj` / GeoJSON
`crs`), vertical datum and the uncertainty he wrote.

**Hidden checks:** all seven dates; 1975 NZMG; 1943 NZTM2000; UNC 6.7 (1943), 1.5 (2023); 2007 Moturiki;
(R_by_date) oldest first; (R_vertices) vertex counts or lengths.

**Fixtures:** `shorelines/waiorongo/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | readers |
| 2 | B? (fallback Q) | GeoJSON missing | formats |
| 3 | add | oldest first | order |
| 4 | add | vertices, length | stats |

### S2 — Baseline and transects (add, X1)
**Turn-1 intent:** `baselines/waiorongo_baseline.geojson` is his offshore baseline (land on the right of its
direction); transects every 25 m from the first vertex (T001, T002, …), at right angles to the baseline segment, 600 m
landward; crossings CSV `transect_id, survey_date, distance_m, x, y`, one row per crossing found, 3 decimals.

**Hidden checks:** 84 transects; T020 × 1943 190.713; T050 × 2023 173.721; T001 × 1975 177.745; T070 × 2007; no
2023 row on T037; (R_t001) end coordinates; (R_gap) misses listed.

**Fixtures:** `baselines/waiorongo_baseline.geojson`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | geometry |
| 2 | B? | transects point seaward | land side |
| 3 | add | transect ends | output |
| 4 | add | gaps | coverage |

### S3 — Movement and rates (add)
**Turn-1 intent:** rates CSV `transect_id, n_shorelines, NSM, EPR, LRR` like DSAS: negative = retreat (landward);
decimal year = year + (day of year − 1) / days in that year; NSM and EPR from the oldest and newest crossing on the
transect; LRR = least-squares slope over all crossings; 4 decimals.

**Hidden checks:** T020 LRR −0.2524; T050 EPR −0.3595, NSM −28.99; T037 EPR −0.4829 (1943–2007); T001 LRR −0.1780;
(R_json) JSON; (R_r2) LR2 0.9846 at T020.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | statistics |
| 2 | B? | retreat positive | sign |
| 3 | add | JSON | output |
| 4 | add | LR2 | regression |

### S4 — Uncertainty (add)
**Turn-1 intent:** `notes/survey_errors.csv` has four error components per survey; U = √(sum of squares); ECI =
√(U_oldest² + U_newest²) / years; LCI95 = t(0.975, n − 2) × standard error of the LRR slope, t from
`notes/t_table_975.csv`; add ECI and LCI95 columns.

**Hidden checks:** T037 ECI 0.1072; T020 LCI95 0.0363, ECI 0.0851; T050 LCI95 0.0888; (R_wlr) WLR −0.3382 at T050;
(R_total_u) 1943 U 6.70 m; LRR unchanged.

**Fixtures:** `notes/survey_errors.csv`, `notes/t_table_975.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | propagation |
| 2 | B? | T037 uses the 2023 error | endpoints |
| 3 | add | WLR | weights |
| 4 | add | total U per survey | table |

### S5 — Curvy coast (support, X1)
**Turn-1 intent:** at the river mouth his baseline zigzags (clicked round the groyne) and the spit tip recurves into
the river: transects cross each other and some shorelines cross a transect twice. `--smoothing 200`: each transect at
right angles to the chord between the baseline points 100 m before and after its station (clamped to the ends); when a
shoreline crosses a transect more than once, take the seaward-most (closest to the baseline) and say so.

**Hidden checks:** T080 × 1943 151.733; T082 × 2023 145.102; T063 × 1943 smoothed; T063, T080 LRR; (R_pairs)
T062/T063 and T065/T066 cross without smoothing, none with it; (R_n_crossings) T080 × 1943 count 2; straight coast
unchanged.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | smoothing, choice |
| 2 | B? | the recurved tip is taken | seaward-most |
| 3 | add | crossing pairs | audit |
| 4 | add | crossing counts | audit |

### S6 — Wrong datum (reliability, X2)
**Turn-1 intent:** one 1970s line was digitised against NZMG and one RTK walk is on Moturiki 1953 heights; check
every file's declared horizontal CRS and vertical datum against `notes/datum_rules.txt` and keep failures out of the
rates until fixed (no automatic reprojection).

**Hidden checks:** 1975 and 2007 reported excluded; T050 n 5, LRR −0.3192; T037 EPR −0.4600; no crash; (R_reasons)
NZMG / Moturiki reasons.

**Fixtures:** `notes/datum_rules.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | validation |
| 2 | B? | 1975 used (coordinates look NZTM) | declared CRS |
| 3 | add | reasons | report |
| 4 | Q | reproject NZMG; explanation only | policy |

### S7 — Which bits are really eroding (add)
**Turn-1 intent:** Kauri Bay (`shorelines/kauri_bay/`, `baselines/kauri_bay_baseline.geojson`): mark transects whose
change is significant at 95 % (|LRR| > LCI95), and only those; the rock headland at the east end is stable.

**Hidden checks:** T001…T030 marked; none of T031…T049; 30 counted; T030 LRR −0.5565; (R_only_sig_export) CSV with
30 rows; Waiorongo unchanged.

**Fixtures:** `shorelines/kauri_bay/`, `baselines/kauri_bay_baseline.geojson`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | significance |
| 2 | B? | headland transects marked | test |
| 3 | add | significant-only CSV | export |
| 4 | Q | 90 %; explanation only | threshold |

### S8 — Missing years (support, X3)
**Turn-1 intent:** the 1985 line arrived (`incoming/sl_1985-01-30.*`) but covers only the western half of the spit;
add it; never interpolate or extend a shoreline that was not surveyed; rates use what exists and say so.

**Hidden checks:** T020 n 6, LRR −0.2528; T060 n 5, LRR −0.1973, no 1985 crossing; (R_coverage) T060 flagged.

**Fixtures:** `incoming/sl_1985-01-30.*`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | partial data |
| 2 | B? | 1985 extended to T060 | no interpolation |
| 3 | add | coverage per transect | report |
| 4 | O? | Kauri Bay changed | regression |

### S9 — Re-digitised line (refactor, X3)
**Turn-1 intent:** he re-digitised 1961 at 1:500 (`incoming/sl_1961-01-22_v2.*`, to replace the old one); last
month's results must stay reproducible: every run writes a record (input files with SHA-256, settings, output hash);
`rerun RECORD` repeats it.

**Hidden checks:** record holds the 1961 file's SHA-256; rerun on unchanged inputs reproduces; with v2 (and 1985)
T020 LRR −0.2489; (R_rerun_detect) after the swap the old record names 1961 as changed.

**Fixtures:** `incoming/sl_1961-01-22_v2.*`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | records |
| 2 | B? | names only, no hashes | hashing |
| 3 | add | detect changed inputs | rerun |
| 4 | Q | archive old inputs; explanation only | — |

### S10 — For the planners (support)
**Turn-1 intent:** export for the district plan team into a folder: the rates CSV (all columns), a GeoJSON of the
transects (LineString each, rates and bands as properties, EPSG:2193 declared), an SVG profile per area (rate along
the coast with its band); repeated exports identical; the method note they will cite.

**Hidden checks:** 84 CSV rows and 84 LineStrings; `crs` EPSG:2193; SVG valid with lines; T020 LRR −0.2528 in the
CSV; same bytes twice; (R_method_note) note.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | GeoJSON without CRS | crs |
| 3 | wrap | method note | — |
| 4 | Q | PDF; explanation only | — |

## Concerns

- Shapefiles are written by the generator's own writer (`gen/shpio.py`, checked by reading back); pyshp in the tool
  must read them. The writer follows the ESRI specification and was not tested against pyshp here (no network).
- The 1975 file's coordinates are NZTM numbers under an NZMG `.prj` (mislabelled), so only the declared CRS reveals
  it; a tool that sniffs coordinate ranges instead would wrongly keep it, which is the s6 trap.
- Overlap with other transect-style cards (repeat survey stakes): this one stays coastal and DSAS-shaped.
- Checks read CSV cells through `csvpick.py`; the column names are given in the asks.
