# tallyroom assets

Own work, CC0. Invented co-ops, people, ballots and rules. No downloads.

Regenerate from this folder: `python3 -I gen/make.py` (a second; every election has its own seed), then `python3 gen/truth.py` (runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (10) | Thabiso's rules: count, typing, committee, queue, follow, silence, close, rules, years, sample | s1-s10 | written |
| `samples/notes/*.txt` (10) | why he is back | one per session | written |
| `samples/chair/`, `typed/`, `committee/`, `queue/`, `batho/`, `rules/`, `old/` | last year's ballots (Johan lost by 9; 6 more for a third person would have changed it), two typists, a committee, half a day, another co-op, three old elections with what was published (2019 with two digits swapped) | s1-s4, s8, s9 | make.py |
| `check_inputs/s1/` ... `s10/` | elections for each rule and edge: ties, mistakes, decisions, seven seats, steps back, open boxes, ten candidates, rules files, wrong minutes, readings | each session | make.py |
| `check_inputs/tools/closecheck.py` | adds the ballots of an answer and counts again | s7 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
