# dotwise assets (more50 card #32)

Everything is own work (CC0). Docs, notes, the letter and the tables parts.txt and names.txt are hand-written; the rest is made by `gen/mkdata.py` with the reference model
`gen/dotref.py` (Python standard library, fixed seeds, no clock). No downloads. The braille signs are ordinary Unified English Braille facts, compared with
public descriptions; the school's old code and the language tables are invented for this card and say so.

Regenerate: `python3 gen/mkdata.py .` from this folder (10 seconds; rewrites everything except docs/, notes/, letters/lesedi.txt, tables/parts.txt, tables/names.txt, check_inputs/tools/ and gen/).

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how Kabelo wants it, one doc per topic | the session that names it |
| `samples/letters/`, `rules/`, `maths/`, `library/`, `drawings/`, `notes/` | letters, the club's rules, homework, old books, drawings, messages | s1-s10 |
| `samples/tables/` | part boundaries, names, a friend's language table | s3, s6 |
| `check_inputs/s1` .. `s10` | every sign, longer books and edited versions, formulas, an unseen table, a phone text, an old shelf, drawings | same |
| `check_inputs/tools/brf_lint.py`, `draw_judge.py` | looks at a file as an embosser would; turns cells back into dots and judges a drawing | s8, s10 |
| `truth/` | expected cells, pages, print, reports | all |
| `gen/` | generator and reference model | never staged |
