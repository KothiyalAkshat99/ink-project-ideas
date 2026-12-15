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
| 1 | **Visit register** (add) | CLI first: list the photos of both visits by element with EXIF time, linked to the BMS element ids | register == truth; 2019 log uses legacy refs and `;`; general views listed unlinked; EXIF DateTimeOriginal | photos/visit_2019-06/, photos/visit_2025-06/, bms/B127_elements.csv | start, B?, add, B?, add, Q, T, wrap | SkiaSharp 2.88.8, MetadataExtractor 2.8.1, xUnit 2.9.2 in the local feed |
| 2 | **Align on targets** (add) | warp the new photo onto the old from the clicked targets; later turns: how far each target is off, a difference picture | corners ≤ 1.5 px; residuals ±0.25 px; warped image 1200×900 | alignment/B127-P1N_points.csv, targets/ | start, add, B?, add, Q, T, wrap | none new |
| 3 | **The window** (add) | a window with old and new side by side; later turns: blend slider, clicking targets, a snapshot without a screen | headless snapshot works at blend 0.5 and 1.0; CLI geometry unchanged; UI tests pass | none new | start, add, add, add, B?, wrap | Avalonia 11.2.1 (+ Desktop, Themes.Fluent, Headless.XUnit) |
| 4 | **Find printed targets** (add, **X1**) | find and name the quadrant stickers in a photo; later turns: alignment without clicked points, a whole visit in one go | centres ≤ 1.5 px named from the layout; the 35° check-time photo; the two-sticker close-up does not crash | targets/*_targets.csv | start, X, add, add, L, T, wrap | none new |
| 5 | **Bad alignment** (reliability, **X2**) | one target is half under moss: flag high residuals and never silently accept | A2 fit refused (exit ≠ 0); T4 named; clean clicks accepted; P1N unchanged | alignment/B127-A2_points.csv | start, X, B?, add, T, wrap | none new |
| 6 | **Change regions** (add) | polygon round new spalling: area in cm² from the targets, note and rating | areas ±3 % on the face (not pixels); detection unchanged | regions/B127-P1N_regions.json, regions/condition_scale.txt | start, B?, add, Q, T, wrap | none new |
| 7 | **Field journals** (support) | merge the two journals with authors, disagreements marked; later turns: the list of conflicts and settling them, the notes in the window | merged == truth; agreed rating has both authors; soffit 3 vs 4 is a conflict; order independent | journals/ | start, add, B?, add, Q, T, wrap | none new |
| 8 | **Lighting or damage?** (add) | brightness of a region old against new; later turns: the exposure difference from EXIF, regions marked uncertain | EV from EXIF (−4.74); luminance ratio 0.57 ±4 %; areas unchanged | regions/B127-SOF1_regions.json, alignment/B127-SOF1_points.csv | start, M, add, B?, T, wrap | none new |
| 9 | **Revisions** (refactor, **X3**) | a follow-up photo as a third visit with June's regions on it; later turns: approved comparisons stay frozen, a region through all visits | regions on the follow-up within 3 px; register takes the unlogged folder; areas unchanged | photos/visit_2025-09_followup/ | start, X, add, add, Q, T, wrap | none new |
| 10 | **Report package** (add) | export folder per element with overlay and region table; later turns: the Word template's names, the whole bridge in one go | region table with the template's field names; overlay PNG + CSV written; tests pass | report/report_fields.csv, report/README.txt | start, M, add, B?, T, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Visit register (add)
**Turn-1 intent:** at each principal inspection Gareth compares this visit's photos with the last one by flicking
between two windows, so he wants his own C# tool, `spanwise` (CLI first, a window later), for comparing the inspection
photos of bridge B127. First: list the photos of the 2019 and 2025 visits by element with the camera's capture time,
linked to the element ids in the BMS export (`bms/B127_elements.csv`); each visit folder has his photo log. Packages
are in the local NuGet feed.

**Deps before this session:** SkiaSharp 2.88.8 (+ NativeAssets.Linux), MetadataExtractor 2.8.1, xunit 2.9.2,
xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1.

**Hidden checks:** register == truth (15 photos); (rule, turn 2) 2019 log `;`-separated with legacy names ("P1 N face" →
B127-P1N); (rule, turn 4) general views listed with empty element; time from DateTimeOriginal. `dotnet test` passes.

**Fixtures:** photos/visit_2019-06/, photos/visit_2025-06/, bms/B127_elements.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | EXIF + logs + BMS |
| 2 | B? (fallback Q) | the 2019 photos have no elements | legacy refs |
| 3 | add | which faces he can compare at all: per element the 2019 and 2025 photos next to each other, and the elements that have a photo from only one visit or none | pairs per element (no spec) |
| 4 | B? (fallback Q) | the general view vanished | unlinked photos |
| 5 | add | the details of one photo: camera model (TG-5 or TG-7), pixel size and capture time, as a command of its own; the register keeps its columns | camera model (no spec) |
| 6 | Q | why not file dates (explain only) | — |
| 7 | T | tests on a tiny JPEG with EXIF | tests |
| 8 | wrap | README | — |

### S2 — Align on targets (add)
**Turn-1 intent:** the register shows which photos belong together; now he wants to lay a pair on top of each other.
For pier 1 north he clicked the five target stickers in both photos (`alignment/B127-P1N_points.csv`). Use them to
warp the 2025 photo onto the 2019 one and save the result as a picture.

**Deps before this session:** none new.

**Hidden checks:** new-photo corners mapped into the old photo within 1.5 px; (rule, turn 2) residuals per target within
0.25 px of a least-squares DLT; (rule, turn 3) warped image has the old photo's size.

**Stretch:** none; the difference picture is turn 4.

**Fixtures:** alignment/B127-P1N_points.csv, targets/ (layout sheets).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | add | he will not trust a fit he cannot put a number on: an alignment report with, per target, where it was clicked, where the fit puts it and how many pixels that is off, and the overall figure, also drawn as small arrows on the warped picture | residual per target (R_residual) |
| 3 | B? (fallback Q) | the warped photo and the old one jump when he flicks between them | same size as the old photo |
| 4 | add | a difference picture of the aligned pair: grey where nothing changed, colour where the concrete looks different, strongest differences first in a short list with their place and size, and the part the new photo does not cover left out instead of shown as change | difference picture (no spec) |
| 5 | Q | why four points are enough and why he has five (explain only) | — |
| 6 | T | tests with made-up points whose answer is known | tests |
| 7 | wrap | README: aligning a pair | — |

### S3 — The window (add)
**Turn-1 intent:** the warped pictures are right, but he is back to flicking between two files. Now a window
(Avalonia): pick an element and see its old and new photo side by side, zoomed and moved together so that the same
spot is in view in both. There is no screen on this machine, so its tests run on Avalonia.Headless. The CLI keeps
working as it is.

**Deps before this session:** Avalonia 11.2.1, Avalonia.Desktop, Avalonia.Themes.Fluent, Avalonia.Headless.XUnit
(all 11.2.1).

**Hidden checks:** (rule, turn 4) snapshot PNG at blend 0.5 and 1.0; CLI corners unchanged; tests pass.

**Fixtures:** none new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | add | what he really wants is one picture: lay the warped new photo over the old one with a slider from old to new, and a key that flips between the two ends | blend slider |
| 3 | add | clicking targets in the window instead of typing pixel positions: click a sticker in both photos, move or delete a click, see the fit change, and save the points in the same CSV format as the ones in `alignment/` | target clicking (no spec) |
| 4 | add | Siân wants the view in a mail: save what the window shows for a pair at a given blend as a PNG from the command line, without opening a screen | headless snapshot (R_headless) |
| 5 | B? (fallback Q) | after zooming in, a clicked target lands beside the sticker | view to photo coordinates |
| 6 | wrap | README: the window | — |

### S4 — Find printed targets (add, X1)
**Turn-1 intent:** clicking five stickers in every photo is the slow part, and they are printed to be found:
black/white quadrant targets. Give spanwise a command that finds them in one photo, also when it was taken at an
angle, and names them as on the element's layout sheet (`targets/<element>_targets.csv`).

**Deps before this session:** none new.

**Hidden checks:** P1N and the steep P1S photo within 1.5 px (named T1..T5); the 35° check-time photo; the close-up
with two stickers does not crash.

**Fixtures:** targets/*_targets.csv; check-time `check_inputs/extra_P1S_angled.JPG`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | X (fallback Q) | two targets have swapped names, so the warped photo is garbage | names from the layout, not the order found |
| 3 | add | then nobody should need a points file any more: aligning a pair, on the command line and in the window, finds the targets itself, clicked points still win where there are any, and the report says for every target whether it was found or clicked | alignment without clicks (no spec) |
| 4 | add | a whole visit in one go: every photo with an element is searched, with a table of which targets were found, which are missing and which photos cannot be aligned because too few are in view | visit overview (no spec) |
| 5 | L | searching the visit takes long on the Toughbook | speed |
| 6 | T | tests with a drawn target at known angles | tests |
| 7 | wrap | README: finding targets | — |

### S5 — Bad alignment (reliability, X2)
**Turn-1 intent:** on abutment 2 one target is half covered in moss and Siân's click is off; flag fits with a bad
target and never silently accept them.

**Deps before this session:** none new.

**Hidden checks:** (rule) A2 fit refused (exit ≠ 0) without an override; (rule) T4 named; re-clicked points
(check-time) accepted; P1N unchanged.

**Fixtures:** alignment/B127-A2_points.csv; check-time `check_inputs/B127-A2_points_clean.csv`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | X (fallback Q) | the moss pair was still saved as if it were fine | refused without an override |
| 3 | B? (fallback Q) | it says the fit is poor but not which click to repeat | the bad target by name |
| 4 | add | sometimes a bad target is all there is: align without it, or accept the fit anyway with a name and a reason, which then stays with that pair and shows wherever its pictures or numbers are used | override on the record (no spec) |
| 5 | T | tests with one click moved | tests |
| 6 | wrap | README: when a pair is refused | — |

### S6 — Change regions (add)
**Turn-1 intent:** regions drawn round the new spall and the crack extension on the pier (`regions/…json`): area in
cm² on the face using the targets for scale, with note and rating (`condition_scale.txt`).

**Deps before this session:** none new.

**Hidden checks:** (rule) areas on the face (photo→mm homography), R1 within 3 %; detection unchanged.

**Fixtures:** regions/B127-P1N_regions.json, regions/condition_scale.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | B? (fallback Q) | the spall at the far edge measures smaller than with the tape | area on the face |
| 3 | add | drawing regions in the window instead of writing pixel lists by hand: click round a patch, give it a kind, a note and a rating, change or delete it later, saved in the same file format | drawing in the window (no spec) |
| 4 | Q | how the targets give the scale (explain only) | — |
| 5 | T | tests with a square of known size | tests |
| 6 | wrap | README: regions | — |

### S7 — Field journals (support)
**Turn-1 intent:** he and Siân wrote notes and ratings offline on their two Toughbooks during the visit (`journals/`,
described in its README). Merge the two journals into one record per element and region that keeps who wrote what.
Where the two of them disagree, do not pick a winner, only mark it; he will look at those next.

**Deps before this session:** none new.

**Hidden checks:** (rule, turn 1) merged record == truth (same value from both = both authors); (rule, turn 2) the soffit rating 3 vs
4 from the same base is a conflict; order of files does not matter.

**Fixtures:** journals/toughbook-gareth.jsonl, journals/toughbook-sian.jsonl, journals/README.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | add | now the disagreements: list each one with both values, who wrote them and what they were looking at, and let the two of them settle it with a command that records the decision, who took it and why, so that the next merge does not ask again | conflicts (R_conflict), decisions |
| 3 | B? (fallback Q) | Siân changed her own rating and it is shown as a conflict with herself | history of one author |
| 4 | add | the merged notes and ratings belong next to the photos: show them in the window for the element in view, and let him add a note or a rating there, written to his own journal in the same format | notes in the window (no spec) |
| 5 | Q | what happens when a journal is merged twice (explain only) | — |
| 6 | T | tests for two changes from the same base | tests |
| 7 | wrap | README: journals | — |

### S8 — Lighting or damage? (add)
**Turn-1 intent:** the stain on the soffit looks darker in 2025, but the sun was low under the deck that day. Before
he rates it he wants to know how much is only light: for the region in `regions/B127-SOF1_regions.json`, compare the
brightness inside it in the old photo and the aligned new one (`alignment/B127-SOF1_points.csv`).

**Deps before this session:** none new.

**Hidden checks:** (rule, turn 2) EV from EXIF for both photos and the difference (−4.737); luminance ratio inside the
region 0.568 ±4 %; areas unchanged.

**Fixtures:** regions/B127-SOF1_regions.json, alignment/B127-SOF1_points.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | M | brightness alone does not say why: add the exposure value of both photos from the camera's own settings (aperture, shutter, ISO) and the difference | EV from EXIF (R_ev) |
| 3 | add | a region can be "uncertain until checked": mark it with a reason, see all the uncertain ones of the bridge as a list for the next site visit, and clear one with who checked it, when and what it turned out to be; the window shows them differently | uncertain mark and its history (no spec) |
| 4 | B? (fallback Q) | a region near the edge of the new photo gives a nonsense ratio | region partly outside |
| 5 | T | tests on two flat grey pictures | tests |
| 6 | wrap | README: light or damage | — |

### S9 — Revisions (refactor, X3)
**Turn-1 intent:** the pier was cleaned and he took a follow-up photo in September (`photos/visit_2025-09_followup/`,
no photo log this time). Take it in as a third visit and show June's regions on it, so he can see whether the spall
has grown.

**Deps before this session:** none new.

**Hidden checks:** (rule, turn 2) regions projected onto the follow-up within 3 px; register includes the unlogged folder;
areas unchanged.

**Fixtures:** photos/visit_2025-09_followup/.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | X (fallback Q) | June's regions sit beside the spall on the new photo | regions on the element face |
| 3 | add | June's comparison was approved and went into a report, so it has to stay exactly as it was: approve a comparison with name and date, after which its photos, points, regions and numbers are fixed; a later change makes a new revision, and any old revision can still be opened and gives the same numbers | approved revisions (no spec) |
| 4 | add | one page per region through all visits: the same patch of concrete cut out of each photo at the same scale, with date, area, rating and notes under it | region through time (no spec) |
| 5 | Q | what is stored for a region now and why (explain only) | face frame |
| 6 | T | tests that an approved comparison does not change | tests |
| 7 | wrap | README: visits and revisions | — |

### S10 — Report package (add)
**Turn-1 intent:** the inspection report is due and he still copies pictures and numbers into Word by hand. Give
spanwise an export for one element that writes a folder with the overlay picture of the pair, regions drawn on it, and
the regions as a CSV. Pier 1 north first.

**Deps before this session:** none new.

**Hidden checks:** (rule, turn 2) region CSV with the template's field names and areas; overlay PNG and CSV in the package;
tests pass.

**Fixtures:** report/report_fields.csv, report/README.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start | turn-1 ask | first step |
| 2 | M | the Word template pulls its fields by name: the CSV and the two pictures, the side-by-side pair comes with them, have to be named and filled as `report/` says, with ratings, notes and authors from the merged journals | template fields (R_fields) |
| 3 | add | the whole bridge in one go: every element that can be compared, the same data as JSON for the next system, and a summary page of what is missing before the report can go out, elements without a pair, refused fits, open conflicts and uncertain regions | bridge export (no spec) |
| 4 | B? (fallback Q) | Word shows the area with a comma and reads 5123 cm² | invariant number format |
| 5 | T | tests for the field names | tests |
| 6 | wrap | README for the team | — |

## Concerns

- **Detection difficulty** on rendered targets is moderate (blur, noise, JPEG, up to ~35° obliquity); real targets
  would be harder.
- **GUI checks are thin by design** (snapshot exists, does not crash); geometry is checked through the CLI core.
- **SkiaSharp native asset** needs libfontconfig on the check machine; verify on jade before the pilot.
- **Persona** is technical (chartered engineer who codes C#); the council, bridge and people are fictional.
