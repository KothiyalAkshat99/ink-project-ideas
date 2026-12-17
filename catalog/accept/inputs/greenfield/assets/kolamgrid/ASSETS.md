# kolamgrid assets — Meenakshi's pages, kolams, puzzles and typed answers (more50 #4)

Everything is made here. Docs and notes are hand-written for this card. Kolams, puzzles, the book of the first test, the returned book and the typed answers come from the seeded generator `gen/gen.py`
with the reference program `gen/kolamgrid.py` and the model in `check_inputs/tools/kolam.py` (Python standard library). All people, schools and shops are invented; Madurai,
Thanjavur and the month of Margazhi are real. Own work, CC0. Nothing is downloaded.

Regenerate from this folder: `python3 -I gen/gen.py` (about two minutes; rewrites samples/{kolams,puzzles,typed}, two files of samples/books, check_inputs/s* and truth/).

| Files | What | Sessions |
|---|---|---|
| samples/docs/KOLAM.md, DRAW.md; samples/kolams/notebook.txt | the picture in letters, the drawing; seven kolams, three of them not good | s1, s4 |
| samples/docs/PUZZLE.md, PLAY.md; samples/puzzles/arjun.txt | what is wrong in an answer; the keys | s2 |
| samples/docs/MAKE.md | one solution, no clue too many, stars | s3 |
| samples/books/first-test.txt | twelve puzzles with `stars:` | s4, s6 |
| samples/notes/street.txt; samples/puzzles/street-*.txt | guesses; 16, 20 and 24 rows | s5 |
| samples/notes/stars.txt | why the stars go | s6 |
| samples/docs/STEPS.md | count, loop, try | s7 |
| samples/docs/PULLI.md; samples/notes/lakshmi.txt | other shapes | s8 |
| samples/docs/BOOK.md; samples/notes/school.txt; samples/books/schools.plan | when two sheets are the same | s9 |
| samples/docs/MARK.md; samples/typed/; samples/books/returned.txt | what volunteers type | s10 |
| check_inputs/tools/kolam.py | model, solver and judge: solutions, clues, drawings, paths, books | all |
| check_inputs/tools/sheetcheck.py | reads a PDF sheet | s4, s6, s8 |
| check_inputs/s1..s10/ | kolams, answers, keys, puzzles and plans she never saw | all |
| truth/ | expected texts | all |
