# unmix — field-season late-blight survey on hyperspectral flights, built on spectral unmixing (Python 3.12, numpy/scipy, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#22`, audit verdict REWORK, all fixes
applied: H10 replaced by H2, H13 and H5 given targets, H6 is peak RSS from `/usr/bin/time -v` (not `ulimit -v`),
BLAS pinned to one thread per worker for H5, data from USGS splib07 only) · **Domain:** precision agriculture /
remote sensing · **Depth:** 4/5 · **Card id:** `unmix`

**Persona:** Femke Wouters (she), 34, remote-sensing scientist in the crop-health group of an applied plant research
institute in Wageningen (fictional, unnamed). Her current project is a three-year late-blight (*Phytophthora
infestans*) survey for a potato cooperative in the Noordoostpolder: a contractor flies an airborne HyMap-class
imaging spectrometer over the cooperative's block every week from late June to haulm killing, and Femke turns each
flight into a blight score per field for the growers and their crop advisor. She has a PhD in imaging spectroscopy,
knows linear mixing models, endmember variability and the USGS spectral library by heart, and has written numpy
since her thesis; until now the survey ran from a Jupyter notebook she re-ran by hand each Tuesday night. What she
has never had to do is make code that other people run, that keeps a season's history honest, or that copes with a
file bigger than her laptop's memory: her instinct is `np.fromfile` and a full array, and she trusts a float sum
without thinking about the order it ran in.

**Why not an existing tool:** HySUPP (MIT, 20 unmixing methods), PySptools (N-FINDR, FCLS, NNLS) and Spectral Python
do the per-pixel maths, and she will still write her own FCLS on scipy's NNLS. None keeps versioned endmember
libraries, per-field abundance history across a season, flight-to-flight comparisons, a Dutch growers' report or
an explanation of each field's number. Blight scouting tools in the trade use vegetation indices or trained
classifiers; unmixing toward a necrotic (non-photosynthetic) leaf endmember is Femke's method and her paper.

## Stack

**Language / toolchain:** Python 3.12, a venv with wheels from `vendor/wheels` (`pip install --no-index`). Package
`unmix` with a console script `unmix` (argparse sub-commands), tests with pytest. The season store is SQLite
(`sqlite3`, stdlib).

| Package (pinned) | Why (one line) | From |
|---|---|---|
| `numpy==2.1.3` | cubes as memory maps, per-pixel algebra | s1 |
| `scipy==1.14.1` | `scipy.optimize.nnls` under her fully constrained least squares | s1 |
| `shapely==2.0.6` | field polygons with holes, the 10 m inward buffer | s1 |
| `pytest==8.3.4` | tests | s1 |
| `threadpoolctl==3.5.0` | pin BLAS/OpenMP to one thread inside each worker | s9 |

**Kept hand-written (the measurable core):** the ENVI header reader and BIL/BSQ access, the splib07 ASCII reader
(with deleted channels), band selection, FCLS, pixel-to-field membership, the season store and its incremental
update, shadow screening, the explanation and pixel export, the worker split and deterministic reduction, the
Dutch report, RD→WGS84 and the FMS GeoJSON.

**No GDAL/rasterio, no pyproj** (the RD approximation formulas are Femke's choice for field scale). **System
libraries:** none. **Size:** vendor ≈ 70 MB of wheels, .venv ≈ 250 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Python 3.12 on jade; manylinux wheels for numpy, scipy, shapely, threadpoolctl |
| Run offline | PASS | files in, CSV/GeoJSON/text out |
| Assets obtainable | PASS | USGS splib07 (public domain, convolved to the HyMap2 2014 bands) + generated cubes |
| Testable objectively | PASS | cubes are integer mixtures of known abundances; a reference FCLS recovers every field within 0.22 points |
| Size | PASS | 2.2 MB committed; six season flights (116 MB) and one 2.06 GB flight line regenerate from `gen/build_all.py` |
| Growth | PASS | one flight → season + report → library versions → full line → incremental → shadow → explain → AVG removal → workers → FMS |

## Assets

**Where the persona keeps it:** `flights/` (the contractor's ENVI deliveries; `flights/full/` for the whole line),
`fields/` (the cooperative's parcel file in RD New), `library/v1`, `library/v2` (her endmember versions),
`notes/` (her processing rules, the report agreement, the scouting round, the AVG letter, the FMS spec).
**Local set:** `assets/unmix/` (see `ASSETS.md`): 2.2 MB committed, 116 MB season flights + 2.06 GB flight line
regenerated (`python3 -I gen/build_all.py [--full]`, numpy needed, integer arithmetic only).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| splib07 HyMap2-2014 convolved spectra: lawn grass (canopy), golden dry grass (necrotic), dry marsh sediment (soil), wet sand (wet soil), wavelengths + FWHM | USGS Spectral Library v7, DS 1035, public domain | 15 KB | s1, s3 |
| Six weekly flights, 240 × 320 px, 126 bands, int16 BIL + ENVI header (RD New map info, `bbl`, `data ignore value`) | generated mixtures of the splib07 spectra | 6 × 19.4 MB, not committed | s1–s3, s5, s6 |
| Full flight line 07 of 15 July, 1,280 × 6,400 px (100 blocks of 16 fields) | generated, the F04 clip is an exact window of it | 2.06 GB, not committed | s4 |
| Field file (16 Emmeloord-block fields + one never flown; L-shape, farmyard hole, two fields off the clip edge), region file (1,600 fields) | generated, fictional growers | 0.4 MB | s1, s4 |
| Femke's notes, report agreement, scouting round, AVG letter, FMS import spec | written for the card | 8 KB | s1, s2, s6, s8, s10 |
| `check_inputs/broken/` (an interrupted copy, a header without wavelengths) | generated, never staged | 1.6 MB | s1 hunts |
| `truth/` (per-field and per-flight tables, region table, pixel lists, FMS values) | generator | 0.15 MB | all checks |

## Product thinking

**Vision.** Every Tuesday morning the cooperative's advisor opens one report and knows which fields are getting
worse; every number in it can be traced to pixels, a library version and a flight, and re-running last month gives
last month's numbers.

**Who uses it and why.** Femke runs it weekly; a PhD student re-runs old seasons for the paper; the advisor reads
the report; the farm-management system receives a GeoJSON.

**Core domain model.**
- `Flight` (id, date, cube, header facts, valid pixels), `Library` (version, roles → splib07 spectra, record
  numbers), `Field` (perceel id, polygon with holes in RD, crop, variety).
- `FieldScore` (field, flight, library version, pixels used, exclusions by reason, canopy/necrotic/soil %, affected
  pixels), `Change` (field, flight, previous scored flight, Δ, signal).
- `Season` store (flights added, scores, changes) and its incremental update.

**Hard technical cores.** FCLS on a masked band set; exact pixel membership with holes and an inward buffer; a 2 GB
cube streamed in chunks with per-field accumulators that survive chunk edges; an incremental season that recomputes
only what a new flight touches and still equals a full rebuild; lineage from a score back to pixels and spectra;
byte-identical results across worker counts; RD→WGS84 and area centroids with holes.

**Done at month 10.** `unmix` scores a flight per field, keeps the season with versioned libraries, streams full
flight lines, updates incrementally, screens shadow, explains any number, keeps growers' personal data out, runs on
four workers with identical results, and delivers to the FMS.

**Prompt guards.** Turn 1 of every session names the files and says packages come from `vendor/wheels`. Prompts
quote what Femke sees (a header line, a scout's note, the AVG letter, a stats line), never truth values.

**Planted clashes (X):**
- **X1 (s2 → s8): grower contacts in the report.** In s2 the report agreement wants teler and telefoon on every row
  so the advisor can call straight away; in s8 the cooperative's privacy officer invokes AVG data minimisation after
  a grower complained. The contacts leave the report, every export and the season store; the parcel file keeps them
  but the tool stops reading them.
- **X2 (s1 → s3): one library baked in.** The F03 flight after a 31 mm shower makes wet soil look like blight under
  v1; library v2 adds wet soil, and v1 results must stay reproducible for what the growers were told in June.
- **X3 (s2 → s5): the season recomputed from scratch.** Weekly flights and the full-line deliveries make a full
  rebuild per flight too slow; the update becomes incremental and must equal the rebuild.
- **X4 (s1 → s6): every pixel with data is scored.** The 29 July cumulus shadow inflates scores; screening applies
  to all flights, old ones included.

**Test surface (GUESSES until built):** `unmix flight HDR --fields F --library DIR [--csv]`,
`unmix season --store S add HDR... [--stats]`, `season table|changes|report`, `unmix line HDR --fields F`,
`unmix explain FIELD FLIGHT`, `unmix pixels FIELD FLIGHT -o CSV`, `unmix reprocess --workers N`,
`unmix fms -o FILE`; `pytest`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **First flight, field scores** (add) | ENVI reader, splib07 library v1, band mask, FCLS per pixel, fields from RD GeoJSON with her membership rule, per-field table | necrotic % per field; exact pixel counts (L-shape, farmyard hole, clip edge); EM-047 not in flight; affected ha | `flights/2025-06-24_F01.hdr/.bil`, `fields/percelen_2025.geojson`, `library/v1/`, `library/*_wavelengths_126ch.txt`, `notes/verwerkingsregels.txt` | B deleted channel, B bbl ignored, add affected ha, B hunt truncated cube | numpy, scipy, shapely, pytest |
| 2 | **Season history and the growers' report** (add; X1, X3 planted) | SQLite season store, per-field history, change against each field's previous flight, UITBREIDING signal, Dutch weekly report with teler/telefoon | F01–F02 table; changes; `;` + decimal comma + dd-mm-jjjj; contacts on the row | `flights/2025-07-01_F02.*`, `notes/weekrapport_formaat.txt` | add signal, B decimal point, Q what advisor reads | none new |
| 3 | **Library v2 after the rain** (add; X2) | library versions; every score records its version; F03's wet fields scored with v2; v1 still reproducible | F03 with v2 within 0.5; no false UITBREIDING; v1 F01 unchanged | `flights/2025-07-08_F03.*`, `library/v2/` | B wet-sand deleted channels, O v1 changed | none new |
| 4 | **The full flight line** (optimise, **H6**) | stream the contractor's 2.06 GB unclipped line under 1 GB peak RSS with the 1,600-field region file | peak RSS ≤ 1 GB; region scores = clip truth; F04 clip unchanged | `flights/full/2025-07-15_vlieglijn07.*`, `flights/2025-07-15_F04.*`, `fields/percelen_regio_vlieglijn07.geojson` | B OOM, B field split by chunk, O clip changed | none new |
| 5 | **Only what the new flight touches** (refactor, **H2**) | incremental season update with `--stats` counters; F05 (east half only) recomputes only its 8 fields; equals a rebuild | stats 1 / ≤38,400 / 8; rerun 0 / 0; table = truth = rebuild | `flights/2025-07-22_F05.*` | B west fields lose history, W counter lies | none new |
| 6 | **Cumulus shadow on F06** (reliability, fix; X4) | scout's report vs F06 scores; screen dark pixels (shadow/water) and refuse fields under 50 % coverage, on every flight | F06 scores/status; pixel counts; changes skip EM-039 | `flights/2025-07-29_F06.*`, `notes/scouting_2025-07-30.csv`, `notes/screening_regels.txt` | O old flights changed, B 50 % on clip-edge fields | none new |
| 7 | **Why this number** (add, **H13**) | `explain FIELD FLIGHT` (pixels used, exclusions by reason, library version, splib07 records) and a pixel export | EM-040 2,592 / 1,152 / 512 / v2; record numbers; pixel lists for EM-040 (shadow) and EM-041 (farmyard) | none new | B off-by-one line/sample, add records | none new |
| 8 | **Grower contacts out** (remove; X1) | AVG letter: no names, phones or e-mails in reports, exports or the store; purge what is stored | report and explain free of contacts; EM-033 row kept | `notes/avg_verzoek_2025-08-06.txt` | O report columns shift, Q what stays in the parcel file | none new |
| 9 | **Four workers, same bytes** (optimise, **H5**) | `reprocess --workers N` over the season; BLAS pinned to one thread per worker; archive table identical at 1 and 4 | 1 worker = truth; 4 workers same-as 1 (tol 0); twice identical | none new | B last-digit drift, B row order | threadpoolctl |
| 10 | **Delivery to the farm-management system** (support) | FMS GeoJSON in WGS84 (RD approximation), latest scored flight, trend, area centroid with holes | centroids within 0.00008°; dates + trend; index; polygons in degrees, lon/lat order | `notes/fms_import_spec.txt` | B centroid ignores hole, B lat/lon swapped | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps.

**Turn size:** each turn is a 10–15 minute job (a reader, a solver, a store, a report with tests). Python asks are
sized by scope: no turn is "add a flag".

### S1 — First flight, field scores (add)
**Turn-1 intent:** Femke starts `unmix` as a package with a CLI: read the contractor's ENVI header and BIL cube
(`flights/2025-06-24_F01.hdr`, int16 reflectance × 10000, 126 HyMap bands, `bbl`, `data ignore value`, RD New map
info), read library v1 (`library/v1/library.txt` maps roles to splib07 ASCII files; the wavelength file sits in
`library/`), unmix every pixel with fully constrained least squares over the bands her rules allow
(`notes/verwerkingsregels.txt`), assign pixels to the fields of `fields/percelen_2025.geojson` by her rule (centre
inside, holes are not field, at least 10 m from every boundary) and print one row per field: pixels used, canopy,
necrotic and soil %, coverage.

**Hidden checks:**
- Necrotic % per field within 0.5 points of truth (FCLS over bbl=1 bands without splib07's deleted channel 122).
- Exact pixel counts: the L-shaped EM-036, EM-041 with its farmyard hole, EM-034/EM-046 cut by the clip edge.
- EM-047 (6 km away) is "not in flight", not 0 %.
- (R_affected) affected area in ha for the two early foci.
- (hunt) an interrupted cube copy and a header without wavelengths do not crash.

**Fixtures:** `flights/2025-06-24_F01.hdr`, `flights/2025-06-24_F01.bil`, `fields/percelen_2025.geojson`,
`library/v1/library.txt` + its three splib07 files, `library/s07_HY14_HyMap2_Alaska2014_wavelengths_126ch.txt`,
`library/s07_HY14_HyMap2_Alaska2014_bandpass_(FWHM)_126ch.txt`, `notes/verwerkingsregels.txt`; check-only
`check_inputs/broken/2025-07-01_F02_truncated.hdr`, `check_inputs/broken/no_wavelengths.hdr`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | reader + library + FCLS + fields | scores |
| 2 | add | affected area per field (pixels ≥ 0.20, ha) | R_affected |
| 3 | B? | "the scores are nonsense around 2.44 µm" (deleted channel used) | band mask |
| 4 | B? | "EM-041 includes the farmyard" | holes |

### S2 — Season history and the growers' report (add; X1, X3 planted)
**Turn-1 intent:** a season store (SQLite) that flights are added to; the season table per field and flight; the
change per field against that field's own previous scored flight; and the weekly growers' report by the agreement in
`notes/weekrapport_formaat.txt`: semicolons, decimal comma, dd-mm-jjjj, UTF-8 with BOM, teler and telefoon from the
parcel file on every row so the advisor can call the grower from the report, and the UITBREIDING signal (≥ 2.0
points and a growing affected area). Rebuild the season from all its flights each time a flight is added: there are
only two so far.

**Hidden checks:**
- Season table F01–F02 within 0.5 points.
- (R_signal) change per field; no UITBREIDING below 2 points.
- Report header and row format (`EM-033;…;F02;01-07-2025;3,x;`).
- Contacts on the row (removed in s8; the spec accepts either state).

**Fixtures:** `flights/2025-07-01_F02.hdr`, `flights/2025-07-01_F02.bil`, `notes/weekrapport_formaat.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | store + table + changes | history |
| 2 | add | the signal rule | R_signal |
| 3 | B? | "Excel puts everything in one column" | separator / BOM |
| 4 | Q | what the advisor reads first (explain only) | judgement |

### S3 — Library v2 after the rain (add; X2)
**Turn-1 intent:** F03 (`flights/2025-07-08_F03.hdr`) was flown the morning after 31 mm of rain; eight eastern
fields jumped by about five points with no blight on the ground. Femke made library v2 (`library/v2/`, wet soil
from splib07 added). Library versions become first-class: every score records the version that made it, a season
can be rebuilt with a chosen version, and v1 must still reproduce June's numbers.

**Hidden checks:**
- F03 with v2: all fields within 0.5 points (v1 overstates the wet fields by 4–5.4).
- Season F01–F03 with v2, library column v2.
- (R_signal) no UITBREIDING on 8 July.
- v1 on F01 unchanged.

**Fixtures:** `flights/2025-07-08_F03.hdr`, `flights/2025-07-08_F03.bil`, `library/v2/library.txt` + four splib07
files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | versions | library |
| 2 | B? | "v2 gives NaN" (wet sand's deleted channels 62–64, 122–125) | band mask per library |
| 3 | O? | "June's numbers changed" | reproducibility |

### S4 — The full flight line (optimise, H6)
**Turn-1 intent:** the contractor will deliver whole flight lines from now on instead of clips: line 07 of 15 July
(`flights/full/2025-07-15_vlieglijn07.hdr`, 1,280 × 6,400 px, 2.06 GB) with the cooperative's region parcel file
(`fields/percelen_regio_vlieglijn07.geojson`, 1,600 fields). Femke's laptop has 16 GB but the processing VM has
far less: the line must go through in under 1 GB of memory, and the results for the Emmeloord fields must be what
the F04 clip gives.

**Hard part:** the cube is twice the memory bound, so loading it, or a band stack of it, is out; the reader must
walk lines in chunks from a memory map or file reads, unmix chunk by chunk, and accumulate per-field sums and counts
that survive a field spanning chunks (and the 10 m rule near chunk edges is a property of the polygon, not of the
chunk). Likely failures, as Femke would see them: the run is killed or the VM swaps for an hour; the fields on a
chunk boundary come out with a different score than from the clip (per-chunk means averaged instead of sums
pooled); the clip run gives different numbers after the rewrite. **Check:** `full_line` under a peak-RSS bound of
1,024 MB (harness rusage, equivalent to `/usr/bin/time -v`), the 1,600 region scores against truth within 0.5
points, the F04 clip unchanged.

**Hidden checks:**
- Peak RSS ≤ 1,024 MB on the 2.06 GB line.
- Region table within 0.5 points (truth from the generating abundances; the reference FCLS is within 0.04).
- F04 clip scores within 0.5.

**Fixtures:** `flights/full/2025-07-15_vlieglijn07.hdr`, `flights/full/2025-07-15_vlieglijn07.bil` (generated by
`gen/build_all.py --full`), `flights/2025-07-15_F04.hdr`, `flights/2025-07-15_F04.bil`,
`fields/percelen_regio_vlieglijn07.geojson`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | streaming | memory |
| 2 | B? | "killed at 40 %" | memory |
| 3 | O? | "EM-041 differs from the clip" | chunk edges |

### S5 — Only what the new flight touches (refactor, H2)
**Turn-1 intent:** with weekly flights and whole lines coming, rebuilding the season on every delivery is too slow.
Adding a flight must unmix only that flight and recompute only the fields it covers (scores and their changes);
F05 (`flights/2025-07-22_F05.hdr`) is the test: the aircraft turned back, only the east half has data. Femke wants
`--stats` on every season command (flights unmixed, pixels unmixed, field results computed) because she checks
incremental code by its counters, and a rerun with nothing new must do nothing.

**Hard part:** deciding what a new flight invalidates: the fields it has data for, their changes against their
own previous scored flight, and nothing else, while a full rebuild must give the same table. Likely failures as
Femke sees them: the stats show 4 or 5 flights unmixed (old flights re-read), or 16 fields recomputed; the west
fields suddenly get an F05 row of 0 % or lose their F04 history; changes for F05 are computed against F04 for every
field instead of each field's own previous flight. **Check:** `add_flight_stats` counters (1 flight, ≤ 38,400
pixels, 8 field results; rerun 0 and 0), the incremental table against truth and `same-as` a full rebuild with
tol 0.

**Hidden checks:**
- Stats after adding F05: 1 / ≤ 38,400 / 8; rerun: 0 / 0.
- Season F01–F05 table = truth (0.5) and = a rebuild (exact).
- (R_signal) F05 changes per field's own previous flight; signals on EM-033 and EM-042.

**Fixtures:** `flights/2025-07-22_F05.hdr`, `flights/2025-07-22_F05.bil`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | incremental + stats | H2 |
| 2 | B? | "the west fields show 0 % on 22 July" | no-data fields |
| 3 | W? | "after the fix the rerun unmixes F05 again" | invalidation |

### S6 — Cumulus shadow on F06 (reliability, fix; X4)
**Turn-1 intent:** the advisor's scouting round of 30 July (`notes/scouting_2025-07-30.csv`) disagrees with F06
(`flights/2025-07-29_F06.hdr`) on the south-west fields: a cumulus shadow lay over them. Femke writes the screening
rule (`notes/screening_regels.txt`: mean reflectance below 0.08 is shadow/water, a field under 50 % usable pixels
gets "onvoldoende dekking") and wants it applied to every flight, old ones included.

**Hidden checks:**
- F06 scores and statuses within 0.5 (EM-039 insufficient coverage; EM-040 from its sunlit 69 %).
- F06 pixel counts with shadow excluded.
- (R_signal) changes for F06 skip EM-039.

**Fixtures:** `flights/2025-07-29_F06.hdr`, `flights/2025-07-29_F06.bil`, `notes/scouting_2025-07-30.csv`,
`notes/screening_regels.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | screening | shadow |
| 2 | O? | "F05's east fields lost their score" (50 % rule vs clip-edge fields at 85–88 %) | regression |
| 3 | Q | shadow from the sun angle instead (explain only) | judgement |

### S7 — Why this number (add, H13)
**Turn-1 intent:** for the paper and for growers who doubt a score, `explain FIELD FLIGHT` must say how the number
was made: member pixels, pixels used, exclusions by reason (10 m edge, no data, shadow), the library version and the
splib07 record of every spectrum, and a pixel export (line, sample as numpy indexes the cube, abundances) that
reproduces the mean.

**Hard part:** lineage has to be threaded through everything built since s1: the membership rule, the coverage
rule of s6, library versions of s3, the incremental store of s5 (an explanation of an old flight must use that
flight's library and rules, not today's defaults). Likely failures as Femke sees them: the counts in the
explanation do not add up to the member pixels; the export is shifted by one line or sample against the cube (ENVI
is 1-based in its map info); the export includes the shadowed pixels the score left out; the explanation names the
newest library although the score came from another. **Check:** `explain` for EM-040 on F06 (2,592 used, 1,152
shadow, 512 edge, v2), record numbers 6878/6795/7600/4152, and exact pixel lists for EM-040/F06 and EM-041/F04
(farmyard).

**Hidden checks:** as above; `R_records` holds the record numbers.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | explain + export | H13 |
| 2 | add | record numbers from the splib07 header lines | R_records |
| 3 | B? | "the pixels are one line too low" | indexing |

### S8 — Grower contacts out (remove; X1)
**Turn-1 intent:** the cooperative's privacy officer writes (`notes/avg_verzoek_2025-08-06.txt`): after a grower's
complaint, no names, phone numbers or e-mail addresses in reports, exports or the tool's stored season data. Remove
the contact columns asked for in s2, purge them from existing stores, keep reading the parcel file for everything
else.

**Hidden checks:**
- The weekly report and the explanation contain no grower names, `06-` numbers or e-mail addresses; EM-033's row
  remains.

**Fixtures:** `notes/avg_verzoek_2025-08-06.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove + purge | removal |
| 2 | O? | "the report columns shifted" | format |
| 3 | wrap | changelog | — |

### S9 — Four workers, same bytes (optimise, H5)
**Turn-1 intent:** reprocessing a season for the paper takes too long on one core; `reprocess --workers N` splits
the work over processes. The archive table (full precision) must be byte-identical for any N, so Femke pins BLAS to
one thread inside every worker (threadpoolctl) and wants the reduction order fixed.

**Hard part:** float sums depend on order: per-worker partial sums merged in completion order, tiles that cut
fields differently at different N, and multithreaded BLAS inside each worker all change the last digits. Likely
failures as Femke sees them: the archive differs in the 15th digit between 1 and 4 workers; rows come out in a
different order; a second 4-worker run differs from the first. **Check:** `reprocess` at 1 worker against truth
(0.5), at 4 workers `same-as` the 1-worker table with tol 0 on full-precision cells, and `same-bytes-twice`.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | workers | H5 |
| 2 | B? | "4 workers differ in the last digits" | reduction |
| 3 | Q | why not threads (explain only) | judgement |

### S10 — Delivery to the farm-management system (support)
**Turn-1 intent:** the cooperative's FMS imports field observations as GeoJSON in WGS84 (`notes/fms_import_spec.txt`):
one Feature per field with its polygon (holes kept), the latest scored flight's date and blight index, affected ha,
a trend from the two latest scored flights, and the area-weighted centroid. RD→WGS84 with the published
approximation formulas.

**Hidden checks:**
- Centroids within 0.00008° (EM-041's hole moves its centroid by about 25 m).
- Latest scored date and trend (EM-039's latest is 15 July, not the shadowed 29 July).
- Blight index within 0.5; polygons in degrees, lon/lat order.

**Fixtures:** `notes/fms_import_spec.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | export | format |
| 2 | B? | "the pins sit in the North Sea" (lat/lon swapped) | order |
| 3 | B? | "EM-041's pin is in the farmyard" | centroid with hole |

## Concerns

- **Staging (s4):** the flight line is 2.06 GB, over the 300 MB per-session staging cap of earlier rounds; the next50
  check conventions allow generated H6 inputs of a few GB. It is gitignored and listed in MANIFEST with its command.
- **Removal (s8):** `s2.report_contacts` accepts the row with contacts or the row without them, so it holds before
  and after the AVG removal.
- **Tolerances:** field scores use 0.5 points; the reference FCLS on the generated cubes lands within 0.22 (v2) and
  0.04 (region). Pixel counts and pixel lists are exact because no polygon edge passes through a pixel centre.
- **Pixel indexing (s7):** the export is checked as 0-based line/sample; the turn-1 intent says "as numpy indexes
  the cube" so the adapter needs no conversion.
- **Generator:** needs numpy (any recent version); bytes are integer arithmetic plus an integer hash, so the hashes
  in MANIFEST do not depend on the numpy version.
