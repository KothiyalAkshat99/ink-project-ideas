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
| 2 | **The departure board from the operator's feed** (add; X1 planted) | feed → the platform 2 board in Thai: Bangkok time, BE date, rows, countdowns, statuses; text dump | header Thai date and clock; row order, countdown floor, cancelled row; English slot; New Year 2569; red pixels | `feeds/platform2_morning.feed`, `layouts/platform2_mono.layout`, `layouts/concourse_tri.layout`, `notes/board.txt` | add flip 20, B UTC dates, add tri-colour concourse in red, B countdown rounding, add feed check | none |
| 3 | **Thai notices that wrap** (add, **H14**) | notices wrap: hand-written dictionary splitter and line filler, seen through the `words` and `lines` tools | 6 exact splits (incl. ตาก/ลม tie, uncovered ทับ…ง, the greedy trap มา/กรุงเทพ); 11 exact line sets incl. "..." and cluster cuts | `dict/thai_words.txt`, `notices/notices_dec.txt`, `notes/thai_lines.txt` | W greedy longest match, add notice field on the boards, B break before a mark, add dictionary report, Q dictionary ownership | none |
| 4 | **Maps and logos on the panels** (add) | the route map dithered for mono exactly like the vendor converter | route map hash; logo hash and 2,809 red pixels; concourse with logo | `images/`, `notes/images.txt` | B rounding toward zero, add tri-colour logo, add images in layouts, B error into red, add compare | none |
| 5 | **Partial refresh on the mono panels** (optimise, **H2**) | refresh plan (full / windows) from a diff of two frames, at the datasheet's cost | plan replays equal; cost ≤ 375,568 and ≤ 315,200; aligned; empty plan when nothing changed; flip update equal | `notes/partial_refresh.txt` | B missed pixel, add plan explanation, W one big bbox, add replay with a dropped update, B misaligned | none |
| 6 | **Notices as the operations desk types them** (reliability, fix) | field report, first point: SARA AM typed as two characters, in the renderer and the splitter | 5 glyph dumps, 5 splits, 5 line sets exact | `feeds/notices_jan.feed`, `notes/field_report_jan.txt` | add leading tone, O s3 cases, add doubled tone, W normalise too much, add notice check for the desk | none |
| 7 | **The minute tick and ghosting** (optimise, **H12**) | the minute tick by the field note's rules, seen through the simulate mode | replay all equal + aligned; streak ≤ 12, ≥ 4 fulls; no full in busy minutes; countdown-only minutes partial and ≤ budget (352,064 / 449,296) | `layouts/platform2_bilingual.layout`, `notes/ghosting_and_minute_tick.txt` | W no lookahead → 14 streak, add day summary, B full during departure, add late feed change, Q flip cost | none |
| 8 | **No more language flip** (remove) | flip removed; the bilingual layout is the way | old layout identical at the Thai and English slots; warning; Thai placeholders; bilingual dump | `notes/language_flip_decision.txt` | O old layout refused, add list of flip layouts, add bilingual version of an old layout, O cost tests | none |
| 9 | **Layout files, version 2** (refactor, **H3**) | layout v2 with row templates, `migrate`, every old sign identical | four v1 layouts: native = migrated (same-as); v2 text uses repeat; v3 refused naming 3; flip note | `notes/layout_v2.txt`, `layouts/from_branch/platform5_v3.layout` | B migrated offsets, add whole-folder migration, O v1 broke, add station values, Q keep v1 writer | none |
| 10 | **The 4-grey platform panel** (support) | the 4-grey panel kind: whole frames, images at four levels | grey map hash; grey update equal, aligned, ≤ 595,728; mono unchanged | `layouts/platform7_grey4.layout`, `notes/grey4_panel.txt` | B levels, add partial refresh at 4 px with its cost, B 8-px alignment kept, O mono plans changed, add minute tick | none |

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
**Turn-1 intent:** the operator's departure feed has arrived (`feeds/platform2_morning.feed`), so the signs can show
real trains. First the platform 2 board (`layouts/platform2_mono.layout`) at a given moment: Bangkok time and the
Buddhist Era date in the header, the next departures with status and countdown below, as `notes/board.txt` describes,
plus the text dump from that note so he can check a board without reading pixels. All in Thai for now; the layout's
`flip` line and the concourse layout can wait.

**Hidden checks:**
- At 00:30 UTC on 15 Dec 2025: วันจันทร์ที่ 15 ธันวาคม 2568, 07:30; row 2 is พัทยา, อีก 7 นาที; row 1 กำลังออก;
  row 3 ยกเลิก.
- (R_flip; rule, turn 2) At 00:30:20 the board is in English: "Mon 15 Dec 2025", "in 6 min", "Cancelled".
- At 17:05 UTC on 31 Dec: "Thu 1 Jan 2026" and 00:05 (R_flip; rule, turn 2). In the Thai slot: วันพฤหัสบดีที่ 1 มกราคม 2569.
- (R_concourse; rule, turn 4) The concourse frame has red pixels.

**Fixtures:** `feeds/platform2_morning.feed`, `layouts/platform2_mono.layout`, `layouts/concourse_tri.layout`, `notes/board.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | feed + platform board in Thai + dump | values |
| 2 | add | the operator wants the platform panels like the old LED signs: `flip 20` alternates Thai and English every 20 seconds, so every placeholder, date and status needs its English form (R_flip) | flip, English texts |
| 3 | B? | "New Year's Eve: the sign shows 31 December at 00:05" | UTC+7 |
| 4 | add | the concourse gets a tri-colour panel (`layouts/concourse_tri.layout`): a third colour in the frames, with the statuses drawn in red (R_concourse) | colour frames |
| 5 | B? | "the countdown says 7 when the train is 6 min 40 s away" | rounding |
| 6 | add | the operations desk edits feeds by hand: `inkrail check` on a feed names the line of a wrong time, an unknown status or a train listed twice, and a board still renders from the good lines (no spec) | feed errors |
| 7 | wrap | README: boards, and what is still missing | — |

### S3 — Thai notices that wrap (add, HARD H14)
**Turn-1 intent:** the board can only show short texts: notices are long Thai without spaces
(`notices/notices_dec.txt`) and have to wrap. Khun Ploy, the Thai editor, and Nattapong agreed how in
`notes/thai_lines.txt`, over a word list they own (`dict/thai_words.txt`). He wants that splitter and line filler
written by hand, with the note's two small tools so that Khun Ploy can see the pieces and the lines herself.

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
| 1 | start (add) | splitter + filler, seen through the tools | rules |
| 2 | W? | "greedy is simpler, isn't it the same?" | DP |
| 3 | add | the notice goes onto the sign: fields with more than one line wrap on the panel, and a notice too long for its field is shown in parts, one part per minute, with a small "1/3" at the end of each (no spec) | wrapping in the renderer, paging |
| 4 | B? | "the board notice field cuts mid-word" | integration |
| 5 | add | Khun Ploy maintains the list: a report over a file of notices and all station names in a feed shows every piece the dictionary does not cover, with how often and where, and the entries no text ever uses (no spec) | dictionary upkeep |
| 6 | Q | who edits the dictionary, and how (explain, then decide) | judgement |
| 7 | wrap | README for Khun Ploy: the two tools and the word list | — |

### S4 — Maps and logos on the panels (add)
**Turn-1 intent:** images go on the panels, and the operator's acceptance test compares them byte for byte with the
vendor's converter. First the route map (`images/route_map.pgm`) on the mono panels: an `inkrail dither` command that
turns it into exactly the frame the converter makes, by the mono rule in `notes/images.txt`. The colour logo comes
after that.

**Hidden checks:** route map mono hash; logo tri-colour hash with 2,809 red pixels (R_tri; rule, turn 3); concourse render with the logo (R_layout_image; rule, turn 4).

**Fixtures:** `images/route_map.pgm`, `images/operator_logo.ppm`, `notes/images.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | Floyd–Steinberg for mono | exactness |
| 2 | B? | "differs from the converter in a few hundred pixels" | truncation toward zero |
| 3 | add | the operator's logo (`images/operator_logo.ppm`) for the tri-colour concourse panels, by the tricolour rule of the same note (R_tri) | red pixels, dropped error |
| 4 | add | the images belong on the signs: `image` items in layouts are drawn in their box, first the logo on the concourse board next to the red statuses (R_layout_image) | integration |
| 5 | add | for the acceptance test: `inkrail compare A B` says whether two frames are the same, how many pixels differ and in which region, and writes a picture with the differences marked (no spec) | acceptance tool |
| 6 | wrap | README: images | — |

### S5 — Partial refresh on the mono panels (optimise, HARD H2)
**Turn-1 intent:** full refreshes on the mono platform panels cost 18.4 M pixel-frames each and blank the screen, and
the halts run on solar power. Nattapong wants an `update` that renders the board at two moments and writes the refresh
plan for the driver, as described in `notes/partial_refresh.txt`: only what changed, as cheaply as the datasheet's
cost model allows, and never a wrong pixel on the panel.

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
| 3 | add | he wants to see where the energy goes: `update --explain` lists every window with its cost, the fields it covers and how many pixels in it really changed, and the total against a full refresh; it can write the frame with the windows outlined (no spec) | cost report |
| 4 | W? | "now it refreshes the whole right column" | merging |
| 5 | add | the field team's question: a driver sometimes loses an update. `inkrail replay` takes a frame and a list of plans, shows what the panel would look like if one of them was dropped, and finds the first plan after which it is right again (no spec) | lost updates |
| 6 | O? | "the tri-colour panel got window plans" | panel kind |
| 7 | wrap | README: plans and their cost | — |

### S6 — Notices as the operations desk types them (reliability, fix)
**Turn-1 intent:** staff at Chachoengsao and Si Racha sent photos of broken signs (`notes/field_report_jan.txt`), with
that week's notices in `feeds/notices_jan.feed`. The worst is the first in the report: on old keyboards SARA AM
arrives as two characters, the sign shows a floating circle and the word splitter loses the word. Fix that one first,
in the drawing and in the splitting; he reads the result off the glyph dump and the word split.

**Hidden checks:** for each of the five notices, the glyph dump, the split and the 300 px / 3-line lines are exact (the leading tone mark: R_leading_tone; rule, turn 2. The doubled one: R_double_tone; rule, turn 4).

**Fixtures:** `feeds/notices_jan.feed`, `notes/field_report_jan.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | decomposed SARA AM | field data |
| 2 | support | the second point of the report: a notice pasted from a chat app starts with a lone tone mark (R_leading_tone) | dotted circle |
| 3 | O? | "the December notices wrap differently now" | regression |
| 4 | support | the third point: the same tone mark typed twice is drawn twice (R_double_tone) | one mark |
| 5 | W? | "the fix removed a legitimate second mark" | over-normalising |
| 6 | add | better caught before it is on a sign: `inkrail check-notice` for the operations desk reads a notice or a feed, shows what was repaired silently, what they should retype, and the characters the font cannot draw, with a cleaned-up copy to paste back (no spec) | desk tool |
| 7 | wrap | reply to the field team: what was fixed | — |

### S7 — The minute tick and ghosting (optimise, HARD H12)
**Turn-1 intent:** the field visit to Chachoengsao showed ghosts of old text on the mono panels after many partial
refreshes. The vendor's rule and the operations budget are in `notes/ghosting_and_minute_tick.txt`. He wants the
minute tick planned by those rules, so that a full refresh never blanks the screen while a train is about to leave,
and the note's simulate mode, which writes every minute's frame and plan, tried on the new bilingual platform layout
(`layouts/platform2_bilingual.layout`).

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
| 3 | add | nobody reads 60 plans: a summary of a simulated stretch with cost per hour, the number of full and partial refreshes, the longest streak, the five most expensive minutes and why they were expensive (no spec) | summary |
| 4 | B? | "full refresh during a departure" | busy minutes |
| 5 | add | trains do not keep to the feed: simulate takes a second feed from a given minute on (a new delay, a cancelled train, a notice) and the planned refreshes adapt without breaking the ghosting rule (no spec) | replanning |
| 6 | Q | what flip costs per minute (explain, then decide) | sets up s8 |
| 7 | wrap | the figures for the operations meeting | — |

### S8 — No more language flip (remove)
**Turn-1 intent:** the operations meeting decided (`notes/language_flip_decision.txt`): the language flip goes. The
minute-tick figures showed it redraws nearly the whole panel every minute, and passengers miss half the text. Platform
panels are bilingual from now on, with the layout from the minute-tick work, and the old layouts must not break on the
signs that still use them.

**Hidden checks:**
- The old flip layout renders identically at the Thai and English slots, with the warning.
- Its placeholders give Thai.
- The bilingual layout shows both languages.

**Fixtures:** `notes/language_flip_decision.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | flip out | removal |
| 2 | O? | "the old platform layouts are refused now" | compatibility |
| 3 | add | which signs still have to change? `inkrail check` on a folder of layouts lists those with a flip line and the fields that now lose their English (no spec) | inventory |
| 4 | add | and he does not want to redraw them by hand: a command that makes the bilingual version of an old flip layout, Thai line with the English line under it, moves the rows apart and says what no longer fits on the panel (no spec) | conversion |
| 5 | O? | "the minute tick got more expensive" (fallback Q: what the panels cost now without flip) | cost |
| 6 | wrap | note for the field team | — |

### S9 — Layout files, version 2 (refactor, HARD H3)
**Turn-1 intent:** there are now 140 layouts for 31 stations and three panel sizes, mostly rows copied by hand. Layout
v2 (`notes/layout_v2.txt`) replaces the copies with row templates, and `migrate` turns a v1 file into it. Every old
sign, from the Ban Pong halt and the platform panels to the concourse, has to look the same to the pixel afterwards. A
colleague's branch has a layout file too (`layouts/from_branch/platform5_v3.layout`), so look at what happens with
that one.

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
| 3 | add | 140 files are not migrated one by one: `migrate` on a folder writes the v2 files next to the old ones, renders both versions of each, and reports what is identical, what differs and where, and what it refused (no spec) | batch with proof |
| 4 | O? | "concourse lost red" | attributes |
| 5 | add | most of the 140 differ only in a name or a panel size: a small table of stations and one v2 layout with station placeholders produce all of them, and a station missing a value is named (no spec) | one layout, many stations |
| 6 | Q | keep writing v1 for the old field tool? (explain, then decide) | judgement |
| 7 | wrap | README: layout v2 | — |

### S10 — The 4-grey platform panel (support)
**Turn-1 intent:** platform 7 gets the new 7.5-inch 4-grey panel (`notes/grey4_panel.txt`,
`layouts/platform7_grey4.layout`). First the picture: the new panel kind with its four grey levels, the board drawn as
a whole frame and the route map dithered for it. Refreshing it in parts comes after that.

**Hidden checks:** grey route-map hash; (R_grey_partial; rule, turn 2) a countdown-only update on grey4 is equal, aligned to 4 and costs at most
595,728; the mono partial refresh is unchanged.

**Fixtures:** `layouts/platform7_grey4.layout`, `notes/grey4_panel.txt`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | grey4 kind, whole frames | levels |
| 2 | add | partial refresh for the 4-grey panel: its windows and its own cost model, as in the note (R_grey_partial) | alignment, cost |
| 3 | B? | "windows still 8-aligned, cost too high" | alignment |
| 4 | add | platform 7 runs on the minute tick like the others: simulate on the 4-grey layout, and a comparison of what an hour costs there and on the mono panel of platform 2 (no spec) | simulate for grey4 |
| 5 | O? | "the mono panels' plans changed" | regression |
| 6 | wrap | README: panel kinds | — |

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
