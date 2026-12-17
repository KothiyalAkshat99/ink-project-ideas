# sunhoard assets

Own work, CC0. No downloads, no real measurements, weather or supply data.

Regenerate from this folder: `python3 -I gen/make.py` (a second; seeded), then `python3 gen/truth.py` (about two minutes; runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (11) | Dumisani's rules: day, ZESA, shed, control, ask, powerless, light hand, words, battery, year, learn | s1-s10, each with its session | written |
| `samples/notes/*.txt` (10) | why he is back | one per session | written |
| `samples/house*.txt`, `samples/days/`, `samples/door/`, `samples/new-battery/` | his house in five states, three days, his wife's rules, the lithium battery | s1-s8 | make.py (text by hand, one day seeded) |
| `samples/year/` | one year: what happened, what was forecast, the jobs | s9 | make.py (seed 77) |
| `samples/october/readings.csv` | four days of measurements, one line per minute | s10 | make.py (seed 3) |
| `check_inputs/s1` to `s4`, `s6`, `s8` | seeded houses, days and batteries; bad lines; guards | s1-s6, s8 | make.py (seed 4477) |
| `check_inputs/s7/` | rule lists | s7 | make.py |
| `check_inputs/s9/` | three years with other weather and other cuts | s9 | make.py |
| `check_inputs/s10/` | three logs with known dust and capacity | s10 | make.py |
| `check_inputs/tools/meter.py` | readings of any length from a seed, whole numbers only | s3, s5 | written |
| `check_inputs/tools/yearcheck.py` | lives through a printed plan and compares it with the two habits | s9 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
