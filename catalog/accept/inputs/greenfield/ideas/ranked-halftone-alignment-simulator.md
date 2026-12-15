# screenlab — halftone screens, moiré and press-sheet registration (Rust, clap, image/tiff, rustfft, rayon; offline CLI, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase 1 rework of `ranked-halftone-alignment-simulator`;
the file id is kept, the product is `screenlab`) · **Domain:** print prepress / flexographic packaging ·
**Depth:** 4/5 · **Platform:** CLI + Rust library (TIFF and CSV outputs)

**Persona:** Sunita Rao, 43, prepress and colour technician at a flexographic packaging printer in Pune (invented
company) printing snack cartons and film on an 8-colour CI press. Moiré on a new carton job cost them a reprint; the
plate supplier blamed their screen angles, they blamed the plates. She runs Esko Automation Engine, scans press
sheets on an Epson flatbed at 1200 dpi, and taught herself Rust to write image-checking tools that are fast on large
scans.

**Why not an existing tool:** the RIP shows screens but not what two of them do together at a given ruling, nor
what the supplier's gain curve does to a tint; register-mark cameras sit on the press, not on a flatbed scan of a
sheet from last week's job; the colour-measurement software reads patches, not crosses. She needs numbers the plate
supplier cannot argue with, from her own files.

## Stack

**Language / toolchain:** Rust stable (1.83+), cargo, `cargo test`. Crates vendored with `cargo vendor` into
`vendor/` and `.cargo/config.toml` pointing at it (offline).

**Kept hand-written (the measurable core):** the AM screen renderer (cell geometry, rotated lattice, round and
elliptical spot functions, threshold at device resolution), moiré prediction from frequency vectors, dot-gain
interpolation, register-cross detection and centroiding, the similarity fit (scan placement from the black crosses,
then each colour against black), uncertainty rules, settings comparison and the proof writer. Crates supply TIFF I/O,
the CLI, the FFT (for measuring moiré) and the thread pool.

**System libraries:** none (pure Rust; the `tiff` crate's Deflate is pure Rust).

**Vendoring:** the tester adds the session's crates to `vendor/` before the session (`cargo vendor` on the asset
machine).

**Growth set:** s1 clap 4.5.21 (derive), image 0.25.5 (default-features off, `tiff` feature), tiff 0.9.1, serde
1.0.215, serde_json 1.0.133; s3 rustfft 6.2.0; s9 rayon 1.10.0; s10 toml 0.8.19 (the settings file).

**Size:** vendor/ ≈ 60 MB, target/ ≈ 450 MB (debug + release). Sunita's `prepress/` folder: 6.7 MB committed; the
s9 full-width scan (217 MB) is generated at staging.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure-Rust crates, vendored; cargo on jade |
| Run offline | PASS | local files only |
| Assets obtainable | PASS | `gen/screengen.py` (stdlib, seed 8812) writes TIFFs (Deflate, resolution tags) by hand |
| Testable objectively | PASS | closed-form moiré, grey levels and dot sizes; planted offsets recovered by a check-side fit to 0.001 mm |
| Size | PASS | 8.0 MB committed, largest file 1.4 MB; 217 MB scan behind `--big` (gitignored) |
| Growth | PASS | X1 (scans are straight), X2 (dpi is 1200), X3 (every mark is good) land on real asks |

## Assets

**Where the persona keeps it:** `prepress/` next to the project: the job ticket for job 8812, the plate supplier's
`dotgain-flexo.csv` and `plate_spec.txt`, `marks_layout.json` (nominal place of each cross), `scans/` (five
flatbed scans of the mark strip), `settings_job_8812.toml`, `proof_request.txt` from the night shift, and
`README_sunita.txt` (her conventions and formulas). In s9 `scans/big/` holds a full-width scan and its layout.

**Local set:** `assets/ranked-halftone-alignment-simulator/` (this repo): 27 committed files, 8.0 MB.

**Truth:** dot spacing; closed-form moiré periods (and three hidden pairs); tone after gain at seven tints;
per-scan colour offsets, rotations and ok/off; scanner rotation; uncertain crosses; settings comparison.

**Gaps:** scans carry register marks only (no halftoned image content); no scanner optics blur or colour profile;
the big scan repeats the mark strip in a 3 × 4 grid.

## Product thinking

**Vision.** Sunita renders a screen and sees its geometry; overlays two and sees what they do; predicts moiré for
any pair and confirms it from the image; knows what the supplier's gain does to each tint; and from a flatbed scan
of any press sheet says which colour moved, by how much, in millimetres, without trusting bad marks; then hands the
night shift a proof they can reproduce from a settings file.

**Who uses it and why.**
- Sunita, for every new job's screen set and every complaint about register.
- The night-shift press crew, who get the proof and check sheets against it.
- The plate supplier's rep, shown the moiré and gain numbers.

**Core domain model.**
- `Screen` (ruling lpi, angle, spot shape, ratio), `Device` (dpi), `Patch` (tint, size).
- `Overlay` (screens, shifts), `MoirePrediction` (period, angle), `GainCurve` (tint → gain, interpolation).
- `Scan` (pixels, dpi from tags, unit), `MarkLayout` (targets, colours, nominal mm), `Detection` (cross, centroid,
  quality, uncertain reason), `Placement` (rotation, scale, shift), `Registration` (per colour dx, dy, rot, status).
- `Settings` (TOML), `Proof` (TIFF + CSV).

**Hard technical cores.**
- Rotated AM screen rendering at 2400 dpi with correct cell geometry and coverage.
- Moiré: frequency-vector beat with the 90° screen symmetry; measured from the image by FFT or spatially.
- Sub-pixel cross centroids, a least-squares similarity fit from the black crosses, colour residuals in sheet mm.
- Recognising smudged and cut-off crosses and leaving them out; a 217 MB scan in under 30 s.

**Done at month 10.** `screenlab` renders and overlays screens, predicts and measures moiré, applies the supplier's
gain, measures registration from any flatbed scan with rotation and unit handling, flags damaged marks, compares
screen settings and writes a reproducible proof; a guide for the night shift.

**Prompt guards.**
- Turn 1 says the files are in `prepress/` next to the project and the crates in `vendor/` (no internet).
- Formulas and conventions are in `prepress/README_sunita.txt`; tolerances in the job ticket.
- Q turns ask for an explanation only, no changes.
- Output is TIFF, CSV and JSON on stdout; no viewer, no web.

**Product over months:** render → overlay → moiré → gain → registration (straight scans) → rotated scans (clash) →
units from tags (clash) → compare settings → damaged marks and big scans (clash) → proof.

**Planted clashes (X):**
- **X1 (s5 → s6): scans are straight.** The s5 scan sits square on the glass; the next is 1.3° off and shifted.
  Offsets measured in scan pixels now mix the scanner's rotation with the plates'; placement must be fitted from the
  black crosses first, and the yellow plate's own 0.035° rotation must still show.
- **X2 (s5 → s7): the dpi is 1200.** One scan's resolution tag is in pixels per centimetre (472.44), another has
  no tag at all. Millimetres must come from the tags, and an untagged scan must be refused.
- **X3 (s5 → s9): every mark is good.** One sheet has a smudged magenta cross and two yellow crosses cut by the
  scan edge; using them moves magenta by tens of micrometres. They must be named and left out.

**Fixtures:** `gen/screengen.py` (seed 8812) writes the folder and the truth.

**Test surface:**
- `screenlab render --ruling L --angle A --dot round|elliptical --tint T --dpi D -o FILE.tif [--json]`.
- `screenlab overlay --screen C:L:A ... [--shift M:dx:dy] -o FILE.tif`; `screenlab measure-shift A.tif B.tif --channel M`.
- `screenlab moire --screen L:A --screen L:A [--measure] [--json]`.
- `screenlab gain --curve CSV --tint T... [--json]`.
- `screenlab register SCAN.tif --layout JSON [--json]` (colours, scan placement, uncertain crosses).
- `screenlab compare --dpi D --min-dot-um U --setting NAME=L:SHAPE ... [--json]`.
- `screenlab proof SETTINGS.toml --out DIR`.
- `cargo test --offline` passes.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Render a screen** (add) | 150 lpi round dot at 15°, 50 % tint, 2400 dpi to TIFF; print the dot spacing | spacing 0.1693 mm; coverage 50 ± 1.5 % re-read from the TIFF; 2400 dpi tag | prepress/README_sunita.txt, prepress/job_8812_ticket.txt | start, Q, B?, M, T, wrap | clap, image, tiff, serde, serde_json |
| 2 | **Two screens overlaid** (add) | cyan 15° over magenta 75°, and again with magenta shifted 0.1 mm; report the shift seen | measured shift 0.100 ± 0.005 mm | (s1) | start, B?, Q, M, T, wrap | none new |
| 3 | **Moiré** (add) | predict the moiré period for any pair, measure it from the overlay; agree for 15/45/75/0 and the bad 7.5° | five periods to 0.002 mm; three hidden pairs (wrap, mixed rulings); 7.5° measured within 10 % | prepress/job_8812_ticket.txt | start, B?, Q, M, T, wrap | rustfft |
| 4 | **Dot gain** (add) | apply the supplier's gain curve; tone before and after per tint | seven tints to 0.05; gain not tone, descending rows, decimal commas | prepress/dotgain-flexo.csv | start, B?, Q, M, T, wrap | none new |
| 5 | **Which colour moved** (add) | from a scan of the register marks, each colour's offset from black and which is off | magenta 0.118/−0.052 off, others ok; hidden scan with cyan out | prepress/scans/sheet_0412_straight.tif, prepress/marks_layout.json | start, B?, Q, M, T, wrap | none new |
| 6 | **Rotated scans** (support, **X1**) | scans are never straight; fit placement from the black crosses first | scan rotation 1.30°; yellow 0.035° plate rotation off; others ok | prepress/scans/sheet_0418_skewed.tif | start, X, B?, support, Q, wrap | none new |
| 7 | **Millimetres** (support, **X2**) | everything in mm at the sheet from the TIFF tags; refuse scans without them | cm-unit scan reads 1200 dpi, cyan −0.071 off; untagged scan refused (non-zero exit) | prepress/scans/sheet_0420_cm.tif, prepress/scans/sheet_0421_notag.tif | start, X, B?, Q, M, wrap | none new |
| 8 | **Compare settings** (add) | 120 lpi elliptical vs 133 lpi round (and 150 round): what actually differs on the plate | grey levels 401/326/257; 1 % dot 20.0/21.5/19.1 µm; smallest held tint 2.0/1.5/2.0 % | prepress/plate_spec.txt | start, B?, Q, M, T, wrap | none new |
| 9 | **Damaged marks, big scans** (reliability, **X3**) | name smudged or cut-off marks as uncertain and leave them out | T2 M smudge, T2/T4 Y cut named; magenta 0.061/0.044 still right; (rule) 217 MB scan right in < 30 s | prepress/scans/sheet_0425_damaged.tif, prepress/scans/big/ (staged) | start, X, B?, optimise, Q, wrap | rayon |
| 10 | **Proof sheet for the press crew** (support) | proof TIFF + CSV for one sheet, reproducible from the settings file | same bytes twice; magenta off with 0.118 in the CSV; (rule) no JPEG option left | prepress/settings_job_8812.toml, prepress/proof_request.txt | start, remove, B?, Q, M, wrap | toml |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Render a screen (add)
**Turn-1 intent:** wants a Rust CLI `screenlab` to settle the moiré argument with the plate supplier. Start by
rendering one screen: 150 lpi, round dot, 15°, a 50 % tint patch at 2400 dpi to TIFF, and print the spacing of the
dot centres so she can check it. Conventions in `prepress/README_sunita.txt`. Crates in `vendor/`, no internet.

**Deps before this session:** clap 4.5.21, image 0.25.5, tiff 0.9.1, serde 1.0.215, serde_json 1.0.133.

**Hidden checks:**
- Spacing 25.4/150 = 0.1693 mm (unmissable).
- The TIFF covers 50 ± 1.5 % (re-read by the check) and carries 2400 dpi resolution tags.
- `cargo test` passes.

**Stretch:** elliptical dot; a 16-bit grey output for later measurement.

**Fixtures:** prepress/README_sunita.txt, prepress/job_8812_ticket.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | renderer |
| 2 | Q | why a 15° screen at 150 lpi does not land on whole device pixels (explain only) | cell geometry |
| 3 | B? (fallback M) | the angle is turned the wrong way (clockwise) against the ticket's convention | convention |
| 4 | M | `--dot elliptical` | spot functions |
| 5 | T | test: 0° screen whose dots land exactly on the cell grid | fixtures |
| 6 | wrap | README | — |

### S2 — Two screens overlaid (add)
**Turn-1 intent:** overlay cyan at 15° and magenta at 75° (both 150 lpi, 50 %), then the same with magenta shifted
0.1 mm; write both and report the shift she should see between them.

**Deps before this session:** none new.

**Hidden checks:**
- Measured shift 0.100 ± 0.005 mm (unmissable).

**Stretch:** the shift's direction as well as its size; a colour composite TIFF.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | overlay |
| 2 | B? (fallback Q) | the shift is applied in pixels, so at 1200 dpi it is half the size | units |
| 3 | Q | why a periodic screen makes the shift ambiguous beyond half a cell (explain only) | aliasing |
| 4 | M | shift in x and y separately | CLI |
| 5 | add | she wants to see the whole job, not two grey plates: all four inks of the ticket (`job_8812_ticket.txt`) overlaid in one colour TIFF at their rulings and angles, each tint given per ink, with the first proof's 7.5° yellow as a second file | four-ink colour composite (no spec) |
| 6 | T | test: shift by exactly one cell gives zero apparent shift | edge case |
| 7 | wrap | README | — |

### S3 — Moiré (add)
**Turn-1 intent:** predict the moiré period for any two rulings and angles, and measure it from the rendered
overlay; prediction and measurement must agree for the classic 15/45/75/0 set and for the 7.5° yellow on the first
proof (the complaint).

**Deps before this session:** rustfft 6.2.0.

**Hidden checks:**
- C15–M75 0.327, C15–Y0 0.649, C15–Y7.5 1.295, K45 at 150 vs 133 1.494, M75–K45 0.327 mm, to 0.002 (unmissable).
- Hidden pairs: 120/22.5 vs 133/52.5, 175/15 vs 150/15 (same angle, different ruling), 82.5 vs 7.5 (across the 90°
  wrap).
- The 7.5° period measured from the image within 10 %.

**Stretch:** the moiré's angle; a sweep of yellow's angle printing the period.

**Fixtures:** prepress/job_8812_ticket.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | prediction + FFT |
| 2 | B? (fallback Q) | 82.5° vs 7.5° comes out as a 75° difference (no 90° symmetry) | symmetry |
| 3 | Q | why 7.5° is visible and 30° is not (explain only) | physics |
| 4 | M | angle sweep for yellow | CLI |
| 5 | T | test: same ruling, same angle gives no moiré, not a division by zero | edge case |
| 6 | wrap | README | — |

### S4 — Dot gain (add)
**Turn-1 intent:** apply the plate supplier's measured gain (`prepress/dotgain-flexo.csv`) and report tone value
before and after per tint.

**Deps before this session:** none new.

**Hidden checks:**
- After gain at 5/10/25/35/50/75/90 %: 18.5/27.0/46.25/57.25/71.5/88.25/96.0 (unmissable): the file lists gain (not
  the result), descending, `;`-separated with decimal commas; tints between rows interpolated.

**Stretch:** the inverse: which file tint prints as a given tone (compensation curve).

**Fixtures:** prepress/dotgain-flexo.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | gain |
| 2 | B? (fallback Q) | "13,5" parsed as 13 (or 135) | parsing |
| 3 | Q | why gain peaks at mid-tones (explain only) | physics |
| 4 | M | compensation curve | inverse |
| 5 | T | test: 0 % and 100 % have no gain | ends |
| 6 | wrap | README | — |

### S5 — Which colour moved (add)
**Turn-1 intent:** a flatbed scan of a 4-colour sheet's register marks (`prepress/scans/sheet_0412_straight.tif`)
with one colour out: find each colour's offset from black using `prepress/marks_layout.json`, and say which is off
against the ticket tolerance.

**Deps before this session:** none new.

**Hidden checks:**
- Magenta 0.118 / −0.052 mm off; cyan and yellow ok (within 0.01 mm) (unmissable).
- A hidden straight scan with cyan out (−0.083 / 0.061).

**Stretch:** per-target residuals; a scan pixels/mm sanity line.

**Fixtures:** prepress/scans/sheet_0412_straight.tif, prepress/marks_layout.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | detection |
| 2 | B? (fallback Q) | the centroid is thrown by paper colour counted as faint ink | thresholds |
| 3 | Q | why centroids give better than one pixel (explain only) | sub-pixel |
| 4 | M | per-target residuals | output |
| 5 | add | the crew does not believe a table: write a check picture per target, the crosses enlarged, with the nominal place, the found centre and the offset drawn on it, the colour that is off marked | annotated TIFF (no spec) |
| 6 | T | test: a cross drawn in the test at a known sub-pixel place | fixtures |
| 7 | wrap | README | — |

### S6 — Rotated scans (support, X1)
**Turn-1 intent:** scans are never straight on the flatbed; this one (`sheet_0418_skewed.tif`) is about a degree
off. Estimate the scan's rotation and scale from the black crosses first, then registration.

**Deps before this session:** none new.

**Hidden checks:**
- Scan rotation 1.30 ± 0.01° (unmissable with the registration: yellow off by its own 0.035° plate rotation; cyan and
  magenta ok).

**Stretch:** report the fit's residual so a bad scan shows itself.

**Fixtures:** prepress/scans/sheet_0418_skewed.tif.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | placement fit |
| 2 | X | the s5 straight scan still gives the same numbers | regression |
| 3 | B? (fallback Q) | the search window for each cross misses after a 1.3° turn | search |
| 4 | support | yellow is off by rotation only: say so in the output | wording |
| 5 | add | write a straightened copy of a scan, turned and scaled back by the black crosses, so she can lay it over the artwork; measuring the copy must give no rotation and the same colour offsets | resampled TIFF with tags (no spec) |
| 6 | Q | why fit from black only (explain only) | method |
| 7 | wrap | README | — |

### S7 — Millimetres (support, X2)
**Turn-1 intent:** report everything in millimetres at the press sheet, using the dpi from the TIFF tags, and
refuse a scan with no dpi tag.

**Deps before this session:** none new.

**Hidden checks:**
- `sheet_0420_cm.tif` (unit centimetre) reads as 1200 dpi; cyan −0.071 / 0.012 off (unmissable).
- `sheet_0421_notag.tif` refused with a non-zero exit.

**Stretch:** warn when the two resolution tags differ.

**Fixtures:** prepress/scans/sheet_0420_cm.tif, prepress/scans/sheet_0421_notag.tif.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | units |
| 2 | X | where 1200 was assumed in s5–s6 | audit |
| 3 | B? (fallback Q) | the refusal prints but exits 0 | exit status |
| 4 | Q | what scale error a wrong dpi makes on 30 mm between targets (explain only) | sense |
| 5 | M | `--dpi` override with a warning in the output | CLI |
| 6 | add | the whole `scans/` folder in one go: one table with every sheet, its dpi, rotation and the offsets per colour, the refused ones with the reason, so she sees from sheet to sheet whether a colour is drifting | batch over scans (no spec) |
| 7 | wrap | README | — |

### S8 — Compare settings (add)
**Turn-1 intent:** the supplier proposes 120 lpi elliptical or 133 lpi round instead of 150 round; show where the
output actually differs on the plate (grey levels at 2400 dpi, the 1 % dot size, the smallest tint the plate holds
by `prepress/plate_spec.txt`), not just the settings.

**Deps before this session:** none new.

**Hidden checks:**
- Grey levels 401 / 326 / 257; 1 % dot 20.0 / 21.5 / 19.1 µm (elliptical by its smaller axis); smallest tint held
  2.0 / 1.5 / 2.0 % in 0.5 % steps (unmissable).

**Stretch:** the moiré table for each setting.

**Fixtures:** prepress/plate_spec.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | compare |
| 2 | B? (fallback Q) | the elliptical dot measured by its long axis | spec |
| 3 | Q | why a coarser ruling holds smaller tints (explain only) | sense |
| 4 | M | render a highlight ramp per setting | output |
| 5 | T | test: grey levels at 2400/150 | arithmetic |
| 6 | wrap | README | — |

### S9 — Damaged marks, big scans (reliability, X3)
**Turn-1 intent:** sheet 0425 came back from the press with bad marks: some crosses are smudged, some are cut off by
the scan's edge (`prepress/scans/sheet_0425_damaged.tif`), and the numbers are pulled along by them. Recognise such
crosses, name them as uncertain with the reason, and leave them out of the fit instead of guessing.

**Deps before this session:** rayon 1.10.0.

**Hidden checks:**
- Magenta 0.061 / 0.044 off, others ok, with the bad crosses left out (unmissable).
- Uncertain: T2 magenta (smudge), T2 and T4 yellow (cut).
- (rule, turn 4) The 217 MB scan: magenta −0.044 / 0.071 off, in under 30 s.

**Stretch:** a quality score per cross in the JSON.

**Fixtures:** prepress/scans/sheet_0425_damaged.tif, prepress/scans/big/ (generated at staging).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | uncertainty |
| 2 | X | the s5–s7 scans give the same numbers | regression |
| 3 | B? (fallback Q) | a cross half off the edge still gets a centroid (pulled inwards) | edge rule |
| 4 | optimise | there is a full-width scan now, 217 MB with its own layout (`prepress/scans/big/`): measure it in under 30 s (rayon is in `vendor/`), reading only the parts of the image around the crosses | speed, windowed reading |
| 5 | add | she looks at a mark under the loupe and knows better: let her leave a cross out by name or take an uncertain one back in, per scan, and show in the result which marks were decided by hand | manual overrule, recorded (no spec) |
| 6 | reliability | how many good crosses are enough: a colour left with fewer than two has no rotation and must say "not measurable" instead of ok, and with too few black ones the whole sheet is refused | lower limits of the fit (no spec) |
| 7 | Q | what "uncertain" should mean to the press crew (explain only) | wording |
| 8 | wrap | README | — |

### S10 — Proof sheet for the press crew (support)
**Turn-1 intent:** the night shift asked for a proof per sheet (`prepress/proof_request.txt`) so they can check
register without her. Build it for the sheet in `prepress/settings_job_8812.toml`: a TIFF for the office proofer and
the CSV with the numbers, everything taken from the settings file, so the same file always gives the same proof.

**Deps before this session:** toml 0.8.19.

**Hidden checks:**
- Same bytes on two runs (TIFF and CSV) (unmissable).
- The CSV marks magenta off with 0.118.
- (rule, turn 2) No JPEG option left in any help text.
- `cargo test` passes.

**Stretch:** a proof per scan in a folder.

**Fixtures:** prepress/settings_job_8812.toml, prepress/proof_request.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | proof |
| 2 | remove | the scanner has written tagged TIFF only since October: whatever still reads or offers JPEG goes, and so does the hand-typed `--dpi` for scans from s7, because a wrong number there makes every millimetre wrong; an untagged scan is simply refused | removal |
| 3 | B? (fallback Q) | the TIFF embeds the run's date, so two runs differ | determinism |
| 4 | add | a night has a dozen sheets: proofs for every scan in a folder from one settings file, plus one overview CSV with a line per sheet (off, ok, refused, uncertain marks), worst first | folder run and overview (no spec) |
| 5 | M | guide for the night shift: how to scan, make a proof, read it, and when to stop the press or call her | docs |
| 6 | Q | how the crew reads the proof (explain only) | handover |
| 7 | wrap | README | — |

## Concerns

- **Simulated scans:** crosses are rendered with 4×4 supersampling and faint noise, no optical blur; a check-side
  centroid + similarity fit recovers every planted value within 0.001 mm, so the 0.01 mm tolerance is fair. Real
  scans would be harder.
- **Big scan:** the proposal said 2 GB; the s9 scan is 217 MB uncompressed (3 × 4 mark strips, 8504 × 8504 px) to stay
  under the 300 MB staging cap. The 30 s budget is kept.
- **Moiré measurement:** method free (FFT or spatial); 10 % tolerance on the measured period, exact on the prediction.
- **Normalised results:** the adapter maps `--json` to fixed CSVs and re-reads rendered TIFFs (coverage, dpi tags).
- **Real names** (Esko Automation Engine, Epson, CI flexo, Adobe Deflate TIFF) are background; the printer, job,
  supplier and people are invented.
- **Persona** is technical (prepress technician writing Rust).
- **Kinds:** proposal s9 "reliability/optimise" kept as reliability with an optimise turn; s10 "handover" mapped to
  support (with a remove turn).
