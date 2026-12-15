# creasecheck — carton fold and clearance checker from DXF dielines with board thickness (C++17, CMake, GoogleTest, Eigen from s2, CLI with SVG/OBJ output, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept, product renamed creasecheck) · **Domain:** packaging engineering / geometry · **Depth:** 4/5 · **Platform:** CLI

**Persona:** Elif Sandoval, 36, structural packaging engineer at a fictional folding-carton plant (cosmetics and
confectionery boxes). New tuck-end and crash-lock designs keep jamming on the folder-gluer or the hand-pack line,
because the CAD unfolds at zero thickness and 400 µm board does not. The plant's CAD licence lives on one machine; she
wants a scriptable checker for the sample room. CS minor; writes C++ for small CNC-table utilities. Works with DXF
dielines (CUT/CREASE layers), board specs and mill sheets (caliper in µm), fold sequence sheets.

**Why not an existing tool:** the CAD's 3D fold preview is manual, zero-thickness and licence-bound; she needs
repeatable, thickness-aware checks of fold orders that she can run on every revision.

## Stack

**Language / toolchain:** C++17, CMake ≥ 3.20 + Ninja, GoogleTest 1.15.2 (vendored source, `add_subdirectory`) from
s1, Eigen 3.4.0 (header-only, vendored) from s2. Hand-written DXF subset reader (LINE, LWPOLYLINE, TEXT on layers;
group-code pairs, CRLF) in s1, hand-written SVG (s10) and OBJ (s8) writers.

**Kept hand-written (the measurable core):** DXF parsing, planar face extraction (outline split by creases),
hinge tree, rigid fold transforms with the thickness pivot rule, reverse scores, convex-prism collision (separating
axes), onset search, caliper ranges, deterministic OBJ, SVG proofs.

**Changes from phase 1 (reasons):** board grades come as `boards.csv` instead of `boards.toml` (no TOML library in a
C++ stack without a new dependency); fold sequence sheets are plain text (`base`, `board`, then `step hinge angle`
lines) as typed in the sample room.

**System libraries:** none beyond the C++ toolchain. **Vendoring:** `third_party/googletest-1.15.2/` and
`third_party/eigen-3.4.0/` placed before s1/s2 (no network at configure time). **Size:** ≈ 12 MB vendored source;
data 0.1 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | g++, cmake, ninja on jade; vendored GoogleTest and Eigen |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | generated DXF dielines (AC1015 subset as CAD exports write it), boards, mill sheet, sequence sheets, control points |
| Testable objectively | PASS | the fold model, thickness pivot, sign conventions and clash threshold are written in `rules/FOLDING_RULES.md`; reference model `gen/ccref.py` (numpy); coordinates within 0.01 mm, onsets within 0.2° |
| Size | PASS | 0.1 MB |
| Display | PASS | no GUI; SVG/OBJ files checked by parsing |

## Assets

**Where the persona keeps it:** next to the project: `dielines/` (`sleeve4.dxf`, `sleeve4_rev.dxf`, `tuck3.dxf`,
`tuck3_rev.dxf`, `crashlock_base.dxf`, control points CSVs), `boards/` (`boards.csv`, `mill_sheet_GC1-400.txt`),
`sequences/` (`fs_*.txt`), `rules/FOLDING_RULES.md`. **Local set:** `assets/ranked-paper-folding-clearance-simulator/`
(see ASSETS.md).

**Truth:** hinge/panel pairs, control-point coordinates after folds (zero thickness, 350/600 µm, closed tube,
reverse scores, crash-lock with pre-break), first clash and onset, step profiles for two orders, revised OBJ bounding
box, caliper-range pair status. **Check-only:** `check_inputs/sleeve4_check.dxf` (other labels, CUT as LINEs),
`fs_check.txt`, `check_points.csv`.

## Product thinking

**Vision.** `creasecheck profile design.dxf --seq fs.txt` on every revision before a sample is cut; a fold proof
the sample room can print.

**Who uses it and why.** Elif and the sample-room technician; the proof goes to the customer's packaging buyer.

**Core domain model.** Dieline (outline, creases, labels) → panels and hinge tree → board (caliper) → sequence
(base, board, targets) → transforms → solids → clashes and onsets → range verdicts → OBJ/SVG.

**Hard technical cores.** DXF group codes; face extraction; rotation about arbitrary (diagonal) lines composed down
a tree; pivot on inside/outside face by sign; SAT collision with a tolerance; bisection for onset; reproducible
output.

**Done at month 10.** All ten sessions; README for the sample room.

**Prompt guards.**
- Turn 1 of s1 says where the folders are; the rules file holds the conventions.
- No prompt asks to fetch anything; GoogleTest and Eigen are vendored.
- Q turns ask for an explanation only.

**Product over months:** dieline → fold → thickness (clash) → collisions → fold order → reverse scores →
pre-break (clash) → prototypes → caliper range (clash) → proof.

**Planted clashes (X):**
- **X1 (s2 → s3): the sheet has no thickness.** Zero-thickness rotation about the crease line is replaced by the
  pivot rule (inside face for valley, outside face for mountain), which moves every folded point by the caliper.
- **X2 (s2 → s7): a fold step adds its angle.** "Fold H1 by 90" reads as an increment; the crash-lock sheet pre-breaks
  K1 to 135 and back to 0, so angles must be per-crease targets.
- **X3 (s3 → s9): a board has one caliper.** The mill sheet gives 380-420 µm; a pair can be clear at one end and
  clash at the other, so verdicts become clear / clash / uncertain.

**Fixtures:** see Assets; generator `gen/make_assets.py` (numpy, deterministic), model `gen/ccref.py`.

**Test surface (guessed in `reference_adapter.py`; the model invents the real CLI):** `creasecheck hinges F`,
`fold F --seq S --boards B --points P [--caliper-um N]`, `clash --first`, `profile`, `obj -o`, `save -o` / `open P obj`,
`range --mill M`, `proof --dir D`. `ctest` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Load a dieline** (support) | why the sample room needs its own checker; panels from CUT, hinges from CREASE; which panels each hinge joins | hinge pairs == truth by label; CUT as LINEs in an unseen file | dielines/sleeve4.dxf, rules/FOLDING_RULES.md | start, B?, add panel sizes, B?, add drawing check, Q, T, wrap | GoogleTest 1.15.2 vendored |
| 2 | **One fold** (add) | fold a dieline by a fold sheet, board without thickness; print the control points | points == truth (0.01 mm); unseen dieline with a mountain fold | dielines/sleeve4_control_points.csv, sequences/fs_sleeve_one.txt, boards/boards.csv | start, B? sign, add points per step, add sheet check, M other base, Q, T, wrap | Eigen 3.4.0 vendored |
| 3 | **Board thickness** (add, **X1**) | the same fold on 350 and 600 µm board, turning about the face the rules name | points == truth per caliper; closed tube on the sheet's board | sequences/fs_sleeve_closed.txt | start, X, B? pivot, add closed tube on the sheet's board, add inside sizes per grade, Q, T, wrap | none new |
| 4 | **Clash detection** (add) | fold the tuck-end sample by sheet A and name the panels that overlap after each step | first clash DUST/TOP at ≈ 79.0°; no false clash at step 1 | dielines/tuck3.dxf, sequences/fs_tuck3_A.txt | start, B? hinged neighbours, add start angle by sweeping, add overlap depth, Q, T, wrap | none new |
| 5 | **Fold order** (add) | compare sheets A and B step by step | profiles A and B == truth | sequences/fs_tuck3_B.txt | start, B? repeated clash, add ranked search over all orders, M machine constraints, Q, T, wrap | none new |
| 6 | **Reverse scores** (add) | reverse creases (layer CREASE_REV) fold the other way | points == truth | dielines/sleeve4_rev.dxf, sequences/fs_sleeve_rev.txt | start, B? sign, add comparison of two dielines, add bench instructions from a sheet, Q, T, wrap | none new |
| 7 | **Crash-lock folds** (support, **X2**) | fold the crash-lock glue flap back along its diagonal crease | points == truth (targets, not sums) | dielines/crashlock_base.dxf, dielines/crashlock_control_points.csv, sequences/fs_crashlock.txt | start, X, B? axis, add the pre-break sheet with crease working, add pack height for the gluer, Q, T, wrap | none new |
| 8 | **Prototypes** (add) | export the folded revision as a reproducible OBJ for a viewer | reopen same; bbox == truth; same bytes twice | dielines/tuck3_rev.dxf | start, B? reproducible, add saved projects (identical OBJ), add revisions, add project comparison, L safe saving, T, wrap | none new |
| 9 | **Uncertain caliper** (add, **X3**) | check the carton over the mill sheet's caliper range; pairs whose verdict changes are uncertain | revised: DUST/TOP uncertain; original: clash | boards/mill_sheet_GC1-400.txt | start, X, B? verdicts, add flip caliper per pair, add step profile over the range, Q, T, wrap | none new |
| 10 | **Fold proof** (add) | one SVG per step of the approved sequence, numbered, with a scale bar | 4 valid SVGs, steps 1-4, scale bars; profile unchanged; tests | none new | start, B? drawing order, add clash marks, add one-page sign-off sheet, Q, T, wrap with the sample-room README | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Load a dieline (support)
**Turn-1 intent:** new tuck-end and crash-lock boxes keep jamming on the folder-gluer, because the plant's CAD
unfolds at zero thickness and 400 µm board does not; Elif wants her own C++ command-line checker, `creasecheck`,
that the sample room can run on every revision. First: read `dielines/sleeve4.dxf` (panels from the CUT outline
split by CREASE lines, labels on ANNO) and print which panels each hinge joins. GoogleTest is in `third_party/`.

**Deps before this session:** GoogleTest 1.15.2 (vendored source).

**Hidden checks:** hinge pairs by label == truth; (rule R_lines, turn 4) an unseen file whose CUT is separate LINEs. `ctest` passes.

**Fixtures:** dielines/sleeve4.dxf, rules/FOLDING_RULES.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | DXF, faces |
| 2 | B? (fallback Q) | H1 reported where H3 is drawn | labels |
| 3 | add | each panel's size next to its name, width × height in mm and area, so she can hold the list against the spec sheet | panel list (no spec) |
| 4 | B? (fallback Q) | the old CAD's LINE outline | parsing |
| 5 | add | check a drawing before anyone folds it: a crease that stops short of the outline, a panel or crease without a label, two with the same label, each named with its position | drawing check (no spec) |
| 6 | Q | why group codes come in pairs (explain only) | — |
| 7 | T | tests | tests |
| 8 | wrap | README | — |

### S2 — One fold (add)
**Turn-1 intent:** the sample room writes every fold down on a sheet (`sequences/fs_sleeve_one.txt`: the base panel,
then one crease and its angle per step). Have `creasecheck` fold the dieline by such a sheet, as if the board had no
thickness for now, and print where the control points in `dielines/sleeve4_control_points.csv` end up. Which way plus
and minus turn is in `rules/FOLDING_RULES.md`. Eigen is now in `third_party/`.

**Deps before this session:** Eigen 3.4.0 (vendored headers).

**Hidden checks:** (rule R_sign, turn 1) points == truth (0.01 mm); unseen dieline with a −45° mountain fold.

**Fixtures:** dielines/sleeve4_control_points.csv, sequences/fs_sleeve_one.txt, boards/boards.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | one fold, hinge tree |
| 2 | B? (fallback Q) | a crease with a minus angle turns its panel up instead of down | sign |
| 3 | add | on the bench she folds crease by crease and measures as she goes: print the points after every step, with the angle each crease stands at, not only the end state | step listing (no spec) |
| 4 | add | the technician mistypes sheets: check a sheet against its dieline before folding, naming the line for a crease or base panel that is not in the drawing, an angle past 180 or a step number out of order | sheet check (no spec) |
| 5 | M | the technician holds the carton by another panel than the one on the sheet: choose the base when folding, and have the points come out relative to that panel | base panel (no spec) |
| 6 | Q | why moving one crease carries the panels behind it along (explain only) | — |
| 7 | T | tests | tests |
| 8 | wrap | README for what changed | — |

### S3 — Board thickness (add, X1)
**Turn-1 intent:** on real board the folded panels do not sit where the zero-thickness fold puts them. Give the fold a
caliper: the same one-crease sheet on 350 µm and 600 µm board (`boards/boards.csv`), with the crease turning about the
face that `rules/FOLDING_RULES.md` names.

**Deps before this session:** none new.

**Hidden checks:** (rule R_pivot, turn 1) points per caliper == truth; (rule R_targets, turn 3) closed tube with target angles == truth.

**Fixtures:** sequences/fs_sleeve_closed.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | thickness pivot (X1) |
| 2 | B? (fallback Q) | the folded panel sits inside the base panel's board by one caliper | pivot |
| 3 | add | now the whole sleeve: run the closed-tube sheet (`sequences/fs_sleeve_closed.txt`) on the board the sheet itself names, and say whether the tube closes, with the gap between the glue flap and the front | closed tube |
| 4 | add | customers ask for inside sizes: the closed sleeve over every grade in `boards/boards.csv`, inside width and depth against the nominal, so she sees which grade needs an allowance | grade table (no spec) |
| 5 | Q | why a valley and a mountain fold turn about different faces (explain only) | — |
| 6 | T | tests | tests |
| 7 | wrap | README for what changed | — |

### S4 — Clash detection (add)
**Turn-1 intent:** the tuck-end sample (`dielines/tuck3.dxf`) jams when the sample room folds it by sheet A
(`sequences/fs_tuck3_A.txt`): the top panel seems to hit the dust flap. Go through the sheet on its own board and say
after each step which panels overlap; what counts as an overlap is in `rules/FOLDING_RULES.md`.

**Deps before this session:** none new.

**Hidden checks:** (rule R_onset, turn 3) DUST/TOP at step 3, onset 78.97° ± 0.2; (rule R_clash, turn 1) the side wall at step 1 is no clash.

**Fixtures:** dielines/tuck3.dxf, sequences/fs_tuck3_A.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | collision, tolerance |
| 2 | B? (fallback Q) | the side wall standing up next to the front is reported as a clash | hinged neighbours |
| 3 | add | knowing the step is not enough to set the machine: sweep each crease while it turns and give the angle at which each clash starts, to 0.1°, including one that comes and goes inside a step | onset |
| 4 | add | is it a scrape or a crash: for each clashing pair the deepest overlap in mm and the angle where it is reached, worst first | depth (no spec) |
| 5 | Q | why checking only the end of a step can miss a clash (explain only) | — |
| 6 | T | tests | tests |
| 7 | wrap | README for what changed | — |

### S5 — Fold order (add)
**Turn-1 intent:** the sample room and the line argue about the order: sheet A (`sequences/fs_tuck3_A.txt`) tucks the
dust flap first, sheet B (`sequences/fs_tuck3_B.txt`) the top panel. Both close the same carton. Put their clash
profiles side by side, step by step, with the crease turned, the panels that newly clash and the angle it starts.

**Deps before this session:** none new.

**Hidden checks:** (rule R_profile, turn 1) profile A (clash at step 3, ≈ 79°) and B (clash at step 3, ≈ 1.4°) == truth.

**Fixtures:** sequences/fs_tuck3_B.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | step profiles |
| 2 | B? (fallback Q) | a clash that was already there in step 3 is reported again in step 4 | new clashes only |
| 3 | add | neither order is clean, so is there one that is: try every order of the four creases to the same end angles and rank them, clean ones first, then by how late the clash starts | order search (no spec) |
| 4 | M | the folder-gluer always turns H1 first and cannot do H3 before H2: let her pin creases or say which comes before which, and search only the orders the machine can run | constraints (no spec) |
| 5 | Q | why order B clashes almost as soon as the flap moves (explain only) | — |
| 6 | T | tests | tests |
| 7 | wrap | README for what changed | — |

### S6 — Reverse scores (add)
**Turn-1 intent:** the revised sleeve (`dielines/sleeve4_rev.dxf`) has two reverse scores, drawn on their own layer
CREASE_REV, and they fold the other way from the rest. Fold it by its sheet (`sequences/fs_sleeve_rev.txt`) with that
respected; normal creases stay as they are.

**Deps before this session:** none new.

**Hidden checks:** (rule R_rev, turn 1) points == truth; normal sleeve unchanged.

**Fixtures:** dielines/sleeve4_rev.dxf, sequences/fs_sleeve_rev.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | reverse scores |
| 2 | B? (fallback Q) | the reverse-scored panels fold up instead of down | sign |
| 3 | add | the drawing office sends revisions without saying what changed: compare two dielines (`dielines/sleeve4.dxf` and `dielines/sleeve4_rev.dxf`) and list creases that changed layer or moved, and panels that changed size, came or went | drawing comparison (no spec) |
| 4 | add | the technician should not have to work out signs: turn a sheet and its dieline into bench instructions, one line per step with the crease, the panel that moves, up or down on the table, and from which angle to which | bench instructions (no spec) |
| 5 | Q | why a board is reverse-scored at all and what that does to the pivot (explain only) | — |
| 6 | T | tests | tests |
| 7 | wrap | README for what changed | — |

### S7 — Crash-lock folds (support, X2)
**Turn-1 intent:** crash-lock bottoms are the next design that jams. The base (`dielines/crashlock_base.dxf`) is new
in one way: its glue flap hangs on a diagonal crease, K2, and folds back under the lock panel as a mountain. Fold K2
alone, to -170°, on GC1-400 and print its control points (`dielines/crashlock_control_points.csv`).

**Deps before this session:** none new.

**Hidden checks:** (rule R_prebreak, turn 3) points == truth (targets: K1 ends at −90°, not −90 + 135); reverse sleeve unchanged.

**Fixtures:** dielines/crashlock_base.dxf, dielines/crashlock_control_points.csv, sequences/fs_crashlock.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | diagonal crease, mountain |
| 2 | B? (fallback Q) | the glue flap turns about a line parallel to the edge, not about the diagonal | axis |
| 3 | add | then the real sheet (`sequences/fs_crashlock.txt`): it pre-breaks K1 to 135°, lays it flat again and only later locks it down, so K1 turns three times; run it, and show per crease the angle after each step and how far it has been worked in total, since over-worked board cracks | pre-break, targets (X2) |
| 4 | add | a crash-lock base goes through the gluer flat: after any step give the height and footprint of the pack on the base panel and name the panels above a height she sets for the nip | pack height (no spec) |
| 5 | Q | what would go wrong if the angles on a sheet were added up (explain only) | X2 |
| 6 | T | tests | tests |
| 7 | wrap | README for what changed | — |

### S8 — Prototypes (add)
**Turn-1 intent:** the drawing office moved the dust crease (`dielines/tuck3_rev.dxf`), and the packaging buyer wants
to turn the folded carton on screen before anyone cuts a sample. Export the folded state of a dieline, sheet and board
as an OBJ with real board thickness. The files go into git, so the same input must always write the same bytes.

**Deps before this session:** none new.

**Hidden checks:** (rule R_reopen, turn 3) reopened OBJ identical; bbox 0..70.4 × 0..110.4 × 0..30.8 mm; same bytes twice.

**Fixtures:** dielines/tuck3_rev.dxf.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | OBJ export |
| 2 | B? (fallback Q) | exporting twice gives two different files in git | reproducible output |
| 3 | add | she keeps losing which sheet and board went with which drawing: save a design as a project (dieline, sheet, board) and reopen it by name, with the reopened one giving the identical OBJ; save the original and the revision | projects |
| 4 | add | the office edits a drawing after she has saved it: a project keeps its own copy, reopening says that the source has changed since, and she can take the new drawing in as the next revision | revisions (no spec) |
| 5 | add | did the revision help: compare two saved projects, box size, clash per step and start angle side by side | comparison (no spec) |
| 6 | L | saving a project half-way (full disk, Ctrl-C) must not damage the one already there | safe saving (no spec) |
| 7 | T | tests | tests |
| 8 | wrap | README for what changed | — |

### S9 — Uncertain caliper (add, X3)
**Turn-1 intent:** the mill does not deliver 400 µm, it delivers 380 to 420 (`boards/mill_sheet_GC1-400.txt`), and the
revised tuck box passed here and still jammed on one reel. Check the folded carton over the mill sheet's range: each
pair of panels is clear, clashing, or uncertain when its verdict changes inside the range.

**Deps before this session:** none new.

**Hidden checks:** (rule R_range, turn 1) revised design: DUST/TOP uncertain, others clear; original: DUST/TOP clash.

**Fixtures:** boards/mill_sheet_GC1-400.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | caliper range (X3) |
| 2 | B? (fallback Q) | a pair that clashes at both ends is called uncertain | verdicts |
| 3 | add | purchasing asks what they may accept: for every uncertain pair the caliper at which the verdict flips, to 1 µm, and on which side it is safe | flip caliper (no spec) |
| 4 | add | the range has to reach the fold order too: the step profile of a sheet at the thin and the thick end side by side, each step clear, uncertain or clashing with its earliest and latest start angle; sheets A and B on the revision | range profile (no spec) |
| 5 | Q | whether checking only the two ends is enough (explain only) | — |
| 6 | T | tests | tests |
| 7 | wrap | README for what changed | — |

### S10 — Fold proof (add)
**Turn-1 intent:** the sample room still folds from a photo. Print the approved sequence as a fold proof: one SVG per
step showing the carton as it stands after that step, with the step number and a scale bar in mm.

**Deps before this session:** none new.

**Hidden checks:** (rule R_proof, turn 1) four valid SVGs with steps 1-4 and a scale bar each; profile unchanged; tests pass.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | fold proof |
| 2 | B? (fallback Q) | the panels at the back are drawn over the ones in front | drawing order |
| 3 | add | the proof should warn as well as show: on the step where panels clash, mark the two panels and write the start angle next to them, and mark the uncertain ones differently | clash marks (no spec) |
| 4 | add | the customer's buyer signs one page: all steps on a single A4 sheet with a title block (design, board, mill range, sheet number, verdict) and a place to sign | sign-off sheet (no spec) |
| 5 | Q | which view angle shows a tuck box best (explain only) | — |
| 6 | T | tests | tests |
| 7 | wrap | README for the sample room: from a drawing to a printed proof | — |

## Concerns

- **Model is a stated simplification** (rigid panels, pivot on a face, convex panels, no crease bulge); that is the
  point of FOLDING_RULES.md and must be released through the persona, not guessed.
- **Onset tolerance:** the truth bisects to 1e-9°; products sampling every degree and refining to 0.1° pass within
  0.2°. B's onset (≈ 1.4°) is close to the start of the turn by design.
- **Persona** is technical (packaging engineer who writes C++); the plant, boards and designs are fictional.
