# longrun assets

Own work, CC0. The watch format is invented. No downloads, no real persons, runs or health data.

Regenerate from this folder: `python3 -I gen/make.py` (seconds; seeded), then `python3 gen/truth.py` (runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (10) | Chebet's rules: watch, weeks, damaged, fitness, book, rest, coach, limits, best, message | s1-s10, each with its session | written |
| `samples/notes/*.txt` (10) | why she is back | one per session | written |
| `samples/watch/`, `season/`, `rain/`, `group/`, `abel/`, `drawer/` | her runs, her season, three broken files, five runners, one long run, old runs | s1-s3, s8, s9 | make.py |
| `check_inputs/s1`, `s2`, `s4`, `s6` | runs at the edges; weeks, pauses and rows of days; months | s1, s2, s4, s6 | make.py (seed 5151 and others) |
| `check_inputs/s3/` | eighteen runs damaged in nine ways, five files that are no runs | s3 | make.py |
| `check_inputs/s5/` | a year and a half, a corrected run of the same size, a found one | s5 | make.py |
| `check_inputs/s7/`, `s8/` | ten pasts and five runners, and for each what `plancheck.py` needs to know (kilometres, longest, load per day) | s7, s8 | make.py with ref.py |
| `check_inputs/s9/`, `s10/` | small folders for the best stretch; groups for the message | s9, s10 | make.py |
| `check_inputs/tools/makeruns.py` | writes runs from a seed, also ten years at check time | s9 | written |
| `check_inputs/tools/plancheck.py` | holds a plan against the limits | s7, s8 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
