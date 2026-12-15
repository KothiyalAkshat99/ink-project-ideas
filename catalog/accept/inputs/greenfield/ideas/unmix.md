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
| 1 | **First flight, field scores** (add) | the weekly blight score per field, out of a hand-run notebook; first one flight → necrotic % per field (affected ha turn 2, pixels used and coverage turn 4, canopy and soil turn 6) | necrotic % per field; exact pixel counts (L-shape, farmyard hole, clip edge); EM-047 not in flight; affected ha | `flights/2025-06-24_F01.hdr/.bil`, `fields/percelen_2025.geojson`, `library/v1/`, `library/*_wavelengths_126ch.txt`, `notes/verwerkingsregels.txt` | add affected ha, B deleted channel, B bbl ignored, add pixels and coverage, add canopy and soil, B hunt truncated cube | numpy, scipy, shapely, pytest |
| 2 | **Season history and the growers' report** (add; X1, X3 planted) | a SQLite season store that flights are added to, and the season table per field and flight (change and signal turn 2, weekly report turn 3) | F01–F02 table; changes; `;` + decimal comma + dd-mm-jjjj; contacts on the row | `flights/2025-07-01_F02.*`, `notes/weekrapport_formaat.txt` | add change + signal, add weekly report, B separator / BOM, add season overview for the advisor, Q what advisor reads | none new |
| 3 | **Library v2 after the rain** (add; X2) | F03 after the rain scored with library v2; every score names the library version (rebuild and compare turn 2, fit per field turn 5) | F03 with v2 within 0.5; no false UITBREIDING; v1 F01 unchanged | `flights/2025-07-08_F03.*`, `library/v2/` | add rebuild with another version, B wet-sand deleted channels, O v1 changed, add fit per field | none new |
| 4 | **The full flight line** (optimise, **H6**) | stream the contractor's 2.06 GB unclipped line under 1 GB peak RSS with the 1,600-field region file (progress and resume turn 3, region summary turn 4) | peak RSS ≤ 1 GB; region scores = clip truth; F04 clip unchanged | `flights/full/2025-07-15_vlieglijn07.*`, `flights/2025-07-15_F04.*`, `fields/percelen_regio_vlieglijn07.geojson` | B OOM, add progress + resume, add region summary, O clip changed, L run time | none new |
| 5 | **Only what the new flight touches** (refactor, **H2**) | incremental season update with `--stats` counters; F05 (east half only) recomputes only its 8 fields (replaced flight turn 3, corrected boundary turn 5) | stats 1 / ≤38,400 / 8; rerun 0 / 0; table = truth = rebuild | `flights/2025-07-22_F05.*` | B west fields lose history, add replaced flight, W counter lies, add corrected boundary | none new |
| 6 | **Cumulus shadow on F06** (reliability, fix; X4) | scout's report vs F06 scores; her screening rule (dark pixels out, too little coverage no score) on every flight (round list turn 3, scouts against scores turn 4) | F06 scores/status; pixel counts; changes skip EM-039 | `flights/2025-07-29_F06.*`, `notes/scouting_2025-07-30.csv`, `notes/screening_regels.txt` | O old flights changed, add round list for the scouts, add scouts against scores, Q sun angle | none new |
| 7 | **Why this number** (add, **H13**) | `explain FIELD FLIGHT` (pixels used, exclusions by reason, library version) with its pixel list (splib07 records turn 2, abundances and proof turn 4) | EM-040 2,592 / 1,152 / 512 / v2; record numbers; pixel lists for EM-040 (shadow) and EM-041 (farmyard) | none new | add records, B off-by-one line/sample, add abundances + recomputed score, add explain a change | none new |
| 8 | **Grower contacts out** (remove; X1) | AVG letter: no names, phones or e-mails in the report, explanations or exports (stored seasons purged turn 3, proof for the officer turn 4) | report and explain free of contacts; EM-033 row kept | `notes/avg_verzoek_2025-08-06.txt` | O report columns shift, add purge of stores, add check for the officer, Q what stays in the parcel file | none new |
| 9 | **Four workers, same bytes** (optimise, **H5**) | `reprocess --workers N` over the season; the archive table identical at 1 and 4 (archive package turn 3, the 2 GB line turn 5) | 1 worker = truth; 4 workers same-as 1 (tol 0); twice identical | none new | B last-digit drift, add archive package, Q why not threads, L full line over workers | threadpoolctl |
| 10 | **Delivery to the farm-management system** (support) | FMS GeoJSON in WGS84: polygon, latest scored date and blight index per field (trend and ha turn 2, centroid turn 4) | centroids within 0.00008°; dates + trend; index; polygons in degrees, lon/lat order | `notes/fms_import_spec.txt` | add trend + ha, B lat/lon swapped, add centroid, B centroid ignores hole, add delivery check | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps.

**Turn size:** each turn is a 10–15 minute job (a reader, a solver, a store, a report with tests). Python asks are
sized by scope: no turn is "add a flag".

### S1 — First flight, field scores (add)
**Turn-1 intent:** every week a contractor flies an imaging spectrometer over the potato cooperative's fields and
Femke turns the flight into a blight score per field for the growers, until now from a notebook she re-runs by hand
each Tuesday night; she starts `unmix`, a Python package with a CLI that colleagues can run too (packages in
`vendor/wheels`). First step: one flight, one number per field. Read the 24 June cube (`flights/2025-06-24_F01.hdr`,
ENVI BIL) and library v1 (`library/v1/library.txt` maps roles to splib07 files; the wavelength file sits in
`library/`), unmix the pixels and print the necrotic % for every field in `fields/percelen_2025.geojson`. Which bands,
the unmixing and which pixels belong to a field are in `notes/verwerkingsregels.txt`; of its figures per field only
the necrotic % for now.

**Hidden checks:**
- Necrotic % per field within 0.5 points of truth (FCLS over bbl=1 bands without splib07's deleted channel 122).
- (R_pixels, turn 4) Exact pixel counts: the L-shaped EM-036, EM-041 with its farmyard hole, EM-034/EM-046 cut by the clip edge.
- EM-047 (6 km away) is "not in flight", not 0 %.
- (R_affected, turn 2) affected area in ha for the two early foci.
- (hunt) an interrupted cube copy and a header without wavelengths do not crash.

**Fixtures:** `flights/2025-06-24_F01.hdr`, `flights/2025-06-24_F01.bil`, `fields/percelen_2025.geojson`,
`library/v1/library.txt` + its three splib07 files, `library/s07_HY14_HyMap2_Alaska2014_wavelengths_126ch.txt`,
`library/s07_HY14_HyMap2_Alaska2014_bandpass_(FWHM)_126ch.txt`, `notes/verwerkingsregels.txt`; check-only
`check_inputs/broken/2025-07-01_F02_truncated.hdr`, `check_inputs/broken/no_wavelengths.hdr`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | reader + library + FCLS + fields | scores |
| 2 | add | a grower asks how big the affected patch is: affected area per field in ha (pixels ≥ 0.20) | R_affected |
| 3 | B? | "the scores are nonsense around 2.44 µm" (deleted channel used) | band mask |
| 4 | add | two fields run off the edge of the flight, so how much does a score rest on: pixels used and coverage next to each score | R_pixels, clip-edge fields |
| 5 | B? | "EM-041 includes the farmyard" | holes |
| 6 | add | she wants to see what the rest of a field is made of before she believes a score: canopy % and soil % beside the necrotic % | other endmembers (no spec) |

### S2 — Season history and the growers' report (add; X1, X3 planted)
**Turn-1 intent:** the second flight is in (`flights/2025-07-01_F02.hdr`) and one flight on its own says nothing about
where the blight is going. Femke wants a season: a store (SQLite) that flights are added to, and a season table with
one necrotic % per field and flight. Rebuilding the season from all its flights each time one is added is fine, there
are only two so far.

**Hidden checks:**
- Season table F01–F02 within 0.5 points.
- (R_signal, turn 2) change per field; no UITBREIDING below 2 points.
- (R_report, turn 3) Report header and row format (`EM-033;…;F02;01-07-2025;3,x;`).
- (R_report, turn 3) Contacts on the row (removed in s8; the spec accepts either state).

**Fixtures:** `flights/2025-07-01_F02.hdr`, `flights/2025-07-01_F02.bil`, `notes/weekrapport_formaat.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | store + table + changes | history |
| 2 | add | which fields are getting worse: the change of each field against its own previous flight, and the UITBREIDING signal as `notes/weekrapport_formaat.txt` defines it | R_signal |
| 3 | add | it is Tuesday and the growers wait: the weekly report of the last flight as `notes/weekrapport_formaat.txt` describes it, teler and telefoon on the row so the advisor can call from it | R_report, X1 planted |
| 4 | B? | "Excel puts everything in one column" | separator / BOM |
| 5 | add | the advisor has one morning for all the fields: a visiting list, the fields with the steepest rise first, with the score of each flight so far, the affected ha and why the field is on the list | visiting list (no spec) |
| 6 | Q | what the advisor reads first (explain only) | judgement |
| 7 | wrap | README | — |

### S3 — Library v2 after the rain (add; X2)
**Turn-1 intent:** F03 (`flights/2025-07-08_F03.hdr`) was flown the morning after 31 mm of rain, and eight eastern
fields jumped by about five points with no blight on the ground: wet soil looks like dead leaf. Femke made library v2
(`library/v2/`, with a wet soil spectrum). Flights have to be scored with the library she picks, in a season too, and
every score in the season table says which version made it. First F03 with v2.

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
| 2 | add | v2 is better for June too, but the growers were told v1 numbers: rebuild the season with another version beside the old one, and list per field and flight what the score was, what it is now and whether a signal appears or goes | two versions side by side (no spec) |
| 3 | B? | "v2 gives NaN" (wet sand's deleted channels 62–64, 122–125) | band mask per library |
| 4 | O? | "June's numbers changed" | reproducibility |
| 5 | add | next time she wants to notice it before the scouts do: how well the library explains each field's pixels (the misfit of the mix), next to the score, and a warning for the fields where it stands out against the rest of the flight; F03 with v1 is the test | misfit per field (no spec) |
| 6 | wrap | README | — |

### S4 — The full flight line (optimise, H6)
**Turn-1 intent:** the contractor will deliver whole flight lines from now on instead of clips. The first is line 07
of 15 July (`flights/full/2025-07-15_vlieglijn07.hdr`, 1,280 × 6,400 px, 2.06 GB), with the cooperative's region
parcel file (`fields/percelen_regio_vlieglijn07.geojson`, 1,600 fields). The processing VM is small: the scores for
the whole line must come out in under 1 GB of memory.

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
| 3 | add | a run over a whole line is long and the VM is shared: show how far it is and how long it still takes, and when it is stopped halfway, go on from there instead of starting over, with the same scores at the end | progress, resume (no spec) |
| 4 | add | nobody reads 1,600 rows: a region summary of the line with the fields per score class, the same per variety and crop, the affected ha, and the thirty worst fields | region summary (no spec) |
| 5 | O? | "EM-041 differs from the clip" | chunk edges |
| 6 | L | the next lines come weekly: say where the time of a run goes (reading, unmixing, fields) and take the slowest part down, with the times before and after and the memory still under 1 GB | run time (no spec) |
| 7 | wrap | README | — |

### S5 — Only what the new flight touches (refactor, H2)
**Turn-1 intent:** with weekly flights and whole lines coming, rebuilding the season on every delivery is too slow.
Adding a flight must unmix only that flight and recompute only the fields it covers. F05
(`flights/2025-07-22_F05.hdr`) is the test: the aircraft turned back, only the east half has data. Femke checks
incremental code by its counters, so `--stats` on the season commands shows flights unmixed, pixels unmixed and field
results computed.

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
- (R_signal, s2) F05 changes per field's own previous flight; signals on EM-033 and EM-042.

**Fixtures:** `flights/2025-07-22_F05.hdr`, `flights/2025-07-22_F05.bil`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | incremental + stats | H2 |
| 2 | B? | "the west fields show 0 % on 22 July" | no-data fields |
| 3 | add | a contractor sometimes delivers a flight again, corrected: the new cube takes the old one's place in the season and only that flight's fields and the changes that lean on it are redone, with the counters to show it, and a flight can be taken out the same way | replaced and withdrawn flight (no spec) |
| 4 | W? | "after the fix the rerun unmixes F05 again" | invalidation |
| 5 | add | a grower moved a fence and the parcel file has a new boundary: the season notices which fields changed, redoes those fields in the flights that cover them and leaves the others alone, and says what it did | corrected boundary (no spec) |
| 6 | wrap | README | — |

### S6 — Cumulus shadow on F06 (reliability, fix; X4)
**Turn-1 intent:** the advisor's scouting round of 30 July disagrees with F06 (`flights/2025-07-29_F06.hdr`) on the
south-west fields: a cumulus shadow lay over them. Femke wrote a screening rule for shadow and for fields with too
little left to score (`notes/screening_regels.txt`) and wants it applied to every flight, old ones included, with the
pixels each score used shown per field.

**Hidden checks:**
- F06 scores and statuses within 0.5 (EM-039 insufficient coverage; EM-040 from its sunlit 69 %).
- F06 pixel counts with shadow excluded.
- (R_signal, s2) changes for F06 skip EM-039.

**Fixtures:** `flights/2025-07-29_F06.hdr`, `flights/2025-07-29_F06.bil`, `notes/scouting_2025-07-30.csv`,
`notes/screening_regels.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | screening | shadow |
| 2 | O? | "F05's east fields lost their score" (50 % rule vs clip-edge fields at 85–88 %) | regression |
| 3 | add | a field without a score is the one somebody has to walk to: after each flight a round for the scouts, the fields with "onvoldoende dekking" or not flown, with the reason, their last score and how old it is, oldest and worst first | scouting round (no spec) |
| 4 | add | and the other way round, the scouts as a check on the tool: read their counts (`notes/scouting_2025-07-30.csv`) next to the scores of the nearest flight, per field the difference, and name the fields where they disagree by more than she accepts | scouts against scores (no spec) |
| 5 | Q | shadow from the sun angle instead (explain only) | judgement |
| 6 | wrap | README | — |

### S7 — Why this number (add, H13)
**Turn-1 intent:** a grower doubts a score and the paper's reviewers will too: Femke wants `explain FIELD FLIGHT` to
say how the number was made: the field's pixels, how many were used, how many were left out for which reason (10 m
edge, no data, shadow) and the library version. With it goes the list of the pixels used, as a CSV of line and sample
the way numpy indexes the cube, so she can look them up herself.

**Hard part:** lineage has to be threaded through everything built since s1: the membership rule, the coverage
rule of s6, library versions of s3, the incremental store of s5 (an explanation of an old flight must use that
flight's library and rules, not today's defaults). Likely failures as Femke sees them: the counts in the
explanation do not add up to the member pixels; the export is shifted by one line or sample against the cube (ENVI
is 1-based in its map info); the export includes the shadowed pixels the score left out; the explanation names the
newest library although the score came from another. **Check:** `explain` for EM-040 on F06 (2,592 used, 1,152
shadow, 512 edge, v2), record numbers 6878/6795/7600/4152, and exact pixel lists for EM-040/F06 and EM-041/F04
(farmyard).

**Hidden checks:** as above; `R_records` (turn 2) holds the record numbers.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | explain + export | H13 |
| 2 | add | the paper has to cite the spectra: the splib07 record number of each one, from the header lines of the library files, in the explanation | R_records |
| 3 | B? | "the pixels are one line too low" | indexing |
| 4 | add | a reviewer should be able to redo the sum without the tool: the pixel list also carries each pixel's abundances and its RD coordinates, and a check recomputes the score from that file alone and says whether it matches the season | abundances, recomputed score (no spec) |
| 5 | add | growers ask about the rise, not the number: explain a field's change between two flights, with what differs in pixels used, exclusions and library version, and how much of the change is left when only pixels used in both count | change explained (no spec) |
| 6 | wrap | README | — |

### S8 — Grower contacts out (remove; X1)
**Turn-1 intent:** the cooperative's privacy officer writes (`notes/avg_verzoek_2025-08-06.txt`) after a grower found
his phone number in a forwarded report. First the output: the grower's name, phone number and e-mail address leave the
weekly report, the explanations and every export, and the tool no longer reads those columns from the parcel file. The
season stores that already hold them are the next step.

**Hidden checks:**
- The weekly report and the explanation contain no grower names, `06-` numbers or e-mail addresses; EM-033's row
  remains.

**Fixtures:** `notes/avg_verzoek_2025-08-06.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | remove + purge | removal |
| 2 | O? | "the report columns shifted" | format |
| 3 | add | the stores: purge what existing season files already hold, so the values are really gone from the file and not only from the tables, scores and history untouched, and say per store what was removed | purge (no spec) |
| 4 | add | the officer wants a confirmation with something behind it: a check over a folder of stores, reports and exports that finds phone numbers, e-mail addresses and the old contact columns, names file and place, and ends in a short dated statement; last month's reports in the folder must turn up | privacy check (no spec) |
| 5 | Q | what stays in the parcel file (explain only) | judgement |
| 6 | wrap | changelog | — |

### S9 — Four workers, same bytes (optimise, H5)
**Turn-1 intent:** the paper needs whole seasons reprocessed, and on one core that takes too long. Femke wants
`reprocess --workers N` to split the work over processes and write the full-precision archive table; the same season
has to give the same bytes for any N, or nobody can check the paper (threadpoolctl is in `vendor/wheels` now).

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
| 3 | add | the archive goes to the journal with the paper: next to the table a manifest with the checksum of every cube, the parcel file and the library version used, the rules in force, and a command that takes the package, redoes the season and says whether the bytes are the same | archive package (no spec) |
| 4 | Q | why not threads (explain only) | judgement |
| 5 | L | the 2 GB line 07 still runs on one core: let it use the workers too, with all of them together under the 1 GB it had to fit in, and the times at 1, 2 and 4 workers | full line over workers (no spec) |
| 6 | wrap | README | — |

### S10 — Delivery to the farm-management system (support)
**Turn-1 intent:** the cooperative's farm-management system should show the blight scores beside the rest of a field's
data; it takes GeoJSON in WGS84 (`notes/fms_import_spec.txt`). First delivery, only the core of that spec: one Feature
per field with its polygon (holes kept) in degrees, and from the latest flight that scored the field the date and the
blight index. The other properties come after.

**Hidden checks:**
- (R_centroid, turn 4) Centroids within 0.00008° (EM-041's hole moves its centroid by about 25 m).
- (R_trend, turn 2) Latest scored date and trend (EM-039's latest is 15 July, not the shadowed 29 July).
- Blight index within 0.5; polygons in degrees, lon/lat order.

**Fixtures:** `notes/fms_import_spec.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | export | format |
| 2 | add | the advisors filter on what is getting worse: the trend and the affected ha of the spec, the trend from the field's own two latest scored flights | R_trend |
| 3 | B? | "the pins sit in the North Sea" (lat/lon swapped) | order |
| 4 | add | on the overview map the system draws a pin per field: the centroid properties of the spec | R_centroid |
| 5 | B? | "EM-041's pin is in the farmyard" | centroid with hole |
| 6 | add | a bad delivery is hard to take back: check a delivery file against the spec before it goes (degrees, order, decimals, properties, no contact data) and compare it with the delivery before: fields new, gone, and scores that moved more than she expects | delivery check (no spec) |
| 7 | wrap | README | — |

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
