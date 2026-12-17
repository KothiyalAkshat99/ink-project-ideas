# dapurku assets

Own work, CC0. No downloads, no real persons or prices. Recipes are everyday Indonesian dishes in amounts made up here.

Regenerate from this folder: `python3 -I gen/make.py` (about half a minute; seeded), then `python3 gen/truth.py` (runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (11) | Siti's rules: stock, cooking, units, looked, shopping, week, eating, two phones, broken, rules, base | s1-s10, each with its session | written |
| `samples/notes/*.txt` (10) | why she is back | one per session | written |
| `samples/rumah/` | her kitchen: things, log, 20 recipes, units, stalls, prices, fixed days, rules | s1-s9, file by file | make.py (text by hand) |
| `samples/dari-ucok/`, `samples/kotor/` | Ucok's log; the same phone after the fish tub | s7, s8 | make.py |
| `samples/dasar/`, `samples/butet/` | the base and the kitchen in Padang | s10 | make.py (text by hand) |
| `check_inputs/s1` to `s4`, `s6` | kitchens with long logs, bad lines, stars; recipes; lists | s1-s4, s6 | make.py (seed 4301) |
| `check_inputs/s5/` | four weeks and their least waste, found by the reference's search | s5 | make.py with ref.py |
| `check_inputs/s7/`, `s8/` | three phones with one past; damaged logs | s7, s8 | make.py |
| `check_inputs/s9/` | eleven fasting weeks; possible or not decided by matching meals to dishes | s9 | make.py with ref.py |
| `check_inputs/s10/` | Siti's kitchen on the base, one without, Butet's | s10 | make.py |
| `check_inputs/tools/weekcheck.py` | reads a printed week and works out waste and rules on its own | s5, s9 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
