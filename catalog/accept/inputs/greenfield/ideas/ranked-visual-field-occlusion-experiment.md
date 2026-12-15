# fieldmask — check device screens against simulated visual-field loss (C++17, CMake + Ninja, Qt 6 Widgets + UiTools + QtTest from s1, offline, no web)

**Status:** new (phase 2 enrichment 2026-12-11 of the approved phase-1 card `ranked-visual-field-occlusion-experiment`,
reworked in phase 1 to `fieldmask`: product, persona, C++/Qt CLI with offscreen rendering plus a small preview window,
and ten sessions as approved; details, assets and checks added. Changes: the essential/task/mask lists are **JSON**,
not YAML (Qt has QJsonDocument and no YAML reader; the stack stays "Qt only"); the s2/s3 mask sizes became 5° scotoma
and 10° tunnel (the phase-1 10°/20° values cover almost all or none of a 10.1-inch panel at 50 cm); s9's kind
"reliability/optimise" is **optimise**; s10's kind "handover" became **remove**, because that session removes the old
pixel-only mask mode) · **Domain:** medical-device HMI / usability engineering · **Depth:** 3/5 · **File id kept:**
`ranked-visual-field-occlusion-experiment`

**Persona:** Lukas Brandt, 38, HMI software engineer at a mid-size maker of home dialysis machines near Stuttgart
(fictional company). The treatment UI is Qt Widgets on embedded Linux with a 10.1-inch 1024x600 touch panel and a
rotary knob. Usability engineering (IEC 62366-1) flagged that many patients have diabetic retinopathy or glaucoma and
wants evidence that alarms and the stop control stay visible. Writes C++/Qt daily; wants the check in CI on every
`.ui` change.

**Why not an existing tool:** vision simulators (browser extensions, image filters) blur a screenshot but do not know
which widget is where, what is essential, which tasks need which controls or what the knob can reach; Qt Designer has
no field-loss view.

## Stack

**Language / toolchain:** C++17, CMake 3.28 + Ninja, g++; Qt 6.4.2 from the distribution packages. Runs with
`QT_QPA_PLATFORM=offscreen`.

| Library | Why (one line) | From |
|---|---|---|
| Qt 6.4.2 Widgets + Gui (qt6-base-dev) | widgets, QImage/QPainter for the evidence PNGs, QJsonDocument | s1 |
| Qt 6.4.2 UiTools (qt6-tools-dev) | QUiLoader: load the shipped `.ui` forms at runtime | s1 |
| Qt 6.4.2 Test (qt6-base-dev) | QtTest + ctest | s1 |

**Kept hand-written (the measurable core):** absolute widget rectangles with clipping to ancestors, the panel geometry
(pitch, eccentricity), the mask rasteriser and per-widget pixel counts, visible/partly/hidden and usable-by-sight
rules, mask comparison, layout diff, task evaluation, focus-order (tab stop) access, viewing conditions with UI scale,
the annotated PNG, the batch and the evidence pack.

**Growth set:** s1 everything (the s1 message says Qt 6 dev packages, CMake and Ninja are installed, no internet). No
later additions: Lukas's device code base uses Qt only.

**Size:** build dir ≈ 40 MB. Lukas's `hmi/` folder (0.22 MB) sits next to the project.

## Feasibility

**Verdict: GO (not on jade)**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Qt 6 from distribution packages (Ubuntu 24.04: 6.4.2); not on jade (no Qt dev packages, no sudo) |
| Run offline | PASS | offscreen platform plugin, no display |
| Assets obtainable | PASS | own work: `.ui` forms written by the generator for a fictional dialysis machine (seed 62366) |
| Testable objectively | PASS | all `.ui` forms use absolute geometry (as is common on fixed-resolution device panels), so rectangles and pixel counts follow from `notes/method.md` alone; truth computed in Python by exact row-wise counting; spot checks avoid widgets near a status boundary |
| Size | PASS | 0.25 MB committed (largest file 12 KB) |
| Growth | PASS | clashes below |

## Assets

**Where the persona keeps it:** `hmi/` next to the project: `ui/` (treatment, treatment_banner_left, confirm, alarms,
settings), `ui/regression/scr_01.ui`–`scr_60.ui`, `essential.json`, `tasks.json`, `masks.json`, `conditions.csv`,
`notes/method.md`, `notes/usability_request.txt`.
**Local set:** `assets/ranked-visual-field-occlusion-experiment/` (samples 0.22 MB, truth 7 KB, check_inputs 3 KB).

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `ui/treatment.ui`, `confirm.ui`, `alarms.ui`, `settings.ui` | own work (generated, fictional device) | 17 KB | s1– |
| `essential.json`, `masks.json`, `notes/method.md`, `notes/usability_request.txt` | own work | 6 KB | s1– |
| `ui/treatment_banner_left.ui` | own work | 5 KB | s4 |
| `tasks.json` | own work | 2 KB | s5 |
| `conditions.csv` | own work | <1 KB | s7 |
| `ui/regression/scr_01..60.ui` | own work, seeded | 0.17 MB | s9 |

**Truth:** `truth/truth.json` (= `checks.json`): rectangles, statuses per mask/condition, task outcomes, knob access,
regression spot statuses. **check_inputs/ (never staged):** a truncated `.ui`, a `.ui` whose tab order names a missing
widget.

## Product thinking

**Vision.** Every `.ui` change gets an evidence table for the usability file: which essential controls each
field-loss profile loses, at which viewing condition, and which tasks remain possible by sight or by knob.

**Who uses it and why.** Lukas in CI; the usability engineers for the IEC 62366 file; other HMI engineers when they
move a control.

**Core domain model.** `Form` (from `.ui`), `WidgetRect` (raw, clipped), `Condition` (panel diagonal, resolution,
scale, distance), `Mask` (type, radius or side), `Coverage` (visible/total pixels, status, usable), `Task` (steps:
screen + widget), `Access` (sight, knob), `Result` (form x mask x condition), `EvidencePack`.

**Hard technical cores.** Exact geometry from `.ui` with nested offsets and clipping; degrees-to-pixels with pitch and
distance; exact pixel-centre rules and the half-visible boundary; UI scale in device pixels; 1,560 form x mask x
condition results in under a minute; deterministic output; annotated rendering.

**Done at month 10.** `fieldmask layout|check|compare|diff|tasks|access|render|batch|export`, a preview window, a guide
for the usability team; the pixel-only mask mode removed.

**Prompt guards.** s1 turn 1 says Qt 6 dev packages (Widgets, UiTools, Test), CMake and Ninja are installed, no
internet. Geometry rules live in `notes/method.md`. Q turns ask for explanations only.

**Product over months:** load → one mask → compare → variant → tasks → evidence → conditions → knob → regression scale
→ hand-off with removal.

**Planted clashes (X):**
- **X1 (s1 → s2): rectangles are parent-relative.** `widget->geometry()` is relative to its parent; masks need form
  coordinates and clipping (`lblPressureUnit` sticks out of its group box).
- **X2 (s2 → s7): pixels are the unit.** s2 can work in panel pixels at one condition; s7's 125% build on a 12.1-inch
  1280x800 panel and the 80 cm wall mount need geometry in mm and degrees with a scale factor. The early pixel radius
  mode is what s10 removes.
- **X3 (s5 → s8): visible means usable.** s8 separates sight from knob access; a task list built only on visibility
  must grow a second axis.

**Test surface:** (assumed) `build/fieldmask layout UI`, `check UI --mask ID --condition ID --essential F --masks F
--conditions F`, `compare UI --mask A --mask B --condition C`, `tasks tasks.json --ui-dir DIR --mask M --condition C`,
`access UI ...`, `render UI ... -o PNG`, `batch DIR -o CSV`, `export DIR --out DIR`; `ctest --test-dir build`;
`QT_QPA_PLATFORM=offscreen`.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Load a screen** (add) | load one treatment-screen `.ui` offscreen at 1024x600 and list every widget with name, type and pixel rectangle | btnStop at 868,500 140x84; lcdTmp at 200,240 (offset added); stable; bad `.ui` files do not crash | hmi/ui/treatment.ui, hmi/essential.json, hmi/notes/method.md | start, B?, Q, add, T, wrap | Qt 6 Widgets, UiTools, Test, CMake, Ninja |
| 2 | **One mask** (add) | central scotoma 5° at 50 cm on the 10.1-inch panel; which essential widgets are hidden, partly or fully | time left, venous and mute partly; stop and banner clear | hmi/masks.json | start (X1), B?, Q, add, M, wrap | none new |
| 3 | **Two masks compared** (add) | right hemianopia vs 10° tunnel on the same screen; list the differing widgets | pause, bolus tunnel only; clock, blood flow hemianopia only; arterial in neither | hmi/masks.json (already there) | start, B?, Q, add, T, wrap | none new |
| 4 | **Move a control** (add) | the alarm banner moved top-left in a variant; does it come back into view; diff | back for hemianopia; still partly cut by the tunnel | hmi/ui/treatment_banner_left.ui | start, B?, Q, add, M, wrap | none new |
| 5 | **Tasks** (add) | tasks in JSON; which are still possible by sight | hemianopia: pause/mute (exact half) yes, stop/time no; tunnel: pause/dim no | hmi/tasks.json, hmi/ui/confirm.ui, hmi/ui/alarms.ui, hmi/ui/settings.ui | start, B?, Q, add, T, wrap | none new |
| 6 | **Evidence pictures + preview** (add) | annotated PNGs for the usability file and a preview window to flip through screens | PNG 1024x600 | hmi/notes/usability_request.txt | start, B?, Q, add, M, wrap | none new |
| 7 | **Viewing conditions** (support) | bedside vs wall-mounted, the 125% build on the 12.1-inch panel; every result records the conditions | wall: mute and time hidden, distance recorded; large build: venous and mute clear, PNG 1280x800 | hmi/conditions.csv | start (X2), B?, Q, support, T, wrap | none new |
| 8 | **Knob navigation** (add) | report sight and knob (focus order) access separately | 10° scotoma: mute lost to sight but on the knob; bolus on neither; ctest green | hmi/ui/treatment.ui (already there) | start (X3), B?, Q, add, T, wrap | none new |
| 9 | **Regression set** (optimise) | all screens x 8 masks x 3 conditions in CI in under a minute, stable | under 60 s; identical twice; regression spot statuses | hmi/ui/regression/scr_01.ui, hmi/ui/regression/scr_60.ui | start, B?, Q, optimise, L, wrap | none new |
| 10 | **Usability file hand-off** (remove) | export the evidence pack (CSV, PNGs, assumptions) | pack covers all masks and conditions; pixel mode gone | hmi/notes/method.md (already there) | start, B?, remove, Q, support, M, wrap | none new |

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Load a screen (add)
**Turn-1 intent:** wants `fieldmask`, a C++/Qt tool to check the dialysis machine's screens against visual-field
loss, run in CI. First: load a `.ui` form from `hmi/ui/` offscreen at 1024x600 and list every widget with object name,
type and pixel rectangle on the screen. Qt 6 dev packages (Widgets, UiTools, Test), CMake and Ninja are installed; no
internet.

**Deps before this session:** Qt 6.4.2 Widgets, UiTools, Test; CMake; Ninja.

**Hidden checks:** btnStop 868,500 140x84 (frame offset added); lcdTmp 200,240 160x40 (group box offset added); output
identical on rerun; a truncated `.ui` and a tab stop naming a missing widget do not crash.

**Fixtures:** hmi/ui/treatment.ui, hmi/essential.json, hmi/notes/method.md.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | QUiLoader, rects |
| 2 | B? (fallback Q) | the stop button shows y=100 | parent offsets |
| 3 | Q | why absolute geometry on the device (explain only) | — |
| 4 | add | mark essential widgets from essential.json | — |
| 5 | T | QtTest | — |
| 6 | wrap | README | — |

### S2 — One mask (add)
**Turn-1 intent:** apply a central scotoma of 5° radius at 50 cm viewing distance on the 10.1-inch panel (masks.json,
method.md); which essential widgets are hidden, partly or fully?

**Hidden checks:** lblTimeLeft, lcdVenous, btnAlarmMute partly; btnStop and lblAlarmBanner visible.

**Fixtures:** hmi/masks.json.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X1) | turn-1 ask | geometry |
| 2 | B? (fallback Q) | the pressure unit label counted outside its box | clipping |
| 3 | Q | degrees vs pixels (explain only) | — |
| 4 | add | percentages per widget | — |
| 5 | M | a radius of 0 | edge |
| 6 | wrap | — | — |

### S3 — Two masks compared (add)
**Turn-1 intent:** compare right hemianopia and a 10° tunnel on the treatment screen; differences must trace to
geometry; list the widgets with the mask that hides each.

**Hidden checks:** btnPause and btnBolus lost only to the tunnel; lblClock and spnBloodFlow only to the hemianopia;
lcdArterial affected by neither (not listed).

**Fixtures:** hmi/masks.json (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | compare |
| 2 | B? (fallback Q) | a widget straddling the midline | partial |
| 3 | Q | what "right" means (explain only) | — |
| 4 | add | JSON output | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S4 — Move a control (add)
**Turn-1 intent:** in a variant `.ui` the alarm banner is moved to the top-left; does it come back into view? Diff the
two layouts.

**Hidden checks:** variant under right hemianopia: banner visible (it was hidden); under the 10° tunnel still partly
hidden.

**Fixtures:** hmi/ui/treatment_banner_left.ui.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | diff |
| 2 | B? (fallback Q) | the moved patient label reported as new | matching by name |
| 3 | Q | which masks the move helps (explain only) | — |
| 4 | add | diff of all masks at once | — |
| 5 | M | widget renamed | edge |
| 6 | wrap | — | — |

### S5 — Tasks (add)
**Turn-1 intent:** "Pause treatment" needs the pause button and the confirm dialog; with tasks in `tasks.json`, say
which tasks are still possible by sight.

**Hidden checks:** right hemianopia: pause, bolus, mute (alarm title exactly half visible = usable), dim possible;
stop, acknowledge, read time left not; 10° tunnel: time left and acknowledge possible, pause and dim not.

**Fixtures:** hmi/tasks.json, hmi/ui/confirm.ui, hmi/ui/alarms.ui, hmi/ui/settings.ui.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tasks |
| 2 | B? (fallback Q) | mute_alarm reported impossible | the half rule |
| 3 | Q | why a label counts as a step (explain only) | — |
| 4 | add | which step blocks | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S6 — Evidence pictures + preview (add)
**Turn-1 intent:** render annotated PNGs (mask drawn, hidden widgets outlined) for the usability file
(`notes/usability_request.txt`), and a preview window to flip through screens and masks.

**Hidden checks:** the PNG is 1024x600.

**Fixtures:** hmi/notes/usability_request.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | QPainter |
| 2 | B? (fallback Q) | outline off by the parent offset | coordinates |
| 3 | Q | preview without a display (explain only) | — |
| 4 | add | legend in the PNG | — |
| 5 | M | keyboard in the preview | — |
| 6 | wrap | — | — |

### S7 — Viewing conditions (support)
**Turn-1 intent:** bedside (50 cm), wall-mounted (80 cm) and the 125% large-text build on the 12.1-inch 1280x800 panel
(`conditions.csv`); every result must record the exact conditions.

**Hidden checks:** wall: mute and time left hidden, banner partly, 800 mm recorded; large build: venous and mute
visible, time left partly, scale recorded; large-build PNG 1280x800.

**Fixtures:** hmi/conditions.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support, X2) | turn-1 ask | conditions |
| 2 | B? (fallback Q) | the 125% form drawn centred | top-left rule |
| 3 | Q | why farther hides more for a scotoma (explain only) | — |
| 4 | support | default condition per screen | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S8 — Knob navigation (add)
**Turn-1 intent:** patients use the rotary knob; a widget outside the field may still be reachable by focus order;
report sight and knob access separately.

**Hidden checks:** 10° scotoma: btnAlarmMute not usable by sight but reachable by knob; btnBolus neither (not in the
tab order); ctest green.

**Fixtures:** hmi/ui/treatment.ui (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add, X3) | turn-1 ask | tab stops |
| 2 | B? (fallback Q) | labels reported as knob-reachable | focus classes |
| 3 | Q | Qt focus chain vs `<tabstops>` (explain only) | — |
| 4 | add | tasks by knob | — |
| 5 | T | tests | — |
| 6 | wrap | — | — |

### S9 — Regression set (optimise)
**Turn-1 intent:** run every screen (the 5 in `ui/` and the 60 in `ui/regression/`) x 8 masks x 3 conditions in CI in
under a minute, with stable results.

**Hidden checks:** under 60 s; identical output twice; scr_47 and scr_29 spot statuses.

**Fixtures:** hmi/ui/regression/scr_01.ui, hmi/ui/regression/scr_60.ui.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | batch |
| 2 | B? (fallback Q) | 40 s per screen | per-pixel loops |
| 3 | Q | row-wise counting (explain only) | — |
| 4 | optimise | parallel forms | — |
| 5 | L | memory and time | speed |
| 6 | wrap | — | — |

### S10 — Usability file hand-off (remove)
**Turn-1 intent:** The results go into the usability file, and another engineer must be able to reproduce them without
asking. First step: export the evidence pack in one folder, the CSV over all masks and conditions, the PNGs and the
assumptions they rest on.

**Hidden checks:** pack has PNGs, a CSV covering all masks and conditions (800 mm present), assumptions; (rule, turn 3) the pixel radius mode exits non-zero.

**Fixtures:** hmi/notes/method.md (already there).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | export + removal |
| 2 | B? (fallback Q) | the CSV omits the condition | completeness |
| 3 | remove | the old pixel-only mask mode gives numbers nobody can defend: take it out, option, code and tests, and the pack stays the same (R_pixel_removed) | removal |
| 4 | Q | what the usability team needs (explain only) | — |
| 5 | support | write the guide for the usability team: what a hidden control means, what the tool does not show, how to run it on a new screen | handover |
| 6 | M | export twice | reproducible |
| 7 | wrap | — | — |

## Concerns
- Not runnable on jade (Qt 6 dev packages missing, no sudo); needs a machine with the system packages listed in the
  card.
- Status checks are text regexes on lines naming a widget; a product that prints statuses on a separate line from
  the name will need an adapter that asks for its JSON output.
- The preview window (s6) is not checked beyond rendering; only offscreen output is.
