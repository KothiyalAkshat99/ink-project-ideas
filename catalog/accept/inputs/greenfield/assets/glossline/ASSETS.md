# glossline assets (more50 card #33)

Everything is own work (CC0). Docs and notes are hand-written; notebooks, recordings and lists are made by `gen/mkdata.py` with the reference model
`gen/glossref.py` (Python standard library, fixed seeds, dates given on the command line). No downloads.
The language of Lorevu and Anelo, the two places and all people are invented: the words only sound like central Vanuatu and are no real language's words.
Bislama meanings are ordinary Bislama words. The recordings are a synthetic hum with one tone per syllable; nobody's voice is in them.

Regenerate: `python3 gen/mkdata.py .` from this folder (one minute; rewrites everything except docs/, notes/, check_inputs/tools/ and gen/).

| File(s) | Purpose | Sessions |
|---|---|---|
| `samples/docs/*.md` | how Jerome wants it, one doc per topic | the session that names it |
| `samples/notebook/`, `samples/notes/` | his notebook with two texts and a recording; messages and notes to himself | s1-s10 |
| `samples/islands/`, `samples/committee/`, `samples/old/`, `samples/course/` | three small notebooks, the new alphabet, the notes of 2019, words a child knows | s6, s8, s9, s10 |
| `check_inputs/s1` .. `s10` | longer notebooks, command files, two islands, alphabets, old versions | same |
| `check_inputs/tools/*.py` | prints a notebook, reads a WAV, judges a course | all, s3, s10 |
| `truth/` | expected prints and notebooks; `_v2` is the same notebook in version 2 | all |
| `gen/` | generator and reference model | never staged |
