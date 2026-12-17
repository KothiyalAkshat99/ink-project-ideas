# cardcalc — the Kidlat K-61 of 1977, back from the flood, with its wrong digits (C, command line)

**Status:** more50 card #18 (2026-12-16) · **Domain:** emulation, retro computing, decimal arithmetic · **Depth:** 5/5 · **Platform:** one command-line program in C; keys as text, programs as text files, cards as small binary files, the printer's tape as a file; no window ·
**Hard milestones:** H10@s3, H13@s5, H4@s7, H20@s9

**Persona:** Edgardo Villaruel, 67, he, Quezon City. Retired electronics engineer. From 1978 to 1984 he repaired calculators at a bench in Raon, the street of electronics stalls in Quiapo, most of all the K-61, and later he looked after the machines of a bank. He writes long messages: what the repair shop smelled like, what his wife said, and somewhere in the middle, quite exactly, what he wants.
He does not think in software words; he says "the lamps", "the bench", "the red display". The manual he trusts almost like scripture, but where his pencil has corrected it, his pencil is right. Weak spot: he remembers more than is written down and says it late, and he has his own names for things that nobody else uses.

**Why now:** in September 2009 typhoon Ondoy put two metres of water into his house. The calculator was in the lowest drawer. A photocopy of the manual survived, some pages torn. This year a friend in Cebu found a machine that still runs, and there are eleven of them in a chat group who remember.

**What exists and why this is something else:** free emulators such as Free42 and nonpareil bring back well-known pocket calculators, mostly by running a dump of the original ROM or by doing the sums better than the original did. Here there is no ROM, only pages; the sums must be exactly as bad as they were, and the card, the printer and the battery belong to the machine.

**Place, concretely:** (1) The flood of 2009 is the reason for the project, and for the holes in the manual that he fills from memory (s1, s3, s7). (2) His programs are from there: jeepney fares at 13 pesos for four kilometres and 1.80 for each after, water by the cubic metre, the loans of a savings cooperative (s2, s5, s10). (3) Benjie in Cebu has a real machine; what Edgardo invents on his own stops working there (s4, s6). Edgardo, Benjie, the maker and the newsletter are invented.

## Stack

**Language / toolchain:** C (C17, GCC 13), CMake 3.28 and Ninja, only the standard library and POSIX files.

## Assets

Listed one by one in `assets/cardcalc/MANIFEST.json`. In the project folder: `docs/<topic>/`, each with its session, `keys/` (s1), `programs/` (s2), `cards/` (s4), `newsletter/` (s8). `gen/k61.cpp` is an independent reference, `gen/arith.py` the arithmetic a second time; both are only for trying the checks.

## Product thinking

**Vision.** Not a better calculator. The same one, down to the digit that was always wrong, so that an old program, an old tape and an old card mean what they meant.

**Who uses it.** Edgardo in the morning, with his electricity bill. Benjie, who compares with the real one. The club, who type in programs from a newsletter of 1977 to 1983. The cooperative, whose loan table was once made on it.

**Core domain model.** `Number` (sign, twelve digits, exponent), `Machine` (stack, LASTX, registers, display mode, the number being typed, the calls it remembers, the step it stands at), `Key` (a code and a number), `Program` (steps), `Side` and `Block` of a card, `Tape`, `Moment` (one key or step done).

**Hard technical cores.**
- Sums that are cut, with thirteen places, and logarithms from a table of eight numbers: right means wrong in the same way (H10).
- A tape that agrees with the manual to the blank, through half typed numbers, skipped steps, errors (H13).
- A card in which new and old blocks lie side by side, and a writer that may die at any moment (H4).
- A way back over millions of steps that brings back everything, cheap in memory and in work (H20).

**Planted clashes (X).**
- **X1 (s1 → s3): ordinary floating-point numbers.** They are good enough for two sessions, and then every sum has to go through something else.
- **X2 (s1 → s6): his own words for keys.** He asked for them; Benjie's machine does not have them, and `clear` meant two things.
- **X3 (s4 → s7): the card written in one go.** The service manual says in which order, and what is left when it stops.
- **X4 (s2, s5 → s9): everything only goes forward,** the tape first of all. Then he wants it to go back.

**Done at month ten.** `kidlat` presses keys, runs, traces, prints, reads and writes cards that the real one could have written, finds what is wrong in fifty-year-old listings, goes back, and makes a program fit that did not.

**Taste.** How a refusal is worded, how a help page reads to a man of 67, how a program is laid out when it is shortened: the product's. The checks read displays, digits, tapes, cards and the words that the pages fix.

**Test surface.** `kidlat keys "KEYS"|--file F [--all] [--prog P] [--card C].. [--tape T [--trace]]`, `kidlat inside "KEYS" [..]`, `kidlat card write C --side N --prog P|--keys K [--pull N] [--motor]`, `kidlat card list|look C`, `kidlat convert OLD --out NEW`, `kidlat check P..`, `kidlat same A B`,
`kidlat steps [--prog P] --script S [--stats]`, `kidlat shorten P --out Q`, `kidlat time "KEYS" [--prog P]`. Exits: 2 wrong input with FILE:LINE:, 3 a bad card, 4 no end, 5 pulled.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **The red display** (add) | — | Edgardo repaired programmable calculators of the type Kidlat K-61 for six years, and his own was lost in … | he forgets what is printed on the keys; he wants to write his own words, the list is in …; a picture of the keyboard in the terminal, so that he can show it at the club | docs/keys/, keys/monday.key |
| 2 | **A hundred steps** (add) | — | the keys feel right, and he has spent a morning only adding. But nobody bought this machine for adding, … | old_fare.prog is in his own words and its last line is a remark; it has to run like the other one and give …; subroutines: `GSB` and what RTN does then, docs/programs/calls.txt; the machine could remember three; a program of their own together: what does a full jeepney earn on a route, with passengers getting off at … | docs/programs/, programs/ |
| 3 | **As it calculated** (refactor) | H10 | Benjie in Cebu has a real one that still runs, and the two compared over the telephone for an hour. One … | on the bench they had a box with lamps that showed all digits of a register: `kidlat inside "KEYS"`, …; where is it worst? He wants three sums that a normal person might type and that go wrong where one can see …; is there still a place that calculates with the computer's own numbers? He would like to see none | docs/service/ |
| 4 | **A card in an envelope** (add) | — | a letter from Cebu with a strip of plastic in it, the size of a stick of chewing gum: Benjie sent a card. … | he has a tin with forty cards and no idea what is on them: `kidlat card list`, docs/cards/list.txt; a label to print and glue on: name, date, what A to E do, taken from the remarks in the .prog file; a card … | docs/cards/, cards/benjie.card |
| 5 | **The manual is right** (reliability) | H13 | the printer, which sat under the machine and smelled of warm paper. At the bench they never believed a … | `PRP`, which printed the whole program, docs/printer/list.txt; he had metres of that hanging on the wall; he wants to see the tape as a strip of paper in the terminal, with torn edges | docs/printer/ |
| 6 | **Only what is on the keys** (remove) | — | Benjie typed in a program that Edgardo had sent, and got stuck at the first line: the real machine has no … | he has two folders full of files in his words, and old_fare.prog, monday.key: `kidlat convert`, …; for himself a help by meaning: he types what he wants to do, "the thing with the square", and gets the key; is there anything left in the code that only the words needed? Only the list for the messages and for … | docs/legends/ |
| 7 | **The card is pulled** (reliability) | H4 | half of all machines that came to his bench with "card broken" had nothing at all: somebody had pulled the … | for the bench: `kidlat card look`, all blocks of both sides as a row of 1, 0 and -, docs/pulled/look.txt; pulled in the very last moment everything is there, and the machine says ERROR 3; he would not change the … | docs/pulled/ |
| 8 | **Ang Kidlat** (support) | — | the owners had a newsletter from 1977 to 1983, typed and copied, "Ang Kidlat", and people from the group … | the ones that are wrong: what did the author mean? For each a correction with a reason, as a proposal, the …; two people sent the same program, he believes: `kidlat same`, docs/newsletter/same.txt | docs/newsletter/, newsletter/ |
| 9 | **Back, and I mean back** (add) | H20 | `BST`, back step, moved the pointer and nothing else; he has been annoyed by it since 1978. If he may wish … | the question of his whole working life: who changed register 05? `when 05`, docs/steps/when.txt; the same without a script: he sits there and types, and sees machine and tape beside each other in the …; the loan program with a wrong month in it that he has prepared himself; find it together, going back | docs/steps/ |
| 10 | **A night with a pencil** (optimise) | — | 1980, the loan table for the cooperative: it printed everything, had 111 steps, and the machine has a … | he remembers it as slow, and liked that: `kidlat time`, docs/short/time.txt; shorter is often slower; for the loan table, what did the saving cost, and where would he rather keep the …; a list of what was done, in his words, "the same ending twice, steps 41 and 77", so that he could have … | docs/short/ |
<!-- /roadmap -->

Shape: the machine under the fingers, then its memory (s1-s2). Before anything else is built on them, the sums are made honest, which means wrong (s3, refactor, hard). The outside world arrives: cards (s4) and a printer that has to agree with a book (s5, reliability, hard). One thing of his own goes again (s6, remove), and the card learns what happens when it is pulled (s7, reliability, hard). The club's old programs get looked through (s8, support).
Then the one thing the real one never had, a true way back (s9, hard), and at the end the sport of those years: a program that does not fit, made to fit (s10, optimise).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — The red display (add)
**Turn-1 intent:** Edgardo repaired programmable calculators of the type Kidlat K-61 for six years, and his own was lost in the flood of 2009; a photocopy of the manual is left, and he wants the machine back as a program in C with CMake, nothing else needed, in the terminal, offline. First step: the keyboard. `kidlat keys "2 ENTER 3 +"` presses keys and prints what the red display would show, as in docs/keys/KEYS.md, also from a file and key by key. Cards, programs and the printer come later.
**Fixtures:** docs/keys/, keys/monday.key.
**Hidden checks:** sixty rows of keys: typing, stack, LASTX, storage, display modes, errors; an electricity bill from a file, key by key; a key that does not exist; (rule, turn 3) his own words for keys, until s6.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | keys, stack, display |
| 2 | B? | he typed a number after CLX and the stack went up; on the real one it did not, his thumb remembers that | which key lifts the stack |
| 3 | add | he forgets what is printed on the keys; he wants to write his own words, the list is in docs/keys/words.txt, mixed with the real ones, and keys/monday.key must run | names for keys |
| 4 | Q | his grandson asked why one would put the plus at the end; he wants an explanation in five lines that a boy of twelve reads | the idea of the stack |
| 5 | add | a picture of the keyboard in the terminal, so that he can show it at the club | a help page with some love, no spec |
| 6 | wrap | how to start it, for somebody who last used a terminal in 1995 | — |

### S2 — A hundred steps (add)
**Turn-1 intent:** the keys feel right, and he has spent a morning only adding. But nobody bought this machine for adding, one bought it for the hundred steps of program memory. First step: programs from a .prog file with `--prog`, labels, jumps, questions, `RS`, as in docs/programs/PROGRAMS.md. Four of his own are in programs/, the fare for the jeepney is the shortest.
**Fixtures:** docs/programs/, programs/.
**Hidden checks:** 27 runs over six programs: labels that are there twice, the search from where one stands, digits before and after a stop, DSZ, the end of memory, errors inside; six kinds of wrong lines; a program without end; (rule, turn 4) three calls deep and not four.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | steps, labels, stops |
| 2 | B? | prime.prog says 1 for 91, or never stops, he does not know which; he let it stand there over lunch | a question that skips |
| 3 | add | old_fare.prog is in his own words and its last line is a remark; it has to run like the other one and give the same for 1 to 20 km | words inside programs |
| 4 | add | subroutines: `GSB` and what RTN does then, docs/programs/calls.txt; the machine could remember three | a small memory, with its fault |
| 5 | M | a program of their own together: what does a full jeepney earn on a route, with passengers getting off at different stops? He has the fares, not the idea | a program from a story, no spec |
| 6 | Q | statistics.prog gives 3.37 for his four numbers and his nephew's phone 2.92; which one is wrong? | n and n - 1 |
| 7 | wrap | his programs with two lines each on how to use them | — |

### S3 — As it calculated (refactor)
**Hard part:** being wrong in the right way. He sees it fail as: a third times three minus one gives 0, and on the real one something very small was left, every owner knew that; five squared with YX looks like 25 and INT makes 24 of it, and his program counted on it; after twenty years of interest the last centavos are others than on the tape of the cooperative. The check compares all twelve digits of 276 sums, made from his page alone by two separate programs: cut and never rounded, the thirteenth place, logarithms from the ROM's table, each result through a register.
**Turn-1 intent:** Benjie in Cebu has a real one that still runs, and the two compared over the telephone for an hour. One divided by three, times three, minus one: here it is zero, there -1.00E-12 is left, and that is the right answer. First step: all calculating goes over to the way the machine did it, docs/service/ARITHMETIC.md, also LN, EXP and YX; his programs must still run.
**Fixtures:** docs/service/.
**Hidden checks:** HARD H10: 21 displays in which the old digits show, also after a subtraction; the rows of s1 and s2 as before; (rule, turn 3) 276 sums with all twelve digits, a loan of 240 months, the whole stack.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | another kind of number under everything |
| 2 | Q | why did they cut and not round? He has a theory with the price of a chip, and wants to know whether it holds | reasons behind a fault |
| 3 | add | on the bench they had a box with lamps that showed all digits of a register: `kidlat inside "KEYS"`, docs/service/inside.txt | looking under the display |
| 4 | M | where is it worst? He wants three sums that a normal person might type and that go wrong where one can see it, to send to the group | knowing where errors grow, no spec |
| 5 | refactor | is there still a place that calculates with the computer's own numbers? He would like to see none | one way to do sums |
| 6 | T | the sums Benjie read out, as a test that stays: 1/3*3, 5 to the second, root of two squared | examples from a real machine |
| 7 | wrap | one page for the club: these answers are wrong, and that is correct | — |

### S4 — A card in an envelope (add)
**Turn-1 intent:** a letter from Cebu with a strip of plastic in it, the size of a stick of chewing gum: Benjie sent a card. A reader for it they will have to solder; what is on it is in cards/benjie.card. First step: write cards and read them, as in docs/cards/CARDS.md, byte for byte, so that Benjie's machine can read his. After reading, `kidlat inside` has to show the same digits that were written.
**Fixtures:** docs/cards/, cards/benjie.card.
**Hidden checks:** a card with a program and registers byte for byte; written again, with the writing number of each side; Benjie's card runs, two cards one after the other; one wrong bit in a block, in the head, on the second side; a new card; (rule, turn 3) the list.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | blocks, checks, two sides |
| 2 | B? | Benjie's reader says that the exponent of 1 EEX 12 CHS is 244 | a negative byte |
| 3 | add | he has a tin with forty cards and no idea what is on them: `kidlat card list`, docs/cards/list.txt | looking without loading |
| 4 | add | a label to print and glue on: name, date, what A to E do, taken from the remarks in the .prog file; a card is 70 by 10 mm | a small layout, no spec |
| 5 | C? | he is sure the check would find any two wrong bits; Benjie says no | what a sum can see |
| 6 | wrap | the answer to Benjie, with the card and how to read it | — |

### S5 — The manual is right (reliability)
**Hard part:** the same tape as in a book. He sees it fail as: after a question that says no the skipped step is on the tape, or the wrong number; a number that is half typed stands there as 1.80 and not as `1.`; with ERROR 0 there are two lines, or none; everything is one blank too far to the left, and he holds the two tapes against the window and sees it. The check runs the manual's seven worked examples and nine others of the same kind and compares whole tapes, blank by blank.
**Turn-1 intent:** the printer, which sat under the machine and smelled of warm paper. At the bench they never believed a repair before the examples from the manual came out on the tape, all of them, line by line. First step: `--tape`, the four printing keys and `--trace` as in docs/printer/PRINTER.md, until every tape in EXAMPLES.txt is the same; also for his programs that call subroutines. In one place his pencil has corrected the manual.
**Fixtures:** docs/printer/.
**Hidden checks:** HARD H13: seven examples from the manual (one printed wrong there), nine others with errors, stops, skipped steps, calls, long numbers, traced and not; the runs of s2 as before; (rule, turn 4) the program on paper.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | a tape like the book's |
| 2 | Q | the sum on page 62: he corrected that in 1981 and no longer knows exactly why; who was right? | reading a misprint |
| 3 | B? | with 1.234567890E-05 the trace gets wider than the paper, he thinks; what did the real one do? | a rule for the long ones |
| 4 | add | `PRP`, which printed the whole program, docs/printer/list.txt; he had metres of that hanging on the wall | the program on paper |
| 5 | T | the worked examples read from EXAMPLES.txt itself, so that the test is the book | a test that reads the manual |
| 6 | M | he wants to see the tape as a strip of paper in the terminal, with torn edges | a drawing, no spec |
| 7 | wrap | what is now like page 61 to 71, and what nobody can know any more | — |

### S6 — Only what is on the keys (remove)
**Turn-1 intent:** Benjie typed in a program that Edgardo had sent, and got stuck at the first line: the real machine has no key that says "store". Then worse, `clear`: one of them meant X, the other the whole stack, and a loan came out wrong by a month. First step: his own words for keys go, everywhere, after docs/legends/LEGENDS.md, and whoever still writes one gets told what is printed on the key.
**Fixtures:** docs/legends/.
**Hidden checks:** a key file and a program with the old words refused, every line named; `clear` with both keys; the right key in the message; real keys as before; (rule, turn 3) old files converted, blanks and remarks untouched, nothing overwritten.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | one language instead of two |
| 2 | B? | `last` in a remark was complained about too | what is a key and what is not |
| 3 | add | he has two folders full of files in his words, and old_fare.prog, monday.key: `kidlat convert`, docs/legends/convert.txt | old files keep their meaning |
| 4 | add | for himself a help by meaning: he types what he wants to do, "the thing with the square", and gets the key | finding without a second language, no spec |
| 5 | refactor | is there anything left in the code that only the words needed? Only the list for the messages and for convert should be | clean after leaving |
| 6 | wrap | three honest sentences to the group: his idea, why it was none | — |

### S7 — The card is pulled (reliability)
**Hard part:** a thing that stops in the middle. He sees it fail as: a card pulled after half a second gives the new program up to step 40 and behind it the old one, and it runs, and calculates nonsense; or it says ERROR 3 for a card of which the service manual says that the first steps can be saved; or his laptop's battery gives up while it writes and the file is empty. The check pulls the card at each of the 27 moments, between two blocks as well, and compares what reading takes; it kills the program seven times while it writes and looks whether the file is in one of the states that can exist.
**Turn-1 intent:** half of all machines that came to his bench with "card broken" had nothing at all: somebody had pulled the card before the motor was through. The service manual says what is on it then, docs/pulled/PULLED.md. First step: exactly that. `--pull N` for writing, `--motor` for the two real seconds, reading takes what is new and nothing that is old, and `kidlat card list` shows the same; and if the laptop dies while it writes, the file is no worse than a pulled card.
**Fixtures:** docs/pulled/.
**Hidden checks:** HARD H4: a program pulled at 27 moments over an old one; registers at eight; exactly between two blocks; killed seven times; what was in memory behind it stays; whole cards byte for byte as before; a scratch is not a pull; (rule, turn 3) the blocks at a glance.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | half written, rightly read |
| 2 | Q | why did they put the number into each check and not only into the head? He understood that in 1982 and would like to understand it again | old and new blocks |
| 3 | add | for the bench: `kidlat card look`, all blocks of both sides as a row of 1, 0 and -, docs/pulled/look.txt | seeing how far it came |
| 4 | M | pulled in the very last moment everything is there, and the machine says ERROR 3; he would not change the machine, but save the card. A proposal | rescue beside the rules, no spec |
| 5 | T | a test that pulls in all 27 places, for a program over registers as well | every moment |
| 6 | C? | his son says: write a new file and rename it, done. And `--motor`, and the other side? | a good habit in the wrong place |
| 7 | wrap | half a page for people who think their card is broken | — |

### S8 — Ang Kidlat (support)
**Turn-1 intent:** the owners had a newsletter from 1977 to 1983, typed and copied, "Ang Kidlat", and people from the group have typed nineteen programs off it again, newsletter/. Some never ran, not even then. He wants to bring them to the meeting in March and not stand there like a fool. First step: `kidlat check`, which runs nothing and says line by line what is wrong, as in docs/newsletter/NEWSLETTER.md.
**Fixtures:** docs/newsletter/, newsletter/.
**Hidden checks:** the nineteen programs, what is wrong and in which line; three others with several mistakes in one line, steps after a question, labels there twice; (rule, turn 3) the same program with other labels.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | reading without running |
| 2 | M | the ones that are wrong: what did the author mean? For each a correction with a reason, as a proposal, the typed ones stay | repair of somebody else's thought |
| 3 | add | two people sent the same program, he believes: `kidlat same`, docs/newsletter/same.txt | equal but for names |
| 4 | B? | 14_rest.prog has a letter O where a zero belongs; he looked at it for ten minutes; could it say so? | a message that helps, no spec |
| 5 | Q | 06_gcd: why does it add .5 before INT? Is that for the machine's way of cutting? | an old trick explained |
| 6 | wrap | a sheet for the meeting: name, number of the newsletter, what it does, runs or not | — |

### S9 — Back, and I mean back (add)
**Hard part:** time that runs backwards. He sees it fail as: one step back, and the register still has the new number; the number he was typing comes back finished and not half typed; the tape keeps the line that was never printed; at step two million each step back takes a minute, or the laptop is full. The check goes back and forth over three programs with subroutines, errors, half typed numbers, other keys after going back, and compares every display, register and tape; then a run of three million steps with 40 MB, and at most 20,000 steps done again for one command.
**Turn-1 intent:** `BST`, back step, moved the pointer and nothing else; he has been annoyed by it since 1978. If he may wish for one thing the real one never had: going back that takes everything back, stack, registers, a half typed number, the tape. First step: `kidlat steps` with a script of commands as in docs/steps/STEPS.md, one key or step at a time, forwards and back, also in a run of three million steps on his small laptop.
**Fixtures:** docs/steps/.
**Hidden checks:** HARD H20: half typed numbers, errors, display modes, a forgotten future; the tape getting shorter, back to a line of it; calls four deep; three million moments there and back in 40 MB; what is done again; (rule, turn 4) the last change of a register.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | every moment again |
| 2 | B? | he went back over an error and the error was gone, but the number before it as well | a moment that did nothing but fail |
| 3 | Q | how many moments fit into a notebook, so to speak? What is written down, and what is worked out again? | space against work |
| 4 | add | the question of his whole working life: who changed register 05? `when 05`, docs/steps/when.txt | searching backwards |
| 5 | L | the same without a script: he sits there and types, and sees machine and tape beside each other in the terminal | a small screen, no spec |
| 6 | M | the loan program with a wrong month in it that he has prepared himself; find it together, going back | the tool at work |
| 7 | wrap | the commands on one card that he can put beside the keyboard | — |

### S10 — A night with a pencil (optimise)
**Turn-1 intent:** 1980, the loan table for the cooperative: it printed everything, had 111 steps, and the machine has a hundred. He sat a whole night with a pencil, and his wife put a blanket over him. Now the program should do the night shift. First step: `kidlat shorten`, fewer steps that do the same in every way one can use them, as in docs/short/SHORT.md; the five programs there have a number each that must be reached.
**Fixtures:** docs/short/.
**Hidden checks:** five programs down to their number; after shortening the same displays, tape, stack, registers and errors for 34 uses, also numbers that are being typed across a label, stops, a fourth call; a short one not longer; (rule, turn 3) how long the real one took.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | fewer steps, the same machine |
| 2 | B? | digits.prog: `1`, a label, `2` made 12 before, and after shortening it does too, but he only believes it when he sees where else that could go wrong | what holds a number together |
| 3 | add | he remembers it as slow, and liked that: `kidlat time`, docs/short/time.txt | the time of the real one |
| 4 | M | shorter is often slower; for the loan table, what did the saving cost, and where would he rather keep the steps? | space against time |
| 5 | add | a list of what was done, in his words, "the same ending twice, steps 41 and 77", so that he could have done it by pencil | a shortening one can follow, no spec |
| 6 | wrap | the loan table on a card for the cooperative, and the story of that night in the README | — |

## Concerns

- **Two ways to be exact.** The page on arithmetic was turned into code twice, by `gen/k61.cpp` and `gen/arith.py`; they agree on every sum of the check. Where s1 and s2 are checked, displays agree with ordinary floating-point numbers as well.
- **The truth of s10** is not a program but a behaviour: the uses are run against the long program's displays, tape and registers. Any way to shorten is fine. The limits are 4 to 7 percent above a second, plain way (`gen/plain_shorten.py`: look at neighbours, join equal endings, one thing at a time, never back): 75, 67, 76 and 47 steps where 80, 72, 80 and 50 are allowed. Only triangle.prog (100, so that it fits into the machine at all) also needs the last hint, equal pieces as a subroutine: 96 with it, 103 without. Looking at neighbours alone gives 76, 81, 103, 91 and 48.
- **`again` is self-reported** in s9; memory is measured from outside, and the 3 million moments make a full replay visible in time as well.
- **`--motor` and killing:** the check asks for states, never for a moment; at least two of seven must have been interrupted.
