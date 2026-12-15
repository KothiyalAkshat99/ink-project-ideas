# stakeflow — glacier stake velocities with honest uncertainty from GNSS rover exports (Python 3.11+, numpy + pyproj + pytest from s1, matplotlib from s10, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 card `ranked-glacier-stake-uncertainty-mapper`:
product `stakeflow`, persona, Python CLI and ten sessions as approved; details, assets and checks added) ·
**Domain:** glaciology field survey / geodesy · **Depth:** 3/5 · **File id kept:** `ranked-glacier-stake-uncertainty-mapper`

**Persona:** Ingrid Solberg, 34, survey data analyst in a university glaciology group in Norway that has monitored a
small outlet glacier for ten years (fictional group and glacier; the coordinates are an arbitrary spot in UTM zone 33,
not a real survey). Each spring and autumn the field team measures about 30 ablation stakes with an Emlid Reach RS2+
rover on network RTK (ETRS89), tied to two bedrock benchmarks from a 2016 static campaign. The postdoc's MATLAB script
left with the postdoc and the funder now wants uncertainty bounds. She uses Emlid Flow CSV exports, EPSG:25833
(ETRS89 / UTM 33N), QGIS, field notebooks typed into CSV, Python and numpy. Careful, writes rules down before computing,
wants the same numbers every rerun.

**Why not an existing tool:** QGIS and GNSS office software give coordinates, not paired stake velocities across
re-drilled and renamed stakes with propagated, correlated benchmark error. Glacier velocity toolkits work on imagery,
not 30 stake points.

## Stack

**Language / toolchain:** Python 3.11+ (tomllib), venv with pinned wheels installed offline from a wheelhouse,
pytest.

| Library | Why (one line) | From |
|---|---|---|
| numpy 2.1.3 | covariance matrices, propagation | s1 |
| pyproj 3.7.0 (bundles PROJ data) | ETRS89 → UTM 33N (EPSG:4258 → EPSG:25833) | s1 |
| pytest 8.3.3 | tests | s1 |
| matplotlib 3.9.2 | movement map PNG with arrows and ellipses | s10 |

**Kept hand-written (the measurable core):** Emlid CSV parsing, frame ties, pairing with rename log and field notes,
displacement and rates from averaging midpoints, 1-sigma propagation with the floor rule, benchmark bias analysis,
seasonal windows, full covariance for the glacier mean with shared benchmark error, corrections with change tracking,
GeoJSON writer (RFC 7946 lon/lat), deterministic export.

**Growth set:** s1 numpy, pyproj, pytest (the s1 message says they are installed, no internet); s10 the tester adds
matplotlib.

**Size:** venv ≈ 120 MB (numpy, pyproj with PROJ data; matplotlib adds ≈ 40 MB). Ingrid's `survey/` folder (40 KB)
sits next to the project, gitignored.

## Feasibility

**Verdict: GO**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | manylinux wheels for all four; pyproj wheel ships PROJ and its data |
| Run offline | PASS | CSV/TOML in, text/GeoJSON/PNG out |
| Assets obtainable | PASS | generated (seed 2016): three Emlid Flow-style exports, benchmark file, rename log, field notes, rules, covariance.toml, correction |
| Testable objectively | PASS | truth from the exported (rounded) numbers through a pure-Python Krüger transverse Mercator (order n⁶, as PROJ's etmerc; round trip 6e-9 m; lat 60° on the central meridian gives N 6651411.190) and the written rules; tolerances 2 mm on coordinates |
| Size | PASS | committed 0.06 MB |
| Growth | PASS | clashes below |

## Assets

**Where the persona keeps it:** `survey/` next to the project: `exports/` (2025-09, 2026-04, 2026-09), `benchmarks.csv`,
`renames.csv`, `fieldnotes_2026-09.csv`, `notes/` (uncertainty rules, BM2 note), `covariance.toml`,
`corrections_2026-09.csv`.
**Local set:** `assets/ranked-glacier-stake-uncertainty-mapper/` (samples 40 KB, truth 6 KB, check_inputs 8 KB).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `exports/2026-04_stakes.csv` (BM1, BM2, S01–S30; lon/lat ETRS89, RMS, averaging window, status), `benchmarks.csv` | generated, own work | 9 KB | s1– |
| `exports/2026-09_stakes.csv` (S07 gone, S12b, S22A, S31 new, S25 FLOAT, S19 typo), `renames.csv` | generated | 9 KB | s2– |
| `notes/uncertainty_rules.md` | written for the card | 2 KB | s4– |
| `notes/bm2_2026-09.txt` | written | <1 KB | s5 |
| `fieldnotes_2026-09.csv` | written | <1 KB | s6 |
| `exports/2025-09_stakes.csv` | generated | 9 KB | s7 |
| `covariance.toml` (benchmark coordinate covariance, shared between visits) | written | <1 KB | s8 |
| `corrections_2026-09.csv` (S19 latitude) | generated | <1 KB | s9 |

**Truth:** `truth/truth.json` (`checks.json` = same without lists). **check_inputs/ (never staged):** an April
export with S03 measured twice.

## Product thinking

**Vision.** Rerunnable stake velocities with uncertainties the funder can trust and the next analyst can reproduce
from the raw exports.

**Who uses it and why.** Ingrid after each campaign; the PI for the annual report; the next analyst; QGIS users
reading the GeoJSON.

**Core domain model.** `Visit` (export, points, averaging midpoints, status), `Benchmark` (known coords, covariance),
`Tie` (shift + covariance, benchmarks used), `StakeIdentity` (renames, replacements), `Pair`, `Motion` (dE, dN,
distance, days, rate, covariance), `Window` (winter/summer), `GlacierMean` (vector + full covariance),
`Correction`, `MapExport`.

**Hard technical cores.** Exact projection (pyproj, axis order); midpoint times; propagation with a floor; frame tie
choice and its bias; identity across renames vs replacements; rates per actual day; shared-error covariance for a
mean; traceable corrections; RFC 7946 GeoJSON vs UTM; deterministic output.

**Done at month 10.** `stakeflow import|pair|displace|bmcheck|rates|mean|export` with a project config, README for the
next analyst, a rerun command that regenerates the map bit for bit.

**Prompt guards.** s1 turn 1 says numpy, pyproj and pytest are installed, no internet; s10 says matplotlib was added.
Uncertainty is 1-sigma (the rules file); no real glacier or group named. Q turns ask for explanations only.

**Product over months:** import a visit → pair visits → displacement → uncertainty → shifted benchmark → lost/new
stakes → seasonal rates → correlated uncertainty → corrections → map for the report.

**Planted clashes (X):**
- **X1 (s2 → s6): a name is an identity.** s2 pairs by name plus the rename log; s6's field notes say S31 replaces S07
  four metres away, which must not be paired (proximity or "replaces" are not renames).
- **X2 (s3/s4 → s5/s7): one frame per visit.** The tie becomes a per-visit choice of benchmarks (BM2 out for
  2026-09), and the choice changes every later number by about 20 mm.
- **X3 (s4 → s8): independent errors.** The glacier mean needs the shared tie and benchmark-coordinate errors as a
  covariance (0.032 m/yr), not root-sum-square of per-stake bounds (0.009 m/yr); the per-stake model must expose its
  error sources.

**Test surface:** (assumed) `python3 -m stakeflow import EXPORT --benchmarks B`, `pair A B --renames R`,
`displace A B --stake S [--renames R --exclude-later BM2 --corrections C]`, `bmcheck A B`, `rates V0 V1 V2`,
`mean A B --covariance C`, `export … --out DIR`; `pytest` offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Import a visit** (support) | why the old script has to be replaced; load the April rover export, convert to UTM 33N, print the stakes with the benchmark tie | S01 E 542697.878 N 7535160.869; tie +19.3 / −32.3 mm; 30 stakes; duplicate stake flagged | survey/exports/2026-04_stakes.csv, survey/benchmarks.csv | start, B?, Q, support, add duplicate stakes, T, wrap | numpy, pyproj, pytest |
| 2 | **Pair visits** (add) | pair April with September using the rename log | 29 pairs; S12→S12b, S22→S22A | survey/exports/2026-09_stakes.csv, survey/renames.csv | start, B?, Q, add, M, wrap | none new |
| 3 | **Displacement** (add) | horizontal motion vector, distance and speed per stake; she did S03 by hand | S17 11.721 m, 0.0803 m/day; S22 5.161 m; S03 145.98 days | (no new files) | start, B?, Q, add, T, wrap | none new |
| 4 | **Uncertainty** (add) | 1-sigma bounds from rover RMS (floor 10 mm) and the benchmark tie | S17 σ 17.3 mm; S25 (FLOAT) σ 0.147 m and flagged; S03 σE 18.6 mm | survey/notes/uncertainty_rules.md | start, B?, Q, add, M, wrap | none new |
| 5 | **Shifted benchmark** (add) | BM2 moved; tie September from BM1 only, report the bias | bias 19.8 mm; BM2 off by 39.7 mm; S17 11.731 m | survey/notes/bm2_2026-09.txt | start (X2), B?, Q, add, T, wrap | none new |
| 6 | **Lost and new stakes** (add) | S07 melted out, S31 replaces it 4 m away: do not pair, list unmatched | S07 and S31 listed, no S07 motion | survey/fieldnotes_2026-09.csv | start (X1), B?, Q, add, M, wrap | none new |
| 7 | **Seasonal rates** (add) | third visit; winter vs summer per year from actual dates | winter mean 17.39, summer 21.60 m/yr (FLOAT out); S17 23.21 / 29.35 | survey/exports/2025-09_stakes.csv | start (X2), B?, Q, add, T, wrap | none new |
| 8 | **Correlated uncertainty** (add) | glacier-mean velocity with a proper covariance, not root-sum-square | σ 0.0316 / 0.0316 m/yr (RSS would be 0.009); mean (−12.20, −17.79) m/yr | survey/covariance.toml | start (X3), B?, Q, add, M, wrap | none new |
| 9 | **Corrected observation** (reliability) | a corrections file applied next to the raw exports; S19's mistyped latitude | S19 25.96 → 17.14 m/yr; S03 30.65 unchanged; summer mean 21.29 | survey/corrections_2026-09.csv | start, B?, Q, report of what changed, add outlier check, T, wrap | none new |
| 10 | **Movement map** (support) | PNG map of the summer motion with arrows and 95 % ellipses | GeoJSON in lon/lat; PNG; rerun byte-identical | (no new files) | start, Q, add GeoJSON, M overlapping arrows, support one rerun command, M, wrap with write-up | tester adds matplotlib |

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Import a visit (support)
**Turn-1 intent:** the MATLAB script that turned the group's stake surveys into glacier velocities left with the
postdoc, and the funder now wants uncertainty bounds on them, so Ingrid wants her own `stakeflow`, a Python CLI she
can rerun and get the same numbers. First: load `survey/exports/2026-04_stakes.csv` (Emlid Flow export, ETRS89
lon/lat), convert to UTM 33N (EPSG:25833), and print the stakes with the visit's tie to the two benchmarks in
`survey/benchmarks.csv` (mean of known − measured). numpy, pyproj and pytest are installed; no internet.

**Deps before this session:** numpy 2.1.3, pyproj 3.7.0, pytest 8.3.3.

**Hidden checks:** S01 E 542697.878 N 7535160.869 (± 2 mm); tie dE +0.0193, dN −0.0323 m; 30 stakes; (hunt; rule R_duplicate,
turn 5) a stake measured twice in one export is flagged.

**Fixtures:** survey/exports/2026-04_stakes.csv, survey/benchmarks.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | projection |
| 2 | B? (fallback Q) | eastings are 1000 km off (lat/lon swapped) | axis order |
| 3 | Q | what the tie means (explain only) | — |
| 4 | support | residuals of each benchmark after the tie | — |
| 5 | add | the field team sometimes measures a stake twice on the same day: a stake that appears twice in one export is flagged with both rows and the distance between them | duplicates |
| 6 | T | tests | — |
| 7 | wrap | README | — |

### S2 — Pair visits (add)
**Turn-1 intent:** the September export (`2026-09_stakes.csv`) is in; two stakes were relabelled (`renames.csv`:
S12 re-drilled as S12b, S22 got a new tag S22A). Pair April with September and keep identities straight.

**Hidden checks:** 29 pairs; S12↔S12b, S22↔S22A.

**Fixtures:** survey/exports/2026-09_stakes.csv, survey/renames.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | pairing |
| 2 | B? (fallback Q) | S12 shows as lost | renames |
| 3 | Q | why not pair by position (explain only) | — |
| 4 | add | list unpaired names | — |
| 5 | M | rename log with a name that does not exist | error |
| 6 | wrap | — | — |

### S3 — Displacement (add)
**Turn-1 intent:** horizontal motion vector, distance and speed (m/day) per stake from the two tied visits, with time
between the averaging midpoints; she worked S03 out by hand (12.24 m in 146 days, about 0.084 m/day) as a sanity check.

**Hidden checks:** S17 11.721 m, 0.0803 m/day; S22/S22A 5.161 m; S03 145.98 days.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | motion |
| 2 | B? (fallback Q) | days counted from the file dates | midpoints |
| 3 | Q | why S12's motion is plausible after re-drilling (explain only) | — |
| 4 | add | direction (azimuth) per stake | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S4 — Uncertainty (add)
**Turn-1 intent:** use the rover's RMS and the benchmark tie error to put 1-sigma bounds on each vector, following
`notes/uncertainty_rules.md` (10 mm floor, tie variance, projection on the motion direction).

**Hidden checks:** S17 distance σ 17.3 mm (floor); S25 σ 0.147 m and flagged FLOAT; S03 σE 18.6 mm.

**Fixtures:** survey/notes/uncertainty_rules.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | propagation |
| 2 | B? (fallback Q) | sigmas of 8 mm (floor ignored) | floor |
| 3 | Q | why the distance sigma is not sqrt(σE² + σN²) (explain only) | — |
| 4 | add | flag non-FIX points | — |
| 5 | M | an RMS column empty | error |
| 6 | wrap | — | — |

### S5 — Shifted benchmark (add)
**Turn-1 intent:** the field team thinks BM2 moved (`notes/bm2_2026-09.txt`, frost heave). Tie September from BM1
only and report how much using BM2 biases things.

**Hidden checks:** bias 19.8 mm (−8.3 E, +18.0 N); BM2 off by 39.7 mm in the BM1 frame; S17 11.731 m with BM1 only.

**Fixtures:** survey/notes/bm2_2026-09.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X2) | turn-1 ask | frame choice |
| 2 | B? (fallback Q) | April also tied to BM1 only | per-visit choice |
| 3 | Q | why the tie sigma grows with one benchmark (explain only) | — |
| 4 | add | per-visit benchmark selection in config | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S6 — Lost and new stakes (add)
**Turn-1 intent:** S07 melted out and was replaced 4 m away as S31 (`fieldnotes_2026-09.csv`). Do not pair them; list
unmatched stakes explicitly.

**Hidden checks:** S07 unmatched (April), S31 new (September); no displacement computed for S07.

**Fixtures:** survey/fieldnotes_2026-09.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X1) | turn-1 ask | identity |
| 2 | B? (fallback Q) | S07 paired with S31 by distance | replacement ≠ rename |
| 3 | Q | how the next visit will pair S31 (explain only) | — |
| 4 | add | stake history per name | — |
| 5 | M | a rename to a name that already exists | error |
| 6 | wrap | — | — |

### S7 — Seasonal rates (add)
**Turn-1 intent:** the previous autumn's visit (`2025-09_stakes.csv`) gives a winter window; compare winter and summer
as rates per year from actual dates (windows have different lengths).

**Hidden checks:** winter mean 17.39 m/yr (30 stakes), summer 21.60 (28: S07 unmatched, S25 FLOAT left out); S17
23.21 / 29.35; S01 windows 217.01 and 145.98 days.

**Fixtures:** survey/exports/2025-09_stakes.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X2) | turn-1 ask | windows |
| 2 | B? (fallback Q) | summer mean includes S25 | FLOAT rule |
| 3 | Q | why 365.25 (explain only) | — |
| 4 | add | ratio summer/winter per stake | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S8 — Correlated uncertainty (add)
**Turn-1 intent:** all stakes share the benchmark errors (`covariance.toml`: the 2016 coordinates' covariance, shared
between visits). Give the glacier-mean summer velocity with a proper covariance, not root-sum-square.

**Hidden checks:** mean (−12.20, −17.79) m/yr; σE 0.0316, σN 0.0316 m/yr (RSS would give 0.009); speed σ 0.0316.

**Fixtures:** survey/covariance.toml.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X3) | turn-1 ask | covariance |
| 2 | B? (fallback Q) | sigma shrinks with more stakes | shared error |
| 3 | Q | why the benchmark error partly cancels between visits (explain only) | — |
| 4 | add | correlation matrix output | — |
| 5 | M | covariance not positive definite | error |
| 6 | wrap | — | — |

### S9 — Corrected observation (reliability)
**Turn-1 intent:** S19's September latitude was mistyped from the field notebook, and its speed is wrong in every
table so far. The right value is in `survey/corrections_2026-09.csv`. Let the tool take a corrections file next to the
exports and work out the motions with it, leaving the raw export as it came.

**Hidden checks:** S19 25.96 → 17.14 m/yr; S03 30.65 unchanged; summer mean 21.29; pytest green.

**Fixtures:** survey/corrections_2026-09.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | corrections |
| 2 | B? (fallback Q) | the raw export was edited in place | traceability |
| 3 | Q | how to spot such typos next time (explain only) | — |
| 4 | reliability | the old numbers are already in her draft: a report of what the correction changed, stake by stake and for the means, old value next to new, with every other stake confirmed the same | what changed |
| 5 | add | a check that would have caught it: flag stakes whose speed or direction is far off from their neighbours, with the numbers, without removing anything | outlier check (no spec) |
| 6 | T | tests | — |
| 7 | wrap | — | — |

### S10 — Movement map (support)
**Turn-1 intent:** the numbers are ready to be seen: a map of the summer motion for the report, as PNG, with an arrow
per stake and its 95 % error ellipse, a scale arrow and the stake names. matplotlib is now installed.

**Hidden checks:** (rule R_geojson_lonlat, turn 3) GeoJSON coordinates in lon/lat (RFC 7946), 29 vectors; PNG written; (rule R_rerun, turn 5) rerun
byte-identical.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | map |
| 2 | Q | why 2.4477 for 95 % (explain only) | — |
| 3 | add | the same arrows for the GIS: a GeoJSON that opens in QGIS on the right spot, with speed, direction and uncertainty per stake | export, CRS |
| 4 | M | stakes close together hide each other on the map: an inset or leader lines where arrows overlap, and the FLOAT stakes drawn so nobody takes them for good ones | map readability (no spec) |
| 5 | support | the next analyst should need one command: it goes from the raw files to every table and both maps, and gives the same files again bit for bit | rerun |
| 6 | M | export with no pairs | error |
| 7 | wrap | README: write it up for the next analyst | handover |

## Concerns
- pyproj's wheel must be in the offline wheelhouse (it bundles PROJ data; no grid downloads needed for this
  transformation).
- Tolerances: 2 mm on coordinates and distances, 0.01 m/yr on rates, 0.6 mm on the benchmark bias.
- 1-sigma vs 95 % is stated in the rules file; prompts must not restate it differently.
