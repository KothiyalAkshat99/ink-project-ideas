# marblebox assets (more50 card #37)

Everything is own work (CC0), written for this card; no downloads. Docs, notes, kinds, papers and shared files in `samples/` are hand-written. Harder kinds stand as text in `gen/mkdata.py`; expected outputs come from the reference model `gen/marbleref.py`
(Python standard library, exact fractions). Teachers, pupils and places of work are invented.
The Somali school words (xoog, tamar socod) were compared with a public school glossary; the sentences are simple and own.

Regenerate: `python3 gen/mkdata.py .` from this folder (about half a minute; rewrites `truth/` and `check_inputs/` except `tools/`; `-v` prints all outputs). It also runs every judge on the reference.

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how Khadija wants it, one doc per topic | the session that names it |
| `samples/kinds/`, `samples/kinds2/`, `samples/shared/` | kinds of problems; kinds that share facts and words | s1 to s5; s8 to s10 |
| `samples/papers/`, `samples/marbles/`, `samples/notes/` | orders for papers, a box for the game, notes | s2, s5, s6; s10; all |
| `check_inputs/s1` .. `s10` | tables of calls, harder kinds, kinds with mistakes, papers before and after corrections | same |
| `check_inputs/tools/kind_judge.py`, `seeds.py` | read a problem or a paper, solve it again, compare the answer; its own solver, not the reference | s1 to s6, s9, s10 |
| `check_inputs/tools/many.py`, `mistakes.py`, `names.py`, `box_judge.py`, `play_judge.py` | run a table of calls; files with mistakes; names; corrections; games | s1 to s10 |
| `truth/` | expected prints | s1, s3 to s5, s7, s8 |
| `gen/` | generator and reference model | never staged |
