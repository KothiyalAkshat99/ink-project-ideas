# tilewright — tiles, and a proof either way (C, terminal)

**Status:** more50 #30 · **Domain:** combinatorial search, certificates, puzzles · **Platform:** C command line and terminal; no network, no windows · **Hard milestones:**
H19@s3, H18@s5, H4@s7, H5@s9

**Persona:** Gerald Penhallow, 71, he, Nanaimo. He wrote compilers for thirty-one years and now cuts puzzle tiles from cedar in his shed. His humour is dry, his sentences are complete, and his pages read like a small language standard because that is what he did for a living. He knows C and logic very well. What he
underestimates is how fast the number of ways grows, and how much his granddaughter Maisie, nine, notices.

**Why this tool:** before he cuts a set he wants to know whether it covers the tray, and how many ways; he tries shapes all evening. And he does not believe a program that says no. It has to hand over something that a much smaller program can check.

**What exists:** Burr Tools (GPL) counts solutions in a window and gives no proof, solvers such as CaDiCaL (MIT) give proofs in a language about variables that nobody relates to a tile. Neither is a small C program that reads tiles as they are drawn, proves a no in steps about cells and colours that a person can
follow on paper, and lets one lay tiles by hand and says when it has gone wrong.

## Stack

C11, standard library, pthreads, CMake with Ninja. Two programs: `tilewright`, and `tilecheck` from one file of at most 600 lines. Hand-written: the drawings, turning on three grids, search, colourings, state on disk, the table.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | libc and pthreads only |
| Assets | PASS | drawings as text, written by a script |
| Testable | PASS | a certificate is checked whatever way it was found; numbers of ways are published or counted a second time |
| Reachable | PASS | `gen/refwright.cpp` and `gen/tilecheck.c` (54 long lines) pass every check |
| Size | PASS | about 0.1 MB |

## Assets

See `assets/tilewright/ASSETS.md`. His folder: `docs/` (a page per topic, with their sessions), puzzles, `small/`, `honey/`, `book/`, `games/`, `near/`.

## Product thinking

**Vision.** Draw it, ask, and get an answer that can be checked by somebody who does not trust you.

**Core model.** `Puzzle` (grid, tiles with their number, shape), `Placement` (tile, cells), `Situation` (covered cells, tiles left), `Step` (cell, colour, seen), `Certificate`, `State` (what is done so far), `Table` (laid tiles, the held one).

**Planted clashes.**
- **X1 (s1 → s4):** a cell is a row and a column and a turn exchanges them; on a honeycomb it does not.
- **X2 (s3 → s5):** the checker knows one kind of step, and then there are three, one of which refers to earlier ones.
- **X3 (s6 → s8):** `hint` is the key that makes the table pleasant, and the one that spoils it; old games have it.
- **X4 (s2 → s7):** a count is a number in memory, and the power fails.
- **X5 (s5 → s9):** `seen 12` depends on the order in which things were found, and several workers find them in any order.

**Done at month 10.** A drawer of puzzles with their certificates, and a table at which Maisie plays without help.

**Prompt guards.** C standard library and pthreads only, no solver, no window. `tilecheck.c` shares no code with the rest. No answer without a proof.

**Test surface.** `solve P`; `count P [--list] [--state F] [--workers N] [--stats]`; `prove P --out C`; `tilecheck P C`; `play P [--keys K --dump D]`; `convert P K`; `nearest P [--hole R,C] [--holes]`.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **Before he cuts** (add) | — | Gerald, a retired compiler engineer in Nanaimo, cuts puzzle tiles from cedar and wants to know before he cuts whether a set covers the tray. He draws tiles and tray with `#` in a text file, garden.tile is one, and `build/tilewright solve garden.tile` shows a way to cover it or says that there is none. He wants it in C without any library. What may stand in such a file and what is printed is in docs/PUZZLE.md; twelve.tile and stairs.tile are others. | another layout problem; drawing edges | `docs/PUZZLE.md`, `garden.tile`, `twelve.tile`, `stairs.tile` |
| 2 | **2339** (add) | — | for the twelve in 6 by 10 there are 2339 ways, he has known this number since 1960-something and would like to see it. `build/tilewright count twelve.tile` should say how many coverings there are, and how many are different if one does not count the same one turned round. docs/COUNT.md says what is the same. long.tile has exactly two. | one of each family; properties of a covering; statistics over all ways | `docs/COUNT.md`, `long.tile`, `domino.tile` |
| 3 | **He does not take its word** (add) | H19 | for small/three.tile the program says `cannot be covered`, and Gerald has tried it for an evening and thinks so too, but thirty-one years with compilers have taught him not to take a program's word. It should hand over a certificate, for yes and for no, and there should be a second, tiny program that checks it and shares nothing with the first. Both are specified in docs/CERT.md, and he would like to see `tilecheck small/three.tile three.cert` say `right`. | a proof for a person; size | `docs/CERT.md`, `small/three.tile`, `small/trees.tile` |
| 4 | **The bees' way** (refactor) | — | the neighbour keeps bees, and now the next tray shall be a honeycomb. In the code a cell is a row and a column and a turn exchanges them, he has looked, in five places. He wants this in one place, so that squares are one grid and hexagons another and nothing else in the program knows the difference; honey/flower.tile is the first. docs/GRIDS.md says how it is drawn, triangles can wait. The small checker must learn it as well, by itself. | a third grid through the same place; making tiles | `docs/GRIDS.md`, `honey/flower.tile`, `honey/roof.tile` |
| 5 | **One sentence** (optimise) | H18 | Max Black's chessboard without two opposite corners: one sentence says why 31 dominoes cannot cover it, and tilewright wrote for twenty minutes and filled his disk. He has extended the certificates by two kinds of steps, a colour and `seen`, in docs/SHORTER.md, with the number of steps he thinks decent for each puzzle in book/. Both programs need it, and tilecheck stays below 600 lines. | a reason in words; searching for a reason; memory | `docs/SHORTER.md`, `book/chess.tile`, `book/corner.tile`, `book/brook.tile` |
| 6 | **Sunday** (add) | — | on Sundays Maisie comes, who is nine, and she wants to lay the tiles herself and not read proofs. `build/tilewright play twelve.tile`: take a tile, push it about with the arrows, turn it, lay it down, take it back, and below it stands whether it can still be finished. A hint if she is stuck. docs/TABLE.md describes the screen. So that he can look at her game afterwards the keys can also come from a file, with all screens written to another: games/monday.txt. | recording; colour; a game from the same parts | `docs/TABLE.md`, `games/monday.txt`, `games/path.txt` |
| 7 | **The storm** (reliability) | H4 | the storm on Thursday took the power, and with it a count that had been running for four days. From now on such a search has to save itself from time to time and go on where it was. He has written down in docs/STATE.md what he expects, also how he can pull the plug on purpose at a chosen moment, because he is going to. week.tile is a small one for trying it out. | recognising a state; estimating a search tree; splitting work | `docs/STATE.md`, `week.tile` |
| 8 | **Maisie and the key** (remove) | — | Maisie has found out that one can finish any puzzle by pressing `hint` twelve times, and she has not laid a tile herself for two Sundays. She says herself that it is boring. The key goes, entirely, not hidden behind a switch, because she finds switches. docs/NOHINT.md. Whether it can still be finished may stay. There is a new word for laying a tile on given cells, so that old games can be kept. | old data keeps its meaning; helping without solving; measuring difficulty | `docs/NOHINT.md`, `games/monday.txt`, `twelve.tile` |
| 9 | **Eight cores and one answer** (optimise) | H5 | his son-in-law gave him a computer with eight cores and tilewright uses one of them. `--workers 8` should use them all, for solving, counting and proving. But he compares certificates with `cmp`, and a program whose output depends on the weather is not finished, in his opinion; he once looked for such a thing in a linker for a whole winter. docs/WORKERS.md is short. | uneven work; ending cleanly | `docs/WORKERS.md`, `week.tile`, `book/corner.tile` |
| 10 | **As close as it gets** (add) | — | the bathroom is five by five and the tiles that he has left are all of four cells. It cannot be covered, that he sees without a program. But how close can one get? `build/tilewright nearest near/tiles.tile` shall say how few cells stay empty, with a way to do it, and fewer must really be impossible. docs/NEAREST.md, first paragraph. | cells given in advance; all answers at once; turning the question round; proofs for a minimum | `docs/NEAREST.md`, `near/tiles.tile` |

Shape: a path to the shed; a number he has known since 1960; a proof one can check, the first hard beat; honeycombs; one sentence instead of a book; the table for Sundays; a storm; a key that did too much; a computer with several cores; and how close one can get.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Before he cuts (add)
**Turn-1 intent:** Gerald, a retired compiler engineer in Nanaimo, cuts puzzle tiles from cedar and wants to know before he cuts whether a set covers the tray. He draws tiles and tray with `#` in a text file, garden.tile is one, and `build/tilewright solve garden.tile` shows a way to cover it or says that there is none. He wants it in C without any library. What may stand in such a file and what is printed is in docs/PUZZLE.md; twelve.tile and stairs.tile are others.
**Fixtures:** `docs/PUZZLE.md`, `garden.tile`, `twelve.tile`, `stairs.tile`
**Hidden checks:** eight puzzles, each covering checked cell by cell: tiles in pieces, tiles that may not be turned over, numbers of tiles, 99 cells; four files with a mistake, by line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | drawings, turns, search |
| 2 | B? | a tile with `noflip` lies there turned over | which turns are allowed |
| 3 | add | a cutting plan: all tiles of the set on a board of cedar so many cells wide, with little waste, and the length of the saw cuts (no spec) | another layout problem |
| 4 | M | when tiles of one name lie side by side he cannot see where one ends: thin lines between them, with the signs for frames (no spec) | drawing edges |
| 5 | Q | how long will it take for a tray twice as large (explain only, honestly) | growth |
| 6 | T | his own seven puzzles as tests | unit tests |
| 7 | wrap | README, one page, complete sentences | — |

### S2 — 2339 (add)
**Turn-1 intent:** for the twelve in 6 by 10 there are 2339 ways, he has known this number since 1960-something and would like to see it. `build/tilewright count twelve.tile` should say how many coverings there are, and how many are different if one does not count the same one turned round. docs/COUNT.md says what is the same. long.tile has exactly two.
**Fixtures:** `docs/COUNT.md`, `long.tile`, `domino.tile`
**Hidden checks:** the published numbers for three trays; smaller ones with several tiles of one kind and with one that may not be turned over, counted a second time; none; (turn 3) the list: one of each family, no two from the same.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | counting, families |
| 2 | C? | 9356 divided by 4 is 2339, but for another tray the division leaves a rest | coverings that look the same when turned |
| 3 | add | he wants to have them all on paper, `--list`, last paragraph | one of each family |
| 4 | add | which is the prettiest: by his own measures, no point where four tiles meet, longest straight line through the tray, fewest (no spec) | properties of a covering |
| 5 | add | which tile can lie on the corner cell, and in how many of the ways: a table per cell and tile (no spec) | statistics over all ways |
| 6 | T | the numbers from his old notebook | tests with known numbers |
| 7 | wrap | README: counting | — |

### S3 — He does not take its word (add)
**Hard part:** a yes is easy to check; a no has to become a list of cases that is complete, in an order laid down to the letter, so that a program which knows nothing about searching can follow it and find every gap. And this program must not believe anything. Gerald sees it fail as: the proof skips a way, and his
checker says right; a tile is used once too often; the checker shares the code for turning tiles with the program, and both are wrong in the same way. The check follows every step with its own list of ways, and gives the project's checker wrong certificates.
**Turn-1 intent:** for small/three.tile the program says `cannot be covered`, and Gerald has tried it for an evening and thinks so too, but thirty-one years with compilers have taught him not to take a program's word. It should hand over a certificate, for yes and for no, and there should be a second, tiny program that checks it and shares nothing with the first. Both are specified in docs/CERT.md, and he would like to see `tilecheck small/three.tile three.cert` say `right`.
**Fixtures:** `docs/CERT.md`, `small/three.tile`, `small/trees.tile`
**Hidden checks:** HARD H19: certificates for six puzzles, followed step by step; tilecheck.c alone, at most 600 lines, compiled by itself, with three right and five wrong certificates that others made.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | complete cases, a checker that believes nothing |
| 2 | B? | `wrong: line 1` for a certificate that was saved on a computer with other line ends | reading carefully |
| 3 | add | the proof to read: as an outline with drawings, cases with the same end put together, on paper for his friend who was a judge (no spec) | a proof for a person |
| 4 | T | break it on purpose: change every line of a right certificate in every way one can think of, and the checker has to say wrong each time, or the change was harmless and it should be said why (no spec) | testing a checker |
| 5 | support | a certificate of 80 megabytes: the checker should read it once, line by line, with little memory (no spec) | size |
| 6 | Q | who checks the checker (explain only; he has his own answer and wants to hear another) | trust |
| 7 | wrap | README: certificates | — |

### S4 — The bees' way (refactor)
**Turn-1 intent:** the neighbour keeps bees, and now the next tray shall be a honeycomb. In the code a cell is a row and a column and a turn exchanges them, he has looked, in five places. He wants this in one place, so that squares are one grid and hexagons another and nothing else in the program knows the difference; honey/flower.tile is the first. docs/GRIDS.md says how it is drawn, triangles can wait. The small checker must learn it as well, by itself.
**Fixtures:** `docs/GRIDS.md`, `honey/flower.tile`, `honey/roof.tile`
**Hidden checks:** four honeycombs: coverings, proofs, the number of ways, one shifted by a column, one with a cell between the cells; the checker; squares as before; (turn 3) triangles.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one place for the grid |
| 2 | B? | a tile can be turned only by half turns | six turns |
| 3 | add | triangles, second half of the page, for the roof of the beehive | a third grid through the same place |
| 4 | add | which tiles are there at all: every different tile of four, five or six cells on each grid, as a file to start from (no spec) | making tiles |
| 5 | Q | would cubes fit into it (explain only) | what the one place promises |
| 6 | T | numbers of tiles with n cells that are known: 5, 12, 35 and 7, 22, 82 | tests with known numbers |
| 7 | wrap | README: grids | — |

### S5 — One sentence (optimise)
**Hard part:** whoever only tries cases needs a book to say why a chessboard without two corners cannot be covered by dominoes. The program has to look for colourings, also inside when some tiles lie already, to see that a situation is one it has buried before, perhaps turned round, and to ask about the right cell
first. And everything has to be written so that the checker can follow. Gerald sees it fail as: book/chess.tile gives a proof of megabytes; it is short and the checker rejects it, or worse, accepts a colouring that proves nothing. The check counts steps in proofs that it has verified.
**Turn-1 intent:** Max Black's chessboard without two opposite corners: one sentence says why 31 dominoes cannot cover it, and tilewright wrote for twenty minutes and filled his disk. He has extended the certificates by two kinds of steps, a colour and `seen`, in docs/SHORTER.md, with the number of steps he thinks decent for each puzzle in book/. Both programs need it, and tilecheck stays below 600 lines.
**Fixtures:** `docs/SHORTER.md`, `book/chess.tile`, `book/corner.tile`, `book/brook.tile`
**Hidden checks:** HARD H18: nine shapes, proofs with at most 10 to 20,000 steps, each step verified (reference 1 to 4,828); colourings and `seen` right and wrong for the checker, with steps that refer to themselves or to something else.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | colourings, symmetry, memory |
| 2 | B? | `seen 1` in the third step is accepted | unfinished steps |
| 3 | add | draw the colouring that did it, and write the sentence: "every T covers an odd number of black cells, there are 25 of them" (no spec) | a reason in words |
| 4 | add | find colourings by itself: weights for the cells, from equations, where the usual ones do not help (no spec) | searching for a reason |
| 5 | L | it takes 900 megabytes for brook: what can be forgotten without making the proof longer (no spec) | memory |
| 6 | Q | are there shapes where no colouring helps (explain only, with an example) | limits |
| 7 | wrap | README: how it finds short proofs | — |

### S6 — Sunday (add)
**Turn-1 intent:** on Sundays Maisie comes, who is nine, and she wants to lay the tiles herself and not read proofs. `build/tilewright play twelve.tile`: take a tile, push it about with the arrows, turn it, lay it down, take it back, and below it stands whether it can still be finished. A hint if she is stuck. docs/TABLE.md describes the screen. So that he can look at her game afterwards the keys can also come from a file, with all screens written to another: games/monday.txt.
**Fixtures:** `docs/TABLE.md`, `games/monday.txt`, `games/path.txt`
**Hidden checks:** screens of four games: holding, pushing against the edge, turning at the edge, laying where it does not fit, taking back, hints (until s8), can or cannot be finished; a word it does not know.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a tile in the hand, keys, dump |
| 2 | C? | "cannot be finished" comes after four seconds, and she has gone on already | answering while she plays |
| 3 | add | write her game down as she plays, with the time of each key, and play it back as fast as she was (no spec) | recording |
| 4 | add | colours in the terminal, one per tile, with letters for his friend who does not see red (no spec) | colour |
| 5 | add | two players take turns, who cannot lay a tile has lost, and the computer as second one, not too good (no spec) | a game from the same parts |
| 6 | T | Monday's game as a test | keys as tests |
| 7 | wrap | README: the table, for a nine-year-old | — |

### S7 — The storm (reliability)
**Hard part:** a count that runs for a week has to survive a kill at any moment, in the middle of writing too, and the two numbers at the end have to be as if nothing had happened: nothing counted twice, nothing left out, families included. Gerald sees it fail as: it starts again from zero; 2340; a file of length 0 after
the power cut; it goes on with the state of yesterday's puzzle. The check kills it at the first, second, up to the seventh moment, over and over, until it is finished, and compares numbers and nodes.
**Turn-1 intent:** the storm on Thursday took the power, and with it a count that had been running for four days. From now on such a search has to save itself from time to time and go on where it was. He has written down in docs/STATE.md what he expects, also how he can pull the plug on purpose at a chosen moment, because he is going to. week.tile is a small one for trying it out.
**Fixtures:** `docs/STATE.md`, `week.tile`
**Hidden checks:** HARD H4: two searches killed 10 to 50 times, also half way through writing: same numbers, same nodes, at most the last piece done again, no files left over, finished ones answered at once; (turn 3) states that are damaged or of another puzzle.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | state, whole files |
| 2 | C? | it saves every second now and is a third slower | how often |
| 3 | support | he gave it the state of another puzzle, and it went on; fifth line of the page | recognising a state |
| 4 | add | how long still: a guess from what is done, with how sure it is, that does not jump about (no spec) | estimating a search tree |
| 5 | add | share it: cut a search into ten files for ten computers of the seniors' club, and put the answers together, each with what it covers so that none is missing or double (no spec) | splitting work |
| 6 | Q | what if the disk lies about having written (explain only) | limits |
| 7 | wrap | README: long searches | — |

### S8 — Maisie and the key (remove)
**Turn-1 intent:** Maisie has found out that one can finish any puzzle by pressing `hint` twelve times, and she has not laid a tile herself for two Sundays. She says herself that it is boring. The key goes, entirely, not hidden behind a switch, because she finds switches. docs/NOHINT.md. Whether it can still be finished may stay. There is a new word for laying a tile on given cells, so that old games can be kept.
**Fixtures:** `docs/NOHINT.md`, `games/monday.txt`, `twelve.tile`
**Hidden checks:** a game with hints is refused with line and sentence; the new word with tiles that do not fit; other games as before; (turn 3) old games are converted, and all screens are as they were.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a key and everything that served only it |
| 2 | B? | `lay` takes a tile of which there is none left | the same rules as by hand |
| 3 | support | her old games shall still run: `convert`, third point | old data keeps its meaning |
| 4 | add | instead of a hint a question back: which cell is the hardest now, without saying why (no spec) | helping without solving |
| 5 | add | puzzles for her age: from easy to hard, by how many wrong ways there are that look right at first (no spec) | measuring difficulty |
| 6 | wrap | a note for Maisie, and the changelog | — |

### S9 — Eight cores and one answer (optimise)
**Hard part:** several workers find things in another order each time, and yet the covering, both numbers, the nodes and every byte of the certificate, with its step numbers in `seen`, have to be the same for one worker and for eight, also after a kill and with another number of them. Gerald sees it fail as: two runs give
two certificates, both right; 9355 on some days; with eight workers it is slower than with one. The check compares bytes for 1, 2, 3 and 8 and continues searches with other numbers.
**Turn-1 intent:** his son-in-law gave him a computer with eight cores and tilewright uses one of them. `--workers 8` should use them all, for solving, counting and proving. But he compares certificates with `cmp`, and a program whose output depends on the weather is not finished, in his opinion; he once looked for such a thing in a linker for a whole winter. docs/WORKERS.md is short.
**Fixtures:** `docs/WORKERS.md`, `week.tile`, `book/corner.tile`
**Hidden checks:** HARD H5: four puzzles with 1, 2, 3 and 8 workers: numbers, nodes, covering and certificate byte for byte; a search killed with two, continued with five and one.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | fixed pieces, results in order |
| 2 | C? | counting is seven times as fast, proving not at all | what can be divided |
| 3 | L | some pieces take a minute and most a millisecond: cut the large ones again, without changing any byte (no spec) | uneven work |
| 4 | T | a test that shuffles which worker gets what, a hundred times | provoking races |
| 5 | support | stop with Ctrl-C: all workers come to rest, state saved, one line about how far it is (no spec) | ending cleanly |
| 6 | Q | why can `seen 12` not be found by two workers at once (explain only) | order and proofs |
| 7 | wrap | README: workers | — |

### S10 — As close as it gets (add)
**Turn-1 intent:** the bathroom is five by five and the tiles that he has left are all of four cells. It cannot be covered, that he sees without a program. But how close can one get? `build/tilewright nearest near/tiles.tile` shall say how few cells stay empty, with a way to do it, and fewer must really be impossible. docs/NEAREST.md, first paragraph.
**Fixtures:** `docs/NEAREST.md`, `near/tiles.tile`
**Hidden checks:** seven puzzles, also a chessboard and a honeycomb, with the fewest empty cells, each covering checked; (turn 3) cells that have to stay empty; (turn 4) the map of cells that can.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | the least, and not only what was found |
| 2 | B? | it says 1 for a tray that can be covered | zero first |
| 3 | add | the drain is in one corner: `--hole` | cells given in advance |
| 4 | add | and for the new tray, where may the hole be at all: the map at the end of the page | all answers at once |
| 5 | add | what would he have to cut: the one tile that is missing to cover it, the smallest, or the set with the fewest different tiles that does (no spec) | turning the question round |
| 6 | support | a certificate for "fewer is impossible", with the steps that exist already (no spec) | proofs for a minimum |
| 7 | wrap | README for the whole, and a page for whoever gets the shed | — |

## Concerns

- The number of steps is counted in certificates that the tool has verified, so it cannot be made up. Nodes are counted by the program; the check only asks that they do not depend on kills or workers.
- The bounds in docs/SHORTER.md are 3 to 13 times what the reference needs. A search that asks about the wrong cells first may miss them with the same rules, which is the point.
- Two searches of some millions of nodes are killed again and again; on a slow computer with a slow program this takes minutes, the limit per check is 400 seconds.
- The reference for the main program is written in C++, the one for the checker in C.
- Mistakes tried and caught: no symmetry, no memory, no colours, text after the end accepted, state written in place, any state accepted, a count lost between workers, the first hint that fits, one hole taken for granted.
