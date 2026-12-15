# accumulate — flood-zone exposure accumulation for a homeowners book on real FEMA FIRM zones (Rust stable, geo + geojson + csv, rstar from s5, offline, no web)

**Status:** new (new50 carding pass 2026-12-12, from `new-ideas-50/README.md#9`, audit verdict PASS) · **Domain:**
property catastrophe exposure management / reinsurance submissions · **Depth:** 4/5 · **Card id:** `accumulate`

**Persona:** Yesenia Morales, 33, catastrophe exposure analyst at a small Florida homeowners insurer (fictional) whose
book is concentrated on southern Pine Island in Lee County. Before insurance she spent five years at a county GIS
office, so she knows FIRM layers, place boundaries and datum quirks. Each reinsurance renewal the lead reinsurer asks
for accumulation by flood zone; today that is a week of desktop GIS clicking she cannot reproduce. She taught herself
Rust for a side project and likes that IT can run a single binary. Precise, skeptical of any number she cannot trace
to a polygon.

**Why not an existing tool:** QGIS/GDAL can overlay once but do not keep a repeatable, testable pipeline with the
reinsurer's rules; the Oasis LMF tools model losses but expect a clean OED file as input. She wants the operational
accumulation tool between the policy system and the modellers.

## Stack

**Language / toolchain:** Rust stable (2021 edition), one binary crate `accumulate` with a library; `cargo test`.
Crates vendored for offline builds.

| Library | Why (one line) | From |
|---|---|---|
| geo 0.29.3 | polygons, point-in-polygon, distances | s1 |
| geojson 0.24.1 | the zone, place and county layers | s1 |
| csv 1.3.1 + serde 1.0.215 + serde_json 1.0.133 | books, reports, cache | s1 |
| clap 4.5.21 | command line | s1 |
| rstar 0.12.2 | R-tree over polygon envelopes | s5 |

**Kept hand-written (the measurable core):** zone assignment rules (null-zone community outlines, open water, the
boundary rule), the street-range geocoder (until s9), accumulation by zone/place/county/cell, the track-buffer
footprint and loss after deductible, map-vintage comparison, the incremental cache, OED mapping and validation.

**System libraries:** none. **Size:** vendor ≈ 90 MB, target ≈ 700 MB (gitignored); her files 4 MB plus the broker's
110 MB stress file from s5.

## Feasibility

**Verdict: PASS**, checked 2026-12-12.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure-Rust crates, vendored |
| Run offline | PASS | GeoJSON/CSV in, CSV/text out |
| Assets obtainable | PASS | **real** FEMA FIRM zones (Lee County GIS republication, two vintages), Census TIGER 2024 places and 2024 cartographic counties, NHC HURDAT2 best track of Ian; policies synthetic; `gen/reference.py` re-checks zones with a different point-in-polygon method |
| Testable objectively | PASS | zone per policy, integer TIV totals, cent losses |
| Size | PASS | committed 7 MB (samples 3.4 MB + the two zone downloads); the 1M-row file is regenerated |
| Growth | PASS | zones → accumulation → events → rule → scale → second vintage → restructure → incremental → removal → export |

## Assets

**Where the persona keeps it:** `book/` (policy-system extracts), `hazard/` (zone layers), `boundaries/`,
`geocoding/street_ranges.csv` (her own table), `events/`, `notes/`.
**Local set:** `assets/accumulate/` (this repo).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `hazard/lee_firm_flood_zones_2025.geojson` (59 polygons; VE, CAZ, AE, X (shaded), X, OPEN WATER, and community outlines with an empty FLD_ZONE) | **real**: Lee County GIS "FIRM Flood Zones" (FEMA FIRM data; county public-information resource), cut to −82.12…−82.04 E, 26.50…26.56 N | 1.4 MB | s1–s10 |
| `hazard/lee_firm_flood_zones_precoastal_2022-11-16.geojson` (older schema: FLD_AR_ID, BFE_ELEV, AR_REVERT ...) | **real**: Lee County GIS "FIRM Flood Zones (Pre-Coastal Study - 11/16/2022)", same cut | 0.3 MB | s6 |
| `boundaries/tiger2024_places_pine_island.geojson`, `boundaries/cb2024_counties_lee_collier_charlotte.geojson` | **real**: US Census TIGER/Line 2024 places (FL), 2024 cartographic boundary counties 1:500k; public domain | 0.1 MB | s2 |
| `events/ian_2022_best_track.csv` (8 fixes, 28–29 Sep 2022) | **real**: NHC HURDAT2 (AL092022), public domain | 0.3 KB | s3 |
| `book/pine_island_book_2025-12-31.csv` (6 000 policies; 400 with address only) | synthetic, placed inside real zones | 0.6 MB | s1–s7 |
| `geocoding/street_ranges.csv` (24 street segments, her table) | synthetic | 1.6 KB | s2 (planted), s9 removed |
| `events/footprint_rules.txt`, `notes/reinsurer_submission_guidelines_2026.txt`, `notes/oed_location_fields.csv`, `notes/README_pine_island.txt` | written by the generator (OED field names from the OED standard) | 3 KB | s3, s4, s10 |
| `book/boundary_locations_2026-01.csv` (12 locations exactly on shared vertices of two zones) | synthetic on real vertices | 1.4 KB | s4 |
| `book/broker_stress_1m.csv` (1 000 000 rows) | synthetic, regenerated (gitignored) | 110 MB | s5 |
| `book/pine_island_book_2026-02-28.csv` (60 moved, 50 revalued, 30 cancelled, 40 new), `book/pine_island_book_2026-03-31.csv` + `notes/inspection_coordinates_2026-02.csv` (120 inspected locations) | synthetic | 1.3 MB | s8, s9, s10 |
| `check_inputs/oed_location_with_errors.csv` | synthetic, never staged | 0.4 KB | s10 |
| `truth/accumulate.json` | generator; zone counts re-checked by `gen/reference.py` | 20 KB | all |

## Product thinking

**Vision.** One command turns the month's policy extract into the reinsurer's accumulation exhibit and the modellers'
OED file, with every location's zone explainable from a named polygon and rule.

**Who uses it and why.** Yesenia runs it monthly and at renewal; the CFO reads the concentration report; the
reinsurance broker and the reinsurers' cat teams read exhibits and OED files.

**Core domain model.** `Policy` (id, location or address, TIV building/contents, deductible), `ZoneLayer` (vintage,
schema mapping, polygons), `Assignment` (zone, how located, boundary flag), `Accumulation` (by zone, place, county,
cell), `Footprint` (track + bands + damage ratios), `Cache` (per-policy assignment keyed by location and layer).

**Hard technical cores.** Robust point-in-polygon with holes and multipolygons, points on shared vertices, empty-zone
features; distance to a polyline on the sphere; exact integer/cent arithmetic; a million points in under a minute;
two schemas mapped to one zone vocabulary; incremental recomputation that equals a full run; OED field rules.

**Done at month 10.** Monthly runs in seconds, reinsurer's rules applied and listed, map vintages compared, no
geocoder guesses, OED export validated; README describes every rule.

**Prompt guards.** Files are in the project folder; crates are vendored; no network, no geocoding service. Prompts quote
what Yesenia sees (a policy row, a reinsurer email, a number from last year's exhibit), never truth.

**Planted clashes (X):**
- **X1 (s1 → s4): a point is in one polygon.** s1's natural loop takes the first containing polygon; the reinsurer's
  s4 rules demand exactly one zone with a hazard order on boundaries, and reconciliation to the book total.
- **X2 (s2 → s9): her geocoder.** In s2 she asks to place address-only policies with her street-range table; in s9 the policy system starts carrying the inspection vendor's rooftop coordinates, the street table is superseded, and she removes it.
- **X3 (s5 → s8): fast vs incremental.** The s5 index makes full runs fast; s8's cache must give identical totals to a
  full run when only some policies changed.

**Test surface (GUESSES until built):** `accumulate assign --book F --zones Z`, `accumulate accumulate --book F...
--zones Z --places P --counties C`, `accumulate event --track T --shift-lat D`, `accumulate compare-maps --current Z
--older Z`, `accumulate accumulate --cache DIR`, `accumulate export-oed`, `accumulate validate-oed F`; `cargo test`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Policies into flood zones** (add) | why she wants the tool; load the book and the county's FIRM zones; list each located policy with its zone | probes per zone; VE count; community outlines with empty FLD_ZONE are not zones | `book/pine_island_book_2025-12-31.csv`, `hazard/lee_firm_flood_zones_2025.geojson`, `notes/README_pine_island.txt` | B MultiPolygon holes, Q open water, add zone counts, add trace one policy to its polygon | geo, geojson, csv, serde, clap |
| 2 | **Accumulation report and her geocoder** (add, X2 planted) | total insured value per flood zone for the whole book | zone/place totals; top cell; geocoded probes | `boundaries/`, `geocoding/street_ranges.csv` | add place and county totals, B Cape Coral place, add geocoder for address-only policies, add top cells, Q county file | none new |
| 3 | **Ian's track and what-ifs** (add) | Ian's best track against today's book: exposed TIV, gross and net loss | Ian net 844 033 090.00; shifted net; % deductibles | `events/` | B km vs degrees, B % deductible, add shifted track, add loss breakdown, Q | none new |
| 4 | **One zone per location** (fix) | the reinsurer's boundary rule (higher hazard, counted once) and 12 surveyed locations on zone lines | boundary locations in the higher zone; totals reconcile | `notes/reinsurer_submission_guidelines_2026.txt`, `book/boundary_locations_2026-01.csv` | B? double count, add unmapped line and reconciliation, add boundary list, Q | none new |
| 5 | **A million locations in under a minute** (optimise) | the broker's 1M-row stress file in under a minute, same numbers | under 60 s; totals exact | `book/broker_stress_1m.csv` | L memory, O probes changed, add several books in one run | rstar |
| 6 | **The 2022 map next to the 2025 map** (support) | read the pre-coastal-study vintage (other schema), same zone codes, change report | VE→CAZ 390, AE→VE 97 | `hazard/lee_firm_flood_zones_precoastal_2022-11-16.geojson` | B schema mapping, Q X zones missing in 2022 | none new |
| 7 | **Exposure, index and reports apart** (refactor) | the code grew into one module; separate exposure model, spatial index, reporting; outputs identical | totals and event loss unchanged | none new | O? output drift, Q module boundaries | none new |
| 8 | **Only redo what changed** (optimise) | monthly refresh: cache zone assignments, redo moved/new only | totals equal a full run; 100 redone | `book/pine_island_book_2026-02-28.csv` | B stale cache for moved policy, Q cache key | none new |
| 9 | **Coordinates or nothing** (remove, X2) | the policy system now carries the inspection vendor's coordinates; remove the geocoder, list ungeocoded | 279 listed; unlocated TIV line; totals without guesses | `notes/inspection_coordinates_2026-02.csv`, `book/pine_island_book_2026-03-31.csv` | B silent drop, Q keep the table?, wrap | none new |
| 10 | **OED export for the modellers** (support) | OED location file per her field list, one row per located policy | required fields; codes; 0.02 % deductibles; bad file rejected | `notes/oed_location_fields.csv` | B % deductible, add validator, add control sheet, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job.

### S1 — Policies into flood zones (add)
**Turn-1 intent:** every renewal the lead reinsurer asks Yesenia for the book's insured values by flood zone, and
today that is a week of desktop GIS she cannot reproduce; she wants her own Rust tool, `accumulate`, that can show
where every number came from. First step: read the policy extract (`book/pine_island_book_2025-12-31.csv`) and the
county's FIRM zones (`hazard/lee_firm_flood_zones_2025.geojson`) and list each policy that has coordinates with its
flood zone (FLD_ZONE).

**Deps before this session:** geo 0.29.3, geojson 0.24.1, csv 1.3.1, serde 1.0.215, serde_json 1.0.133, clap 4.5.21.

**Hidden checks:**
- Four probe policies (VE, CAZ, AE, X (shaded)) in the right zone.
- (rule R_zone_counts, turn 4) VE count 905.
- Community outline polygons (FLOODZONE "City of Sanibel" etc., FLD_ZONE empty) are not reported as zones.
- `cargo test` passes.

**Fixtures:** `book/pine_island_book_2025-12-31.csv`, `hazard/lee_firm_flood_zones_2025.geojson`, `notes/README_pine_island.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | point in polygon |
| 2 | B? (fallback Q) | some policies show "City of Sanibel" as zone | empty zones |
| 3 | Q | what OPEN WATER means for a house (explain only) | data |
| 4 | add | how many policies sit in each zone, as a short summary and a CSV she can paste into the renewal file | zone counts |
| 5 | add | trace one policy: she gives a policy number and sees the polygon it fell in (OBJECTID, FLOODZONE label, static base flood elevation where there is one) | explainability (no spec) |

### S2 — Accumulation report and her geocoder (add, X2 planted)
**Turn-1 intent:** first number the reinsurer asks for: total insured value (building + contents) per flood zone, for
the whole book, from the zones the tool already assigns, as a table on screen and a CSV.

**Hidden checks:**
- AE/VE/CAZ totals.
- (rule R_places, turn 2) St. James City total.
- (rule R_cells, turn 5) top cell 26.53,−82.10.
- (rule R_geocoder, turn 4) geocoded probes land in their zones.

**Fixtures:** `boundaries/tiger2024_places_pine_island.geojson`, `boundaries/cb2024_counties_lee_collier_charlotte.geojson`, `geocoding/street_ranges.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | TIV per zone |
| 2 | add | the reinsurer also wants it by Census place and by county (`boundaries/`): TIV and policy count for each | point in place and county polygons, totals |
| 3 | B? (fallback Q) | one policy in "Cape Coral" | place polygons over water |
| 4 | add | the zone totals are short of the book: 400 older policies have only a street address. Place them with her street-range table (`geocoding/street_ranges.csv`), interpolating by house number along the segment, and mark which policies were placed that way | geocoder |
| 5 | add | the top 10 concentrations by 0.01-degree cell, with TIV, policy count and the zones in each cell | cells |
| 6 | Q | county from the generalized 1:500k file (explain only) | data quality |

### S3 — Ian's track and what-ifs (add)
**Turn-1 intent:** the reinsurer wants to see what Hurricane Ian would do to today's book: from its best track
(`events/ian_2022_best_track.csv`) and the distance bands, damage ratios and deductible rules in her notes
(`events/footprint_rules.txt`), the exposed TIV, the gross loss and the loss after deductible for the storm as it
really ran.

**Hidden checks:**
- Ian: exposed 5 706 289 000, gross 900 702 540.00, net 844 033 090.00 (with geocoded policies).
- (rule R_whatif, turn 3) shifted south: net 1 888 735 760.00.

**Fixtures:** `events/ian_2022_best_track.csv`, `events/footprint_rules.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | distance to polyline |
| 2 | B? | "2%" deductibles read as 2 dollars | parsing |
| 3 | add | the first question back is always "and if it had come closer?": run the same event with the whole track moved 0.10° south, and show both runs side by side with the difference | what-if |
| 4 | add | where the loss comes from: exposed TIV, gross and net per distance band and per flood zone, adding up to the event total, plus the 20 largest single losses | loss breakdown (no spec) |
| 5 | Q | sphere vs ellipsoid (explain only) | method |

### S4 — One zone per location (fix)
**Turn-1 intent:** the lead reinsurer's guidelines for the 2026 renewal arrived
(`notes/reinsurer_submission_guidelines_2026.txt`). Start with the boundary rule, number 2: a location on the line
between two zones is counted once, in the zone with the higher hazard. She had 12 homes surveyed that sit exactly on
zone lines (`book/boundary_locations_2026-01.csv`); count them together with the book.

**Hidden checks:**
- Each boundary location in the higher of its two zones; listed as boundary locations.
- Totals with the survey: AE 3 987 862 000, VE 937 981 000, reconciling to the book TIV.

**Fixtures:** `notes/reinsurer_submission_guidelines_2026.txt`, `book/boundary_locations_2026-01.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (fix) | turn-1 intent | boundary rule |
| 2 | B? | a surveyed location appears in no zone | vertex ray casting |
| 3 | add | the totals must tie out, as guideline 1 says: nothing dropped, an "unmapped" line for locations outside every polygon, open water on its own line, and a last line that compares the sum with the book total | reconciliation |
| 4 | add | guideline 4, the list for the reinsurer: every location that sits on a zone boundary, with its two zones, the one it was counted in and its TIV | boundary list (no spec) |
| 5 | Q | why the higher hazard (explain only) | rule |

### S5 — A million locations in under a minute (optimise)
**Turn-1 intent:** the broker ran a stress test with a million-row file in our format (`book/broker_stress_1m.csv`)
and wants the accumulation; the current run would take far too long. Index the zone polygons (rstar is vendored) so
the accumulation finishes in under a minute, with the same numbers.

**Deps before this session:** rstar 0.12.2.

**Hidden checks:** under 60 s; AE total and book total exact; small-book probes unchanged.

**Fixtures:** `book/broker_stress_1m.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | index |
| 2 | L | IT runs it on a small virtual machine and memory climbs past 2 GB on the big file: keep it flat however long the book is | streaming |
| 3 | O? | a probe changed zone | envelope test |
| 4 | add | the broker sends several books at once: take a folder of files in one run, with a line per file (rows, TIV, seconds) and the combined accumulation | several books, progress (no spec) |

### S6 — The 2022 map next to the 2025 map (support)
**Turn-1 intent:** the reinsurer wants to see how the 2025 coastal study moved the book: read the pre-coastal-study
layer (`hazard/lee_firm_flood_zones_precoastal_2022-11-16.geojson`, older field layout) mapped to the same zone codes,
and report policies moving between zones.

**Hidden checks:** VE→CAZ 390, AE→VE 97; a VE→AE probe shows both zones.

**Fixtures:** `hazard/lee_firm_flood_zones_precoastal_2022-11-16.geojson`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | schema mapping |
| 2 | Q | the 2022 layer has no X polygons here (explain only) | data |
| 3 | add | TIV moved between zones | report |

### S7 — Exposure, index and reports apart (refactor)
**Turn-1 intent:** five features later, policy parsing, geometry and reporting are tangled in one module and the
cache she is planning needs clean seams: separate the exposure model, the spatial index and reporting, every output
byte-identical.

**Hidden checks:** zone totals and the Ian loss unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | structure |
| 2 | O? | the event report's column order changed | drift |
| 3 | Q | where the boundary rule lives (explain only) | design |

### S8 — Only redo what changed (optimise, X3)
**Turn-1 intent:** the monthly refresh (`book/pine_island_book_2026-02-28.csv`) changes a few percent of policies;
cache zone assignments per policy and redo only moved and new ones, totals identical to a full run.

**Hidden checks:** AE 3 983 598 120 and book total; 100 policies redone (60 moved + 40 new).

**Fixtures:** `book/pine_island_book_2026-02-28.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | cache |
| 2 | B? | a moved policy keeps its old zone | cache key |
| 3 | Q | cache invalidation when the zone layer changes (explain only) | design |

### S9 — Coordinates or nothing (remove, X2)
**Turn-1 intent:** from March the policy system takes rooftop coordinates from the inspection vendor's feed (first batch: `notes/inspection_coordinates_2026-02.csv`, 120 homes, already in the March extract), and the rest of the address-only homes are booked for inspection before the June renewal. The street-range table is superseded: remove the geocoder she added in s2; policies need coordinates; list the
ungeocoded policies and their TIV instead (`book/pine_island_book_2026-03-31.csv`).

**Hidden checks:** 279 ungeocoded listed; unlocated TIV line (280 172 680); AE total without guesses.

**Fixtures:** `notes/inspection_coordinates_2026-02.csv`, `book/pine_island_book_2026-03-31.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 intent | removal |
| 2 | B? | ungeocoded policies vanish from the total | reconciliation |
| 3 | wrap | README and changelog | — |

### S10 — OED export for the modellers (support)
**Turn-1 intent:** the broker's modellers want an OED location file instead of our own CSV. Her field list with the
mappings is `notes/oed_location_fields.csv`: write the book out that way, one row per located policy, with our zone in
FloodZone.

**Hidden checks:** required columns; occupancy codes 1051/1055; % deductibles as type 2 with 0.02; the bad file
(USA, FLD, latitude 126.53, missing AccNumber) rejected with each problem named.

**Fixtures:** `notes/oed_location_fields.csv`; check-only `check_inputs/oed_location_with_errors.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | 2% written as 2 | deductible mapping |
| 3 | add | the modellers bounce files for small mistakes, and other people send her OED files too: a validator that checks any OED location file against her field list and names every problem with its row and field | rules |
| 4 | add | a control sheet to go with the export: locations and building and contents TIV by flood zone and by occupancy, read back from the OED file and compared with the accumulation | export ties out (no spec) |
| 5 | wrap | README | — |

## Concerns

- **Real data, licences:** the FEMA FIRM content is public domain; Lee County republishes it as a public-information
  resource with a disclaimer (kept in ASSETS.md). TIGER/cartographic boundaries and HURDAT2 are public domain. FEMA's
  own NFHL services were not reachable from here, so the county copy is used.
- **Small area, not small county:** Lee is a large county; the audit's "small coastal counties" is honoured by cutting
  to one 8 × 7 km window (southern Pine Island). County accumulation is therefore one county; places split the book.
- **The 1M-row file** is the 5 600 located policies repeated with value multipliers (the broker's stress method) and
  is regenerated, not committed.
- **Geocoder plant:** asked for in s2, turn 4; removed in s9 once the policy system carries the inspection vendor's coordinates (a system change, not an incident).
- **No fix presumes a bug:** s4 brings the reinsurer's new guidelines and a survey of boundary locations.
- The s4 exact-vertex locations are real FIRM polygon vertices shared by two zones.
