# cowright assets

Own work, CC0. The play, its people and its writers are invented. No downloads.

Regenerate from this folder: `python3 -I gen/make.py` (about half a minute; everything seeded), then `python3 gen/truth.py` (runs every spec that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (11) | Eilidh's rules: play, format, parts, together, locks, undo, suggest, nolocks, names, year, broken | s1-s10 | written |
| `samples/notes/*.txt` (10) | what happened | one per session | written |
| `samples/draft.txt` | the first draft, four scenes | s1 | written |
| `samples/three/`, `locked/`, `year/`, `van/` | three copies that went apart; eleven changes that wait; a year of 9,600 things and a pack from the boat; a broken log | s3, s7, s9, s10 | make.py |
| `check_inputs/s1/` ... `s10/*.scene` | what happens, line by line (the language is in `actions.yaml`); the `mix` scenes are seeded evenings | each session | make.py |
| `check_inputs/s3/*.cow`, `s7/`, `s9/`, `s10/` | packs in pieces, folders from older and newer programs or killed half way, a smaller year, broken logs and packs | s3, s7, s9, s10 | make.py |
| `check_inputs/tools/playcheck.py` | works the play out from a log or a pack alone | s1, s3 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
