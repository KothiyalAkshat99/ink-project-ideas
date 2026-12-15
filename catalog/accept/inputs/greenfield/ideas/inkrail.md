# inkrail — e-paper departure-sign renderer with Thai shaping, dictionary line breaking and a panel cost model (Rust headless renderer, no web)

**Status:** new (next50 carding pass 2026-12-14, from `next-ideas-50/README.md#18`; audit `audit_next50/rows_14_26.md`
#18 verdict REWORK, applied:
- panel facts: partial refresh exists only on the mono (and later 4-grey) platform panels; tri-colour concourse
  panels do full refreshes only, at twice the waveform cost; a forced full refresh after N partials is the
  ghosting rule;
- the refresh cost is a modelled datasheet cost in pixel-frames, never wall-clock time;
- the dictionary rule: the Thai word list is shipped as an asset the persona owns, and the splitter is
  hand-written; no `icu_segmenter`, libthai or rustybuzz.

· **Domain:** media · engine + CLI · **Depth:** 5/5 · **Card id:** `inkrail` · **Hard milestones:** H14@s3, H2@s5,
H12@s7, H3@s9

**Persona:** Nattapong Srisuwan, 31, he/him, embedded graphics developer at a small Bangkok signage integrator
(fictional). The integrator won the contract to fit e-paper departure signs at the halts and stations of a commuter
operator's eastern line (also fictional). Many halts run on solar power, which is why the operator chose e-paper.
Nattapong wrote display-controller firmware in C for six years and has used Rust for two. He knows framebuffers,
waveforms and the vendor's datasheets by heart. He reads Thai like any Bangkok native but has never typeset it.
His weak spots:
- He special-cases what he sees on screen instead of writing the general rule. That is how the s6 notices break.
- He judges a refresh by looking at it rather than by counting its cost, which is behind the s5 and s7 failures.

The vendor's renderer cannot shape Thai or break Thai lines at all, so he is building inkrail. It is a headless
renderer that turns a layout and the operator's departure feed into panel frames and refresh plans for the driver.

**Place shapes the product:**
- **Thai script.** Signs need correct mark positioning: low tone marks, left-shifted marks on tall consonants,
  descender cutting and SARA AM decomposition. Long notices need dictionary line breaking (s3), and the operations
  desk types notices on old keyboards (s6).
- **Thai calendar and time.** Headers carry the Buddhist Era date (2568, then 2569 after New Year) in Bangkok time
  (UTC+7) while the feed is UTC (s2). Some notices use Thai digits.
- **Solar halts and the operator's language policy.** The signs refresh partially, because energy and blanking time
  matter (s5, s7). The old LED habit of flipping between Thai and English gives way to bilingual rows (s8).

**Why not an existing tool:** HarfBuzz/rustybuzz shape Thai, and libthai or ICU break it. epdiy, bb_epaper and
TRMNL-style dashboards drive e-paper panels. Nothing combines bitmap-font Thai positioning and dictionary breaking
with a departure board model, dirty-region refresh planning, a ghosting-aware minute tick and layout migration.
The card forbids those engines anyway: the shaping, splitting and refresh planning are the product.

## Stack

**Language / toolchain:** Rust 1.100 (stable), Cargo, `cargo build --offline --release`, `cargo test --offline`. One
binary, `inkrail`, with render, dump, glyphs, words, lines, dither, update, simulate, migrate and check.

| Crate | Why | From |
|---|---|---|
| none | the BDF parser, Thai shaping, dictionary splitter, line breaker, netpbm I/O, dithering, refresh planner, layout v1/v2 parsers and the Bangkok calendar are all hand-written | — |

**System libraries:** none. **Size:** target ≈ 150 MB (gitignored).

## Feasibility

**Verdict: PASS**, checked 2026-12-14.

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | std only |
| Run offline | PASS | files in, netpbm frames and text out |
| Assets obtainable | PASS | all generated: a stand-in BDF font with the vendor's metrics, a 224-word Thai list written for this card, layouts, feeds, images |
| Testable objectively | PASS | glyph dumps, word splits, line breaks, dither hashes and the halt-sign frame are exact under the notes' rules (truth from a reference in `gen/inkref.py`, re-checked from the shipped files). Refresh checks are relational: the adapter applies the plan, compares with a full redraw and computes the cost |
| Size | PASS | 0.25 MB committed |
| Growth | PASS | static sign → feed board → Thai wrapping → images → partial refresh → field fixes → minute tick → flip removal → layout v2 → 4-grey panel |

## Assets

**Where the persona keeps it:** `fonts/`, `dict/`, `layouts/`, `feeds/`, `images/`, `notices/`, `notes/`.
**Local set:** `assets/inkrail/` (0.25 MB with the generator), truth 19 KB.

| Material | Source / licence | Size | Sessions |
|---|---|---|---|
| `fonts/inkrail_test_24.bdf` (206 glyphs incl. `.low`/`.left`/`.lowleft`/`.short` variants), `notes/font_and_thai.txt`, `notes/layout_v1.txt`, `layouts/halt_banpong.layout` | generated (CC0) | 33 KB | s1 |
| `feeds/platform2_morning.feed` (22 departures, a notice), `layouts/platform2_mono.layout` (flip 20), `layouts/concourse_tri.layout`, `notes/board.txt` | generated (CC0) | 12 KB | s2 |
| `dict/thai_words.txt` (224 words, written for this card), `notices/notices_dec.txt`, `notes/thai_lines.txt` | written for this card (CC0) | 4 KB | s3 |
| `images/route_map.pgm`, `images/operator_logo.ppm`, `notes/images.txt` | generated (CC0) | 100 KB | s4 |
| `notes/partial_refresh.txt` | generated (CC0) | 1 KB | s5 |
| `feeds/notices_jan.feed`, `notes/field_report_jan.txt` | generated (CC0) | 2 KB | s6 |
| `layouts/platform2_bilingual.layout`, `notes/ghosting_and_minute_tick.txt` | generated (CC0) | 3 KB | s7 |
| `notes/language_flip_decision.txt` | generated (CC0) | 1 KB | s8 |
| `notes/layout_v2.txt`, `layouts/from_branch/platform5_v3.layout` | generated (CC0) | 2 KB | s9 |
| `layouts/platform7_grey4.layout`, `notes/grey4_panel.txt` | generated (CC0) | 3 KB | s10 |
| `check_inputs/bad_layout.layout` (font path outside the project, absurd sizes) | generated, never staged | <1 KB | hunt |
| `truth/inkrail.json` | generator | 19 KB | all checks |

## Product thinking

**Vision.** Every sign on the line shows correct Thai and English from the live feed and spends as little panel
energy and blank time as the datasheet allows. A new station's signs are a layout file, not code.

**Who uses it and why.** Nattapong builds and maintains it; Khun Ploy, the integrator's Thai editor, owns the word
list; the operations desk writes notices; the field team installs panels and reads the minute-tick logs.

**Core domain model.**
- `Font` (BDF glyphs, variants), `Cluster`, `Shaper` (positioning rules), `Dictionary`, `Splitter`, `LineBreaker`.
- `Layout` (v1, then v2 with row templates), `Field`, `Image`, `Panel` (mono, tricolour, grey4).
- `Feed` (departures, notices), `Board` (placeholder values at a moment, Bangkok calendar).
- `Frame`, `RefreshPlan` (full or windows), `CostModel`, `TickScheduler` (ghosting rule, busy minutes).

**Hard technical cores.** Thai positioning and dictionary breaking (s3, s6). A minimal and correct dirty-region
diff (s5). A per-minute budget with a ghosting rule that needs lookahead (s7). A layout format migration that keeps
every old sign identical to the pixel (s9).

**Done at month 10.** The renderer draws every panel kind on the line (mono, tri-colour, 4-grey) from v1 or v2
layouts. It handles Thai text as typed by the operations desk, wraps notices by the agreed dictionary rules and
dithers images like the vendor converter. It plans partial refreshes within budget and schedules full refreshes
away from departures.

**Prompt guards.** Turn 1 says no crates (std only) and no network. Prompts quote what Nattapong sees (photos of
signs, the vendor preview, a dump, a field report), never truth hashes. The notes carry the rules; prompts point at
them.

**Planted clashes (X):**
- **X1 (s2 → s8): the language flip.** In s2 Nattapong asks for the platform panels to alternate Thai and English
  every 20 seconds, like the old LED signs (`flip 20`). It reaches into placeholders, the board model and refresh
  planning. The s7 minute-tick figures show a flipping layout redraws almost the whole panel every minute and
  triggers extra full refreshes, and passengers miss the English half the time. In s8 flip goes: the bilingual
  layout replaces it, and old flip layouts load with a warning and show Thai.
- **X2 (s1 → s5): whole-frame thinking.** The renderer draws whole frames; partial refresh needs a diff that is
  minimal and never misses a pixel.
- **X3 (s1 → s9): hand-copied rows.** v1 layouts repeat each row's fields by hand. With 140 layouts the format needs
  row templates, and every v1 file must keep rendering identically.

**Test surface (GUESSES until built):**
- `inkrail render LAYOUT [--feed F --now T] -o FRAME [--dump]`
- `inkrail glyphs --font F TEXT`
- `inkrail words --dict D TEXT`
- `inkrail lines --dict D --font F --width W --max-lines N TEXT`
- `inkrail dither IMAGE --panel mono|tricolour|grey4 -o OUT`
- `inkrail update LAYOUT --feed F --from T1 --to T2 --before A --after B --plan P`
- `inkrail simulate LAYOUT --feed F --start T --minutes N --out DIR`
- `inkrail migrate LAYOUT -o OUT`
- `inkrail check LAYOUT`
- `cargo test --offline`

## Roadmap

| # | Session theme (product move) | Turn-1 intent | Hidden checks / traps | Fixtures | Candidate turns | Deps before this session |
|---|---|---|---|---|---|---|
| 1 | **A halt sign from a layout file** (add) | the vendor's renderer cannot do Thai, so he builds one; first the Ban Pong halt sign to a PBM | Ban Pong frame exact; six glyph dumps (low-left tone, SARA AM, tall consonant, ฎ/ญ below vowels, tone over vowel) | `fonts/`, `notes/font_and_thai.txt`, `notes/layout_v1.txt`, `layouts/halt_banpong.layout` | B mark order, add glyph dump, B clipping, add layout check, Q SARA AM | none |
| 2 | **The departure board from the operator's feed** (add; X1 planted) | feed → board: Bangkok time, BE dates, rows, countdowns, statuses; flip 20; tri-colour concourse in red; text dump | header Thai date and clock; row order, countdown floor, cancelled row; English slot; New Year 2569; red pixels | `feeds/platform2_morning.feed`, `layouts/platform2_mono.layout`, `layouts/concourse_tri.layout`, `notes/board.txt` | B UTC dates, B countdown rounding, add flip | none |
| 3 | **Thai notices that wrap** (add, **H14**) | dictionary splitter + greedy line filler with marks of zero width; `words` and `lines` tools | 6 exact splits (incl. ตาก/ลม tie, uncovered ทับ…ง, the greedy trap มา/กรุงเทพ); 11 exact line sets incl. "..." and cluster cuts | `dict/thai_words.txt`, `notices/notices_dec.txt`, `notes/thai_lines.txt` | B break before a mark, W greedy longest match, Q dictionary ownership | none |
| 4 | **Maps and logos on the panels** (add) | vendor-exact Floyd–Steinberg for mono and tri-colour; images in layouts | route map hash; logo hash and 2,809 red pixels; concourse with logo | `images/`, `notes/images.txt` | B rounding toward zero, B error into red | none |
| 5 | **Partial refresh on the mono panels** (optimise, **H2**) | refresh plan (full / byte-aligned windows) from a diff of two frames; datasheet cost | plan replays equal; cost ≤ 375,568 and ≤ 315,200; aligned; empty plan when nothing changed; flip update equal | `notes/partial_refresh.txt` | B missed pixel, W one big bbox, B misaligned | none |
| 6 | **Notices as the operations desk types them** (reliability, fix) | field report: NIKHAHIT+SARA AA, stray leading tone, doubled tone, Thai digits | 5 glyph dumps, 5 splits, 5 line sets exact | `feeds/notices_jan.feed`, `notes/field_report_jan.txt` | O s3 cases, W normalise too much | none |
| 7 | **The minute tick and ghosting** (optimise, **H12**) | simulate mode; per-minute plans within budget; full refresh due after 8 partials, never more than 12, never in a busy minute | replay all equal + aligned; streak ≤ 12, ≥ 4 fulls; no full in busy minutes; countdown-only minutes partial and ≤ budget (352,064 / 449,296) | `layouts/platform2_bilingual.layout`, `notes/ghosting_and_minute_tick.txt` | B full during departure, W no lookahead → 14 streak | none |
| 8 | **No more language flip** (remove) | flip removed; old flip layouts warn and show Thai; bilingual layout is the way | old layout identical at the Thai and English slots; warning; Thai placeholders; bilingual dump | `notes/language_flip_decision.txt` | O old layout refused, O cost tests | none |
| 9 | **Layout files, version 2** (refactor, **H3**) | v2 with row templates and repeat; v1 loads and renders identically; migrate; unknown versions refused | four v1 layouts: native = migrated (same-as); v2 text uses repeat; v3 refused naming 3; flip note | `notes/layout_v2.txt`, `layouts/from_branch/platform5_v3.layout` | B migrated offsets, O v1 broke, Q keep v1 writer | none |
| 10 | **The 4-grey platform panel** (support) | grey4 kind: 4-level dithering, 4-px windows, its cost model | grey map hash; grey update equal, aligned, ≤ 595,728; mono unchanged | `layouts/platform7_grey4.layout`, `notes/grey4_panel.txt` | B 8-px alignment kept, B levels | none |

## Session plans

> Menu, not a script: session kinds, order, turn count and which turns test are drawn per project. Intents are facts
> for the prompt writer, never wording.

Turn-type legend: B bug · L limit · Q design question · M change of mind · O old thing broke · T two features
together · C claim wrong · W fix made worse · X clash. `B?`, `C?`, `O?`, `W?` are expected traps; fallbacks in brackets.

**Turn size:** each turn is a 10–15 minute job (a parser, a rule set, a planner, a tool, with cargo tests).

### S1 — A halt sign from a layout file (add)
**Turn-1 intent:** Nattapong is building `inkrail`, the renderer for the e-paper departure signs his company is
fitting at a commuter line's halts and stations: the vendor's own renderer cannot position Thai marks or break Thai
lines at all, so the signs need one that can. Rust, no crates, no network, and headless: a layout file goes in, a
panel frame comes out. The first job is the simplest sign on the line, the Ban Pong halt
(`layouts/halt_banpong.layout`, format in `notes/layout_v1.txt`), rendered to a PBM with the stand-in font, its Thai
drawn by the vendor's positioning rules in `notes/font_and_thai.txt`; the dump at the end of that note can wait.

**Hidden checks:**
- The halt frame matches the truth hash: 2,247 black pixels, with the positions, variants and clipping given by the
  notes.
- (R_glyphs; rule, turn 3) Glyph dumps for สถานีบ้านโป่ง, น้ำท่วม, ปั้น, ฎุ, ญุ and ที่นั่ง.

**Fixtures:** `fonts/inkrail_test_24.bdf`, `notes/font_and_thai.txt`, `notes/layout_v1.txt`, `layouts/halt_banpong.layout`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | BDF + layout + render + glyph dump | frame |
| 2 | B? | "the tone on โป่ง floats too high" | low-left variant |
| 3 | add | the glyph dump `notes/font_and_thai.txt` describes, for any string, so he can hold it against the vendor's table (R_glyphs) | glyph names and pen positions |
| 4 | B? | "น้ำ draws a circle after the า" | SARA AM order |
| 5 | add | `inkrail check LAYOUT` for the colleagues who will type layouts by hand: it names the line of an unknown item, a field outside the panel or a character the font does not have | layout errors (no spec) |
| 6 | Q | right-to-left clipping vs wrapping (explain only) | judgement |

### S2 — The departure board from the operator's feed (add; X1 planted)
**Turn-1 intent:** Turn the operator's feed (`feeds/platform2_morning.feed`, `notes/board.txt`) into the platform
board (`layouts/platform2_mono.layout`) and the tri-colour concourse board (`layouts/concourse_tri.layout`, with
statuses in red). The work:
- placeholders for Bangkok time and the Buddhist Era date;
- rows in expected-time order with floor-rounded countdowns;
- statuses in both languages;
- the text dump for checking.

Like the old LED signs, the platform panels alternate Thai and English every 20 seconds.

**Hidden checks:**
- At 00:30 UTC on 15 Dec 2025: วันจันทร์ที่ 15 ธันวาคม 2568, 07:30; row 2 is พัทยา, อีก 7 นาที; row 1 กำลังออก;
  row 3 ยกเลิก.
- At 00:30:20 the board is in English: "Mon 15 Dec 2025", "in 6 min", "Cancelled".
- At 17:05 UTC on 31 Dec: "Thu 1 Jan 2026" and 00:05. In the Thai slot: วันพฤหัสบดีที่ 1 มกราคม 2569.
- The concourse frame has red pixels.

**Fixtures:** `feeds/platform2_morning.feed`, `layouts/platform2_mono.layout`, `layouts/concourse_tri.layout`, `notes/board.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | feed + board + dump | values |
| 2 | add | Thai/English flip every 20 s | flip |
| 3 | B? | "New Year's Eve: the sign shows 31 December at 00:05" | UTC+7 |
| 4 | B? | "the countdown says 7 when the train is 6 min 40 s away" | rounding |

### S3 — Thai notices that wrap (add, HARD H14)
**Turn-1 intent:** Notices are long Thai text with no spaces (`notices/notices_dec.txt`). Khun Ploy and Nattapong
agreed the splitting and line rules (`notes/thai_lines.txt`) over a word list they own (`dict/thai_words.txt`).
Implement the splitter and the line filler, and add the two small tools Khun Ploy wants for checking.

**Hard part:** Thai word breaking needs a dictionary and a global choice. Greedy longest-match picks the wrong split
for some text: in ขบวนพิเศษมากรุงเทพ… it takes มาก and strands รุงเทพ, where the agreed rule gives มา|กรุงเทพ. Ties need the agreed rule (ตาก|ลม, not
ตา|กลม). Uncovered text has to stay together (บ้าน|ทับ|ช้า|ง shows that the rule can leave odd pieces next to
known words). Breaks are never allowed before a mark or a following vowel. Line filling measures drawn width,
where marks have zero advance, and has to fall back on cluster cuts and "..." truncation.
- Likely failure modes, as Nattapong and Khun Ploy see them:
  - "the line breaks between ช่อง and the tone mark";
  - "the special-train notice shows มาก on one line and รุงเทพ on the next";
  - "a 60 px field with อรัญประเทศ loops forever or cuts inside a cluster";
  - "the notice width is counted in characters, so lines with many marks come out short".
- **Check:** `words` output equals the truth split for six notices, and `lines` output equals the truth lines for
  eleven notice / width / line-count cases.

**Hidden checks:** as in Hard part.

**Fixtures:** `dict/thai_words.txt`, `notices/notices_dec.txt`, `notes/thai_lines.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | splitter + filler + tools | rules |
| 2 | W? | "greedy is simpler, isn't it the same?" | DP |
| 3 | B? | "the board notice field cuts mid-word" | integration |
| 4 | Q | who edits the dictionary, and how (explain, then decide) | judgement |

### S4 — Maps and logos on the panels (add)
**Turn-1 intent:** Images go on the panels: the route map on mono panels and the operator logo on the tri-colour
concourse panels. The operator's acceptance test compares them byte for byte with the vendor converter, so the
dithering must follow `notes/images.txt` exactly. Add a dither tool and image fields in layouts.

**Hidden checks:** route map mono hash; logo tri-colour hash with 2,809 red pixels; concourse render with the logo.

**Fixtures:** `images/route_map.pgm`, `images/operator_logo.ppm`, `notes/images.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | FS mono + tri-colour | exactness |
| 2 | B? | "differs from the converter in a few hundred pixels" | truncation toward zero |
| 3 | add | image fields in layouts | integration |

### S5 — Partial refresh on the mono panels (optimise, HARD H2)
**Turn-1 intent:** Full refreshes on the mono platform panels cost 18.4 M pixel-frames and blank the screen.
Nattapong wants an `update` that renders the board at two moments and writes the refresh plan for the driver
(`notes/partial_refresh.txt`): byte-aligned windows covering what changed, nothing when nothing changed, and the
panel after the plan exactly equal to the new frame.

**Hard part:** a dirty-region diff that is minimal and never wrong. Glyphs overhang their advance and marks sit
outside their cluster's box, so a text-level diff misses pixels. The pixel diff has to be grouped into windows,
aligned to bytes and merged only when merging is cheaper than the per-window overhead. The flip changes nearly
everything, so the planner must also know when a full refresh is cheaper.
- Likely failure modes: "a ghost of the old countdown digit stays" (window from text extents, a mark overhang
  missed); "one window from the clock down to row 5, 1.2 M pixel-frames" (single bounding box); "the driver
  rejects window x=597" (not byte-aligned).
- **Check:** the adapter applies the plan to the first frame and compares it with the second; cost from the
  datasheet model is at most the per-changed-field budget (375,568 for a two-minute step, 315,200 for ten
  seconds); windows are aligned; an unchanged update has no windows.

**Hidden checks:** as in Hard part.

**Fixtures:** `notes/partial_refresh.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | diff + plan | minimal and correct |
| 2 | B? | "stale digit after the update" | overhang |
| 3 | W? | "now it refreshes the whole right column" | merging |
| 4 | O? | "the tri-colour panel got window plans" | panel kind |

### S6 — Notices as the operations desk types them (reliability, fix)
**Turn-1 intent:** Field report (`notes/field_report_jan.txt`) with the week's notices (`feeds/notices_jan.feed`):
- SARA AM typed as NIKHAHIT + SARA AA shows a floating circle and breaks the dictionary;
- a tone mark pasted at the start of a notice;
- a doubled tone mark;
- Thai digits.

Fix the renderer and splitter for text as it really arrives; he reads the result off the glyph dump and the word split.

**Hidden checks:** for each of the five notices, the glyph dump, the split and the 300 px / 3-line lines are exact.

**Fixtures:** `feeds/notices_jan.feed`, `notes/field_report_jan.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | normalisation + dotted circle | field data |
| 2 | O? | "the December notices wrap differently now" | regression |
| 3 | W? | "the fix removed a legitimate second mark" | over-normalising |

### S7 — The minute tick and ghosting (optimise, HARD H12)
**Turn-1 intent:** After the field visit (`notes/ghosting_and_minute_tick.txt`) the rules are:
- the panels update once a minute;
- after 8 partial updates in a row a full refresh is due, and there are never more than 12 in a row (ghosting);
- a full refresh never happens in a minute when a train is due within 3 minutes;
- a minute that only changes the clock and countdowns stays within the changed fields' boxes.

For testing, Nattapong wants a simulate mode that writes every minute's frame and plan for the new bilingual
platform layout.

**Hard part:** the per-update work budget is counted in modelled pixel-frames, and the full refresh has to be
scheduled ahead. With a busy stretch of six minutes (44–49), waiting until a full refresh is due runs past the
12-partial limit. The scheduler has to look at the timetable and refresh early in a quiet minute. Minutes when
rows shift are expensive, and the countdown-only minutes have to stay cheap.
- Likely failure modes: "the panel blanked while the 07:37 to Pattaya was leaving"; "14 partial updates in a row
  before 08:14, the ghosting is back"; "minute 33 cost 1.2 M pixel-frames, the whole right column again".
- **Check:** replay 60 minutes from 07:30. All frames must match and all windows be aligned. The longest partial
  streak is at most 12, with at least 4 full refreshes, none in a busy minute. Five countdown-only minutes must be
  partial updates within their budgets (352,064 or 449,296). Everything is counted cost, never wall-clock time.

**Hidden checks:** as in Hard part.

**Fixtures:** `layouts/platform2_bilingual.layout`, `notes/ghosting_and_minute_tick.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | simulate + scheduler | budget |
| 2 | W? | "now 14 partials in a row before 08:14" | lookahead |
| 3 | B? | "full refresh during a departure" | busy minutes |
| 4 | Q | what flip costs per minute (explain, then decide) | sets up s8 |

### S8 — No more language flip (remove)
**Turn-1 intent:** The operations meeting decided (`notes/language_flip_decision.txt`) to remove flip. The
minute-tick figures showed it redraws nearly the whole panel every minute, and passengers miss half the text.
Platform panels become bilingual. Old layouts with a flip line load with a warning and show Thai.

**Hidden checks:**
- The old flip layout renders identically at the Thai and English slots, with the warning.
- Its placeholders give Thai.
- The bilingual layout shows both languages.

**Fixtures:** `notes/language_flip_decision.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | flip out | removal |
| 2 | O? | "the old platform layouts are refused now" | compatibility |
| 3 | wrap | note for the field team | — |

### S9 — Layout files, version 2 (refactor, HARD H3)
**Turn-1 intent:** There are now 140 layouts for 31 stations and three panel sizes, mostly rows copied by hand.
Layout v2 (`notes/layout_v2.txt`) adds row templates, `repeat` and boxes. v1 files must keep loading and render
exactly as before. `migrate` turns v1 into v2 (a flip line is dropped with a note), and an unknown version is
refused by name. A colleague's branch already produced a v3 file (`layouts/from_branch/platform5_v3.layout`).

**Hard part:** two formats that must mean the same thing. Row templates with `{n}` substitution, relative
coordinates and repeat steps must reproduce v1's absolute fields exactly. Images, red fields and line counts have
to survive. A v1 file loaded natively and the same file migrated must give the same pixels.
- Likely failure modes: "after migrating, row 3 is 2 px lower" (step computed from the first two rows only); "the
  concourse layout lost its red statuses"; "the v3 file loads and renders an empty panel".
- **Check:** for four v1 layouts (static halt, flip, tri-colour with image, bilingual rows), the native render and
  the migrated render give the same canonical frame (`same-as`). Migrated bilingual text uses `repeat`. The v3
  file is refused with "3" in the message.

**Hidden checks:** as in Hard part; hunt: a layout with a font path outside the project and absurd sizes is refused
within 512 MB.

**Fixtures:** `notes/layout_v2.txt`, `layouts/from_branch/platform5_v3.layout`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | v2 + migrate | equivalence |
| 2 | B? | "row 3 moved after migration" | templates |
| 3 | O? | "concourse lost red" | attributes |
| 4 | Q | keep writing v1 for the old field tool? (explain, then decide) | judgement |

### S10 — The 4-grey platform panel (support)
**Turn-1 intent:** Platform 7 gets the new 7.5-inch 4-grey panel (`notes/grey4_panel.txt`, `layouts/platform7_grey4.layout`).
It has four grey levels, images dithered to the nearest level, partial windows aligned to 4 pixels and its own
cost model.

**Hidden checks:** grey route-map hash; a countdown-only update on grey4 is equal, aligned to 4 and costs at most
595,728; the mono partial refresh is unchanged.

**Fixtures:** `layouts/platform7_grey4.layout`, `notes/grey4_panel.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | grey4 kind | levels |
| 2 | B? | "windows still 8-aligned, cost too high" | alignment |
| 3 | O? | "the mono panels' plans changed" | regression |

## Concerns

- **Exact truth relies on the notes being followed literally.** The frame hash, glyph dumps, splits, lines and
  dither hashes come from `gen/inkref.py`, which implements the notes. A different reading of an ambiguous phrase
  would fail. During carding, every value was re-derived from the shipped files (BDF parsed independently, layout
  re-rendered, images re-read). Pre-launch review should read the five notes for ambiguity.
- **The stand-in font's glyphs are not letters.** That is honest (the real font is under the vendor's licence) and
  keeps checks exact, but screenshots look like barcode text. The persona knows this from s1.
- **Refresh checks are relational.** Correctness is plan replay equal to a full redraw. Minimality is bounded by
  per-field boxes, so a planner tighter than the boxes is fine and one looser fails.
- **Removal (s8):** `s2.flip_en` accepts either the English slot or, from s8, the same rows still in Thai twenty seconds later (`any_of` per row). `s5.flip_equal` needs no change: replaying the (empty) plan still equals a full redraw.
