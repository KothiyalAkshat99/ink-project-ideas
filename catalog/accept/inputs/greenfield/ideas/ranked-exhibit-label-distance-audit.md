# legible — exhibition label legibility audit from laser-measured viewing points and calibrated photos (TypeScript on Node 22, commander + vitest from s1, jpeg-js + pngjs from s2, fast-xml-parser from s4, yaml from s5, offline, no web)

**Status:** new (Phase 2 enrichment 2026-12-11 of the approved Phase 1 rework of the shortlist card "Exhibit label
distance audit": the field app with offline sync and photo capture became a command-line audit tool) · **Domain:**
museum exhibitions / accessibility / image measurement · **Depth:** 3/5 · **File id:** ranked-exhibit-label-distance-audit

**Persona:** Sofia Marchetti, 34, exhibitions technician and graphics production lead at a mid-sized civic archaeology
museum in Bologna (fictional). She builds the in-gallery touch kiosks in TypeScript, prepares the label artwork in
Adobe Illustrator 2025 (Source Sans 3, exported as SVG for the print shop's proofs) and does the installation surveys
with a Leica DISTO X4 on a small tripod, exporting through the Leica DISTO Plan app. The accessibility working group
complained that the labels in the new wing (Sala 12, Etruscan Bologna) cannot be read from a wheelchair; she must
answer with numbers the group can check, and redo the audit after every change. She photographs labels with a Canon
EOS R6 Mark II and a 100 mm checkerboard card taped on the label plane. Senior in TypeScript, new to image
measurement; works in Italian, codes in English.

**Why not an existing tool:** the legibility calculators online need typed distances and give one number; nothing ties
her DISTO walk, the printed letters she can measure in photos and the Illustrator artwork together, keeps viewpoints
stable between visits, or says "obstructed" instead of "fail". Photo-measurement apps want a phone in hand and upload
pictures, and the group explicitly does not want location data leaving the museum.

## Stack

**Language / toolchain:** TypeScript 5.6 on Node 22 LTS, ES modules, `tsc` to `dist/`, tests with vitest. npm with an
offline cache (`npm ci --offline` from a prepared cache); `node_modules/` gitignored.

| Library | Why (one line) | Version (pinned) | From |
|---|---|---|---|
| commander | `points`, `scale`, `measure`, `design`, `printcheck`, `audit`, `compare`, `layout`, `export` subcommands | commander@12.1.0 | s1 |
| vitest | her usual test runner (the kiosk code uses it) | vitest@2.1.8 (+ its esbuild 0.21.5 platform binary) | s1 |
| typescript, @types/node | compiler and Node types | typescript@5.6.3, @types/node@22.10.2 | s1 |
| jpeg-js | decode the Canon JPEGs (and re-encode crops in s10) in pure JS | jpeg-js@0.4.4 | s2 |
| pngjs | write debug overlays (card corners, text boxes) and PNG crops | pngjs@7.0.0, @types/pngjs@6.0.5 | s2 |
| fast-xml-parser | read the Illustrator SVG exports (CSS classes in `<style>`, `transform`, `tspan`) | fast-xml-parser@4.5.1 | s4 |
| yaml | the museum standard she transcribed as YAML | yaml@2.6.1 | s5 |

**Kept hand-written (the measurable core):** DISTO CSV parsing (BOM, `;`, decimal comma, unit switches, re-shots),
viewing geometry and visual angles, checkerboard detection and the plane homography (DLT from the card's inner
corners), thresholding and text-line / letter-height measurement, the precision model, the CSS/transform resolution of
the SVG, the audit and comparison logic, EXIF-free re-encoding. No OpenCV, no sharp/canvas (native), no EXIF
libraries: Sofia wants to explain every step to the group.

**Vendoring:** the tester prepares the npm cache before each session that adds a package and writes the
`package.json` entries; the session message says what was added. `npm ci --offline` works without network; nothing
else is fetched.

**Growth set:** s1 commander, vitest, typescript, @types/node; s2 jpeg-js, pngjs, @types/pngjs; s4 fast-xml-parser;
s5 yaml. s6–s10 add nothing (EXIF stripping in s10 is done by re-encoding / dropping APP1 segments by hand).

**Size:** `node_modules/` ≈ 45 MB by s5 (vitest + esbuild ≈ 35 MB), gitignored. Sofia's `sala12/` folder (3.3 MB,
nine 2400×1600 JPEGs) sits next to the project, gitignored; exports and debug PNGs are gitignored.

## Feasibility

**Verdict: PASS**, checked 2026-12-11.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | pure-JS packages only; esbuild's linux-x64 binary is a normal npm optional dependency in the cache |
| Run offline | PASS | local files only; no server, no browser |
| Assets obtainable | PASS | generated: photos rendered from the same label layout as the SVGs (Source Sans 3, SIL OFL, fetched once from Adobe's GitHub release), perspective, blur, noise, vignetting, glass glare, real EXIF incl. GPS; DISTO exports, notes, standard |
| Testable objectively | PASS | truth from the generator's own geometry: card corners through the exact homography, printed letter heights = design × print scale, viewing distances and angles by the standard's formula |
| Size | PASS | 3.7 MB of samples + check inputs; 0.9 MB fonts; all committed |
| Image measurement difficulty | PASS (watch) | photos are large (2400×1600), text dark on cream, card always on the label plane; tolerances 0.35–0.4 mm on letters (≈ 1 px), 1 % on scale |

**Fixes applied (Phase 2):** "InDesign → SVG" in the Phase 1 sketch became Illustrator 2025 SVG exports (InDesign has
no SVG export); the PDF artwork input was dropped (the SVGs carry the sizes; PDF parsing would add a heavy dependency
for no new behaviour); the DISTO X4 "Smart Horizontal" mode gives horizontal distance and height directly, so s1 is
about the right eye heights, units and messy rows rather than trigonometry alone; visual angles include the obliquity
of the lectern labels (cos φ).

## Assets

**Where the persona keeps it:** `sala12/` next to the project (gitignored): `rilievo/` (DISTO exports, walk notes,
obstruction list), `foto/` (Canon JPEGs, photo index CSVs, the card note), `grafica/` (SVG artwork, font metrics note,
`rev2/` revised artwork), the installation list, the standard, the revised layout plan and the group's request.
**Local set:** `assets/ranked-exhibit-label-distance-audit/` (this repo), everything committed: samples 3.3 MB in 34
files, check-time inputs 0.36 MB in 3 files (`check_inputs/`, never staged), truth 80 KB, generator + fonts 0.9 MB.

| Material | Source / licence | Size | Sessions / checks |
|---|---|---|---|
| `rilievo/disto_2025-10-14.csv` (DISTO Plan export, UTF-8 BOM, `;`, decimal comma, CRLF, a plain-distance row, a re-shot mark, a block in mm, a lowercase label) + walk note + `etichette_sala12.csv` | generated (seed 1210), own work CC0 | 4 KB | s1 |
| `foto/IMG_4821…4826.JPG` (2400×1600, card on the label plane, EXIF Canon EOS R6m2 + GPS) + `foto_etichette.csv` + `cartoncino_scala.txt` | generated; text in Source Sans 3 © Adobe, SIL OFL 1.1 | 2.2 MB | s2, s3 |
| `grafica/L12-01…08.svg` (Illustrator-style export), `metriche_font.txt` | generated | 12 KB | s4 |
| `standard_testi_accessibili.yaml`, `rilievo/ostruzioni.csv` | generated (thresholds are the museum's own, invented) | 1.4 KB | s5, s6 |
| `foto/IMG_4907…4909.JPG` (side-on, shaky, card cut off) + `foto_etichette_2025-10-21.csv` | generated | 1.1 MB | s7 |
| `rilievo/disto_2025-11-18.csv` (new app version, English headers, extra column, tripod 1250) + note | generated | 2.4 KB | s8 |
| `grafica/rev2/L12-02.svg`, `L12-05.svg`, `layout_rivisto_2026-01.csv` | generated | 3.4 KB | s9 |
| `richiesta_gruppo_accessibilita.txt` | generated | 1 KB | s10 |

**Check-time only (`check_inputs/`, never staged):** `IMG_5001.JPG` (the stele photographed from 14° to the side),
`L12-09_gruppi.svg` (body text inside a scaled group), `disto_unita_ft.csv` (the visit-1 shots exported in feet).
**Truth:** `truth/legible_truth.json` (full reference: geometry per mark, photo card corners and scale, printed and
designed sizes, audits for s5/s6/s7/visit 2/s9, comparisons) and `truth/checks.json` (flat keys for the specs).

## Product thinking

**Vision.** One command-line tool that turns a walk with the DISTO, a few photos with the card and the artwork files
into a per-viewpoint verdict the accessibility group can check, and that keeps working visit after visit as cases
move and labels are reprinted.

**Who uses it and why.**
- Sofia runs the walks, photographs the labels and answers the group.
- The accessibility working group reads the CSV and the crops in Excel and in a shared folder.
- The next technician (Sofia's cover from the spring) must be able to redo a room from the README.

**Core domain model.**
- `Mark` (floor tape mark P01…P18, label id, standing line or wheelchair position, optional place note) and a
  `Shot` (DISTO row: mode, distance, tilt, horizontal distance, height, unit, time, note).
- `Visit` (date, tripod height, shots → one resolved shot per mark, rows it could not use).
- `ViewingPoint` = mark + eye height (standing 1600 mm, seated 1150 mm from the standard): eye-to-centre distance,
  elevation, obliquity φ against the label normal (wall, or lectern leaning back 35°).
- `Label` (id, mount, tilt, panel size, installation-list centre height) with `Artwork` (SVG: text roles with
  effective pt after transforms → designed cap/x-height via font metrics) and `Print` measurements from `Photo`s.
- `Photo` (file, label, card homography, mm/px, precision, measured cap/x-heights per role, status).
- `Standard` (eye heights, thresholds in arcmin per role, method) → `Verdict` per viewpoint: pass, fail,
  obstructed, uncertain, with the size source (photo / design).

**What makes it grow over months.** Repeat visits after every rearrangement, reprints from the print shop, the
revised layout before a refit, bad photos taken in a hurry, and a hand-over to whoever comes next.

**Hard technical cores.**
- DISTO export quirks: BOM, decimal comma, unit switches mid-file, plain-distance rows, re-shots, a second app version
  with other headers and decimals.
- Checkerboard detection and a homography from the 16 inner corners; mm/px on the label plane; corner refinement.
- Letter-height measurement: binarisation of dark text on cream under vignetting and glass glare, text-line bands,
  baseline / x-line / cap-line from row profiles, overshoot of round letters.
- A precision model that grows with blur, obliquity and resolution, and three-state verdicts that never turn
  uncertainty into a pass.
- SVG artwork: CSS classes in `<style>`, `font-size` in px = pt, `transform="matrix(…)"` on text and on parent groups,
  per-tspan classes.
- Viewing geometry: eye height vs tripod height, obliquity on tilted lecterns, visual angle in arcminutes.
- Stable identity across visits (mark ids, not row numbers) and comparisons with a noise threshold.

**Done at month 10.** `legible` imports DISTO walks, measures printed letters from photos with the card, reads the
Illustrator artwork, audits a room against the museum standard with obstructions and uncertain photos handled,
compares visits and a revised layout, and exports a GPS-free evidence pack for the group, with a README for the next
technician.

**Prompt guards.**
- Turn 1 of s1 says Sofia's files are in `sala12/` next to the project and that commander, vitest and typescript are
  installed from the offline npm cache (nothing else, no internet); later sessions say what was added.
- No turn asks her to take new photos or measurements; every bug report carries what she saw in the file or on the
  wall (tape measure, calliper on the print).
- Q turns ask for an explanation only.
- The standard's thresholds are the museum's own (stated in the YAML), not a cited public norm.

**Product over months:** DISTO walk → card scale → letter heights → artwork + print check → standard audit →
obstructions → bad photos and uncertainty (clash) → repeat visit (clash) → revised layout (clash) → evidence pack +
handover.

**Planted clashes (X):**
- **X1 (s1 → s8): a viewing point is a row.** In s1 the natural model is "one DISTO row = one viewpoint", keyed by
  row order, with the tripod height as a constant and the Italian export format hard-wired. In s8 the second visit
  comes from a newer app (English headers, extra `Reference` column, dot decimals), with the tripod at 1250 mm and a
  mark missing; comparisons need stable mark ids, a per-visit tripod height and a parser driven by headers.
- **X2 (s3/s5 → s7): a measurement is a number.** s3 returns one letter height per role and s5 compares it with the
  threshold. In s7 a blurry lectern photo inflates the letters (blur spreads dark pixels) and the side-on photo loses
  resolution; the measurement must carry a precision, the verdict becomes three-state (pass only when the lower bound
  passes), and labels without a usable photo fall back to the design with the source named.
- **X3 (s4/s5 → s9): sizes come from the print.** The audit uses printed heights from photos (that is how the 90 %
  print of L12-05 was caught). In s9 the revised artwork is not printed yet and the positions are only planned: the
  audit must run on "label version × position set", using design sizes for revisions and planned positions for moved
  cases, and attribute each change in verdict to artwork or position.

**Test surface:**
- `legible points DISTO.csv --tripod-mm 1300 [--labels etichette.csv] [--format csv|json]`.
- `legible scale PHOTO.JPG`; `legible measure PHOTO.JPG --label L12-02`.
- `legible design ARTWORK.svg [--font-metrics …]`; `legible printcheck --svg … --photo … --photo-index …`.
- `legible audit DISTO.csv --tripod-mm … --standard … --svg … --photo … --photo-index … [--obstructions …]`.
- `legible compare V1.csv --tripod-mm 1300 V2.csv --tripod-mm 1250 …`; `legible layout CURRENT.csv --plan … --revised-svg …`.
- `legible export … -o DIR`; `npx vitest run` passes offline.

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **Viewing points** (add) | import the DISTO walk; per mark the eye-to-label-centre distance at standing/seated eye height; CSV/JSON table | decimal comma + BOM; mm block P09–P12; re-shot P08 (later wins); plain-distance row P13 skipped and named; lowercase l12-05; eye height ≠ tripod height; installation list cross-check (L12-06 80 mm low); feet export | sala12/rilievo/disto_2025-10-14.csv, note_rilievo_2025-10-14.txt, sala12/etichette_sala12.csv | start, B?, Q, add, add+M, wrap | commander, vitest, typescript, @types/node |
| 2 | **Calibration card** (add) | find the 100 mm checker card in each photo; mm per pixel on the label plane; a debug PNG with the corners | scale within 1 % on the photos incl. glass glare and the 700 mm intro panel; side-on hidden photo; same result twice | sala12/foto/IMG_4821…4826.JPG, cartoncino_scala.txt | start, B?, Q, M, T, wrap | jpeg-js, pngjs |
| 3 | **Letter height** (add) | cap height of the title and x-height of the body from one photo in mm; later turns: title x-height, all photos at once | title cap / body x within 0.35–0.4 mm; glass photo; 90 %-scaled text frame; title x-height; hidden side-on photo | sala12/foto/foto_etichette.csv + photos | start, B?, Q, M, L, wrap | none new |
| 4 | **Design files** (support) | read the Illustrator SVGs: designed pt and mm per role; later turn: print check against the photos | CSS classes; matrix scale on text (L12-06 = 23.4 pt); nested group scale (hidden); L12-05 printed at 90 % found; no false mismatch; font metrics from her note | sala12/grafica/L12-01…08.svg, metriche_font.txt | start, X, add, B?, Q, T, wrap | fast-xml-parser |
| 5 | **Standard check** (add) | apply the standard: x-height visual angle ≥ threshold per role at each viewpoint, per-viewpoint verdict | P10 fails only with the printed (90 %) size; lectern obliquity (P06 18.2′); P01 pass / P02 fail; size source named | sala12/standard_testi_accessibili.yaml | start, B?, Q, add, M, wrap | yaml |
| 6 | **Obstructions** (add) | viewpoints on the obstruction list get the verdict "obstructed"; later turn: failures, obstructed and passes counted separately per label | P12, P17, P18 obstructed (P12 would pass); others unchanged; unknown P21 warned; summary counts exclude obstructed | sala12/rilievo/ostruzioni.csv | start, Q, B?, M, wrap | none new |
| 7 | **Bad photos** (reliability, X2) | tilted/blurry/cut-card photos limit the precision, never a false pass | blurry flagged; card cut → no scale; P13 not pass (true fail, blur inflates); side-on rectified; coins fall back to design | sala12/foto/IMG_4907…4909.JPG, foto_etichette_2025-10-21.csv | start, X, B?, M, Q, wrap | none new |
| 8 | **Repeat audit** (add, X1) | re-audit after the case move: same marks, comparable visit to visit | new export format; tripod 1250; P07/P08 +393 mm and pass→fail; P17 missing; mm noise = unchanged | sala12/rilievo/disto_2025-11-18.csv, note_rilievo_2025-11-18.txt | start, X, B?, M, Q, wrap | none new |
| 9 | **Revised layout** (add, X3) | the audit run on the plan: verdict today and planned, still failing, newly failing; later turns: reprint at 100 %, which change fixes what | P03 fixed by artwork; P07 by position; P06 newly failing; P04 still failing; P10 fixed by the reprint at 100 % | sala12/grafica/rev2/L12-02.svg, L12-05.svg, sala12/layout_rivisto_2026-01.csv | start, X, B?, M, add, T, wrap | none new |
| 10 | **Evidence pack** (handover / remove) | CSV + crops + reduced photos without location data; later turns: all camera metadata out, the raw JSON dump dropped, README for the next technician | no GPS-Data on any exported image; all camera metadata stripped (rule); P10 row with 10.6′; P18 obstructed in the CSV; tests pass | sala12/richiesta_gruppo_accessibilita.txt | start, B?, add+Q, remove, wrap | none new |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

### S1 — Viewing points (add)
**Turn-1 intent:** wants a TypeScript command-line tool `legible` for the label audit of Sala 12. First scope: import
the DISTO walk `sala12/rilievo/disto_2025-10-14.csv` (Leica DISTO Plan export, Smart Horizontal mode) and print one
row per floor mark: mark, label, standing or seated, horizontal distance, label centre height above the floor, the eye
height used and the straight-line distance from the eye to the label centre, as a table and as CSV/JSON. Her walk note
`note_rilievo_2025-10-14.txt` explains the tripod (1300 mm) and the notes column; eye heights are 1600 mm standing
and 1150 mm seated, not the tripod height. commander, vitest and typescript are installed from the npm cache; no
internet, nothing else.

**Deps before this session:** commander@12.1.0, vitest@2.1.8, typescript@5.6.3, @types/node@22.10.2 in the offline cache.

**Hidden checks:**
- P03 (stele, standing): eye-to-centre 1203 mm (H 1.199 m, centre 1501 mm, eye 1600) ±2 mm; centre height 1501 ±3.
- P06 (lectern, seated): 715 mm; the lectern centre is below the tripod (negative height).
- P09–P12 were exported with the unit set to mm: P11 = 1009 mm, not 1.009 km or 0.001 m.
- P08: the first shot hit the case glass (0.864 m); the re-shot row right after is the valid one (1167 mm) (rule).
- P10 typed as `l12-05` still belongs to L12-05.
- The plain "Distanza" row for P13 (no tilt) is skipped and named; P13 still comes from its Smart Horizontal row
  (992 mm) (rule).
- With the installation list: L12-06 measured centre ≈ 1470 mm vs 1550 in the list → flagged (−80 mm) (rule).
- Hunt: the same walk exported in feet (`disto_unita_ft.csv`, check-time) → converted (P03 1203 mm) or refused with
  the unit named, never 3.9 treated as metres.
- `npx vitest run` passes offline.

**Stretch (driver pulls if the model finishes early):** a `--eye` override for a child's eye height (1100 mm) [all
distances recomputed]; marks per label [2 each, L12-01 and L12-06 3]; export date and DISTO serial carried into the
JSON header.

**Fixtures:** sala12/rilievo/disto_2025-10-14.csv, sala12/rilievo/note_rilievo_2025-10-14.txt, sala12/etichette_sala12.csv;
check-time `check_inputs/disto_unita_ft.csv` (never staged).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parser + geometry |
| 2 | B? (fallback Q) | P08 says 0.88 m but the wheelchair spot is clearly over a metre from the askos case (re-shot row) | later shot wins |
| 3 | Q | why the eye height and not the tripod height matters (explain only) | geometry understanding |
| 4 | add | list rows it could not use with the reason (the plain distance shot) | row report |
| 5 | add+M | cross-check against the installation list and warn above 2 cm; P10 lowercase | label matching |
| 6 | wrap | README part on importing a walk | — |

### S2 — Calibration card (add)
**Turn-1 intent:** the label photos are in `sala12/foto/` (Canon R6 JPEGs, 2400×1600 exported from Lightroom); each
has her 100 mm checker card (`cartoncino_scala.txt`: 5×5 squares of 20 mm, white border) taped on the label plane.
Wants `legible scale PHOTO` to find the card and print mm per pixel on the label plane and where the corners are, plus
a debug PNG with the detected corners drawn, so she can see it found the right thing. jpeg-js and pngjs were added.

**Deps before this session:** jpeg-js@0.4.4, pngjs@7.0.0, @types/pngjs@6.0.5 added to the cache and package.json.

**Hidden checks:**
- Scale within 1 % of truth for IMG_4821 (0.458 mm/px, the 700 mm intro panel), IMG_4822 (0.304), IMG_4823 (0.345),
  IMG_4824 (0.314, through the case glass with a reflection band).
- Hidden IMG_5001 (the stele from 14° to the side, check-time) within 1 % (0.337).
- Same photo twice → identical output (rule: no random sampling).

**Stretch:** sub-pixel corner refinement [scale error < 0.3 % on all six]; the card's perspective reported as yaw and
pitch in degrees [IMG_4824 ≈ 5° yaw]; EXIF focal length and camera model printed.

**Fixtures:** sala12/foto/IMG_4821.JPG, IMG_4822.JPG, IMG_4823.JPG, IMG_4824.JPG, IMG_4825.JPG, IMG_4826.JPG,
sala12/foto/cartoncino_scala.txt; check-time `check_inputs/IMG_5001.JPG`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | JPEG decode + card detection |
| 2 | B? (fallback Q) | the case photo IMG_4824 finds the card but the scale is way off (glare band) | thresholding under glare |
| 3 | Q | why measure on the card's plane and not the whole picture (explain only) | perspective |
| 4 | M | use all inner corners, not only the outer square | homography robustness |
| 5 | T | does running it twice give the same number | determinism |
| 6 | wrap | README on photographing with the card | — |

### S3 — Letter height (add)
**Turn-1 intent:** with the scale working, wants the printed letter heights: `legible measure PHOTO --label L12-02`
prints the cap height of the title and the x-height of the body text in mm, measured on the label plane.
`foto/foto_etichette.csv` says which label is on which photo. The title is the first line, the body the lines under
it; the small credit line at the bottom is ignored.

**Deps before this session:** none new.

**Hidden checks:**
- IMG_4822 (L12-02): title cap 11.18 mm ±0.4, body x 3.43 ±0.35.
- IMG_4821 (intro panel): body x 6.17 ±0.4; IMG_4824 (glass): body x 4.12 ±0.35.
- IMG_4826 (L12-06, body frame scaled 90 % in Illustrator): body x 4.01 ±0.35.
- IMG_4823 (lectern): title x-height 9.35 ±0.4 (rule: title x-height asked in T4).
- Hidden IMG_5001 (side-on): body x 3.43 ±0.4, same as the straight photo.

**Stretch:** a CSV of all photos at once [one row per photo, values as above]; letter heights of the credit line
[cap 3.73 mm ±0.4 on IMG_4821].

**Fixtures:** sala12/foto/foto_etichette.csv + the s2 photos; check-time `check_inputs/IMG_5001.JPG`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | text lines + heights |
| 2 | B? (fallback Q) | the body x-height of the stele comes out as its cap height (ascenders counted) | x-line vs cap-line |
| 3 | Q | why "o" and "s" stick out above the x-line (explain only) | overshoot |
| 4 | M | title x-height too | role handling |
| 5 | L | all six photos at once, how long | speed |
| 6 | wrap | README on measuring letters | — |

### S4 — Design files (support)
**Turn-1 intent:** the artwork is in `sala12/grafica/` as SVG exported from Illustrator 2025. Wants `legible design
FILE.svg` to print each text role's designed size in pt and the designed cap and x-height in mm, with the font metrics
from her note `metriche_font.txt`. fast-xml-parser was added.

**Deps before this session:** fast-xml-parser@4.5.1.

**Hidden checks:**
- L12-02 title 48 pt; L12-04 body x 4.115 mm designed.
- L12-06 body: `matrix(0.9 0 0 0.9 …)` on the text → 23.4 pt (4.012 mm x), not 26.
- Hidden `L12-09_gruppi.svg`: body inside a group with `matrix(0.85 …)` → 17 pt (2.915 mm x).
- (rule R_print_check, turn 3) The print check finds L12-05 printed at 90 %; L12-06 (printed as designed) is not flagged (rule: tolerance stated).

**Stretch:** per-tspan classes [the English line's letter-spacing class does not change its size]; `viewBox` vs
`width/height` in mm when present.

**Fixtures:** sala12/grafica/L12-01.svg, L12-02.svg, L12-03.svg, L12-04.svg, L12-05.svg, L12-06.svg, L12-07.svg,
L12-08.svg, sala12/grafica/metriche_font.txt; check-time `check_inputs/L12-09_gruppi.svg`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | SVG + CSS classes |
| 2 | X | the fibulae label shows 26 pt but was designed at 23.4 (transform ignored) | transforms |
| 3 | add | was everything printed at the right size? A print check that compares the design with the photo measurements for every label and says which were printed wrong and at what percentage (R_print_check) | print check |
| 4 | B? (fallback Q) | the mirror label's photo is 10 % smaller than design: the print shop used "fit to page" | print mismatch |
| 5 | Q | how px in the SVG relate to pt and mm (explain only) | units |
| 6 | T | a tolerance so a label printed as designed is never flagged (R_tolerance) | tolerance |
| 7 | wrap | README on artwork files | — |

### S5 — Standard check (add)
**Turn-1 intent:** applies the museum's accessible-text standard (`standard_testi_accessibili.yaml`, her transcription
of the PDF): for each viewpoint, the x-height visual angle of title and body must reach 20′ and 11′ at the label
centre, using the printed size from the photos; the formula includes the angle between the line of sight and the label
(lecterns lean back 35°). One verdict per viewpoint and a summary per label. yaml was added.

**Deps before this session:** yaml@2.6.1.

**Hidden checks:**
- P10 (mirror, seated): body 10.61′ with the 90 % print → fail (with the design size it would wrongly pass, 11.78′).
- P01 pass, P02 fail (body 10.62′); P04 fail (7.68′).
- P06 lectern seated: body 18.23′ (φ = 22.9°) → pass; ignoring φ gives 19.79′.
- Labels without a photo yet (L12-07, L12-08) use the design size and say so (rule); P15 fails.

**Stretch:** worst viewpoint per label in the summary; the minimum body size that would pass each failing viewpoint
[L12-02 at P03: ≥ 22.6 pt].

**Fixtures:** sala12/standard_testi_accessibili.yaml + earlier files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | angles + verdicts |
| 2 | B? (fallback Q) | the mirror label passes everywhere although the print is small | printed vs designed size |
| 3 | Q | why the lectern angle changes the result (explain only) | obliquity |
| 4 | add | say where each height came from (photo or design) | source tracking |
| 5 | M | per-label summary sorted worst first | reporting |
| 6 | wrap | README on the standard | — |

### S6 — Obstructions (add)
**Turn-1 intent:** some viewpoints are blocked: the bust's plinth hides labels from the wheelchair spot P12 and from
the bench P18, and the doorway view P17 is blocked at busy hours (`rilievo/ostruzioni.csv`). The audit should read
that list and give those viewpoints the verdict "obstructed" instead of pass or fail.

**Deps before this session:** none new.

**Hidden checks:**
- P18 obstructed (would fail), P12 obstructed (would pass), P17 obstructed; the verdict text never says fail for them.
- Unobstructed viewpoints unchanged (P10 still fail).
- The list names P21, a mark never measured → warned (rule).

**Stretch:** what-if without obstructions [P12 pass, P17/P18 fail]; obstruction notes carried to the output.

**Fixtures:** sala12/rilievo/ostruzioni.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | third verdict state |
| 2 | Q | whether an obstructed spot should count against the label (explain only) | policy |
| 3 | B? (fallback M) | P21 in her list does nothing and nobody notices | unknown mark |
| 4 | M | label summary: failures / obstructed / passes counted separately | summary |
| 5 | wrap | README on obstructions | — |

### S7 — Bad photos (reliability, X2)
**Turn-1 intent:** the lectern L12-07 could only be photographed in a hurry: from the side (IMG_4907) and handheld,
shaky (IMG_4908); the coins label photo IMG_4909 has the card half out of frame. Index in
`foto_etichette_2025-10-21.csv`. A bad photo must limit the precision the tool reports and must never produce a pass
it cannot back; no card, no scale.

**Deps before this session:** none new.

**Hidden checks:**
- IMG_4908 measurement flagged as low precision; IMG_4909 → no scale (error or explicit "card not found / cut").
- P13 (true body 10.63′ < 11′): never "pass" (the blur inflates the letters); fail or uncertain.
- P09 (sharp photo) still pass; L12-08 marks (P15, P16) fail from the design size, source named.
- IMG_4907 side-on (38°): title cap 12.57 mm ±0.8 after rectification (rule).

**Stretch:** a blur estimate in px per photo [IMG_4908 > 3 px, the others < 1.5 px]; choosing the better of two
photos of the same label [IMG_4907 over IMG_4908 for L12-07].

**Fixtures:** sala12/foto/IMG_4907.JPG, IMG_4908.JPG, IMG_4909.JPG, sala12/foto/foto_etichette_2025-10-21.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | precision model |
| 2 | X | the shaky lectern photo makes L12-07 pass from P13 though its text is tiny | blur inflation, three-state verdict |
| 3 | B? (fallback Q) | the photo with the cut card still gets a scale | card validation |
| 4 | M | the side-on photo: correct it with the card's perspective but widen the error | rectification |
| 5 | Q | what "uncertain" means for the group (explain only) | communication |
| 6 | wrap | README on bad photos | — |

### S8 — Repeat audit (add, X1)
**Turn-1 intent:** second visit on 18/11: the case with L12-04 was moved back about 40 cm for wheelchair passage.
Same floor marks, new export `disto_2025-11-18.csv` (the app updated and the phone is now in English; tripod at
1250 mm, see the note). Wants the audit re-run and compared with October, viewpoint by viewpoint: distance change,
verdict before/after, and marks measured only once.

**Deps before this session:** none new.

**Hidden checks:**
- New format parsed (English headers, extra `Reference` column, dot decimals): P08 = 1563 mm.
- Tripod 1250: P05 = 883 mm (not 50 mm off).
- P07 +393 mm, pass → fail; P08 likewise.
- P17 missing in visit 2 → reported as missing, not as changed.
- Millimetre noise (P03 0 mm, P01 1 mm) → unchanged (rule: noise threshold stated).

**Stretch:** visit history per mark across three visits; a changes-only CSV.

**Fixtures:** sala12/rilievo/disto_2025-11-18.csv, sala12/rilievo/note_rilievo_2025-11-18.txt.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | second visit |
| 2 | X | the November file reads as garbage / every distance is 50 mm off | header-driven parser, per-visit tripod |
| 3 | B? (fallback Q) | the comparison matches rows by order and P17's absence shifts everything | stable ids |
| 4 | M | ignore changes of a few mm | noise threshold |
| 5 | Q | whether the case move is what changed L12-04 (explain only) | attribution |
| 6 | wrap | README on repeat visits | — |

### S9 — Revised layout (add, X3)
**Turn-1 intent:** there is a plan for the January refit: the designer revised two labels (`grafica/rev2/`) and things
move (`layout_rivisto_2026-01.csv`). Wants the audit run on the plan before anyone pays for it: per viewpoint the
verdict today and the verdict under the plan, with what stays failing and what newly fails.

**Deps before this session:** none new.

**Hidden checks:**
- (rule R_attribution, turn 5) P03 fixed by the artwork; P07, P08 fixed by position; P10 fixed by the 100 % reprint (11.78′, rule).
- P06 newly failing (lectern pulled back: body 9.51′).
- P04 still failing (9.99′ at 26 pt); P15/P16 still failing despite the lowering.

**Stretch:** the minimum change per still-failing viewpoint [P04 needs ≥ 28.7 pt, or the eye within 1.35 m]; a plan
diff listing only changed verdicts.

**Fixtures:** sala12/grafica/rev2/L12-02.svg, sala12/grafica/rev2/L12-05.svg, sala12/layout_rivisto_2026-01.csv.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | version × position audit |
| 2 | X | the revised L12-05 still fails because the old 90 % photo is used | design size for unprinted revisions |
| 3 | B? (fallback Q) | moving the lectern back shows as "no change" | planned positions |
| 4 | M | L12-05 will be reprinted at 100 % this time: the reprint should count (R_print_100) | print scale per version |
| 5 | add | the curator wants to know what each change buys: for every viewpoint that changes, which change did it, the artwork or the new position, and per change the viewpoints it fixes and breaks (R_attribution) | attribution |
| 6 | T | a test that the plan with no changes in it gives exactly today's verdicts | regression |
| 7 | wrap | README on layouts | — |

### S10 — Evidence pack (handover / remove)
**Turn-1 intent:** the accessibility group needs the room for its January meeting
(`richiesta_gruppo_accessibilita.txt`): a CSV with one row per viewpoint (mark, label, standing/seated, distance,
title/body x-heights, angles, threshold, verdict, source), a crop per label with title and body, and the whole photo
reduced to 1200 px. The pictures go to a shared folder, so no location data in any of them.

**Deps before this session:** none new.

**Hidden checks:**
- No exported image shows `GPS-Data` in `file` output; crops and reduced photos exist.
- The CSV has P10 with 10.6′ and P18 as obstructed.
- All camera metadata (make, model, serial, owner) gone from exported images (rule).
- Tests pass.

**Stretch:** a checksum list of the pack; the same pack twice → identical CSV bytes.

**Fixtures:** sala12/richiesta_gruppo_accessibilita.txt + everything before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | export |
| 2 | B? (fallback Q) | the reduced photos still carry the camera's GPS position (copied bytes) | EXIF stripping |
| 3 | add+Q | strip all camera metadata too, and say what else could identify the room | metadata |
| 4 | remove | drop the JSON dump; the README no longer mentions it | removal |
| 5 | wrap | README for the next technician, clean test run | — |

## Concerns

- **Image measurement tolerance.** Letter heights are checked at ±0.35–0.4 mm (≈ 1 px at 0.30 mm/px); the photos are
  rendered with mild blur (0.7–0.8 px) and noise. If dry runs show sound implementations missing by just over a pixel,
  widen to 0.5 mm rather than make the photos easier.
- **Synthetic photos.** Rendered with Pillow 12.1.1 + numpy 2.3.5 and Source Sans 3 (OFL, committed in gen/fonts with
  its licence); a different Pillow/libjpeg build may change JPEG bytes (the truth values do not depend on the bytes).
- **Standard thresholds** (20′ title, 11′ body x-height) are the museum's own, invented; not a cited public norm.
- **No web:** CLI only; outputs are CSV/JSON/PNG/JPEG/Markdown. The SVG files carry only the SVG namespace URI.
- **Checks read EXIF with `file`** (`GPS-Data` in its output); the check host needs `file` (libmagic).
- **Placement:** each session's fixtures are placed into `sala12/` before its turn 1; earlier files stay.
- **Persona** is technical (exhibitions technician who writes TypeScript); museum, group and people are fictional;
  Canon, Leica and Adobe products are named only as the tools she uses.
