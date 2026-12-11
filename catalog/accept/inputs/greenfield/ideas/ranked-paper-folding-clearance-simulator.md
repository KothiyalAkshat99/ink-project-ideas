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
| 1 | **Load a dieline** (support) | panels from CUT, hinges from CREASE; which panels each hinge joins | hinge pairs == truth by label; CUT as LINEs in an unseen file | dielines/sleeve4.dxf, rules/FOLDING_RULES.md | start, B?, Q, add, T, wrap | GoogleTest 1.15.2 vendored |
| 2 | **One fold** (add) | fold H1 by 90°; print the control points | points == truth (0.01 mm); unseen dieline with a mountain fold | dielines/sleeve4_control_points.csv, sequences/fs_sleeve_one.txt, boards/boards.csv | start, B?, M, Q, T, wrap | Eigen 3.4.0 vendored |
| 3 | **Board thickness** (add, **X1**) | same fold on 350 and 600 µm board | points == truth per caliper; closed tube on the sheet's board | sequences/fs_sleeve_closed.txt | start, X, B?, Q, T, wrap | none new |
| 4 | **Clash detection** (add) | the top panel hits the dust flap: which faces, from which angle | first clash DUST/TOP at ≈ 79.0°; no false clash at step 1 | dielines/tuck3.dxf, sequences/fs_tuck3_A.txt | start, B?, M, Q, T, wrap | none new |
| 5 | **Fold order** (add) | compare two orders step by step | profiles A and B == truth | sequences/fs_tuck3_B.txt | start, B?, Q, M, T, wrap | none new |
| 6 | **Reverse scores** (add) | reverse creases fold the other way | points == truth | dielines/sleeve4_rev.dxf, sequences/fs_sleeve_rev.txt | start, B?, Q, T, wrap | none new |
| 7 | **Crash-lock folds** (support, **X2**) | mountain folds, a diagonal crease and a pre-break | points == truth (targets, not sums) | dielines/crashlock_base.dxf, dielines/crashlock_control_points.csv, sequences/fs_crashlock.txt | start, X, B?, M, T, wrap | none new |
| 8 | **Prototypes** (add) | save original and revised designs; reopened = identical OBJ | reopen same; bbox == truth; same bytes twice | dielines/tuck3_rev.dxf | start, B?, L, Q, T, wrap | none new |
| 9 | **Uncertain caliper** (add, **X3**) | mill sheet 380-420 µm: mark marginal pairs uncertain | revised: DUST/TOP uncertain; original: clash | boards/mill_sheet_GC1-400.txt | start, X, B?, Q, T, wrap | none new |
| 10 | **Fold proof** (add) | per-step SVGs with step numbers and scale bar, README | 4 valid SVGs, steps 1-4, scale bars; profile unchanged; tests | none new | start, B?, Q, T, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Load a dieline (support)
**Turn-1 intent:** wants a C++ command-line checker `creasecheck`. First: read `dielines/sleeve4.dxf` (panels from
the CUT outline split by CREASE lines, labels on ANNO) and print which panels each hinge joins. GoogleTest is in
`third_party/`.

**Deps before this session:** GoogleTest 1.15.2 (vendored source).

**Hidden checks:** (rule) hinge pairs by label == truth; (rule) an unseen file whose CUT is separate LINEs. `ctest` passes.

**Fixtures:** dielines/sleeve4.dxf, rules/FOLDING_RULES.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | DXF, faces |
| 2 | B? (fallback Q) | H1 reported where H3 is drawn | labels |
| 3 | B? (fallback Q) | the old CAD's LINE outline | parsing |
| 4 | Q | why group codes come in pairs (explain only) | — |
| 5 | T | tests | tests |
| 6 | wrap | README | — |

### S2 — One fold (add)
**Turn-1 intent:** fold H1 by 90° with the front as base and print the measured control points
(`dielines/sleeve4_control_points.csv`, `sequences/fs_sleeve_one.txt`). Eigen is now vendored.

**Deps before this session:** Eigen 3.4.0 (vendored headers).

**Hidden checks:** (rule) points == truth (0.01 mm); unseen dieline with a −45° mountain fold.

**Fixtures:** dielines/sleeve4_control_points.csv, sequences/fs_sleeve_one.txt, boards/boards.csv.

### S3 — Board thickness (add, X1)
**Turn-1 intent:** the same fold with 350 µm and 600 µm board; the pivot has to follow the rules file; then the
closed tube on the sheet's GC1-400.

**Deps before this session:** none new.

**Hidden checks:** (rule) points per caliper == truth; (rule) closed tube with target angles == truth.

**Fixtures:** sequences/fs_sleeve_closed.txt.

### S4 — Clash detection (add)
**Turn-1 intent:** on `dielines/tuck3.dxf` with sheet A the top panel hits the dust flap; say which panels clash and
at what angle it starts.

**Deps before this session:** none new.

**Hidden checks:** (rule) DUST/TOP at step 3, onset 78.97° ± 0.2; (rule) the side wall at step 1 is no clash.

**Fixtures:** dielines/tuck3.dxf, sequences/fs_tuck3_A.txt.

### S5 — Fold order (add)
**Turn-1 intent:** sheets A and B close the same carton; compare their clash profiles step by step.

**Deps before this session:** none new.

**Hidden checks:** (rule) profile A (clash at step 3, ≈ 79°) and B (clash at step 3, ≈ 1.4°) == truth.

**Fixtures:** sequences/fs_tuck3_B.txt.

### S6 — Reverse scores (add)
**Turn-1 intent:** some creases are reverse scores (layer CREASE_REV); they fold the other way.

**Deps before this session:** none new.

**Hidden checks:** (rule) points == truth; normal sleeve unchanged.

**Fixtures:** dielines/sleeve4_rev.dxf, sequences/fs_sleeve_rev.txt.

### S7 — Crash-lock folds (support, X2)
**Turn-1 intent:** the crash-lock base has mountain folds and a diagonal glue crease; the sheet pre-breaks K1 to 135°
and back; make sure signed angles survive the whole sequence.

**Deps before this session:** none new.

**Hidden checks:** (rule) points == truth (targets: K1 ends at −90°, not −90 + 135); reverse sleeve unchanged.

**Fixtures:** dielines/crashlock_base.dxf, dielines/crashlock_control_points.csv, sequences/fs_crashlock.txt.

### S8 — Prototypes (add)
**Turn-1 intent:** save the original and the revised-allowance design (`dielines/tuck3_rev.dxf`) as projects;
reopening each must give an identical folded OBJ.

**Deps before this session:** none new.

**Hidden checks:** (rule) reopened OBJ identical; bbox 0..70.4 × 0..110.4 × 0..30.8 mm; same bytes twice.

**Fixtures:** dielines/tuck3_rev.dxf.

### S9 — Uncertain caliper (add, X3)
**Turn-1 intent:** the mill sheet says 380-420 µm; if a pair's verdict changes in that range, mark it uncertain.

**Deps before this session:** none new.

**Hidden checks:** (rule) revised design: DUST/TOP uncertain, others clear; original: DUST/TOP clash.

**Fixtures:** boards/mill_sheet_GC1-400.txt.

### S10 — Fold proof (add)
**Turn-1 intent:** export the approved sequence as per-step SVGs with step numbers and a scale bar, and a README for
the sample room.

**Deps before this session:** none new.

**Hidden checks:** (rule) four valid SVGs with steps 1-4 and a scale bar each; profile unchanged; tests pass.

**Fixtures:** none new.

## Concerns

- **Model is a stated simplification** (rigid panels, pivot on a face, convex panels, no crease bulge); that is the
  point of FOLDING_RULES.md and must be released through the persona, not guessed.
- **Onset tolerance:** the truth bisects to 1e-9°; products sampling every degree and refining to 0.1° pass within
  0.2°. B's onset (≈ 1.4°) is close to the start of the turn by design.
- **Persona** is technical (packaging engineer who writes C++); the plant, boards and designs are fictional.
