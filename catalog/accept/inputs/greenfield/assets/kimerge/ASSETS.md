# kimerge assets — Seun's pages, boards and notes (more50 #8)

Everything is made here: docs and notes are hand-written for this card; boards, schematics, keys and truth come from `gen/gen.py` (seeded,
Python standard library) with the boards of `gen/boards.py`, the reference program `gen/kimerge.py` and the reader of the checks,
`check_inputs/tools/kc.py` and `km.py`. The files have the form in which KiCad 7 and 8 write theirs; names of libraries and parts are the usual
ones, no library file is included. The charge controller, the firm and the people are invented. Own work, CC0. Nothing is downloaded.

Regenerate from this folder: `python3 -I gen/gen.py` (about a minute; rewrites samples/boards, check_inputs/{b,broken,keys,open,rules} and truth/).

| Files | What | Sessions |
|---|---|---|
| samples/docs/SHOW.md; samples/boards/sunbox.kicad_pcb, .kicad_sch | the board and what of it is shown | s1 |
| samples/docs/TAKE.md; samples/boards/halima-power.kicad_pcb | parts of another board | s2 |
| samples/docs/MERGE.md; samples/boards/monday/ | the merge, its questions; the day with number 23 | s3 |
| samples/docs/SCHEMATIC.md; samples/boards/tuesday/ | schematics, two R9, rules | s4 |
| samples/docs/WORDS.md; samples/boards/rev4.kicad_pcb | the difference in words | s5 |
| samples/docs/RECHECK.md; samples/notes/forty-boards.txt; samples/boards/january/ | no rules; what was decided | s6 |
| samples/docs/KICAD8.md; samples/boards/friday8/ | what KiCad 8 writes differently | s7 |
| samples/docs/REBASE.md; samples/boards/panel/ | a big panel, twelve sunboxes | s8 |
| samples/docs/BROKEN.md; samples/notes/light.txt; samples/boards/light.kicad_pcb, from-jos.kicad_pcb | broken files | s9 |
| samples/docs/SCREEN.md; samples/boards/friday.kicad_pcb, .conflicts | the screen | s10 |
| check_inputs/tools/ | kc.py, km.py read and merge on their own; gitmerge.py, light.py, fuzz.py, big.py run the product | all |
| check_inputs/b/ | triples of boards the person never saw: written cases, weeks without a plan, the same in version 8 | all |
| check_inputs/broken/, open/, keys/, rules/ | broken files, open questions, keys, a rules file | s4, s6, s9, s10 |
| truth/ | lists, questions, contents of boards, words, screens; `_after` once rules no longer decide | all |
