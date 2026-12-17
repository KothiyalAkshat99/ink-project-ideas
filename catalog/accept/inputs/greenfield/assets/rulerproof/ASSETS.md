# rulerproof assets: Tshering's lessons, tools, puzzles and docs/

Everything is own work (CC0), nothing is downloaded. The constructions are Euclid's, Ptolemy's and Descartes's, which belong to everybody; the people are invented.

- `python3 gen/make_files.py [OUTDIR]` writes all `.ruler`, `.puzzle`, key and move files.
- `python3 gen/make_truth.py [OUTDIR]` writes `truth/` with the machine in `check_inputs/tools/rcheck.py`, which works with 400 decimals and knows nothing of exact numbers.
- `gen/refruler.py` is a reference with exact numbers (a tower of square roots). It made nothing in `truth/`; both agree on every file.
- `rcheck.py` reads exact values, checks every step of a proof against the reasons in docs/PROOF.md, works out counterexamples, and counts what depends on a moved point.

| File | What it is | Session |
|---|---|---|
| `samples/docs/LANGUAGE.md`, `samples/first.ruler`, `flag.ruler` | the language, two constructions | s1 |
| `samples/docs/TOOLS.md`, `samples/basic.ruler`, `lesson.ruler` | own tools | s2 |
| `samples/docs/EXACT.md`, `samples/numbers.ruler`, `samples/exact/` | exact answers | s3 |
| `samples/docs/WRONG.md`, `samples/homework/`, `samples/near.ruler` | students' files | s4 |
| `samples/docs/MOVE.md`, `samples/lesson/` | moving a point | s5 |
| `samples/docs/BOARD.md`, `samples/play.ruler`, `samples/keys/first.txt` | the board | s6 |
| `samples/docs/PROOF.md`, `samples/prove/` | proofs and counterexamples | s7 |
| `samples/docs/NONEAR.md` | `near` goes | s8 |
| `samples/docs/LONG.md`, `samples/long/` | long constructions | s9 |
| `samples/docs/PUZZLE.md`, `samples/puzzles/`, `samples/friday/` | Friday puzzles | s10 |
| `check_inputs/` | other files of every kind, the tool | checks |
