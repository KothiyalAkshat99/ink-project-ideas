# spanwise — bridge inspection photo comparison between visits (C# / .NET 8, Avalonia 11 desktop app + CLI on one core, SkiaSharp, MetadataExtractor, xUnit + Avalonia.Headless.XUnit, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 proposal; file id kept, product renamed spanwise; the phase-1 rework from a mobile notebook to a desktop app + CLI is kept) · **Domain:** civil engineering / structures inspection · **Depth:** 4/5 · **Platform:** desktop GUI (Avalonia, checked headless) + CLI

**Persona:** Gareth Pryce, 45, senior bridge inspector in a county council structures team in Wales (Glanmor County
Council, fictional). Chartered civil engineer; taught himself C# writing Excel add-ins for the team's inspection
spreadsheets. On principal inspections every six years he compares old and new photos by flicking between two
windows. Kit: Olympus TG-5 (2019) and OM System TG-7 (2025) rugged cameras, printed 100 mm quadrant target stickers
epoxied to each face in 2019, a Panasonic Toughbook in the van, the council's bridge management system (BMS) exports
as CSV, Word report templates. His colleague Siân Morgan inspects with him.

**Why not an existing tool:** photogrammetry suites want dozens of overlapping photos and a licence; the BMS only
stores files. He needs two photos of one face aligned on the stickers he already has, regions measured in cm² on the
face, and notes from two Toughbooks merged without losing who wrote what.

## Stack

**Language / toolchain:** C# 12 / .NET 8 SDK, solution with `Spanwise.Core` (class library), `Spanwise.Cli`,
`Spanwise.App` (Avalonia 11 from s3) and `Spanwise.Tests` (xUnit).

**Dependencies (NuGet, local feed):** s1: `SkiaSharp 2.88.8` + `SkiaSharp.NativeAssets.Linux 2.88.8` (decode, warp,
encode), `MetadataExtractor 2.8.1` (EXIF), `xunit 2.9.2`, `xunit.runner.visualstudio 2.8.2`, `Microsoft.NET.Test.Sdk
17.11.1`; s3: `Avalonia 11.2.1`, `Avalonia.Desktop 11.2.1`, `Avalonia.Themes.Fluent 11.2.1`,
`Avalonia.Headless.XUnit 11.2.1`. System.Text.Json is in the BCL.

**Kept hand-written (the measurable core):** normalised DLT homography, residuals and leave-one-out, target detection
(quadrant crossing), target naming from the layout sheet, the warp, area on the element face, the journal merge,
EV from EXIF, region storage on the face.

**System libraries:** none beyond the SkiaSharp native asset (needs `libfontconfig1`, normally present). **Display:**
none; the GUI is exercised through Avalonia.Headless. **Size:** NuGet cache ≈ 180 MB; photos 3 MB.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | NuGet packages in a local feed / pre-filled cache |
| Run offline | PASS | local JPEG/CSV/JSON files |
| Assets obtainable | PASS | photos rendered from planar wall models (procedural concrete, formwork lines, cracks, spall, targets) through known camera homographies, with EXIF; logs, BMS export, layout sheets, journals all generated |
| Testable objectively | PASS | every target centre, homography and region area is known from the rendering; detection to 1.5 px, corners to 1.5 px, areas to 3 % |
| Size | PASS | 3.5 MB committed in total |
| Display | PASS | Avalonia.Headless renders without X; checks use a snapshot mode |

## Assets

**Where the persona keeps it:** next to the project: `photos/visit_2019-06/` (7 JPEGs + `photo_log_2019.csv`, old
spreadsheet export with legacy element names, `;`), `photos/visit_2025-06/` (8 JPEGs + `photo_log_2025.csv`),
`photos/visit_2025-09_followup/` (one photo, no log), `bms/B127_elements.csv`, `targets/<element>_targets.csv` (+
README), `alignment/<element>_points.csv` (clicked points), `regions/` (`B127-P1N_regions.json`,
`B127-SOF1_regions.json`, `condition_scale.txt`), `journals/` (two Toughbook JSONL files + README), `report/`
(`report_fields.csv` + README).
**Local set:** `assets/ranked-visual-inspection-alignment-notebook/` (see ASSETS.md).

**Truth:** register, homography corners and residuals, target centres per 2025 photo, outlier, areas, merged journal
and conflicts, EV/luminance, regions on the follow-up photo, the exported region table. **Check-only:**
`check_inputs/extra_P1S_angled.JPG` (35° shot), `check_inputs/B127-A2_points_clean.csv`.

**Gaps / synthesised stand-ins:** photos are rendered, not real concrete; the targets are clean printed patterns with
blur, noise and JPEG; detection on real weathered stickers would be harder.

## Product thinking

**Vision.** Open two visits of a structure, see each element's old and new photos aligned on the stickers, measure
and rate what changed, merge the field notes, and export the package the report template pulls.

**Who uses it and why.** Gareth and Siân on principal inspections; the structures team for the report.

**Core domain model.** Structure → elements (BMS) → visits → photos (EXIF, log) → target layout (mm) → alignment
(homography, residuals) → regions on the element face (mm) with notes, ratings, authors → journals → export.

**Hard technical cores.** DLT with normalisation; robust leave-one-out on five points; detection and naming of
quadrant targets under perspective; areas via photo→face homography; merge with bases and conflicts; EXIF EV; storing
regions in the face frame.

**Done at month 10.** Register, alignment with a refusal for bad fits, automatic targets, a desktop window for
flicking/blending, measured regions, merged journals, exposure warnings, regions that survive new photos, and the
report package.

**Prompt guards.**
- Turn 1 of s1 says where the photo folders and BMS export are; NuGet packages are in the local feed.
- s3 says the window must also run headless for tests (Avalonia.Headless); no prompt asks for a screen.
- Q turns ask for an explanation only.

**Product over months:** register → align → window → detection (clash) → bad fits (clash) → regions → journals →
lighting → revisions (clash) → report package.

**Planted clashes (X):**
- **X1 (s2 → s4): a point list says which target is which.** In s2 the clicked CSV pairs T1..T5 by row. Detection
  finds unnamed crossings in any order (and only two in the close-up); names must come from the layout sheet (fit the
  mm layout to the found points), or the homography is garbage.
- **X2 (s2 → s5): a least-squares fit on all points is fine.** With five honest clicks the residuals are sub-pixel.
  Siân clicked the moss edge for T4 on A2: the fit spreads the error (RMS 2.4 px), so the bad target must be found
  (leave-one-out) and the fit refused instead of saved.
- **X3 (s6 → s9): regions live in the pixels of the photo they were drawn on.** That works while each element has one
  pair. The September follow-up photo of P1N must show June's regions; they have to be stored on the element face in
  mm (through the targets) and projected onto any photo.

**Fixtures:** see Assets; generator `gen/make_assets.py` (seeded, numpy + Pillow).

**Test surface (guessed in `reference_adapter.py`; the model invents the real CLI):** `spanwise register --elements
F DIR…`, `align OLD NEW --points P [--corners|--residuals]`, `warp … -o`, `snapshot OLD NEW --points P --blend B -o
PNG` (headless Avalonia), `detect PHOTO --layout L`, `area REGIONS --photo P --layout L`, `merge J1 J2
[--conflicts]`, `exposure …`, `reproject …`, `export ELEMENT … -o DIR`. `dotnet test` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Visit register** (add) | CLI first: list the photos of both visits by element with EXIF time, linked to the BMS element ids | register == truth; 2019 log uses legacy refs and `;`; general views listed unlinked; EXIF DateTimeOriginal | photos/visit_2019-06/, photos/visit_2025-06/, bms/B127_elements.csv | start, B?, B?, Q, T, wrap | SkiaSharp 2.88.8, MetadataExtractor 2.8.1, xUnit 2.9.2 in the local feed |
| 2 | **Align on targets** (add) | warp the new photo onto the old from the clicked targets; residual per target | corners ≤ 1.5 px; residuals ±0.25 px; warped image 1200×900 | alignment/B127-P1N_points.csv, targets/ | start, B?, M, Q, T, wrap | none new |
| 3 | **The window** (add) | a window: old and new side by side, blend slider, click targets | headless snapshot works at blend 0.5 and 1.0; CLI geometry unchanged; UI tests pass | none new | start, add, B?, T, M, wrap | Avalonia 11.2.1 (+ Desktop, Themes.Fluent, Headless.XUnit) |
| 4 | **Find printed targets** (add, **X1**) | find the quadrant stickers automatically, even at an angle | centres ≤ 1.5 px named from the layout; the 35° check-time photo; the two-sticker close-up does not crash | targets/*_targets.csv | start, X, B?, L, T, wrap | none new |
| 5 | **Bad alignment** (reliability, **X2**) | one target is half under moss: flag high residuals and never silently accept | A2 fit refused (exit ≠ 0); T4 named; clean clicks accepted; P1N unchanged | alignment/B127-A2_points.csv | start, X, B?, M, T, wrap | none new |
| 6 | **Change regions** (add) | polygon round new spalling: area in cm² from the targets, note and rating | areas ±3 % on the face (not pixels); detection unchanged | regions/B127-P1N_regions.json, regions/condition_scale.txt | start, B?, Q, M, T, wrap | none new |
| 7 | **Field journals** (support) | merge the two Toughbooks' journals, keep who wrote what, ask on conflicts | merged == truth; agreed rating has both authors; soffit 3 vs 4 is a conflict; order independent | journals/ | start, B?, M, Q, T, wrap | none new |
| 8 | **Lighting or damage?** (add) | low sun makes things look changed: mark uncertain and show the exposure difference | EV from EXIF (−4.74); luminance ratio 0.57 ±4 %; areas unchanged | regions/B127-SOF1_regions.json, alignment/B127-SOF1_points.csv | start, B?, M, add, T, wrap | none new |
| 9 | **Revisions** (refactor, **X3**) | a follow-up photo arrived; approved comparisons stay reproducible, regions show on the new photo | regions on the follow-up within 3 px; register takes the unlogged folder; areas unchanged | photos/visit_2025-09_followup/ | start, X, B?, Q, T, wrap | none new |
| 10 | **Report package** (add) | export per element: aligned pair, overlay, regions, notes for the Word template; README | region table with the template's field names; overlay PNG + CSV written; tests pass | report/report_fields.csv, report/README.txt | start, B?, Q, T, M, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Visit register (add)
**Turn-1 intent:** wants his own C# tool `spanwise` (CLI first, a window later) for comparing inspection photos of
B127. First: list the photos of the 2019 and 2025 visits by element with the camera's capture time, linked to the
element ids in the BMS export (`bms/B127_elements.csv`); each visit folder has his photo log. Packages are in the
local NuGet feed.

**Deps before this session:** SkiaSharp 2.88.8 (+ NativeAssets.Linux), MetadataExtractor 2.8.1, xunit 2.9.2,
xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:** register == truth (15 photos); (rule) 2019 log `;`-separated with legacy names ("P1 N face" →
B127-P1N); (rule) general views listed with empty element; time from DateTimeOriginal. `dotnet test` passes.

**Stretch:** camera model column [TG-5 / TG-7].

**Fixtures:** photos/visit_2019-06/, photos/visit_2025-06/, bms/B127_elements.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | EXIF + logs + BMS |
| 2 | B? (fallback Q) | the 2019 photos have no elements | legacy refs |
| 3 | B? (fallback Q) | the general view vanished | unlinked photos |
| 4 | Q | why not file dates (explain only) | — |
| 5 | T | tests on a tiny JPEG with EXIF | tests |
| 6 | wrap | README | — |

### S2 — Align on targets (add)
**Turn-1 intent:** given the target pixel positions he clicked in both photos of pier 1 north
(`alignment/B127-P1N_points.csv`), warp the 2025 photo onto the 2019 one and save it; report the residual per target
in pixels.

**Deps before this session:** none new.

**Hidden checks:** new-photo corners mapped into the old photo within 1.5 px; (rule) residuals per target within
0.25 px of a least-squares DLT; (rule) warped image has the old photo's size.

**Stretch:** a difference image [mean absolute difference lower than unaligned].

**Fixtures:** alignment/B127-P1N_points.csv, targets/ (layout sheets).

### S3 — The window (add)
**Turn-1 intent:** now a window (Avalonia) with old and new side by side, click targets, and a slider to blend the
warped new photo over the old. It must also run headless for tests (Avalonia.Headless), with a snapshot mode.

**Deps before this session:** Avalonia 11.2.1, Avalonia.Desktop, Avalonia.Themes.Fluent, Avalonia.Headless.XUnit
(all 11.2.1).

**Hidden checks:** (rule) snapshot PNG at blend 0.5 and 1.0; CLI corners unchanged; tests pass.

**Fixtures:** none new.

### S4 — Find printed targets (add, X1)
**Turn-1 intent:** the stickers are black/white quadrant targets; find them automatically, even at an angle, and
name them from the element's layout sheet.

**Deps before this session:** none new.

**Hidden checks:** P1N and the steep P1S photo within 1.5 px (named T1..T5); the 35° check-time photo; the close-up
with two stickers does not crash.

**Fixtures:** targets/*_targets.csv; check-time `check_inputs/extra_P1S_angled.JPG`.

### S5 — Bad alignment (reliability, X2)
**Turn-1 intent:** on abutment 2 one target is half covered in moss and Siân's click is off; flag fits with a bad
target and never silently accept them.

**Deps before this session:** none new.

**Hidden checks:** (rule) A2 fit refused (exit ≠ 0) without an override; (rule) T4 named; re-clicked points
(check-time) accepted; P1N unchanged.

**Fixtures:** alignment/B127-A2_points.csv; check-time `check_inputs/B127-A2_points_clean.csv`.

### S6 — Change regions (add)
**Turn-1 intent:** regions drawn round the new spall and the crack extension on the pier (`regions/…json`): area in
cm² on the face using the targets for scale, with note and rating (`condition_scale.txt`).

**Deps before this session:** none new.

**Hidden checks:** (rule) areas on the face (photo→mm homography), R1 within 3 %; detection unchanged.

**Fixtures:** regions/B127-P1N_regions.json, regions/condition_scale.txt.

### S7 — Field journals (support)
**Turn-1 intent:** he and Siân add notes offline on their Toughbooks; merge both journals later, keep who wrote what,
and ask on conflicts.

**Deps before this session:** none new.

**Hidden checks:** (rule) merged record == truth (same value from both = both authors); (rule) the soffit rating 3 vs
4 from the same base is a conflict; order of files does not matter.

**Fixtures:** journals/toughbook-gareth.jsonl, journals/toughbook-sian.jsonl, journals/README.txt.

### S8 — Lighting or damage? (add)
**Turn-1 intent:** low sun under the deck makes the soffit look changed; mark a region "uncertain until checked" and
show the exposure difference.

**Deps before this session:** none new.

**Hidden checks:** (rule) EV from EXIF for both photos and the difference (−4.737); luminance ratio inside the
region 0.568 ±4 %; areas unchanged.

**Fixtures:** regions/B127-SOF1_regions.json, alignment/B127-SOF1_points.csv.

### S9 — Revisions (refactor, X3)
**Turn-1 intent:** a September follow-up photo of the pier (after cleaning) arrived; approved comparisons must stay as
approved, and June's regions must show on the new photo.

**Deps before this session:** none new.

**Hidden checks:** (rule) regions projected onto the follow-up within 3 px; register includes the unlogged folder;
areas unchanged.

**Fixtures:** photos/visit_2025-09_followup/.

### S10 — Report package (add)
**Turn-1 intent:** export per element the aligned pair, overlay, regions with notes and ratings as PNG + CSV + JSON
named the way the Word template expects (`report/report_fields.csv`), and write the README for the team.

**Deps before this session:** none new.

**Hidden checks:** (rule) region CSV with the template's field names and areas; overlay PNG and CSV in the package;
tests pass.

**Fixtures:** report/report_fields.csv, report/README.txt.

## Concerns

- **Detection difficulty** on rendered targets is moderate (blur, noise, JPEG, up to ~35° obliquity); real targets
  would be harder.
- **GUI checks are thin by design** (snapshot exists, does not crash); geometry is checked through the CLI core.
- **SkiaSharp native asset** needs libfontconfig on the check machine; verify on jade before the pilot.
- **Persona** is technical (chartered engineer who codes C#); the council, bridge and people are fictional.
