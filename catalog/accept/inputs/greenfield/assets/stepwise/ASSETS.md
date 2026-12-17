# stepwise assets (more50 card #36)

Everything is own work (CC0). Docs, notes and the two word files are hand-written; the programs stand as text in `gen/mkdata.py`, expected outputs come from the reference model
`gen/stepref.py` (Python standard library, no randomness). No downloads.
The places of the mistakes in session 3 were worked out by hand from docs/MISTAKES.md and the reference is compared with them, not the other way round.
Pupils, teacher and class are invented. `words/ewe.words` is what an invented class agreed on; a word they did not agree on stays English, so nothing depends on a translation being the only right one.

Regenerate: `python3 gen/mkdata.py .` from this folder (about three minutes; rewrites everything except docs/, notes/, words/, check_inputs/tools/ and gen/; `-v` prints all outputs).

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how Emefa wants it, one doc per topic | the session that names it |
| `samples/lessons/` | programs of the lessons, with answers and instructions for a tour | s1, s2, s4, s5, s8, s10 |
| `samples/pupils/` | eleven programs with one mistake each, as the pupils wrote them | s3, s6 |
| `samples/words/`, `samples/notes/` | their own words; notes after class | s10; all |
| `check_inputs/s1` .. `s10` | harder programs, mistakes of every kind with their places, a sort with three million steps, endless and too deep programs | same |
| `check_inputs/tools/mistake_judge.py` | runs programs and compares the place, the help and the words of the message | s3 |
| `truth/` | expected prints and files | all |
| `gen/` | generator and reference model | never staged |
