# flatpanel — flattening 3D boat-cover panels into seam-matched cut patterns for a canvas loft (C++20 / CMake, doctest from s1, Eigen 3.4 from s4, offline, no web)

**Status:** new (phase 2, from the approved phase-1 proposal) · **Domain:** marine canvas / pattern making /
computational geometry · **Depth:** 4/5 · **Card id:** `ranked-surface-articulation-planner` (product name flatpanel)

**Persona:** Rhys Pritchard, 39, patterning engineer at a 30-person marine canvas and sail loft in Southampton that
makes custom spray hoods, biminis, cockpit covers and winter covers. The 3D shape comes from a Rhino 8 model he builds
over a Leica BLK360 scan of the boat; he splits it into panels in Rhino and exports an OBJ with one object per panel.
Flattening today goes through an expensive per-seat plug-in that runs on one PC, gives no numbers he can check, and
seam mismatches still show up as puckers on the boat. He studied mechanical engineering, writes the C++
post-processor that feeds the loft's Eastman cutter (DXF R12, millimetres), and wants a tool he controls. Senior,
precise, impatient with tools that "just work" without saying what they did.

**Why not an existing tool:** the commercial plug-in is per-seat and opaque; general unfolders (Rhino's UnrollSrf and
Squish) need the Rhino licence on the cutter PC and give no seam table; sail-design suites are priced for sail lofts
and do not know the loft's allowance table or notch rule. He wants a small command-line tool that reads the OBJ, gives
numbers he can check with a tape, and writes the cutter's files.

## Stack

**Language / toolchain:** C++20 with GCC 13 or newer, CMake 3.28, ctest. One CMake project: a `flatpanel_core`
static library (OBJ reader, mesh, flattening, seams, allowances, DXF/SVG writers) and a `flatpanel` executable;
doctest tests registered with ctest.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| doctest 2.4.11 (MIT) | unit tests for the reader, unroller, seam pairing, writers | `third_party/doctest/doctest.h` | s1 |
| Eigen 3.4.0 (MPL-2.0) | sparse least squares (LSCM) for doubly curved panels; `SparseQR` or normal equations + `SimplicialLDLT` | `third_party/eigen-3.4.0/` (headers only) | s4 |

**Kept hand-written (the measurable core):** the OBJ reader (objects/groups, quads, `v//vn`, CRLF, `l` elements),
seam detection by coincident coordinates, exact unrolling of developable panels (triangle-by-triangle unfolding), the
developability test (angle defect), LSCM assembly, strain measures, mitred allowance offsets, notch placement, easing,
nesting for fabric use, the DXF R12 writer and reader, the SVG writer. No CGAL, libigl, OpenMesh or dxflib: in s1 Rhys
rules them out ("I want to read every line that decides where the knife goes").

**System libraries:** none (header-only libraries vendored in the project).

**Growth set:** s1 doctest only. s4: Eigen added to `third_party/` (turn 1 says so). s9: `std::thread` for parallel
panels (no new library).

**Size:** doctest 0.3 MB and the Eigen headers ≈ 9 MB are tracked in `third_party/` (under the 50 MB tracked cap);
`build/` ≈ 60 MB, gitignored. Rhys's files: 0.9 MB for s1–s8; the s9 yacht cover is 15 MB, generated at staging and
gitignored in the project.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | GCC + CMake on jade; doctest and Eigen are header-only and vendored |
| Run offline | PASS | file in, file out; DXF and SVG written to disk, nothing opened |
| Assets obtainable | PASS | every model generated from parametric surfaces the way Rhino meshes them (oblique-cone hood meshed along its rulings so every quad is planar and the cone panels are exactly developable; paraboloid biminis and covers; spherical winch-cover gores) |
| Testable objectively | PASS | exact developable truth (areas, perimeters, seam lengths), LSCM reference computed QA-side with numpy (pin-independent up to similarity; area-scaled, so unique up to a rigid motion), damaged files with known faults, DXF measured by a QA script |
| Size | PASS | 0.9 MB committed samples; 15 MB staging file for s9 |
| Growth | PASS | a real job sequence over months: hood, winch cover, re-export, domed hood, allowances, bad scans, bimini, cockpit cover, 14 m winter cover, handover |

## Assets

**Where the persona keeps it:** `models/sN/` (Rhino OBJ exports per job, job sheets), `patterns/` (allowance table,
the 2019 hand pattern), `materials/rolls.csv`. **Local set:**
`catalog/accept/inputs/greenfield/assets/ranked-surface-articulation-planner/` (internal only). **Placement:**
`samples/models/sN/` → `models/sN/` before session N; `samples/patterns/` and `samples/materials/` before the session
that names them (s2, s5, s8). Earlier folders stay. `check_inputs/` (the DXF measurer and the tamper script) is never
staged.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| spray hood v3 (4 panels, quads, normals, `.mtl`, a reference polyline), job sheet, three-flap test file | generated (`gen/build_all.py`), own work CC0 | 64 KB | s1 panels, areas, seams |
| winch cover (4 spherical gores), 2019 hand pattern DXF (R12) | generated | 22 KB | s2 refusal, compare |
| hood re-export (shuffled vertices, `g` groups, SIDE_S inward), split-top variant | generated (seed 4107) | 127 KB | s3 seams |
| hood v4 with a 38 mm domed crown on TOP (triangles) | generated | 67 KB | s4 LSCM, strain |
| seam/allowance table | generated | <1 KB | s5 |
| 5 damaged scans + note | generated (seed 4108) | 314 KB | s6 |
| four-bow bimini (3 paraboloid panels) | generated | 45 KB | s7 easing |
| cockpit cover split 7 ways and 3 ways, layout note, rolls | generated | 120 KB | s8 |
| 14 m winter cover, 8 panels, ≈ 197 000 triangles | generated at staging (`--big`), not committed | 15 MB | s9 |
| truth (`truth/flatpanel.json`) | generator + numpy LSCM | 6 KB | hidden checks |
| `check_inputs/dxfstat.py`, `check_inputs/dxf_nudge.py` | own QA scripts | 5 KB | DXF measurements, s10 tamper |

**Truth:** exact for developable panels (3-D area and lengths of the written mesh); LSCM reference with the area
scaled to the 3-D area; allowance areas from a mitred offset of the exact outline; notch counts from the 300 mm rule;
fabric metres from the stated nesting rule (wide tolerance). **Gaps:** no real boat scans (Rhino surfaces of real
customers are not public); the shapes are parametric but sized like real hoods and covers.

## Product thinking

**Vision.** Feed in the Rhino export and get cut files the cutter takes without edits, with a seam table and strain
numbers Rhys can check with a tape before cloth is cut.

**Who uses it and why.** Rhys for every job; the second patterner (from s10) for repeat work; the welding and sewing
benches read the seam table and notches; the yard's project manager reads the layout comparison (s8).

**Core domain model.**
- `Mesh`/`Panel`: name, vertices (mm), faces (quads triangulated on load), source file:line per face.
- `Seam`: the maximal chain of boundary edges two panels share (by coordinates, never by index), direction from the
  aft/port end, 3-D length, flattened length on each side.
- `Pattern`: flattened outline (2-D), method (exact unroll or LSCM), strain per edge, sew line, cut line, notches,
  label; saved as the product's own pattern file from s10.
- `AllowanceTable`: seam → type and allowance, free-edge hem, notch spacing.
- `Layout`: a split of one cover into panels, with strain, fabric metres and seam length.

**Hard technical cores.**
- OBJ as Rhino writes it: one object per panel with its own vertex copies, quads, `v//vn`, CRLF, `mtllib`/`usemtl`,
  `o` or `g`, polylines (`l`) that are not panels.
- Developability: angle defect per interior vertex; exact unrolling that keeps every edge length.
- LSCM: the conformal energy, two pinned vertices, sparse least squares; area scaling; strain per edge.
- Offsetting with different allowances per edge, mitred corners; notches at matching arc lengths on both panels.
- Easing: shorten the longer side's seam edge along the seam without moving its end points or the other seams.
- Nesting on a roll with selvedges (a stated heuristic) and fabric/seam metrics.
- Speed and memory on 200 000 triangles (s9): sparse assembly, no O(n²) seam search, parallel panels.

**Done at month 10.** `flatpanel` reads any Rhino OBJ the loft produces, checks it, unrolls or flattens every panel,
pairs and eases seams, adds allowances and notches, compares layouts, writes R12 DXF and SVG, verifies its own files,
and the second patterner can run it from the README.

**Session-killer guards.**
- Turn 1 of every session: the files are in `models/`, `patterns/` and `materials/` in the project folder; nothing
  else can be copied onto the machine; keep builds and test files inside the project folder.
- Turn 1 of s1 names the vendored doctest and rules out geometry libraries; s4 says Eigen was added to `third_party/`.
- Prompts quote the one number Rhys sees (Rhino's area, his tape measure), never the truth file.
- No prompt asks to install or download anything.

**Planted clashes (X):**
- **X1 (s2 → s4): exact unroll vs least-distortion flattening.** s2 builds a triangle-by-triangle unroller and
  refuses anything with an angle defect. In s4 the domed TOP must flatten anyway, by LSCM with area scaling: the
  `flatten` path needs a method per panel, and every output that assumed "2-D length = 3-D length" (seam table,
  compare) must now use the flattened lengths.
- **X2 (s3 → s7): seams as matched pairs vs seams that differ.** s3 treats a seam as one length shared by two panels.
  s4 shows the two sides differ after LSCM, and s7 must change one side's pattern edge (easing) without touching the
  other side, the seam end points or the neighbouring seams; the seam model must carry per-side lengths and edits.
- **X3 (s5 → s9): per-panel geometry code vs 200 000 triangles.** The allowance offset and notch placement written for
  hoods of 400 faces tend to be O(n²) and allocate per edge; the yacht cover needs linear passes and parallel panels
  while keeping byte-identical output (s10 determinism).

**Fixtures:** see Assets; generated by `gen/build_all.py` (geometry in `gen/geom.py`, QA measurements and the LSCM
reference in `gen/meshtruth.py`).

**Test surface:** `flatpanel panels OBJ`, `flatpanel check OBJ`, `flatpanel flatten OBJ --panel P|all --out DIR
[--seams CSV] [--fix-flips]`, `flatpanel seams OBJ [--ease] [--threshold MM] [--csv OUT]`, `flatpanel strain OBJ
--panel P --svg OUT`, `flatpanel compare-old OBJ --panel P OLD.dxf`, `flatpanel layouts A.obj B.obj --rolls CSV
--fabric NAME`, `flatpanel verify DXF --pattern FILE` (all GUESSES until built). DXF is measured QA-side by
`check_inputs/dxfstat.py` (layers, closed polylines, LINEs, TEXTs, perimeter, area); `ctest` must pass offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the panels** (add) | the loft's plug-in gives no numbers he can check, so his own flattening tool; first load the hood OBJ and list the panels and shared seams | quads triangulated (TOP 1.3436 m²); seams by coordinates across per-object vertex copies (1325.9, 1099.2 mm); reference polyline not a panel; no-normals file loads | `models/s1/hood_v3.obj`, `.mtl`, job sheet, `three_panels.obj` | B quad area, perimeter, test file, Q seam rule, README | doctest |
| 2 | **Unroll the developable panels** (add) | exact unroll, one R12 DXF per panel; refuse non-developable | areas/outlines kept (SIDE_P 0.9204 m², 4017.7 mm); closed POLYLINE in AC1009; winch gores refused with a reason; 2019 pattern −124.5 mm | `models/s2/winch_cover.obj`, `patterns/2019/hood_side_port.dxf` | B open outline, O panel list, compare, defect | none new |
| 3 | **Pair the seams** (add) | seam table with both sides; re-export must give the same answers | shuffled vertices, `g` groups, inward SIDE_S; split TOP centre seam 1332.0 mm; CSV | `models/s3/hood_v3_reexport.obj`, `hood_v3_splittop.obj` | B mirrored side, M direction, split top, CSV | none new |
| 4 | **Flatten the domed top** (add, X1) | the domed TOP flattened (LSCM, same area as the surface); the sides still unrolled | TOP 1.3676 m²; worst strain 1.06 %; sides unchanged; mismatch 9.1 / 6.9 mm on request | `models/s4/hood_v4_dome.obj` | B area scale, add strain figures and map, Q pins, T mismatch, add relief cuts | Eigen 3.4.0 |
| 5 | **Seam allowance and notches** (add) | the knife line on CUT with the allowance of each seam, the sew line kept on PEN | cut areas (1.0410, 1.4662 m²); notches 6 and 11; hem 40 mm; labels | `patterns/seam_types.csv` | B wrong allowance, add hem, add label, add notches, W notches moved | none new |
| 6 | **Bad meshes from the scan** (reliability) | check before flattening; name panel and fault; no cut file | hole, flips, fin, bad index, sliver; clean file passes; line numbers 414/496/513, 1926; fix-flips | `models/s6/*.obj` (5) + note | B crash, lines, C claim, fix-flips | none new |
| 7 | **Ease the mismatched seams** (add, X2) | worst mismatch, ease seams over 3 mm, list changes | 4.9 mm → under 1 mm; FWD seam (1.2 mm) untouched; threshold option | `models/s7/bimini_4bow.obj` | B over-easing, Q which side, threshold | none new |
| 8 | **Compare two seam layouts** (add) | strain, fabric on the roll, verdict per layout | ≈10.0 m vs ≈7.5 m; B strain 0.22 % > A; unknown fabric error; seam metres | `models/s8/cockpit_cover_{A,B}.obj`, note, `materials/rolls.csv` | B nesting, seam length, M price | none new |
| 9 | **The 14 m yacht cover** (optimise, X3) | flatten 200 k triangles fast, memory sane | < 90 s; list < 15 s; 58.986 m²; 4211.1 mm seams; < 2.5 GB; parallel deterministic | `models/s9/yacht_cover_14m.obj` (staging) | B slow parse, O regression, threads | none new |
| 10 | **Round trip and the second patterner** (support) | check a written DXF against the saved pattern, hand edits caught | clean verifies; 4 mm edit caught; dome verifies; same bytes twice; regressions | no new files | B rounding, add whole job in one command, add identical files, add what changed between two versions, README | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its output, edge cases and a doctest case. Merge two
small neighbouring turns rather than sending a five-minute one.

### S1 — Read the panels (add)
**Turn-1 intent:** Rhys is building `flatpanel`, a small C++ tool that turns the loft's 3D boat-cover panels into flat
cut patterns. Flattening today goes through an expensive per-seat plug-in on one PC that gives no numbers he can
check, and seam mismatches still show up as puckers on the boat; he wants a tool he controls. First scope: load the
spray hood OBJ that Rhino 8 exported (the job sheet next to it gives the export settings), list each panel with its
area in m², vertex and triangle counts, and which panels share an edge with the 3-D length of each shared seam. Rhino
writes each object with its own vertex block, quads and normals; SCAN_REF_GUNWALE is a reference polyline, not a
panel. doctest is in `third_party/`; no geometry libraries, he wants to read every line. Files in `models/s1/`.

**Deps before this session:** doctest 2.4.11 (vendored).

**Hidden checks:**
- Panels SIDE_P, TOP, SIDE_S, BACK; TOP 1.3436 m², BACK 1.4145 m² (±0.2 %; a reader that takes only the first three
  corners of each quad gets half).
- Seams found by coincident coordinates although the panels share no vertex indices: SIDE_P|TOP 1325.9 mm, BACK|TOP
  1099.2 mm (±1 mm); BACK neighbours SIDE_S.
- (R_perimeter) SIDE_P boundary 4017.7 mm. (R_three_panels) three_panels.obj (triangles, no normals, no `mtllib`)
  loads; FLAP_A 0.24 m².
- ctest passes.

**Stretch:** panel bounding box in the boat's axes [SIDE_P x 0–1250 mm]; warn on a panel name used twice.

**Fixtures:** `models/s1/hood_v3.obj`, `models/s1/hood_v3.mtl`, `models/s1/jobsheet_hood_v3.txt`,
`models/s1/three_panels.obj`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reader, areas, seams |
| 2 | B? (fallback Q) | Rhino says TOP is 1.344 m², the tool says about half | quad triangulation |
| 3 | add | boundary length per panel for the job-sheet tape numbers | perimeter |
| 4 | support | the three-flap test file must load too | OBJ variants |
| 5 | Q | how shared edges are found without shared indices; explanation only | seam rule |
| 6 | wrap | README with the Rhino export settings that work | — |

### S2 — Unroll the developable panels (add)
**Turn-1 intent:** the side, top and back panels are cut from cones and flats; unroll them exactly (every length and
the area kept) and write one DXF per panel for the Eastman cutter: R12 (AC1009), millimetres, one closed POLYLINE per
outline. A panel that cannot be unrolled exactly must be refused with the reason, not forced flat; the winch cover in
`models/s2/` is domed.

**Deps before this session:** none new.

**Hidden checks:**
- SIDE_P DXF: area 0.9204 m² (±0.1 %), outline 4017.7 mm (±2 mm); TOP 1.3436 m²; BACK 1.4145 m².
- `$ACADVER AC1009` and a closed polyline (flag 70 bit 1).
- winch_cover.obj: nonzero exit, a reason about curvature/developability.
- (R_compare_old) compare with the 2019 pattern: perimeter 124.5 mm shorter (±3), area 0.0112 m² less.
- (R_defect) the refusal names the worst angle defect, 1.34° (±0.15).

**Stretch:** grain line drawn along the longest seam [one LINE on layer GRAIN]; DXF `$EXTMIN/$EXTMAX` written.

**Fixtures:** `models/s2/winch_cover.obj`, `patterns/2019/hood_side_port.dxf`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | unroller, DXF writer |
| 2 | B? (fallback Q) | the cutter software shows the outline open at one corner | closed flag |
| 3 | O? (fallback L) | the panel list now prints flattened areas instead of 3-D | regression |
| 4 | add | compare SIDE_P with the 2019 hand pattern | compare |
| 5 | L | how far from developable a refused panel is | angle defect |
| 6 | wrap | README section on cutter files | — |

### S3 — Pair the seams (add)
**Turn-1 intent:** for every shared seam print both panels, the 3-D length, the flattened length on each side and the
difference. He re-exported the hood from Rhino 8 on another PC: vertex order shuffled, `g` groups instead of `o`, and
SIDE_S came out with its normals pointing inward; the seam table and the patterns must not change. Files in
`models/s3/`.

**Deps before this session:** none new.

**Hidden checks:**
- Re-export: SIDE_S|TOP 1325.9, BACK|SIDE_P 943.8, BACK|TOP 1099.2 mm (±1); the v3 file unchanged.
- SIDE_S flattens to 0.9204 m² (not refused, not negative).
- (R_split_top) split TOP: TOP_P|TOP_S 1332.0 mm, BACK|TOP_P 549.6 mm.
- (R_seam_csv) a seam CSV file next to the patterns.

**Stretch:** seam end points printed in boat coordinates.

**Fixtures:** `models/s3/hood_v3_reexport.obj`, `models/s3/hood_v3_splittop.obj`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | seam table |
| 2 | B? (fallback C) | SIDE_S comes out mirrored or with a negative area | winding |
| 3 | M | list each seam from the aft or port end, as the welders read it | direction |
| 4 | add | the version with the TOP split down the middle | seams meeting three panels |
| 5 | add | seam table as CSV next to the patterns | CSV |

### S4 — Flatten the domed top (add, X1)
**Turn-1 intent:** the v4 hood (`models/s4/hood_v4_dome.obj`) has a 38 mm domed crown on the TOP, and such a panel
cannot be unrolled: today the tool refuses it. Flatten it by least-squares conformal mapping (Eigen 3.4 is now in
`third_party/`), with the flat pattern holding as much cloth as the surface. The sides must still unroll exactly. The
TOP is written as triangles.

**Deps before this session:** Eigen 3.4.0 (vendored, header-only).

**Hidden checks:**
- TOP DXF area 1.3676 m² (±0.2 %); (R_strain; rule, turn 3) worst |strain| 1.06 % (±0.15), SVG written; SIDE_P outline 4017.7 mm.
- Flattening the whole hood exits 0 (TOP no longer refused).
- (R_mean_strain) mean |strain| 0.449 % (±0.08).
- (R_mismatch) seam table: SIDE_P|TOP 9.1 mm, BACK|TOP 6.9 mm (±0.8).

**Stretch:** strain colour scale legend in the SVG; per-panel method shown in the panel list.

**Fixtures:** `models/s4/hood_v4_dome.obj`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | LSCM, area |
| 2 | B? | the domed TOP pattern is 3 % smaller than the surface | area scaling |
| 3 | add | a flat dome always pulls somewhere, and he has to know where the cloth must stretch: the worst and the mean edge strain in percent, to hold against the plug-in, and a strain map as SVG that shows the spot (R_strain, R_mean_strain) | strain report |
| 4 | Q | why two pinned points do not change the shape; explanation only | LSCM |
| 5 | T (X1) | the seam table now shows the domed TOP edges against the sides | mismatch |
| 6 | add | a crown with more than his cloth takes needs a dart: try cuts from the edge towards the worst spot, show for one and for two darts how far the strain comes down and how much seam they cost, and write the pattern with the one he picks (no spec) | relief darts |
| 7 | wrap | README: domed panels | — |

### S5 — Seam allowance and notches (add)
**Turn-1 intent:** the patterns so far are the sew line only, and nobody can cut cloth on that. Add the allowance from
`patterns/seam_types.csv`: the knife line on layer CUT, outside the sew line by what that seam needs, welded or sewn,
with clean corners, and the sew line kept on layer PEN. First the seams; the free edges and the notch spacing in that
table come after.

**Deps before this session:** none new.

**Hidden checks:**
- PEN closed outline 0.920 m². (R_hem; rule, turn 3) SIDE_P CUT area 1.0410 m², TOP 1.4662 m² (±0.4 %): both have free edges.
- (R_notches; rule, turn 5) NOTCH lines: SIDE_P 6 (4 + 2), TOP 11 (4 + 4 + 3).
- (R_hem) BACK cut area 1.5325 m² (its bottom edge is a 40 mm hem).
- (R_label) a TEXT on PEN with the panel name.

**Stretch:** notch numbers printed beside each notch; a cut file per fabric colour.

**Fixtures:** `patterns/seam_types.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | offsets |
| 2 | B? (fallback Q) | the welded seam got 15 mm | allowance lookup |
| 3 | add | free edges take the hem from the table, with mitred corners where a hem meets a seam (R_hem) | hem |
| 4 | add | panel name and job number on the pattern (R_label) | TEXT |
| 5 | add | two panels have to be sewn together without creeping: notches as short LINE entities on layer NOTCH, every 300 mm along each seam from its aft/port end, stopping 50 mm short of the far end, on both panels so that they line up (R_notches) | notches |
| 6 | W? | after the notches a label sits across the sew line, or the notches moved off it | notch positions |
| 7 | wrap | README: layers and the table | — |

### S6 — Bad meshes from the scan (reliability)
**Turn-1 intent:** the apprentice's quick clean-ups produce broken files (note in `models/s6/`); check a model before
flattening, say which panel and what is wrong, exit with an error and write no cut file; the clean hood must still pass.

**Deps before this session:** none new.

**Hidden checks:**
- hood_scan_hole (TOP), hood_flipped (SIDE_P, 3 faces), hood_nonmanifold (SIDE_S fin), hood_badindex (index 9999 in
  BACK), hood_degenerate (TOP sliver): nonzero exit, panel and fault named.
- hood_v3 passes; no DXF from the holed file.
- (R_lines) flipped faces at OBJ lines 414, 496, 513; bad index at line 1926.
- (R_fix_flips) with the fix option SIDE_P flattens to 0.9204 m²; the holed file is still refused.

**Stretch:** all problems in one run, not just the first [hood_flipped lists all three faces].

**Fixtures:** `models/s6/hood_scan_hole.obj`, `models/s6/hood_flipped.obj`, `models/s6/hood_nonmanifold.obj`,
`models/s6/hood_badindex.obj`, `models/s6/hood_degenerate.obj`, `models/s6/README_scans.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | mesh checks |
| 2 | B? | the bad index file crashes | parse errors |
| 3 | add | faces named by their OBJ line | line numbers |
| 4 | C? (fallback L) | "checks everything", but the sliver went through | claim |
| 5 | add | option to turn flipped faces round and carry on | fix-flips |

### S7 — Ease the mismatched seams (add, X2)
**Turn-1 intent:** on the four-bow bimini the flattened panels' shared edges differ; print a "worst seam mismatch"
line, ease every seam over 3 mm by adjusting the longer side's pattern edge (end points fixed), print what was
changed, and leave seams under the threshold alone. File in `models/s7/`. The v4 hood's domed TOP keeps its pattern
and its reported worst strain.

**Deps before this session:** none new.

**Hidden checks:**
- Before: worst mismatch 4.9 mm (±0.7), on BIMINI_AFT|BIMINI_MID.
- Easing names AFT|MID; worst under 1 mm afterwards; FWD|MID still about 1.2 mm; exit 0.
- (R_threshold) with 1 mm the FWD|MID seam is eased too.
- Regression: the hood TOP strain unchanged.

**Stretch:** ease shared between both sides (half each) as an option.

**Fixtures:** `models/s7/bimini_4bow.obj`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | easing |
| 2 | B? (fallback Q) | easing changed the FWD seam too | threshold |
| 3 | Q | which side gets eased and why; explanation only | method |
| 4 | add | threshold as an option for clear PVC | option |

### S8 — Compare two seam layouts (add)
**Turn-1 intent:** the same cockpit cover split two ways (note in `models/s8/`); for each layout show the worst strain
and the fabric used on the chosen roll from `materials/rolls.csv` (each panel's long extent along the roll, up to two
panels side by side inside the selvedges, 25 mm seams and 40 mm hems included), and say which wins on what.

**Deps before this session:** none new.

**Hidden checks:**
- A ≈ 10.0 m, B ≈ 7.5 m of Sunbrella Marine 152 (±12 %); B's worst strain 0.22 % (±0.06) and higher than A's.
- All panels A1…A7, B1…B3 listed; an unknown fabric is an error (hunt).
- (R_seam_length) 14.56 m vs 4.85 m of seam.

**Stretch:** the nesting written as an SVG per layout.

**Fixtures:** `models/s8/cockpit_cover_A.obj`, `models/s8/cockpit_cover_B.obj`, `models/s8/layout_note.txt`,
`materials/rolls.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | layouts |
| 2 | B? | the narrow panels are laid one per width | nesting |
| 3 | add | total seam length per layout | seam metres |
| 4 | M | cost in pounds from the price column | price |

### S9 — The 14 m yacht cover (optimise, X3)
**Turn-1 intent:** the winter cover for a 14 m ketch (README in `models/s9/`) has about 200 000 triangles and the old
plug-in took 40 minutes; list, check and flatten all eight panels in well under a minute on the cutter PC (8 GB) with
the same answers as before.

**Deps before this session:** none new (std::thread).

**Hidden checks:** flatten all < 90 s; list < 15 s; total 58.986 m²; COVER_4|COVER_5 4211.1 mm; peak RSS < 2.5 GB;
hood unchanged; (R_threads) parallel output byte-identical across runs.

**Fixtures:** `models/s9/yacht_cover_14m.obj` (15 MB, staging), `models/s9/README_yacht_cover.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | speed |
| 2 | B? | listing alone takes 20 s | parser |
| 3 | O? | after the speed-up the hood TOP strain changed | regression |
| 4 | add | use the other cores | threads |

### S10 — Round trip and the second patterner (support)
**Turn-1 intent:** one point moved by hand on the cutter PC is enough for a hood that does not fit. Re-read a DXF the
tool wrote and check it against the saved pattern, so that a hand edit is caught and named before the cloth is cut.
The patterns themselves, with their allowances and hems and the eased seams, stay as they are.

**Deps before this session:** none new.

**Hidden checks:** clean SIDE_P verifies (exit 0); a copy with one vertex moved 4 mm fails naming the difference; the
domed TOP verifies; (R_identical; rule, turn 4) two runs give identical files; allowance and easing regressions; ctest passes.

**Fixtures:** no new files (check-time tamper script `check_inputs/dxf_nudge.py`, never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | verify |
| 2 | B? | verify fails on the domed TOP it just wrote | tolerance |
| 3 | add | the whole hood in one command: check the model, flatten every panel, write the cut files, verify each of them and end with one job sheet that says which files may go to the cutter (no spec) | pipeline |
| 4 | add | the cutter's job history shows changes that are none: the same model has to give byte-identical files on every run (R_identical) | deterministic output |
| 5 | add | customers come back after years: compare a new version of a hood with the job as it was cut, panel by panel, say which pieces can be cut from the old files and which not, and draw old and new outline on top of each other for those that changed (no spec) | versions compared |
| 6 | wrap | the guide for the second patterner | — |

## Concerns

- LSCM truth depends on the method stated in the s4 ask (LSCM, area scaled); an ARAP or angle-based flattener gives
  different strain and mismatch numbers. Tolerances (0.15 % strain, 0.7–0.8 mm mismatch) allow implementation noise,
  not another method.
- Fabric metres (s8) come from a nesting heuristic; ±12 % plus the ordering is all that is checked.
- DXF layer names (CUT, PEN, NOTCH) are given in the s5 ask; a product that ignores them fails the notch checks.
- The s9 OBJ (15 MB) is generated at staging (`python3 -I gen/build_all.py --big`) and must be gitignored in the
  project; specs reach it as `project:models/s9/yacht_cover_14m.obj`.
- numpy is needed QA-side to regenerate truth (`gen/meshtruth.py`); the samples themselves are stdlib-generated.
- Eastman, Rhino, Leica BLK360 and Sunbrella are named as the tools and cloth the persona uses; no claim to represent
  them.
