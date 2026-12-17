# kinweave assets

Own work, CC0. No downloads, no real persons or archive references. Mauritian surnames and place names are common ones; every act, letter and story is invented. The new-year days of the Republican calendar and the 30-year
Hijri cycle are public tables, stated in full in `samples/docs/DATES.md`.

Regenerate from this folder: `python3 -I gen/make.py` (family folders, names.txt, check_inputs/ except tools/; seeded), then `python3 gen/truth.py` (runs every spec
that names a truth file through the reference adapter with `gen/ref.py` as the product). Both give the same bytes again.

| Files | Purpose | Sessions | How made |
|---|---|---|---|
| `samples/docs/*.md` (16) | Mireille's rules: papers, decisions, tree and kin, belief, doubts, dates, belief over dates, book (and French), merge, quarrels, remarks, names (2), apart, quiz | s1-s10, each with its session | written |
| `samples/notes/*.txt` (10) | why she comes back this time | one per session | written |
| `samples/family/` | 13 papers, no decisions yet | s1 | make.py (text by hand) |
| `samples/family-march/` | the same plus the genealogy club's cards and 29 decisions, one of them wrong (mireille-4) | s2-s9 | make.py (text by hand) |
| `samples/oldest/` | papers in the Republican and the Hijri calendar | s4 | make.py (text by hand) |
| `samples/dominique/` | the cousin's folder, with two papers they both have | s6 | make.py (text by hand) |
| `samples/names.txt` | spellings of four names | s8 | make.py |
| `check_inputs/village/` | 123 papers, three generations and their children, copies of copies and of lost originals | s1-s3, s5, s7, s10 | make.py (seed 411) |
| `check_inputs/calendars/` | a family whose dates are in three calendars | s4, s5, s7 | make.py (seed 58) |
| `check_inputs/cannot/`, `check_inputs/s1/broken/` | impossible dates; a typing mistake | s4, s1 | make.py (by hand) |
| `check_inputs/leela/`, `check_inputs/anil/` | two cousins' folders of one village: 17 papers in common, 3 of them in two readings, three pairs held apart, wrong joins on both sides | s6 | make.py (seed 733) |
| `check_inputs/flacq/` | family-march with three old `trust` lines | s7 | make.py |
| `check_inputs/march-named/`, `check_inputs/named/` | folders with a names.txt | s8, s10 | make.py |
| `check_inputs/season/` | 195 decisions on the village; the third joins two men who are not one | s9 | make.py |
| `check_inputs/s4/`, `check_inputs/s10/` | 93 dates, 107 pairs; keys of every question that may be asked | s4, s10 | make.py with ref.py |
| `check_inputs/tools/bookcheck.py`, `quizcheck.py` | read the printed book and the quiz paper | s5, s10 | written |
| `gen/ref.py` | reference model with all ten sessions (`REF_ASOF`), and deliberate mistakes (`REF_WRONG`) | — | written |
| `truth/` | expected outputs | all | truth.py |
