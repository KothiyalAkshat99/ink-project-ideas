# adlamforge assets (more50 #14)

All own work, CC0: pages, drawings and notes written by hand, check files and truth made by `gen/make.py` (Python standard library, fixed seeds, no clock, no network) with the reference model `gen/penmodel.py`.
Character numbers are those of the Unicode block Adlam. The shapes are invented notebook drawings, not a model for the script; no font was copied.

Regenerate, from this folder: `python3 -I gen/make.py` (under a minute). `gen/refcli.py` is the command line over the model used to run the checks.

| Files | What | Sessions |
|---|---|---|
| `samples/docs/<topic>/*` | his pages | s1-s10 |
| `samples/drawings/*` | font.txt, parts, letters (s1), capitals (s2), marks (s3), a pair (s10) | s1-s10 |
| `samples/styles/*.txt` | bold and light | s8 |
| `check_inputs/set/` | his drawings and two more letters, for the checks | all |
| `check_inputs/s*/` | further drawings, texts, and lists of points `x y ink` | s1-s10 |
| `check_inputs/tools/fonttool.py` | reads SVG paths and TrueType fonts, tests tables, shapes words | all |
| `truth/` | lines of mistakes, lists, users of parts, the converted primer | s1, s3, s4, s7, s9, s10 |
