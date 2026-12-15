# inkrail assets: stand-in sign font, Thai word list, layouts, feeds, images and Nattapong's notes

`gen/build_all.py` generates everything (stdlib only, deterministic, under a second): `python3 -I gen/build_all.py`.
The truth comes from `gen/inkref.py`, a reference implementation of the rules in the notes (shaping, splitting, line
filling, dithering, rendering, cost model). During carding every truth value was re-derived from the shipped files
by an independent check: BDF parsed from the file, the halt layout re-rendered from the layout file, images re-read.

Nothing comes from outside:
- The font is a stand-in with the vendor's metrics. Its glyph bitmaps are SHAKE-256 patterns, not letters, because
  the real panel font cannot be shared.
- The 224-word Thai list was written for this card.
- Station names are real places on Thailand's eastern line. The operator, the integrator, the sign vendor and all
  people are fictional.
- Images are synthetic.

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/fonts/inkrail_test_24.bdf` | 206 glyphs: ASCII, Thai, Thai digits, dotted circle, mark variants `.low` `.left` `.lowleft`, `.short` for ญ ฐ | s1- | generated | CC0 | 28 KB | make_font(), bdf() |
| `samples/notes/font_and_thai.txt`, `samples/notes/layout_v1.txt`, `samples/layouts/halt_banpong.layout` | positioning rules and glyph-dump format; layout v1; the halt sign (frame hash, 2,247 black pixels) | s1 | generated | CC0 | 5 KB | FONT_NOTE, LAYOUT_V1 |
| `samples/feeds/platform2_morning.feed`, `samples/layouts/platform2_mono.layout` (flip 20), `samples/layouts/concourse_tri.layout`, `samples/notes/board.txt` | 22 departures from 07:30 Bangkok time on 15 Dec 2025 (on time, delayed, cancelled) and a notice; placeholders, Buddhist Era dates, the dump format | s2- | generated | CC0 | 8 KB | feed_rows(), BOARD_NOTE |
| `samples/dict/thai_words.txt`, `samples/notices/notices_dec.txt`, `samples/notes/thai_lines.txt` | dictionary; 11 notices (tie ตาก/ลม, uncovered ทับ…ง, greedy trap มา/กรุงเทพ, Latin + Thai, cluster cut, "..." overflow) | s3, s6 | written for this card | CC0 | 6 KB | WORDS, LINES_NOTE |
| `samples/images/route_map.pgm` (320×200), `samples/images/operator_logo.ppm` (160×80), `samples/notes/images.txt` | vendor-exact Floyd–Steinberg (mono, tri-colour; 2,809 red pixels) | s4, s10 | generated | CC0 | 102 KB | route_map(), logo() |
| `samples/notes/partial_refresh.txt` | refresh plan format and datasheet cost model | s5 | generated | CC0 | 1 KB | REFRESH_NOTE |
| `samples/feeds/notices_jan.feed`, `samples/notes/field_report_jan.txt` | five notices as typed: NIKHAHIT+SARA AA, stray leading tone, doubled tone, Thai digits | s6 | generated | CC0 | 2 KB | FIELD_REPORT |
| `samples/layouts/platform2_bilingual.layout`, `samples/notes/ghosting_and_minute_tick.txt` | bilingual rows; ghosting rule, busy minutes, budget, simulate mode | s7- | generated | CC0 | 4 KB | bilingual_fields(), GHOST_NOTE |
| `samples/notes/language_flip_decision.txt` | the removal decision | s8 | generated | CC0 | 1 KB | FLIP_NOTE |
| `samples/notes/layout_v2.txt`, `samples/layouts/from_branch/platform5_v3.layout` | v2 format; a v3 file to refuse | s9 | generated | CC0 | 2 KB | LAYOUT_V2_NOTE |
| `samples/layouts/platform7_grey4.layout`, `samples/notes/grey4_panel.txt` | 4-grey panel kind | s10 | generated | CC0 | 3 KB | GREY_NOTE |
| `check_inputs/bad_layout.layout` | font path outside the project, absurd sizes; never staged | s9 hunt | generated | CC0 | <1 KB | main() |
| `truth/inkrail.json` | frame and dither hashes, glyph dumps, splits, lines, board values, refresh budgets, busy minutes | all | generator | — | 19 KB | main() |

Total committed: about 0.2 MB. Nothing is uncommitted.
