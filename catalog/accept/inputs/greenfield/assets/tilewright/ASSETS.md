# tilewright assets: Gerald's puzzles, games and docs/

Everything is own work (CC0), nothing is downloaded. The pentominoes, the chessboard without two corners (Max Black, 1946) and tiling with bars are common knowledge, drawn anew; Gerald and Maisie are invented.

- `python3 gen/make_files.py [OUTDIR]` writes all puzzles and games.
- `python3 gen/make_certs.py [OUTDIR]` writes `check_inputs/certs/`, right and wrong certificates, and `truth/`, with `check_inputs/tools/tcheck.py` and not with the reference. The numbers for the twelve pentominoes are the published ones (2339, 1010, 2, 65).
- `gen/refwright.cpp` and `gen/tilecheck.c` are a reference for the program and its checker. They made nothing in `truth/` or `certs/`.
- `tcheck.py` reads puzzles in its own way (turns in the plane instead of cube coordinates), checks coverings and every step of a proof, plays a game, kills a search at chosen moments and goes on.

| File | What it is | Session |
|---|---|---|
| `samples/docs/PUZZLE.md`, `samples/garden.tile`, `twelve.tile`, `stairs.tile` | a puzzle as drawn | s1 |
| `samples/docs/COUNT.md`, `samples/long.tile`, `domino.tile` | how many ways | s2 |
| `samples/docs/CERT.md`, `samples/small/` | certificates | s3 |
| `samples/docs/GRIDS.md`, `samples/honey/` | hexagons and triangles | s4 |
| `samples/docs/SHORTER.md`, `samples/book/` | colour and seen | s5 |
| `samples/docs/TABLE.md`, `samples/games/` | the table and two games | s6 |
| `samples/docs/STATE.md`, `samples/week.tile` | going on after a kill | s7 |
| `samples/docs/NOHINT.md` | `hint` goes | s8 |
| `samples/docs/WORKERS.md` | several at once | s9 |
| `samples/docs/NEAREST.md`, `samples/near/` | the fewest empty cells | s10 |
| `check_inputs/` | other puzzles, games and certificates, the tool | checks |
