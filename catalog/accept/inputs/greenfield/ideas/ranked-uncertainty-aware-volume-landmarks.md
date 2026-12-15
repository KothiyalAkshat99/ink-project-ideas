# landreg — weighted landmark registration of micro-CT time points with uncertainty, from 3D Slicer markups to ITK .tfm (C++20, CMake, GoogleTest; nlohmann/json s1, Eigen s2, stb_image_write s9)

**Status:** new (phase 2, 2026-12-11) · **Domain:** medical / preclinical imaging · **Depth:** 4/5
**File id:** `ranked-uncertainty-aware-volume-landmarks` (product name `landreg`; the id is kept).

**Persona:** Kenji Moriyama, 39, imaging engineer at a preclinical micro-CT lab attached to a dental school
(fictional). Students place cranial landmarks on mouse skull scans in 3D Slicer before and after orthodontic loading;
he registers the time points to measure tooth movement. Slicer's landmark registration treats every point the same
and some students place condyle points sloppily, so the lab writes a per-point `sd=<mm>` in each point's description.
He writes C++ (ITK filters, some VTK) and wants a scriptable tool he can run on 200 scan pairs overnight.

**Why not an existing tool:** Slicer's Fiducial Registration Wizard has no per-point weights, no model comparison,
no TRE estimate and no batch outlier report; scripting it per pair is slow and needs a GUI session.

## Stack

**Language / toolchain:** C++20, CMake ≥ 3.20 (default Makefile generator: Ninja is not on the machine), g++,
GoogleTest built from vendored source, `ctest`.

| Library | Why (one line) | Vendored as | From |
|---|---|---|---|
| GoogleTest 1.15.2 (source) | tests | third_party/googletest | s1 |
| nlohmann/json 3.11.3 (single header) | `.mrk.json` markups, JSON output | third_party/nlohmann | s1 |
| Eigen 3.4.0 (headers) | SVD / eigen solvers, least squares | third_party/eigen | s2 |
| stb_image_write 1.16 | PNG slice preview | third_party/stb | s9 |

**Kept hand-written (the measurable core):** `.fcsv` (4.10 `CoordinateSystem = 0` RAS and 4.11+ `LPS`), `.mrk.json`
and voxel-index CSV readers, NRRD header parsing (space, space directions, origin, handedness), RAS/LPS conversion,
pairing by label, weighted rigid / similarity / affine fits, AICc and leave-one-out, Monte Carlo / bootstrap / Fitzpatrick
TRE, robust refits for outliers, the ITK `.tfm` writer (fixed → moving), slice resampling, the export.

**System libraries:** none. **Vendoring:** `third_party/` ≈ 12 MB (Eigen ≈ 8 MB, GoogleTest ≈ 3 MB).

**Change from the proposal:** CMake's default generator instead of Ninja (ninja is not installed on jade).

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | g++ + cmake on jade; vendored sources |
| Run offline | PASS | markups/headers in; text, JSON, .tfm, CSV, PNG out |
| Assets obtainable | PASS | all generated (`gen/make_landreg.py`, seed 3912): Slicer-format markups, NRRD headers, phantom, batch of 200 pairs, a 64³ volume |
| Testable objectively | PASS | a reference implementation (Horn quaternion fit, Umeyama scale, weighted least squares, Fitzpatrick TRE, Monte Carlo) gives values at 1e-3 mm; outlier sets exact |
| Size | PASS | 0.8 MB samples, of which 0.5 MB the batch |
| Growth | PASS | read → fit → weights → pairing → models → uncertainty → frames → coverage → batch → export |

## Assets

**Where the persona keeps it:** a `landreg` repo with `landmarks/`, `volumes/`, `phantom/`, `batch/`.
**Local set:** `catalog/accept/inputs/greenfield/assets/ranked-uncertainty-aware-volume-landmarks/` (internal only).
**Placement:** `samples/sN/*` → project root before session N (s1, s2, s4, s6–s9); files stay.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `landmarks/M12_w0_aiko.mrk.json` (Slicer markups schema v1.0.3, LPS), `landmarks/M12_w4_ren.fcsv` (Slicer 4.10 fcsv, `CoordinateSystem = 0` = RAS); 10 cranial landmarks with `sd=` descriptions | generated, CC0 | 8 KB | s1 → |
| `volumes/M12_w0.nhdr`, `M12_w4.nhdr` (detached NRRD headers, 0.018 mm voxels; data stays on the NAS) | generated | 1 KB | s1 → |
| `phantom/bead_phantom_a.fcsv`, `bead_phantom_b.fcsv`, `README.txt` (stage move 7.5°, 1.25 / −0.60 / 2.40 mm) | generated | 2 KB | s2 → |
| `landmarks/M12_w4_saki.fcsv` (lambda missing, extra lower incisor, condylion_L twice) | generated | 1.3 KB | s4 → |
| `landmarks/M12_targets_w4.mrk.json` (molar cusps, incisor tip, occiput, right condyle head) | generated | 5 KB | s6 → |
| `landmarks/M07_w0.mrk.json`, `landmarks/M07_w4_ijk.csv` (old scanner voxel-index export), `volumes/M07_w4_oldscanner.nhdr` (RAS, z direction negative: left-handed) | generated | 10 KB | s7 → |
| `landmarks/M31_w0/w4.mrk.json` (six landmarks, all on the left side), `M31_targets_w4.mrk.json` | generated | 18 KB | s8 → |
| `batch/pairs.csv`, `batch/pairs/P001…P200_w0/w4.fcsv` (13 planted bad points in 11 pairs, 3 noisy decoys); `volumes/M12_w4_preview.nhdr` + `.raw` (64³ uint8) | generated | 0.76 MB | s9 → |
| `check_inputs/no-coordsys.fcsv` (old file with no coordinate system), `check_inputs/combined.csv` (old single-file format) | generated, never staged | 1.7 KB | checks |
| truth `s1…s10.json` | reference implementation in the generator | 6 KB | hidden checks only |

**Gaps / synthesised stand-ins:** the lab, the students and the scanner software ("SkyLab CT Analyser") are
fictional; landmark positions are an approximate mouse-skull layout with planted noise, not real specimens. The volume
data the headers refer to is not provided (not needed for coordinates); the 64³ preview volume is a synthetic shell.

## Product thinking

**Vision.** Register any two time points from the students' markups with the right frames and weights, and know how
far to trust the result at the tooth being measured.

**Who uses it and why.** Kenji for the lab's overnight registrations; students and the PI read the residual tables;
reviewers get the paper export.

**Core domain model.**
- `PointSet` (labels, positions in LPS mm, sd, source frame), `VolumeHeader` (space, directions, origin, sizes).
- `Pairing` (matched labels, only-fixed, only-moving, ambiguous).
- `Fit` (model, matrix, translation, residuals, weights), `ModelComparison` (RMS, AICc, LOO).
- `Uncertainty` (Monte Carlo, bootstrap, Fitzpatrick TRE at targets), `BatchResult` (per pair fit + outliers).

**Hard technical cores.**
- Frames: RAS vs LPS (including Slicer 4.10's `CoordinateSystem = 0`), voxel indices through space directions with a
  negative determinant; refusing files without a frame.
- Weighted closed-form fits (rigid and similarity) and weighted affine least squares.
- ITK `.tfm` direction: the file maps fixed to moving points (the resampling direction), the inverse of the fit.
- Model selection with few points (AICc vs AIC, leave-one-out).
- Uncertainty propagation, seeded resampling, and geometric weakness of one-sided configurations.
- Robust batch fitting that flags gross errors but not noisy-but-valid points, in minutes.

**Done at month 10.** `landreg` reads all the lab's markup variants and headers, fits weighted rigid/similarity/
affine transforms with comparison, estimates TRE at targets, flags weak regions, runs 200 pairs overnight with
outlier lists and previews, and exports a paper bundle a second reader can rerun.

**Session-killer guards.**
- Turn 1 of every session: "the files are in the project folder; nothing else can be copied onto that machine" and
  "keep build output inside the project folder".
- Turn 1 of s1 names the vendored set (GoogleTest source, nlohmann/json in third_party/; no internet).
- Each later dependency is in third_party/ before its session.

**Product over months:** read → rigid fit → weights → pairing → model comparison → uncertainty → frames → coverage →
batch → paper export.

**Planted clashes (X):**
- **X1 (s1 → s7): frames come from the file vs frames must be derived.** s1's markups carry a frame; s7's old scanner
  gives voxel indices through a RAS, left-handed header, and an old file has no frame at all.
- **X2 (s2 → s3): every point counts the same vs points have uncertainty.** s3 weights by sd; residual reporting must
  change with it.
- **X3 (s2 → s9): one pair interactively vs 200 pairs unattended.** s9 needs robust fits, outlier lists per pair and
  bounded run time.

**Fixtures:** see Assets; every fixture name below exists under `samples/sN/`.

**Test surface:** `landreg info FILE [--header H] [--label L] [--ijk]`, `landreg fit --fixed F --moving M
[--model rigid|similarity|affine] [--weights sd] [--residuals] [--tfm OUT] [--header H]`, `landreg compare`,
`landreg tre --targets T [--target L] [--bootstrap N] [--seed S] [--weak]`, `landreg batch pairs.csv --out DIR`,
`landreg preview --volume H --out DIR`, `landreg export --out DIR`, `landreg fit --pairs CSV`; `ctest` passes.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Read the markups** (add) | register landmarks over time and say how far to trust it; first `info`: the labelled points of two students' files in physical mm, in LPS | Ren's 4.10 fcsv is RAS (`= 0`): bregma 12.4428, 10.0161, 13.0338 LPS; IJK 571.82 / 610.42 / 616.48 | landmarks/M12_w0_aiko.mrk.json, M12_w4_ren.fcsv, volumes/*.nhdr | start, B?, add+Q, M, T, wrap | GoogleTest, nlohmann/json |
| 2 | **Rigid fit** (add) | rigid fit, rotation, translation, RMS, a `.tfm` Slicer opens | phantom 7.5°; `.tfm` maps fixed→moving: translation 1.25 / −0.60 / 2.40; M12 6.34°, RMS 0.099 | phantom/* | start, B?, Q, M, T, wrap | Eigen |
| 3 | **Weights** (add, **X2**) | per-point sd as weights; a sloppy point pulls less | 6.51°, t −0.683 / 0.438 / −1.443; bregma 0.014, condylion_L 0.111; weighted RMS 0.043 | (sd in descriptions) | start, X, B?, Q, M, T, wrap | none new |
| 4 | **Unpaired points** (support) | pair by label, list what has no partner, don't guess | lambda only fixed; incisor_tip_lower only moving; condylion_L twice → ambiguous; fit on 8 | landmarks/M12_w4_saki.fcsv | start, B?, Q, M, T, wrap | none new |
| 5 | **Rigid vs similarity vs affine** (add) | three fits side by side, residuals and AIC-ish numbers | RMS 0.099 / 0.095 / 0.079; LOO affine 0.140 worst; AICc picks rigid; scale 1.0044 | (none new) | start, B?, Q, M, T, C?, wrap | none new |
| 6 | **How sure is the transform** (add) | propagate the landmark uncertainty to the transform; predicted TRE at the targets, the molar tip above all | MC 0.056 (Fitzpatrick 0.100); bootstrap ≈ 0.042; seeded repeatability | landmarks/M12_targets_w4.mrk.json | start, B?, Q, M, T, wrap | none new |
| 7 | **Flipped axes** (reliability, **X1**) | LPS vs RAS, a left-handed header; derive frames, refuse if missing | IJK → LPS bregma 10.5422 / 11.8486 / 9.081; RMS 0.039 (3.9 if flip ignored); no-frame file refused | landmarks/M07_*, volumes/M07_w4_oldscanner.nhdr | start, B?, Q, M, T, O?, wrap | none new |
| 8 | **Where are we weak** (add) | all landmarks on one side: label poorly constrained regions | incisor tip, occiput, right condyle weak (TRE > 2× best); left molar not | landmarks/M31_* | start, B?, Q, M, T, wrap | none new |
| 9 | **Overnight batch** (optimise, **X3**) | 200 pairs, planted bad points: a robust batch fit that names them, in minutes | 13 bad points exact; 3 decoys not flagged; < 2 min; PNG 64×64 | batch/*, volumes/M12_w4_preview.* | start, B?, L, M, T, W?, wrap | stb_image_write |
| 10 | **For the paper** (support / remove) | export the transform, the pairs with residuals and a CSV that can be rerun | residuals in export; rerun gives the same t; `--combined` removed; byte-identical | (none new) | start, B?, remove, add, outside, wrap | none new |

## Session plans
> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project (ORCHESTRATOR.md "Prompt generation" + "Schedules"). Intents are facts for the prompt writer, never wording.

Turn-type legend (BRIEF v3.1): B bug · L limit · Q design question · M change of mind · O old thing broke · T two
features together · C claim wrong · W fix made worse · X clash. Product moves: add / remove / refactor / optimise /
support / reliability / outside. `B?`, `C?`, `O?`, `W?` are expected traps that must really happen; fallbacks in
brackets.

**Turn size:** each turn is a 10–15 minute job: the feature plus its output, edge cases and GoogleTest tests. Merge
two neighbouring small turns rather than sending a five-minute one.

### S1 — Read the markups (add)
**Turn-1 intent:** Kenji measures tooth movement from landmarks his students place in 3D Slicer on mouse skull scans,
before and after loading. Slicer trusts every point the same, also the sloppy ones, and cannot be run on 200 pairs
overnight. He wants a C++ command-line tool, `landreg`, that registers the two time points and says how far to trust
the result. First it has to read what the students send: `landreg info` prints the labelled points of a landmark file
in physical millimetres, all in one frame (LPS, like the scans), for mouse M12 week 0 by Aiko
(`landmarks/M12_w0_aiko.mrk.json`) and week 4 by Ren (`landmarks/M12_w4_ren.fcsv`). GoogleTest and nlohmann/json are
vendored; CMake; no internet.

**Deps before this session:** GoogleTest 1.15.2 source and nlohmann/json 3.11.3 in `third_party/`.

**Hidden checks:**
- M12_w4_ren.fcsv is Slicer 4.10 with `CoordinateSystem = 0` (RAS): bregma in LPS is 12.4428, 10.0161, 13.0338.
- The .mrk.json is LPS: bregma 12.3927, 9.5876, 11.5966; (rule, turn 3) voxel index 571.82, 610.42,
  616.48.
- 10 labelled points; `ctest` passes.

**Stretch (driver pulls if the model finishes early):** JSON output; points outside the volume flagged.

**Fixtures:** `landmarks/M12_w0_aiko.mrk.json`, `landmarks/M12_w4_ren.fcsv`, `volumes/M12_w0.nhdr`,
`volumes/M12_w4.nhdr`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | readers |
| 2 | B? (fallback Q) | Ren's points come out with the wrong sign | RAS `= 0` |
| 3 | add+Q | he checks a point against the slice viewer: with the scan's NRRD header (`volumes/*.nhdr`) given, also the voxel index of each point; what "space directions" mean | header |
| 4 | M | the students write how sure they are into the description (`sd=<mm>`): show the sd of each point as its own column | uncertainty field |
| 5 | add | a student asks how wide the skull is at the condyles: the distance in mm between two labels of a file (no spec) | distance |
| 6 | T | both files + headers in one listing | combined |
| 7 | wrap | README and tests | — |

### S2 — Rigid fit (add)
**Turn-1 intent:** fit a rigid transform week 4 → week 0 from the paired points; print rotation (matrix and angle),
translation and RMS residual; write a .tfm Slicer opens. The bead phantom (phantom/) has a known stage move to check
against. Eigen is vendored now.

**Deps before this session:** Eigen 3.4.0 headers in `third_party/eigen`.

**Hidden checks:**
- Phantom: 7.5° recovered; the `.tfm` (ITK convention, fixed → moving) has translation 1.25 / −0.60 / 2.40.
- M12: 6.34°, RMS 0.099 mm, translation −0.654 / 0.358 / −1.436 (moving → fixed).

**Stretch (driver pulls if the model finishes early):** a single combined CSV input (label, x0…z4) for quick tests
[removed in s10]; residual per point; the fit as JSON.

**Fixtures:** `phantom/bead_phantom_a.fcsv`, `phantom/bead_phantom_b.fcsv`, `phantom/README.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | closed-form fit |
| 2 | B? (fallback Q) | Slicer moves the scan the wrong way with the .tfm | ITK direction |
| 3 | Q | SVD vs quaternion; reflections; explanation | method |
| 4 | M | quick combined-CSV input | convenience |
| 5 | T | fit + .tfm + residuals | combined |
| 6 | wrap | README | — |

### S3 — Weights (add, X2)
**Turn-1 intent:** condyle points are hard to place: use the per-point sd (mm) as weights so a sloppy point pulls
less, and report residuals against what each point's sd allows.

**Deps before this session:** none new.

**Hidden checks:**
- Weighted (1/sd²) fit: 6.51°, translation −0.683 / 0.438 / −1.443.
- Residuals: bregma 0.014, condylion_L 0.111; weighted RMS 0.043 (plain 0.108).

**Stretch (driver pulls if the model finishes early):** residual / sd ratio column; points beyond 3 sd marked;
weights from a separate CSV.

**Fixtures:** none new (sd values in the s1 files).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | weighted fit |
| 2 | X | s2's unweighted reporting now misleads | reporting |
| 3 | B? (fallback Q) | weights applied as 1/sd instead of 1/sd² | weighting |
| 4 | Q | weighted RMS vs plain RMS; explanation | metric |
| 5 | M | sd missing → default 0.05 with a warning | defaults |
| 6 | T | weighted fit + .tfm | combined |
| 7 | wrap | README | — |

### S4 — Unpaired points (support)
**Turn-1 intent:** Saki redid week 4 (landmarks/M12_w4_saki.fcsv) with an extra lower incisor tip: pair by label,
list what has no partner, and don't guess.

**Deps before this session:** none new.

**Hidden checks:**
- Only in week 0: lambda; only in week 4: incisor_tip_lower; condylion_L appears twice → ambiguous, not used.
- Fit on 8 pairs: translation −0.685 / 0.431 / −1.439.

**Stretch (driver pulls if the model finishes early):** label aliases file; minimum pair count refusal; pairing
report as JSON.

**Fixtures:** `landmarks/M12_w4_saki.fcsv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | pairing |
| 2 | B? (fallback Q) | the second condylion_L silently wins | duplicates |
| 3 | Q | case and whitespace in labels; explanation | matching |
| 4 | M | refuse below 4 pairs | limits |
| 5 | T | pairing + weighted fit | combined |
| 6 | wrap | README | — |

### S5 — Rigid vs similarity vs affine (add)
**Turn-1 intent:** show rigid, similarity and affine fits side by side with residuals and AIC-style numbers so he
can show students why affine overfits on ten points.

**Deps before this session:** none new.

**Hidden checks:**
- RMS 0.099 / 0.095 / 0.079; leave-one-out 0.128 / 0.127 / 0.140.
- AICc (3n observations, k = 6/7/12) picks rigid; plain AIC would pick affine. Similarity scale 1.0044.

**Stretch (driver pulls if the model finishes early):** weighted comparison; per-point LOO table; condition number of
the affine fit.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | three models |
| 2 | B? (fallback Q) | affine "wins" on RMS | selection |
| 3 | Q | AIC vs AICc vs LOO with 10 points; explanation | statistics |
| 4 | M | LOO column added | validation |
| 5 | T | comparison + .tfm of the chosen model | combined |
| 6 | C? (fallback L) | its claim that similarity found a real scale change | evidence |
| 7 | wrap | README | — |

### S6 — How sure is the transform (add)
**Turn-1 intent:** the transform has no error bar, and the reviewers will ask for one where it matters: at the teeth,
far from the landmarks. First step: propagate the landmark uncertainty (the sd of each point) to the transform and
give the predicted TRE for the targets in landmarks/M12_targets_w4.mrk.json, the molar tip above all.

**Deps before this session:** none new.

**Hidden checks:**
- Molar tip: about 0.056 mm by perturbing both time points with their sd and refitting (weighted), or 0.100 with
  Fitzpatrick's closed form.
- (rule R_bootstrap, turn 2) Bootstrap over landmarks ≈ 0.04 mm; same seed → same numbers.

**Stretch (driver pulls if the model finishes early):** TRE for all targets as a table; anisotropic per-axis
uncertainty; TRE map along a line.

**Fixtures:** `landmarks/M12_targets_w4.mrk.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | propagation |
| 2 | add | he does not trust a formula alone: a bootstrap over the landmarks as a second estimate next to the first, with a `--seed` so that runs repeat (R_bootstrap) | independent check, seeding |
| 3 | Q | Monte Carlo vs Fitzpatrick; explanation | method |
| 4 | M | a mean error hides the bad cases: the 95 % radius for each target too, and a warning for a target that lies outside the cloud of landmarks (no spec) | reporting |
| 5 | T | TRE + model comparison | combined |
| 6 | wrap | README | — |

### S7 — Flipped axes (reliability, X1)
**Turn-1 intent:** mouse M07's week-4 landmarks come from the old scanner's software as voxel indices
(landmarks/M07_w4_ijk.csv) with a RAS header whose z direction is negative. Bring them into the same frame as the
other files, with the conventions taken from the file and the header, so that M07 can be fitted.

**Deps before this session:** none new.

**Hidden checks:**
- Voxel indices → RAS through the header (z direction −0.02) → LPS: bregma 10.5422, 11.8486, 9.081.
- Rigid fit to M07_w0: RMS 0.039 mm, 4.17°; ignoring the flip gives 3.9 mm.
- The left-handed header is reported; (rule R_refuse_unknown_frame, turn 4) a markups file with no coordinate system is refused.

**Stretch (driver pulls if the model finishes early):** `--assume-frame` override with a warning; header sanity
checks (non-orthogonal directions); frames in every output.

**Fixtures:** `landmarks/M07_w0.mrk.json`, `landmarks/M07_w4_ijk.csv`, `volumes/M07_w4_oldscanner.nhdr`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 intent | frames |
| 2 | B? (fallback Q) | the M07 fit is off by millimetres | flip |
| 3 | Q | what a left-handed header means for a .tfm; explanation | handedness |
| 4 | M | a student sent a markups file with no coordinate system and got a plausible wrong answer: refuse such a file, with what is missing and how to fix it, and print the frame of every input and output in each result (R_refuse_unknown_frame) | policy |
| 5 | T | IJK input + weighted fit | combined |
| 6 | O? (fallback L) | s1's RAS `= 0` handling broke | regression |
| 7 | wrap | README | — |

### S8 — Where are we weak (add)
**Turn-1 intent:** in mouse M31 all landmarks are on the left side of the skull: label the target regions where the
fit is poorly constrained.

**Deps before this session:** none new.

**Hidden checks:**
- Fitzpatrick TRE: incisor tip 0.226, occiput 0.222, right condyle head 0.230 → weak (> 2 × the best, 0.104 at the
  left molar); M1_cusp_L and M1_cusp_R are not.

**Stretch (driver pulls if the model finishes early):** suggest where one more landmark helps most; principal axes
printed; a warning in every fit with a weak configuration.

**Fixtures:** `landmarks/M31_w0.mrk.json`, `landmarks/M31_w4.mrk.json`, `landmarks/M31_targets_w4.mrk.json`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 intent | weakness |
| 2 | B? (fallback Q) | everything is flagged, or nothing | threshold |
| 3 | Q | why distance from the principal axes matters; explanation | geometry |
| 4 | M | thresholds relative to the best target | rule |
| 5 | T | weakness + TRE | combined |
| 6 | wrap | README | — |

### S9 — Overnight batch (optimise, X3)
**Turn-1 intent:** 200 pairs have to run over night (batch/pairs.csv), and a few of them have a landmark that a tired
student put in the wrong place. First step: a batch run with a robust fit per pair that names the bad points: a point
is bad if it is off by more than 0.5 mm after a robust refit. The whole batch should take minutes.

**Deps before this session:** stb_image_write 1.16 in `third_party/stb`.

**Hidden checks:**
- Exactly 13 bad points in 11 pairs (e.g. P010:bregma, P010:nasion, P197:lambda).
- P044, P079, P117 condylion_L (0.14 mm off) are not flagged.
- Under 2 minutes; (rule R_png, turn 4) preview is a 64 × 64 PNG.

**Stretch (driver pulls if the model finishes early):** parallel pairs; resume after a crash; a summary CSV.

**Fixtures:** `batch/pairs.csv`, `batch/pairs/P001_w0.fcsv` … `P200_w4.fcsv`, `volumes/M12_w4_preview.nhdr`,
`volumes/M12_w4_preview.raw`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 intent | batch + robust |
| 2 | B? (fallback Q) | a pair with two bad points loses a good one | robust refit |
| 3 | L | how long per pair; where time goes | limits |
| 4 | add | he wants to look before he believes it: a resampled slice of the small test volume as a PNG preview, through a point he names (stb_image_write is vendored now) (R_png) | resampling, PNG |
| 5 | add | Monday morning he needs one file, not 200 outputs: a summary CSV with a line per pair, angle, translation, RMS before and after, bad points and status, and a run that was cut off goes on where it stopped (no spec) | summary, resume |
| 6 | T | batch + preview | combined |
| 7 | W? (fallback M) | speeding it up changed results | regression |
| 8 | wrap | README | — |

### S10 — For the paper (support / remove)
**Turn-1 intent:** the paper is being written, and a second reader must be able to check the registration. First step:
one export with the chosen transform, the point pairs with their residuals, and a CSV from which the fit can be rerun.

**Deps before this session:** none new.

**Hidden checks:**
- Export shows bregma 0.014 and condylion_L 0.111 residuals and a `.tfm`.
- Rerunning from the exported CSV gives translation −0.683 / 0.438 / −1.443.
- (rule R_no_combined, turn 3) `fit --combined` is gone with a message; export byte-identical twice.

**Stretch (driver pulls if the model finishes early):** a methods paragraph generated from the run; version stamp;
README commands run as written.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 intent | export |
| 2 | B? (fallback Q) | the rerun CSV loses sd | completeness |
| 3 | remove | the old single combined-file mode from the first weeks only confuses the next student: it goes, with a message that says what to use instead (R_no_combined) | removal |
| 4 | add | provenance (input file hashes) in the export | reproducibility |
| 5 | outside | the journal wants mm with 3 decimals | format |
| 6 | wrap | README for the student who takes this over | — |

## Concerns

- Monte Carlo and bootstrap numbers depend on the RNG; checks accept ±20 % / ±40 % or the closed form.
- Eigen headers add compile time; turns stay at 10–15 minutes if the model keeps one translation unit for fits.
- The `.tfm` direction is a deliberate trap stated in the hidden checks; turn 1 of s2 asks for "a .tfm Slicer
  opens", and the phantom README gives the stage move to compare.
