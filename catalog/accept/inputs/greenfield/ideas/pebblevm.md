# pebblevm — a small console that never existed: its machine, its language, and a debugger that walks backwards (Rust, command line and terminal)

**Status:** more50 card #17 (2026-12-16) · **Domain:** virtual machines, compilers, developer tools · **Depth:** 5/5 · **Platform:** one command-line program; games are text sources or cartridge files, the screen is 64 x 48 characters or a file; no window, no web ·
**Hard milestones:** H12@s3, H20@s5, H8@s7, H3@s9

**Persona:** Zodwa Nkabinde, 21, she, Durban. Third year computer science; she failed the architecture course once because she kept asking why, and passed it the second time for the same reason. To understand a computer she wants to have made one. She asks short questions, often three in a row, says "wait, why?" to answers that were meant to end a conversation, and is happy for a day
when something turns out stranger than she thought. She designs on paper and is proud of her tables; what is not in the table she considers obvious, and then it is not.

**Why now:** the Pebble exists in a squared notebook since March, and her cousin Lwazi has asked to play on it.

**What exists and why this is something else:** CHIP-8 interpreters are the usual first console, with a machine others designed; PICO-8 is a beautiful fantasy console, closed and with a high-level language only; rr records real programs and is enormous. This one is her own machine from its instruction table up, with an exact clock, a compiler and a debugger in which the past is as reachable as the next step, small enough to be read in an evening.

**Place, concretely:** (1) Games travel on memory sticks between the university and her old school in Umlazi, where the computer room has no internet and twenty different old machines: that is why a frame has to be the same everywhere, why cartridges have a checksum (s2, s3), and why sixty old ones cannot be called back (s9).
(2) The contest is in that computer room, in one afternoon between two power cuts: tapes get recorded on any machine and are checked later, all at once, on hers (s10). (3) Her first game is the surf off the beachfront (s2). Zodwa, Lwazi, Ayanda and the others are invented.

## Stack

**Language / toolchain:** Rust 1.100, standard library only, no crates, `cargo build --offline`, `cargo test`.

## Assets

Listed one by one in `assets/pebblevm/MANIFEST.json`. In the project folder: `docs/<topic>/`, each with its session, `games/` (s1 a first one, s2 `surf.s`, s7 `bounce.pip`), `tapes/` (s2). Her pages are the machine: tables of instructions, cycles, formats.
`gen/pebble.cpp` is an independent reference of everything; `gen/pipwalk.py` runs Pip from its text without any console, so that the truth for s7 and s8 does not come from a compiler, and both must agree.

## Product thinking

**Vision.** A computer that a person can know completely. Every question "why is this so?" has an answer inside, and the debugger is the place where one asks.

**Who uses it.** Zodwa; people who write games in an assembler for fun; a class of fifteen-year-olds who have one afternoon.

**Core domain model.** `Machine` (registers, memory, clock, random number: nothing else), `Version` of the console, `Source`, `Cartridge`, `Tape` (everything that comes from outside), `Moment` (the number of instructions done), `Snapshot`, `Pip` source with a map from code to lines and variables.

**Hard technical cores.**
- A clock without exceptions: the instruction that goes over, the debt, the frames a `fill` eats (H12).
- Twenty million moments, each reachable, in 100 MB (H20).
- A compiler whose code knows at every moment which line it is and where each variable lives (H8), also after it has become clever (s8).
- A second console in the same program, and the first one with all its accidents (H3).

**Planted clashes (X).**
- **X1 (s1 → s3): "until wait".** The first machine runs to the next `wait`, however long it takes; then time gets a price.
- **X2 (s4 → s5 → s6): `set`.** To change a register is the most natural wish in a debugger, until there is a way back over it.
- **X3 (s1 → s9): "numbers that are not in the table do nothing".** She calls it room. Then she needs the room, and an old game lives in it.
- **X4 (s7 → s8): one line, one piece of code.** Good code moves things around, and the debugger has promised lines and variables.

**Done at month ten.** `pebble` assembles, compiles, plays, records, profiles, debugs in both directions, runs two consoles, and tells a class who has won.

**Taste.** The games, their colours, the words of the messages. The machine itself is hers and exact.

**Test surface.** `pebble run GAME --frames N [--keys F] [--state] [--stats] [--vars] [--screen F] [--plain]`, `pebble pack GAME --title T --out F`, `pebble profile`, `pebble debug GAME --script F [--keys F] [--stats]`, `pebble cost`, `pebble habits`, `pebble contest DIR [--table]`; GAME is `.s`, `.cart` (s2) or `.pip` (s7). Refusals: exit 2 and FILE:LINE:; a fault: exit 3.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **A console that does not exist** (add) | — | Zodwa studies computer science and has designed a small game console on squared paper that nobody will … | her own typing errors: all of them at once, with the lines, not one after the other; `pebble play GAME`: live in the terminal, two dots in one character, coloured, 60 frames a second, with … | docs/machine/, games/dot.s |
| 2 | **What did he press?** (support) | — | Lwazi played SURF for an hour on his phone's terminal and then said "at some point it got stuck", and that … | `play` writes such a tape by itself, also when one stops it with ctrl-c; Lwazi has no source and does not want one: a cartridge, one file, with a title, that notices when the …; a small second game of her choice, forty lines, to see whether the machine is any fun | docs/tapes/, games/surf.s, tapes/ |
| 3 | **8000 cycles** (reliability) | H12 | at the university SURF is too fast and at her old school it is too slow, because a frame simply takes what … | her own game is at 7600 in a bad frame. Where does it go? By label, the most expensive first; a hundred thousand frames for a test take too long; the machine may be as fast as it likes, as long as …; draw() of SURF paints the whole sea every frame; she has an idea how not to, but does it look the same? | docs/clock/ |
| 4 | **Looking inside** (add) | — | the board in SURF jumps by two sometimes, and all she can do is stare at the source and guess. First step: … | in the terminal: registers, the next ten instructions and the screen next to each other, one key for a step; what if I had nine lives now? `set` for registers, memory and pc; `break X if r0 > 60` | docs/debug/ |
| 5 | **Backwards** (add) | H20 | the moment a bug shows is never the moment it happened, and she always arrives too late; then she starts … | "who has put a 3 there?": `who ADDRESS`; `back 1` twenty times in a row feels sticky | docs/back/ |
| 6 | **One past** (remove) | — | with `set` she gave herself nine lives, went back over it, forwards again, and died with three; and Ayanda … | but nine lives she still wants to try: a line `poke` on the tape, then it belongs to the game; what is different with and without the poke? `pebble compare TAPE1 TAPE2 GAME`: the first frame in which …; the debugger must not be able to write into the machine at all; can Rust say that for her? | docs/recorded/ |
| 7 | **Pip** (add) | H8 | her cousin's friends will not learn 43 instructions, and she is tired of them herself. She has thought up … | she forgets `end` all the time: mistakes with lines, all at once, and one mistake must not make ten; SURF again, in Pip. Is the language good enough for it, and what is missing that really hurts?; the dots of a small picture in the source, rows of letters between `picture` and `end`, and `draw(name, x, … | docs/pip/, games/bounce.pip |
| 8 | **Cycles are the currency** (optimise) | — | SURF in Pip is late in every second frame, and by hand it was not. What comes out of the compiler pushes … | and in her own programs, which line is expensive? `pebble cost`; it must stay readable; she has to explain this in front of a class. What goes out again because it is not … | docs/fast/ |
| 9 | **Pebble 2** (refactor) | H3 | she has learned a lot, and the Pebble 2 is in the notebook: a larger screen, 16000 cycles, two new … | of the sixty, which live on something that was never meant? `pebble habits`; SURF 2 with the large screen; `pebble port GAME.s`, which says line by line what one has to think about | docs/machine2/ |
| 10 | **The contest** (support) | — | one afternoon in the computer room of her old school, two games, twenty machines without a network, and … | the wall: places per game, each player once; the winner's game, to be shown to all on the projector: `pebble replay FILE.rec`, with the name and the …; half a page for each player to take home: the game as ten small screens, the best moment marked | docs/contest/ |
<!-- /roadmap -->

Shape: a machine out of a notebook (s1), and at once somebody else plays it, so that what he did has to be known (s2, support). Then it gets a heart that beats the same everywhere (s3, reliability, hard). Two sessions for looking inside, forwards and then backwards (s4, s5, hard), and what does not fit to a past goes (s6, remove). A language with its own debugger (s7, hard),
then that language has to earn its cycles (s8, optimise). The second console moves in beside the first (s9, refactor, hard). And then one afternoon in a school (s10, support).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — A console that does not exist (add)
**Turn-1 intent:** Zodwa studies computer science and has designed a small game console on squared paper that nobody will ever build, the Pebble; to understand it she wants it to run: `pebble`, in Rust, only the standard library, offline, everything in the terminal and in files. First step: `pebble run games/dot.s --frames N` with `--state` and `--screen`, an assembler and the machine behind it, after docs/machine/MACHINE.md.
**Fixtures:** docs/machine/, games/dot.s.
**Hidden checks:** all ways to write a line; calls in calls and a stack round the corner; three long programs of every instruction; the random picture; numbers that do nothing; a division by zero and the state after it; (rule, turn 3) all mistakes with their lines.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | an assembler and a machine |
| 2 | Q | why does `0 - 1` count as larger than 5, and where would one see that in a game? | numbers without a sign |
| 3 | add | her own typing errors: all of them at once, with the lines, not one after the other | mistakes, collected |
| 4 | add | `pebble play GAME`: live in the terminal, two dots in one character, coloured, 60 frames a second, with the arrow keys | it is a console, no spec |
| 5 | B? | `jmp loop+4` lands in the middle of nowhere | labels with a sum |
| 6 | wrap | a picture of memory and the instruction table in the README, as in her notebook | — |

### S2 — What did he press? (support)
**Turn-1 intent:** Lwazi played SURF for an hour on his phone's terminal and then said "at some point it got stuck", and that is all she knows. What he pressed has to be something one can send. First step: `--keys FILE`, a tape with the keys for each frame, as docs/tapes/TAPES.md says, so that `run` plays the same game again; games/surf.s is the game.
**Fixtures:** docs/tapes/, games/surf.s, tapes/.
**Hidden checks:** 1500 frames of surf and two smaller ones with tapes, state and screen exact; in which frame a key arrives and that a program may overwrite it; wrong keys and frames that go back, with the line; (rule, turn 3) cartridges byte for byte, damaged ones refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | input from a file |
| 2 | add | `play` writes such a tape by itself, also when one stops it with ctrl-c | what happened is kept, no spec |
| 3 | add | Lwazi has no source and does not want one: a cartridge, one file, with a title, that notices when the memory stick has damaged it | packing, checking |
| 4 | Q | why a sum, and which damage does it not see? | what a check is worth |
| 5 | add | a small second game of her choice, forty lines, to see whether the machine is any fun | the machine in use, no spec |
| 6 | wrap | how to send me a bug, for Lwazi | — |

### S3 — 8000 cycles (reliability)
**Hard part:** one clock for all. She sees it fail as: on the school's machines the wave is slower; a frame that uses exactly 8000 counts as late; after a huge `fill` the game runs as if nothing had happened; keys arrive in another frame than at home. The check runs programs that end a frame on the cycle, one before and one after, fills that cost ten frames while keys come, and random programs of every instruction, and compares cycles, late frames, state and screen.
**Turn-1 intent:** at the university SURF is too fast and at her old school it is too slow, because a frame simply takes what it takes. A real console has a clock. First step: what every instruction costs, and 8000 cycles for a frame, as in docs/clock/CLOCK.md, with what is too much carried over, and `--stats`.
**Fixtures:** docs/clock/.
**Hidden checks:** HARD H12: cycles, late frames and the busiest frame, with state and screen, for five programs; (rule, turn 3) the profile by label.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | cycles, cuts, debt |
| 2 | Q | why not just drop what is too much? And what do real consoles do? | the reason for a rule |
| 3 | add | her own game is at 7600 in a bad frame. Where does it go? By label, the most expensive first | a profile |
| 4 | L | a hundred thousand frames for a test take too long; the machine may be as fast as it likes, as long as nobody can tell | speed without change |
| 5 | M | draw() of SURF paints the whole sea every frame; she has an idea how not to, but does it look the same? | fewer cycles, same picture |
| 6 | T | a test in which a frame ends on each of the 8000 cycles once | borders, all |
| 7 | wrap | the table of costs in the README, and why each is what it is | — |

### S4 — Looking inside (add)
**Turn-1 intent:** the board in SURF jumps by two sometimes, and all she can do is stare at the source and guess. First step: `pebble debug GAME --script FILE`, with steps, frames, breakpoints, registers and memory, exactly as in docs/debug/DEBUG.md, so that she can look at it while it runs. Changing things from there is for later.
**Fixtures:** docs/debug/.
**Hidden checks:** scripts for surf, for a table of every instruction written back as text, for late frames, for labels and memory round the corner; (rule, turn 4) `set`, until s6.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a debugger with a script |
| 2 | B? | `run` from a breakpoint stays where it is | leaving a breakpoint |
| 3 | add | in the terminal: registers, the next ten instructions and the screen next to each other, one key for a step | looking while it runs, no spec |
| 4 | add | what if I had nine lives now? `set` for registers, memory and pc | changing things inside |
| 5 | add | `break X if r0 > 60` | stopping with a condition, no spec |
| 6 | Q | why does `call` cost 4 and `jmp` 2? Show her in the debugger what it does | the machine, explained by itself |
| 7 | wrap | the bug of the jumping board: cause and cure, with the script that shows it | — |

### S5 — Backwards (add)
**Hard part:** any moment of the past. She sees it fail as: a step back, and the random numbers are others than before; the keys are those of the frame after; after ten minutes of game the laptop has no memory left; a single step back takes a minute, because everything runs again from the start. The check goes to twenty million instructions and back to seven, compares registers, memory, keys and cycles at each stop, bounds memory at 100 MB and what is calculated again at 400,000.
**Turn-1 intent:** the moment a bug shows is never the moment it happened, and she always arrives too late; then she starts from the beginning and again steps once too often. First step: `back`, `back frame`, `back run` and `goto` in the debugger, every moment exactly as it was, however long ago, as docs/back/BACK.md describes.
**Fixtures:** docs/back/.
**Hidden checks:** HARD H20: a long script over frames, keys and breakpoints in surf; twenty million instructions with memory bounded; how much is calculated again; a breakpoint six million back; (rule, turn 4) who wrote a byte.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | every moment again |
| 2 | Q | does it really go backwards, or does it run forwards very cleverly? | the idea, honestly told |
| 3 | B? | back over a `wait`, and the cycles of the frame are 0 instead of 7411 | the whole state |
| 4 | add | "who has put a 3 there?": `who ADDRESS` | from an effect to its cause |
| 5 | C? | Lwazi says storing every change would be simpler than snapshots. Is it, and how large? | two designs, with numbers |
| 6 | L | `back 1` twenty times in a row feels sticky | many small steps |
| 7 | wrap | how a bug of SURF was found from its end to its beginning | — |

### S6 — One past (remove)
**Turn-1 intent:** with `set` she gave herself nine lives, went back over it, forwards again, and died with three; and Ayanda sent her a script that crashes nowhere but at Ayanda's. A past that can be changed in the middle is none. First step: `set` goes from the debugger, as docs/recorded/RECORDED.md says; old scripts still run, with a note where it stood.
**Fixtures:** docs/recorded/.
**Hidden checks:** an old script with `set` runs to its end and changes nothing; going back as before; `help` without it; (rule, turn 3) `poke` on the tape, forwards and backwards.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a command goes, scripts stay |
| 2 | Q | are there other ways from outside into a game? She wants a list, with proof | what the machine depends on |
| 3 | add | but nine lives she still wants to try: a line `poke` on the tape, then it belongs to the game | a change that is recorded |
| 4 | add | what is different with and without the poke? `pebble compare TAPE1 TAPE2 GAME`: the first frame in which both differ, and where | two pasts next to each other, no spec |
| 5 | refactor | the debugger must not be able to write into the machine at all; can Rust say that for her? | a rule the compiler keeps |
| 6 | wrap | one paragraph: why there is no `set` | — |

### S7 — Pip (add)
**Hard part:** a language one can debug as a language. She sees it fail as: `next` jumps from line 12 to line 15 and back; a variable of an inner block shows the value of the outer one; a function that calls itself shows the variables of the wrong call; `a - b - c` is calculated from the right. The check runs five programs against a walker that reads the text and knows no console, compares variables and screen at the end, and at more than a hundred stops the line and each variable that exists there.
**Turn-1 intent:** her cousin's friends will not learn 43 instructions, and she is tired of them herself. She has thought up a language with fewer words than that, Pip. First step: `pebble run games/bounce.pip` and `pebble debug` with the lines and variables of Pip, as in docs/pip/PIP.md, compiled for the console as it is.
**Fixtures:** docs/pip/, games/bounce.pip.
**Hidden checks:** HARD H8: order, strength, scopes, recursion, keys, fault; four scripts with `next`, `break LINE`, `vars`; no `main`; (rule, turn 3) twenty-one mistakes in one file, no more and no fewer.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a compiler with a map |
| 2 | Q | show her what `x = clamp(x + 2, LAST)` becomes, instruction by instruction | code made readable |
| 3 | add | she forgets `end` all the time: mistakes with lines, all at once, and one mistake must not make ten | going on after a mistake |
| 4 | M | SURF again, in Pip. Is the language good enough for it, and what is missing that really hurts? | the language in use |
| 5 | add | the dots of a small picture in the source, rows of letters between `picture` and `end`, and `draw(name, x, y)` | a word for pictures, no spec |
| 6 | C? | a friend says: no types, no language. Is he right? | her design, defended or not |
| 7 | wrap | Pip on one page, for people who have never programmed | — |

### S8 — Cycles are the currency (optimise)
**Turn-1 intent:** SURF in Pip is late in every second frame, and by hand it was not. What comes out of the compiler pushes and pops all day long. First step: the five programs in docs/fast/ under the cycles FAST.md allows them, with the same results, and the debugger still knowing each line and variable.
**Fixtures:** docs/fast/.
**Hidden checks:** five budgets, reached by general means: another program gets faster as well; variables and screens as before; lines and variables at more than fifty stops; the programs of s7; `--plain`; (rule, turn 3) cycles by line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | better code, same meaning |
| 2 | Q | which change brought how much, for each of the five? She wants to see it one by one | effects, measured |
| 3 | add | and in her own programs, which line is expensive? `pebble cost` | cycles by source line |
| 4 | B? | `dot()` is called 60 times a frame, and half of it is asking whether it is on the screen | a built-in on the hot path |
| 5 | T | two hundred random Pip programs, plain and fast, compared | compiled twice, compared |
| 6 | M | it must stay readable; she has to explain this in front of a class. What goes out again because it is not worth its lines? | enough is enough |
| 7 | wrap | the table: before, after, by hand | — |

### S9 — Pebble 2 (refactor)
**Hard part:** a new machine in the house of the old one. She sees it fail as: an old game uses number 0x61, which did nothing, and now it copies memory over its own code; division by zero, with which one game ended on purpose, no longer ends it; old games run twice as fast; late frames are gone and with them the slow motion everybody loved. The check plays four old cartridges, one of them written to live on such accidents, and compares state, screen, cycles and late frames with what they did before; and three programs for the new one.
**Turn-1 intent:** she has learned a lot, and the Pebble 2 is in the notebook: a larger screen, 16000 cycles, two new instructions. But sixty cartridges are out there on memory sticks, and they must never notice. First step: both consoles in one program, after docs/machine2/MACHINE2.md, where the cartridge (docs/tapes/cart.txt) decides which one it gets.
**Fixtures:** docs/machine2/.
**Hidden checks:** HARD H3: four old cartridges exactly as before, accidents included; two long random programs and the screen for the new one; its cartridge; new words refused in old sources; a version 3 refused; (rule, turn 3) which old games live on accidents.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | two machines, one program |
| 2 | Q | in how many places does the code ask "one or two?", and could it be one? | where the versions part |
| 3 | add | of the sixty, which live on something that was never meant? `pebble habits` | accidents, listed |
| 4 | add | SURF 2 with the large screen; `pebble port GAME.s`, which says line by line what one has to think about | moving on, as advice, no spec |
| 5 | T | the old cartridges with their tapes and final states go into the tests, for ever | old behaviour, nailed down |
| 6 | B? | `play` draws old games into a corner of the large screen | two sizes in the terminal |
| 7 | wrap | a letter to the owners of a Pebble 1 | — |

### S10 — The contest (support)
**Turn-1 intent:** one afternoon in the computer room of her old school, two games, twenty machines without a network, and the power goes at four. Everybody plays, saves a tape and writes down the score; who has won comes out later. First step: `pebble contest DIR`, which plays all the tapes again and says which scores are true, after docs/contest/CONTEST.md.
**Fixtures:** docs/contest/.
**Hidden checks:** eighteen tries: true, wrong, poked, faults, broken in six ways, the longest that is allowed; the cartridge plays as at home; (rule, turn 3) the table for the wall.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | scores, proved by playing |
| 2 | B? | one file comes from Windows, one is empty, one is a photograph; nobody may be lost because of it | files from an afternoon |
| 3 | add | the wall: places per game, each player once | a table with equal places |
| 4 | add | the winner's game, to be shown to all on the projector: `pebble replay FILE.rec`, with the name and the score running along | a game shown again, no spec |
| 5 | Q | could one cheat all the same? How would she do it? | the limits of a proof |
| 6 | add | half a page for each player to take home: the game as ten small screens, the best moment marked | something to keep, no spec |
| 7 | wrap | the afternoon's plan, for a teacher who does it without her | — |

## Concerns

- **Exact formats:** states, the debugger's line, cartridges and cost tables are compared exactly; every one of them is on her pages. Messages are free, only FILE:LINE: counts.
- **s1 before the clock:** the programs of s1 and s2 stay under 8000 cycles in each frame, so their truth holds before and after s3.
- **`set` (s4 → s6):** its spec accepts the answer of s4 or that of s6.
- **Truth for Pip** comes from `pipwalk.py`, which interprets the text; `gen/make.py` stops if the compiled reference disagrees at any stop.
- **Budgets of s8** lie 11 to 41 percent above a simple reference (registers as a stack, constants folded, compare and branch in one) and 9 to 39 percent below its plain code. A second compiler, `gen/plain_pip.py` (all through one register, the stack only for what is more than a number or a variable, shifts for powers of two), needs 57518, 471042, 22971, 65892, 255301 and 149441 cycles for fib, life, sieve, sort, stars and queens, 8 to 22 percent below the budgets, and leaves the same variables. They are absolute cycles of her machine and do not depend on the computer. queens.pip has a budget she does not name; FAST.md says that others will be tried.
- **`replayed`** is the product's own count; memory is measured from outside. A product that runs everything again and says otherwise would only be slow.
- **Copies of `surf.cart`** in two folders are intended: the contest folder must be complete.
