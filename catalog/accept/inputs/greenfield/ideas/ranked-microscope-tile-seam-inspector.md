# seamcheck — inspecting and fixing the seams of tiled microscope scans (C++20, CMake + Catch2, libtiff s1, pocketfft s2, Qt 6 Widgets s3, Eigen s5, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal) · **Domain:** bioimaging / image registration ·
**Depth:** 4/5 · **Card id:** `ranked-microscope-tile-seam-inspector` (product name seamcheck)

**Persona:** Dr. Amara Okafor, 36, imaging technician in the bioimaging core facility of a (fictional) university.
Physics PhD; wrote C++ for detector readout before moving to microscopy. Users bring tiled widefield and confocal
scans; Fiji's Grid/Collection stitching sometimes fails silently and she spends afternoons in Fiji and Python
notebooks finding which tile moved. Uses Fiji/ImageJ (Grid/Collection stitching, BigStitcher), 16-bit TIFF tiles, the
microscope software's stage-position CSV export, OME metadata. Careful, evidence-minded, wants a tool she can hand to
the other technicians.

**Why not an existing tool:** Fiji's stitching reports little about why a seam was accepted; BigStitcher is heavy for a
quick check; nothing shows her the seam evidence and the gain picture together. The facility's in-house viewers are
Qt/C++ and she maintains them.

## Stack

**Language / toolchain:** C++20, CMake + CTest, Catch2 v3. One library `seamcore` (TIFF I/O, positions, seams,
solver, blend, project, export), a CLI `seamcheck`, and from s3 a Qt 6 Widgets viewer (`seamcheck view`), tested with
`QT_QPA_PLATFORM=offscreen`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| libtiff 4.5 (libtiff licence) | 16-bit TIFF tiles in, stitched TIFF out | system (`libtiff-dev`, pkg-config `libtiff-4`) | s1 |
| Catch2 3.4 (BSL-1.0) | tests | system (`catch2`, `find_package(Catch2 3)`) | s1 |
| pocketfft C++ header (BSD-3-Clause) | FFT for phase correlation | `third_party/pocketfft/pocketfft_hdronly.hpp` | s2 |
| Qt 6 Widgets (LGPL-3.0) | the viewer; offscreen grab in tests | system (`qt6-base-dev`) | s3 |
| Eigen 3.4.0 (MPL-2.0) | least-squares global placement | system (`libeigen3-dev`) | s5 |

**Kept hand-written (the measurable core):** stage-to-pixel conversion, overlap strips, phase correlation with
sub-peak analysis, flat-field gain ratios, the global solve and seam bookkeeping, ambiguity rule, blending, missing
tiles, the project format, Fiji TileConfiguration export.

**System libraries:** libtiff, Qt 6 base, Eigen, Catch2 (not on jade: **jade_ok false**). **Size:** build ≈ 150 MB;
scans 6.3 MB committed.

## Feasibility

**Verdict: PASS (needs a machine with the packages)**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS on a prepared machine | `build-essential cmake pkg-config libtiff-dev qt6-base-dev libgl-dev libeigen3-dev catch2 fonts-dejavu-core`; jade lacks Qt 6 and libtiff |
| Run offline | PASS | files in, TIFF/PNG/text out; GUI offscreen |
| Assets obtainable | PASS | procedural "tissue" (blobs, fibres, background) cut into 256 x 256 tiles at known integer positions, with vignetting, gains, noise, a calibration-grid patch, a missing tile; written as baseline 16-bit TIFF |
| Testable objectively | PASS | integer true offsets (reference matcher recovers them all, asserted at build time); gains within 2 %; blend values on flat tiles; QA measurers parse the outputs |
| Size | PASS | 6.3 MB |
| Growth | PASS | load → measure → see → gain → solve → ambiguity → blend → missing data → projects → evidence |

## Assets

**Where the persona keeps it:** `scans/<user scan>/` (tiles + `positions.csv`), `notes/`, `fiji/`. **Local set:**
`catalog/accept/inputs/greenfield/assets/ranked-microscope-tile-seam-inspector/`. **Placement:** `samples/scans/sN`,
`samples/notes/*`, `samples/fiji/*` copied into the project before the session that names them. **QA measurers (never
staged):** `check_inputs/tcparse.py` (Fiji TileConfiguration → positions), `tiffpx.py` (pixel values of a stitched
TIFF), `pngstat.py` (screenshot size, grey levels, coloured overlay).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `scans/s1` 2 x 2 nominal + README_positions | generated, seed 101, CC0 | 0.5 MB | s1 |
| `scans/s2` 2 x 2, s002 off by (+2, +1) px | seed 202 | 0.5 MB | s2, s3 |
| `scans/s4` 2 x 2 with vignetting, gains 1.00/1.00/1.15/0.92, flat field | seed 404 | 0.7 MB | s4 |
| `scans/s5` 4 x 4 snake, third row slipped +6 px | seed 505 | 2.1 MB | s5–s10 |
| `scans/s6` 3 x 3 with a calibration grid over s005–s006, s006 off (+3, −2) | seed 606 | 1.2 MB | s6 |
| `scans/s7` two flat tiles (1000, 3000) | generated | 0.3 MB | s7, s9 |
| `scans/s8` 3 x 3 with s009 missing, s005 off (−3, +2); `notes/s8_missing_tile.txt` | seed 808 | 1.0 MB | s8 |
| `fiji/TileConfiguration.registered.txt` (Fiji's format, another scan) | hand-written in the generator | <1 KB | s10 |
| truth `truth/seamcheck.json` | generator | 15 KB | hidden checks |

## Product thinking

**Vision.** For any tiled scan, one look shows which seams are bad and why, and one command gives Fiji a corrected
TileConfiguration with the evidence attached.

**Who uses it and why.** Amara triaging users' scans; the other technicians from the README; users receive the export.

**Core domain model.** `Tile` (file, size, bit depth, stage µm, nominal px), `Seam` (pair, direction, measured shift,
score, peak ratio, gain ratio, flags), `Solution` (positions, which seams used), `Blend` (linear/cosine), `Project`
(scan folder, solution, gains, approvals, blend), `Export`.

**Hard technical cores.** Stage Y up vs image Y down; phase correlation on narrow strips with window and peak
analysis; flat-field division before ratios; least squares with one tile fixed and seams excluded; ambiguity from the
second peak; weights that sum to one; holes; byte-identical reopen; Fiji's exact file syntax.

**Done at month 10.** `seamcheck` CLI and viewer used on real facility scans; the export goes back to users with a
README.

**Session-killer guards.** Turn 1 of every session: the scans are in `scans/` in the project folder; nothing else can
be copied onto the machine; libraries are the installed ones plus `third_party/`; GUI tests run offscreen. Prompts
quote what Amara sees (a Fiji result, a seam in the viewer, a user's email), never truth.

**Planted clashes (X):**
- **X1 (s2 → s5): seams are measurements vs positions are the product.** s2 reports per-seam shifts; s5 needs one
  consistent solution where the slipped row moves and nothing else does, keyed by positions, not file numbers (snake).
- **X2 (s2 → s6): the best peak is the answer vs the best peak can lie.** Repetitive texture makes the top peak
  meaningless; the score must carry the second peak and the solver must drop the seam.
- **X3 (s1 → s8): every listed tile exists vs files go missing.** Positions list nine tiles, the folder has eight; the
  model must carry "missing" through solve, stitch and export.

**Test surface:** `seamcheck info DIR`, `seamcheck seams DIR [--csv OUT] [--changed]`, `seamcheck gains DIR
[--flat FF]`, `seamcheck view DIR [--seam A:B] --screenshot PNG`, `seamcheck solve DIR --out TC.txt`,
`seamcheck stitch DIR --blend linear|cosine --out TIF`, `seamcheck project save DIR --out P`,
`seamcheck stitch --project P --out TIF`, `seamcheck export DIR --out FOLDER` (GUESSES until built); `ctest`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Load tiles** (add) | tile list with µm and px positions | 4 × 256² 16-bit; s004 12595.60/8684.40 µm, (224, 224) px not −224; mosaic 480² | `scans/s1/` | B Y up, mosaic, bad file, README | libtiff, Catch2 |
| 2 | **Overlap and shift** (add) | phase correlation per seam | s001–s002 (+2, +1); s002–s004 (−2, −1); s002 moved; CSV | `scans/s2/` | B zero shifts, culprit, CSV | pocketfft |
| 3 | **Viewer** (add) | Qt mosaic with coloured seams; later turns: both strips side by side, a review of the seams by keyboard | offscreen PNG with mosaic and overlay; seam selection | no new files | B black tiles, side by side, Q contrast, seam review | Qt 6 Widgets |
| 4 | **Gain across seams** (add) | flat-field-corrected ratio per seam; later turns: a gain per tile, the viewer with gains evened out, shading estimated when there is no flat field | 1.15, 0.80, 1.00 (not 1.13); tile gains | `scans/s4/` | B vignetting, tile gains, Q robust, gains in the viewer, shading estimate | none new |
| 5 | **Global placement** (add, X1) | least squares, TileConfiguration out | row 2 +6 px; others nominal; 16 tiles; 8 changed seams | `scans/s5/` | B snake order, changed list, Q weights | Eigen 3.4 |
| 6 | **Ambiguous fits** (reliability, X2) | flag and exclude repeated-texture seams | s005–s006 flagged; s006 at (451, 222); ratio shown | `scans/s6/` | B grid used, threshold, O regression | none new |
| 7 | **Blending** (add) | stitched 16-bit TIFF with a linear ramp, raw untouched; later turns: cosine ramp, gains evened out | 1531 / 1328 at 8 px; 2000 centre; hashes | `scans/s7/` | B dark seam, cosine, Q order, gain-corrected stitch | none new |
| 8 | **Missing tile** (support, X3) | name the missing tile, solve the rest; later turns: hole = 0, a check of the scan folder, a list of tiles to acquire again | s009 missing; s005 (221, 226); exit 0; hole 0 | `scans/s8/`, note | B stop, hole, Q advice, folder check, re-acquisition list | none new |
| 9 | **Project files** (refactor) | save a project, byte-identical reopen; later turns: readable text, one core library for viewer and CLI, changed tiles noticed | same SHA-256; repeatable; names tiles; nothing moved | no new files | O precision, readable format, core split, Q layering, stale projects | none new |
| 10 | **Evidence export** (support) | Fiji TileConfiguration export; later turns: before/after CSV, preview PNGs, the week's scans in one go, README | parses with 16 solved; before/after; PNG; README | `fiji/TileConfiguration.registered.txt` | B Fiji syntax, before/after CSV, previews, Q layout, batch, README | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (feature + output + edge cases + Catch2 test); merge small neighbours.

### S1 — Load tiles (add)
**Turn-1 intent:** Fiji's stitching sometimes fails silently on users' tiled scans and Dr. Okafor spends afternoons
finding which tile moved, so she wants a C++ tool the other technicians can use too, `seamcheck` (CMake, Catch2,
libtiff installed). First a CLI: read a scan folder of 16-bit TIFF tiles plus the microscope's `positions.csv` (stage
µm at each tile's top-left; stage Y points up; 0.65 µm per pixel; `README_positions.txt` explains) and print each
tile's size, bit depth, position in µm and in pixels relative to the first tile (image axes, y down).

**Hidden checks:** 4 tiles, 256 x 256, 16-bit; s004 at 12595.60 / 8684.40 µm and (224, 224) px, never −224; s002 at
(224, 0); (R_mosaic_size) 480 x 480 px, 312 µm; (R_bad_file) the README in the folder does not crash it; tests pass.

**Fixtures:** `scans/s1/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | TIFF + CSV |
| 2 | B? (fallback Q) | the bottom row is drawn above the top row | stage Y |
| 3 | add | mosaic size in px and µm | mosaic |
| 4 | add | a non-TIFF file is reported and skipped | robustness |
| 5 | wrap | README | — |

### S2 — Overlap and shift (add)
**Turn-1 intent:** for each neighbouring pair, cut the overlap strips (32 px nominal) and measure the shift relative to
the stage positions by phase correlation (pocketfft is in `third_party/`); she suspects one tile of the liver scan.

**Deps before this session:** pocketfft header.

**Hidden checks:** s001–s002 (+2, +1) (or 226 absolute); s002–s004 (−2, −1); (R_moved_tile) s002 named; (R_seam_csv)
CSV with the shift columns; info unchanged.

**Fixtures:** `scans/s2/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | phase correlation |
| 2 | B? | every seam reports 0 | sign / window |
| 3 | add | which tile moved | culprit |
| 4 | add | seam table as CSV | CSV |

### S3 — Viewer (add)
**Turn-1 intent:** the seam table tells Dr. Okafor a number, not whether she would believe it; she wants to look.
First step: a Qt window that shows a scan's mosaic from its 16-bit tiles, with every seam drawn in colour by how
well it matches. Tests grab the window offscreen.

**Deps before this session:** Qt 6 Widgets.

**Hidden checks:** offscreen screenshot ≥ 100 px with ≥ 50 grey levels and a coloured overlay; (R_side_by_side; rule, turn 3) seam
selection works; seam report unchanged.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | viewer |
| 2 | B? | 16-bit tiles show black | display range |
| 3 | add | click a seam and see its two overlap strips side by side, large | side by side |
| 4 | Q | one contrast or per tile; explanation only | contrast |
| 5 | add | going through a scan seam by seam: the keys step from the worst seam to the best, and she marks each one accepted or rejected, with the counts in the window (no spec) | seam review |

### S4 — Gain across seams (add)
**Turn-1 intent:** a user's lung scan (`scans/s4/`) comes out of Fiji with one quarter visibly brighter, and nobody
can say by how much. First step: the intensity ratio across each seam. The microscope darkens the edges of every
tile, which are just where the seams are, so the tiles are divided by the flat field (`flatfield_10x.tif`) first.

**Hidden checks:** s001–s003 1.15 (or 0.87); s003–s004 0.80 (or 1.25); s001–s002 1.00, not the 1.13 vignetting alone
gives; (R_tile_gain; rule, turn 3) s003 1.15, s004 0.92; shifts unchanged.

**Fixtures:** `scans/s4/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | ratios |
| 2 | B? | equal tiles 13 % apart | flat field |
| 3 | add | from the seams to the tiles: one gain per tile relative to the first, so that she knows which tile is the bright one | gains |
| 4 | Q | median or mean; explanation only | robust |
| 5 | add | see it in the viewer: a switch between the tiles as they are and with the gains evened out, each seam labelled with its ratio (no spec) | gains in the viewer |
| 6 | add | users often forget to send a flat field: estimate the shading from the scan's own tiles, and say in the report that it was estimated (no spec) | shading estimate |

### S5 — Global placement (add, X1)
**Turn-1 intent:** the 4 x 4 brain scan (acquired in a snake) has one slipped row; solve all positions together with
the first tile fixed (Eigen is installed) and write a Fiji TileConfiguration; only bad seams should change anything.

**Deps before this session:** Eigen 3.4.0.

**Hidden checks:** s009 x=6 y=448 and s012 x=678 y=448; s013, s005, s016 at their stage positions; 16 tiles;
(R_changed_seams) the eight changed seams only; the 2 x 2 still puts s002 at (226, 1).

**Fixtures:** `scans/s5/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | solver |
| 2 | B? (fallback C) | the snake row comes out mirrored | positions not index |
| 3 | add | only the changed seams | changed list |
| 4 | Q | weighting seams; explanation only | weighting |

### S6 — Ambiguous fits (reliability, X2)
**Turn-1 intent:** a user's scan crosses a calibration grid; flag a seam when the second correlation peak is nearly as
strong as the first, leave it out of the solve, place every tile anyway.

**Hidden checks:** s005–s006 flagged; s006 at (451, 222); (R_threshold) ratio about 1 shown; 4 x 4 unchanged.

**Fixtures:** `scans/s6/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | ambiguity |
| 2 | B? | s006 off by a grid period | exclusion |
| 3 | add | threshold setting, ratio in table | threshold |
| 4 | O? | 4 x 4 changed | regression |

### S7 — Blending (add)
**Turn-1 intent:** users want the repaired picture itself, not only the positions, and it must not show where the
tiles meet. First step: stitch a scan with its solved positions to one 16-bit TIFF, with a linear ramp across each
overlap. The raw tiles are evidence and are never written to. `scans/s7/` has two flat tiles (1000 and 3000) to test
it on.

**Hidden checks:** 480 x 256; left 1000; 8 px into the overlap 1470–1599 (linear 1531); centre 1960–2039;
(R_cosine; rule, turn 3) 1270–1389 (1328); raw tiles' SHA-256 unchanged.

**Fixtures:** `scans/s7/`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | blend |
| 2 | B? | dark line along the seams | weights |
| 3 | add | a cosine ramp as an option next to the linear one | cosine |
| 4 | Q | blend gain-corrected or raw; explanation only | order |
| 5 | add | as an option the tile gains are evened out before blending, so the lung scan loses its bright quarter; values that would not fit into 16 bits are counted and reported (no spec) | gains and blend together |

### S8 — Missing tile (support, X3)
**Turn-1 intent:** a user's last tile never saved and they ask whether they can still have the rest (their email is
in `notes/s8_missing_tile.txt`, the scan in `scans/s8/`). First step: solving such a scan says which tile is missing
and places the other eight.

**Hidden checks:** s009 reported; s005 (221, 226), s008 at its position; exit 0; (R_hole_in_view; rule, turn 3) stitched pixel
(576, 576) = 0; 4 x 4 unchanged.

**Fixtures:** `scans/s8/`, `notes/s8_missing_tile.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | missing data |
| 2 | B? | stops on the missing file | robustness |
| 3 | add | the picture for the user: stitched and in the viewer the place of the missing tile stays an empty hole, zero, with nothing stretched into it | hole |
| 4 | Q | advice to the user; explanation only | — |
| 5 | add | most of this is noticed days too late: a check of a scan folder that the technicians run before the user leaves, naming tiles that are missing, empty, cut off, of another size or not in the positions list (no spec) | folder check |
| 6 | add | so that the user can repair the scan: a positions file in the microscope's own layout with only the tiles to acquire again (no spec) | re-acquisition list |

### S9 — Project files (refactor)
**Turn-1 intent:** what she decides about a scan is lost when she closes the program, and when a user comes back in
spring she starts again. First step: save the approved correction of a scan as a project file and reopen it to
exactly the same stitched image, byte for byte.

**Hidden checks:** direct and reopened stitch SHA-256 equal; repeatable; (R_project_text; rule, turn 3) project names the tiles;
4 x 4 solution and linear blend unchanged; tests pass.

**Fixtures:** no new files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 intent | project |
| 2 | O? | reopened positions rounded, image differs | precision |
| 3 | M | she wants to read and correct the file in an editor: text with positions, gains, approved seams and blend, and a line that makes no sense is named when it is opened | readable format |
| 4 | refactor | the viewer should open and save projects too, and the solver sits half in the command line code: one core library that the viewer and the CLI both use, each of them thin (no spec) | core, GUI, CLI |
| 5 | Q | what goes in the core; explanation only | layering |
| 6 | add | somebody replaced a tile after the project was approved: reopening notices tiles that changed, vanished or were added, and says which approvals no longer hold (no spec) | stale projects |

### S10 — Evidence export (support)
**Turn-1 intent:** users go on working in Fiji, so a correction is only worth something if Fiji takes it. First
step: an export folder for an approved scan with `TileConfiguration.registered.txt` exactly as Fiji writes it (an
example from another scan is in `fiji/`).

**Hidden checks:** parses as Fiji's format with 16 tiles and s009 at (6, 448); (R_before_after; rule, turn 3) CSV with before/after;
(R_preview; rule, turn 4) a PNG; identical
twice; (R_readme; rule, turn 7) README.

**Fixtures:** `fiji/TileConfiguration.registered.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? | Fiji rejects the file | syntax |
| 3 | add | users ask what was changed: a seam CSV in the export, every seam before and after the correction | evidence table |
| 4 | add | and they want to see it: preview PNGs of the mosaic before and after, small enough to mail, with the corrected seams marked | previews |
| 5 | Q | layout per user or scan; explanation only | — |
| 6 | add | Friday is export day: all approved projects of the week in one go, each into its own folder, with an overview of scans, worst seams and anything that failed (no spec) | batch export |
| 7 | wrap | README for the other technicians | — |

## Concerns

- jade has no Qt 6 or libtiff: this card needs a machine with the listed packages (`jade_ok: false`).
- Shifts are integers by construction; a sub-pixel method must still round to the truth (checks compare whole pixels
  after `tcparse.py` rounds).
- The s3 screenshot checks only that a mosaic and coloured seams are drawn; layout is free.
- The blend checks accept ±1 px of ramp definition (pixel centres vs edges).
- No public microscopy image is used (the phase-1 option): procedural tissue keeps the truth exact and the licence
  trivial.
