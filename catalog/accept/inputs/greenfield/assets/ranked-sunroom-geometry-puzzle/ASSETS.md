# glasshouse (ranked-sunroom-geometry-puzzle) assets — Marisol's levels/ and notes/

Everything is generated, own work, CC0. No real game, studio or player is named; plant species are common names.
`gen/glassgen.py` (stdlib only, seed 3121) writes every sample, the check-time inputs and `truth/truth.json` from its
own reference model (NOAA solar position, ray/box and ray/segment shading at the cell centre, 56 quarter-hour samples
06:00-19:45, exhaustive counting solver with monotone pruning). Every truth decision is checked for near-ties: it must
not change when the sun is nudged by ±1e-6° in azimuth and elevation (the generator aborts otherwise).
`gen/check_truth.py` flattens it into `truth/checks.json` (dot-free keys for the specs).

Regenerate (≈ 4-5 min, pure Python):
```
python3 -I gen/glassgen.py --out .          # samples/, check_inputs/, truth/truth.json
python3 -I gen/check_truth.py --assets .    # truth/checks.json
```

| File(s) | Purpose / checks | Sessions | Source | Licence | Size | How made |
|---|---|---|---|---|---|---|
| `samples/levels/proto/proto_01..06.json` | jam prototype exports (v1): `tiles` with `/` rows, `flora` in minutes; proto_04 has a UTF-8 BOM, proto_05 `origin: bottom-left`, proto_06 minutes as strings and a trailing `/` | s1 (show, convert), s10 (refused) | generated | CC0 | 3 KB | glassgen.py |
| `samples/levels/proto/proto_07..10.json` | broken prototypes: row 4 one cell short, orchid on the pier at (4,3), agave need 420 > burn 300, unknown tile `X` at row 5 col 4 | s1 validate | generated | CC0 | 2 KB | glassgen.py |
| `samples/notes/proto_format.txt`, `level_format_v2.txt` | her notes on the old and new level formats | s1 | generated | CC0 | 2 KB | glassgen.py |
| `samples/notes/shadow_rules.txt` | heights, cell-centre rule, text-map letters, a toy worked example (not a real level) | s2 | generated | CC0 | 1 KB | glassgen.py |
| `samples/notes/sun_and_day.txt` | sundial time, NOAA formulas, 06:00-19:45 quarter-hour samples, inclusive quotas, season dates | s3, s6 | generated | CC0 | 1 KB | glassgen.py |
| `samples/notes/panel_rules.txt` | panels: 2.0 m, slot edge by rotation, one per slot, budget | s5 | generated | CC0 | 1 KB | glassgen.py |
| `samples/notes/pack_format.txt` | what the Godot build loads: pack.json keys, stars rule, replays | s10 | generated | CC0 | 1 KB | glassgen.py |
| `samples/notes/playtest_feedback_demo.txt` | Next Fest feedback: "Pier Shadows (7) impossible" (true), "Tomato House (14) impossible" (false) | s8 | generated | CC0 | <1 KB | glassgen.py |
| `samples/levels/world1/w1-01..08.json` | v2 levels without panels; quotas from the no-panel equinox day, every 2nd/3rd plant deliberately under/over | s2, s3, s4, s6 | generated | CC0 | 7 KB | glassgen.py |
| `samples/levels/world2/w2-01..04.json` | v2 levels with slots and panel budgets 2-3; quotas around a designer placement | s5, s7, s8 | generated | CC0 | 5 KB | glassgen.py |
| `samples/levels/seasons/lemon_house_{spring,summer,autumn,winter,1may}.json` | the Lemon House (w1-05) per season and with an exact date | s6 | generated | CC0 | 6 KB | glassgen.py |
| `samples/levels/playtests/w2-01_try3.json`, `w2-03_try1.json`, `w2-04_try2.json` | playtest saves with panels placed that fail | s7 | generated | CC0 | 4 KB | glassgen.py |
| `samples/levels/demo/demo-01..16.json` | Next Fest demo pack, 8-10 x 7-8, budget 2-3; demo-07 and demo-13 have no solution (each plant individually satisfiable) | s8, s10 | generated (procedural, seeded) | CC0 | 20 KB | glassgen.py |
| `samples/levels/big/big-01..04.json` | 12x12 houses, 8 plants, 14 slots, budget 4 (281,065 placements) | s9 | generated (procedural) | CC0 | 9 KB | glassgen.py |
| `check_inputs/h-01.json` | hidden conservatory annex for shadow maps and the day | s2, s3 checks | generated | CC0 | 2 KB | glassgen.py |
| `check_inputs/panels/bad_*.json`, `good_w2-02.json` | invalid panel placements (on a bench, rot 45, over budget, two in one slot) and a valid one | s5 checks | generated | CC0 | 6 KB | glassgen.py |
| `check_inputs/h-lat37.json` | winter Lemon House at latitude 37.4 | s6 checks | generated | CC0 | 2 KB | glassgen.py |
| `check_inputs/h-solve.json`, `h-big.json` | hidden solver levels (9x8 budget 3; 12x12 budget 4) | s8, s9 checks | generated | CC0 | 3 KB | glassgen.py |
| `truth/truth.json` | per session: proto grids/invalid findings/converted hours, shadow maps, day reports, sun tables, edited level, rotation maps, season days, explanations, solution counts by panel number, pack manifest | s1-s10 | reference model | — | 40 KB | glassgen.py |
| `truth/checks.json` | flat check truth (grid blocks, sun angles, counts, pack ids) | s1-s10 | from truth.json | — | 5 KB | check_truth.py |

**check_inputs/ is never staged on the machine:** it is not under `samples/`, no session lists it as a fixture, and
only the hidden-check stage copies these files when a spec names them.

**Placement:** `samples/levels/` → `levels/` and `samples/notes/` → `notes/` in the project before s1 (tracked).

**Key truth numbers (hand-checked):** 20 March 2025 declination −0.461° (NOAA series, doy 79); 52°N 06:00 elevation
−0.36° (dark), 12:00 elevation 37.54° = 90 − 52 − 0.46; 21 June 06:00 azimuth 75.05° (north of east); 21 December
08:00 elevation −1.76°. Shadow check: a 0.9 m bench at elevation 30° throws 1.56 m, so in w1-01 at noon it shades (2,1) north of the bench at
(2,2), and the aloe at (5,3) is shaded by the bench at (5,4) 1 m south (entry at 0.5 m, height 0.29 m < 0.9 m). Solver: 12x12 search space Σ_{k≤4} C(14,k)·4^k = 281,065.

**Totals:** samples 62 KB in 57 files, check_inputs 11 KB in 9 files, truth 46 KB; all committed (MANIFEST.json).

**Gaps:** nothing is real data (a game's levels are its own); no sprites; the editor is checked through its command
layer and PNG size only.
