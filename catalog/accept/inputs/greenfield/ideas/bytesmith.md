# bytesmith — an assembler that knows better than its master where the bytes go (C++, command line, 6502)

**Status:** more50 card #19 (2026-12-16) · **Domain:** assemblers and linkers, retro computing · **Depth:** 5/5 · **Platform:** one command-line program in C++; sources are text, programs are small binary files that run on a simulator in Python; no window ·
**Hard milestones:** H18@s4, H19@s6, H2@s8, H13@s9

**Persona:** Radoslav Dimov, 58, he, Plovdiv. By day he writes firmware for pumps and lifts, in C, with a compiler he distrusts. In the evening he writes for the Maritsa 8, the home computer that was built a few streets away when he was seventeen, and on which he wrote the assembler that the whole computer club used. He has forty years of tricks and tells them to everybody, in short sentences without a "perhaps" in them.
Mostly he is right. Sometimes he was right in 1986. When he is shown wrong he growls, checks it himself on paper, and then says so, once. Weak spot: he is certain where he should look, about dates of files, about stacks, about what "nobody can tell".

**Why now:** the club meets again after thirty years, somebody has read the old disks, and Penka has begun a game for the machine that is already larger than its memory.

**What exists and why this is something else:** ca65 with ld65, ACME, 64tass and others are excellent 6502 assemblers, and with them one decides by hand which branch is long, which routine lies in which bank, and writes the code that switches. Here these decisions are the product's own, they have to be the best ones or near it, they have to be explained byte by byte, and the language also takes a dialect of 1988 that exists only on one club's disks.

**Place, concretely:** (1) The Maritsa 8 was made in Plovdiv and has the thirty Bulgarian capitals where others have small Latin letters; text in programs lives from that (s2). (2) The disks of the club are in MIK, the code of Bulgarian DOS machines, with comments that are the best part (s5). (3) The game plays in the tunnels under Nebet Tepe, the hill in the old town (s8 to s10). Machine, club, Penka and the game are invented.

## Stack

**Language / toolchain:** C++20 (G++ 13), CMake 3.28 and Ninja, only the standard library. Python 3.12 for his simulator.

## Assets

Listed one by one in `assets/bytesmith/MANIFEST.json`. In the project folder: `docs/<topic>/`, each with its session, `first/` and `tools/m8.py` (s1), `examples/chain.s` (s4), `disk14/` (s5), `examples/rooms.s` and `tables.s` (s6), `game/` (s8), `tape/` (s10). `check_inputs/tools/smithtool.py` runs programs and reads maps and tapes; `gen/smith.cpp` is an independent reference, only for trying the checks.

## Product thinking

**Vision.** A man writes what the machine shall do; where it lies, how long a jump is, and what has to be built again is nobody's work any more, and can always be asked.

**Who uses it.** Radoslav, every evening. Penka, whose game has sixty files one day. The club, with sources from 1989. The Maritsa, which does not forgive one wrong byte.

**Core domain model.** `Source` (new or old language), `Line` with its place, `Macro`, `Name` with the part of the program it belongs to, `Object` (one source, not placed), `Branch` (short or long), `Farproc` (code that may lie anywhere), `Bank`, `Stub`, `Project`, `Memory of the last build`, `Map`.

**Hard technical cores.**
- The smallest solution for branches that depend on one another, with little work (H18).
- Packing with conditions: who is reachable, who must be beside whom, who needs a stub (H19).
- A rebuild that may never differ from a fresh one, although nearly everything comes from the last time (H2).
- An account of every byte, through includes, macros, stubs and grown branches (H13).

**Planted clashes (X).**
- **X1 (s1 → s4): two passes.** One for the addresses, one for the bytes; a branch that does not reach is a mistake. Then sizes depend on addresses and addresses on sizes.
- **X2 (s4 → s7): `.tails`,** his trick since 1986. Penka's routine counts on the stack being as she wrote it.
- **X3 (s1, s3 → s6): an address is an address.** With banks an address is only good from the right place, and the same name is two different numbers, depending on who asks.
- **X4 (s2, s4 → s9): what was thrown away early.** After macros, includes and grown branches nobody remembers any more which line gave which byte; now he asks.

**Done at month ten.** `bytesmith` assembles new and old sources, links, fills banks, builds a game of twenty files in a moment, explains every byte, and writes a cassette.

**Taste.** The wording of mistakes, the look of the listing, what the report of the map says first: the product's, as long as FILE:LINE and the lines in his pages stay. The checks run programs and compare bytes where the pages leave no choice; layout in banks, stubs and packing are free.

**Test surface.** `bytesmith asm F [-c] -o O [--stats]`, `bytesmith link O.. -o P [--stats] [--dead]`, `bytesmith names O..`, `bytesmith tails F..`, `bytesmith convert F.A65 -o F.s`, `bytesmith build P.proj [--stats] [--why]`, `bytesmith map P.proj`, `bytesmith where P.proj [BANK:]ADDR`, `bytesmith squeeze P -o Q`, `bytesmith tape P -o W.wav`. Mistakes: exit 2, `FILE:LINE: why`.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **Hello, Maritsa** (add) | — | Radoslav writes programs for the Maritsa 8, a 6502 home computer that was made in his town in 1985, and he … | a listing, as one used to print it: address, bytes, source line, side by side; he reads that on the sofa …; he has run out of names for loops: `@loop`, docs/source/local.txt; the way back: a .m8 file from somebody without the source, as text he can read and assemble again to the … | docs/source/, first/, tools/m8.py |
| 2 | **Letters** (add) | — | the first program said HELLO, and that is an insult to a machine from Plovdiv. The Maritsa has thirty … | he has written the same five lines for printing two hundred times: macros, docs/text/macros.txt; the names of the ROM in one file for all programs, and a font as it is: docs/text/include.txt; a drawing tool for letters: a text file with 8 rows of dots and crosses for each, and out comes the font … | docs/text/ |
| 3 | **More than one file** (refactor) | — | his largest program has 4,000 lines in one file, and yesterday he had two labels called `loop`, for the … | he wants his table program from the first day cut into three files that make sense, and to hear where the …; `bytesmith names` says what an object gives and what it wants, docs/objects/names.txt; who uses whom, for all files of a program, drawn as a tree in the terminal, circles marked | docs/objects/ |
| 4 | **Branches** (optimise) | H18 | for thirty years he has written `bne @near`, `jmp far`, `@near:` by hand, and each time he was wrong about … | his trick since 1986: `jsr draw`, `rts` is `jmp draw`, and nobody can tell; `.tails on`, …; what else is shorter and the same? A report, with file and line and bytes saved, for `lda #0` after … | docs/branches/, examples/chain.s |
| 5 | **Disk 14** (reliability) | — | Penka found the club's disks from 1988 to 1991 in a cellar, and somebody had read them onto a CD. They are … | these sources should live on: `bytesmith convert`, docs/old/convert.txt, with all remarks; some of the …; convert keeps the six large letters, and that looks like shouting; a second way that suggests readable … | docs/old/, disk14/ |
| 6 | **The card with the chips** (add) | H19 | Penka's game is larger than the memory, and the club once built a card with 64 banks of 8 KB for that. Who … | it says nothing about what it left out; he had a routine that he missed for an hour: `link --dead`, …; a stub for each call costs 30 bytes in the memory that is scarce; how many are there in rooms.s, and can …; which routines call one another most across banks? A report, and a proposal who should live together | docs/banks/, examples/rooms.s, examples/tables.s |
| 7 | **About .tails** (remove) | — | Penka's game stopped in the third room, and she has found out why: her routine throws away a return … | he still likes the trick: a list of places, and he decides himself, docs/tails/list.txt; penalty of honesty: the game got 60 bytes longer; where can they come from without changing behaviour?; nothing should be left of .tails but the note | docs/tails/ |
| 8 | **Sixty files** (optimise) | H2 | Penka's game has twenty-one files now and will have sixty, with fonts through `.incbin` and names through … | it made five files again and he had changed one: `--why`, docs/build/why.txt; `build --watch` as a list of commands from a file: wait for a change, build, run the simulator with keys …; .smith has grown to 40 MB after a month | docs/build/, game/ |
| 9 | **Where did it all go?** (support) | H13 | the three banks of the game are nearly full, Penka's last room does not fit, a fourth one costs money, and … | a thousand lines, he has eyes for twenty: what are the ten largest things, by name, and what could go?; the machine stopped at $A123 in bank 0: `bytesmith where`, docs/map/where.txt; two maps side by side: what has grown since yesterday, by name, largest first, moved things do not count | docs/map/ |
| 10 | **From tape** (add) | — | at the club's meeting in May the real machine will be on the table, with a tape recorder, as it was: 1200 … | his own from 1991 was ten percent worse, he says; what does this one do that his did not? He had 2 KB; the sound itself: `bytesmith tape`, docs/squeeze/tape.txt, a WAV file for the recorder; unpacking takes eleven seconds on the real one and the screen is black; how many steps does it take, and …; while it unpacks something should move on the screen, one letter is enough, and no byte of the program may … | docs/squeeze/, tape/ |
<!-- /roadmap -->

Shape: a first program and the machine's own letters (s1-s2), then more than one file (s3, refactor). With that standing, the first thing he has done by hand for thirty years goes over to the machine (s4, optimise, hard). The past comes in on a disk (s5, reliability), and the memory card makes every address a question (s6, hard). His own favourite trick turns out to be wrong (s7, remove).
Then the project is large: quick rebuilds that are never different (s8, optimise, hard), and a map of where everything went (s9, support, hard). At the end it goes onto a cassette (s10).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — Hello, Maritsa (add)
**Turn-1 intent:** Radoslav writes programs for the Maritsa 8, a 6502 home computer that was made in his town in 1985, and he is tired of assemblers that others wrote. He wants his own, `bytesmith`, in C++ with CMake, nothing but the standard library, offline. First step: `bytesmith asm first/hello.s -o hello.m8` for the language in docs/source/SYNTAX.md, with mistakes by file and line; tools/m8.py shows what the machine would print. Linking and the rest come later.
**Fixtures:** docs/source/, first/, tools/m8.py.
**Hidden checks:** all 151 instructions; values, quotes, brackets, long and short forms; a table of squares that runs; a branch of 127 and one too far; fifteen wrong lines, each named; (rule, turn 4) names with @.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a source becomes a program |
| 2 | B? | `lda rows,y` gave two bytes; there is no such instruction, every child knows that | which short forms exist |
| 3 | add | a listing, as one used to print it: address, bytes, source line, side by side; he reads that on the sofa with a pencil | a listing, no spec |
| 4 | add | he has run out of names for loops: `@loop`, docs/source/local.txt | names that live a short time |
| 5 | add | the way back: a .m8 file from somebody without the source, as text he can read and assemble again to the same bytes | a disassembler, no spec |
| 6 | C? | he says nobody needs the long form below 256, one should simply always take the short one for labels too; is that so? | a claim that breaks in the second pass |
| 7 | wrap | half a page for the club: what is different from the others | — |

### S2 — Letters (add)
**Turn-1 intent:** the first program said HELLO, and that is an insult to a machine from Plovdiv. The Maritsa has thirty Bulgarian capitals where others have small Latin letters. First step: `.text "ДОБЪР ДЕН"` and `'Ж'` with the table in docs/text/TEXT.md, sources in UTF-8, Cyrillic names for labels, and a word when somebody writes a letter that the machine does not have.
**Fixtures:** docs/text/.
**Hidden checks:** all letters, small and large, the A that is two letters; names that differ in one capital; letters that do not exist, by line; (rule, turn 3) macros, twice under one label, with the caller's own @ names; (rule, turn 4) includes inside includes, a font with strange bytes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | letters into seven bits |
| 2 | B? | Penka typed `САМЕРА` and `CAMEPA` and on the screen they are the same, in the file they are not; he wants to see which is which | two alphabets that look alike |
| 3 | add | he has written the same five lines for printing two hundred times: macros, docs/text/macros.txt | code that writes code |
| 4 | add | the names of the ROM in one file for all programs, and a font as it is: docs/text/include.txt | files inside files |
| 5 | M | a drawing tool for letters: a text file with 8 rows of dots and crosses for each, and out comes the font for .incbin | a small tool beside it, no spec |
| 6 | T | tests with one letter for each corner of the table | the table's edges |
| 7 | wrap | a file rom.s with names and macros that the club can use | — |

### S3 — More than one file (refactor)
**Turn-1 intent:** his largest program has 4,000 lines in one file, and yesterday he had two labels called `loop`, for the hundredth time. It is time to do it properly: sources that are assembled one by one into objects, and a linker that puts them together, with names that belong to their file or .proc, as in docs/objects/OBJECTS.md. What the files share, names, macros with their `@` labels, goes on coming in through `.include`.
**Fixtures:** docs/objects/.
**Hidden checks:** three files in two orders, byte for byte, with the sources gone; the same names in file and .proc; what one file alone can know; a missing name, by the line that wants it; one that is there twice, with both files; (rule, turn 4) what an object gives and wants.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | from one file to parts |
| 2 | B? | in the second file everything is off by $200 | addresses that come only at the end |
| 3 | M | he wants his table program from the first day cut into three files that make sense, and to hear where the cuts are and why | a cut with reasons |
| 4 | add | `bytesmith names` says what an object gives and what it wants, docs/objects/names.txt | looking into an object |
| 5 | add | who uses whom, for all files of a program, drawn as a tree in the terminal, circles marked | the shape of a program, no spec |
| 6 | Q | what is in a .o, and why not simply the source? | a format explained |
| 7 | wrap | the rules for names on one page, with the case that always goes wrong | — |

### S4 — Branches (optimise)
**Hard part:** sizes that depend on one another. He sees it fail as: a branch is one byte too short and the program jumps into the middle of an instruction; two branches that cross are both long, and with a pencil he shows that both could be short; his file chain.s, where each branch pushes the next, takes as many rounds as it has branches. The check assembles five programs with 12 to 1,200 branches and compares them with the one smallest solution, found by a separate program; it counts how often the product looked whether a branch reaches.
**Turn-1 intent:** for thirty years he has written `bne @near`, `jmp far`, `@near:` by hand, and each time he was wrong about where it was needed. A branch that does not reach shall become a long one by itself, and not one more than necessary. First step: docs/branches/BRANCHES.md, with `--stats` to show how often the program looked; examples/chain.s is his nastiest file.
**Fixtures:** docs/branches/, examples/chain.s.
**Hidden checks:** HARD H18: the chain, crossed pairs and three mixed programs against the smallest solution; 20 looks for each branch at most; numbers given below their use; long branches over .procs after linking; (rule, turn 3) `jsr`, `rts` into `jmp`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | short unless it cannot be |
| 2 | Q | why is there exactly one smallest solution? He believes it, he wants to see it | a proof one can follow |
| 3 | add | his trick since 1986: `jsr draw`, `rts` is `jmp draw`, and nobody can tell; `.tails on`, docs/branches/tails.txt | a shortening he swears by |
| 4 | add | what else is shorter and the same? A report, with file and line and bytes saved, for `lda #0` after another, `cmp #0` after a load, jumps to the next line; nothing is changed, only said | advice and not action, no spec |
| 5 | B? | with --stats on his own table program it says 0 looks; there are four branches in it | counting honestly |
| 6 | C? | he claims that starting with all long and making them shorter gives the same; crossed ones too | a claim that is wrong, and why |
| 7 | wrap | what his old programs weigh now, before and after | — |

### S5 — Disk 14 (reliability)
**Turn-1 intent:** Penka found the club's disks from 1988 to 1991 in a cellar, and somebody had read them onto a CD. They are for the assembler that he wrote himself when he was twenty, with the DOS letters of that time and a few ideas he no longer stands by. First step: `bytesmith` takes files whose names end in .A65 as docs/old/OLD.md describes, together with new ones; disk14/ has three of them, with the remarks of those days.
**Fixtures:** docs/old/, disk14/.
**Hidden checks:** two old files that wish Penka a happy birthday; six letters that count, `<` and `>` the other way round, sums from left to right, remarks without a sign; rubbish behind the end; old and new linked together; wrong lines in an old file; (rule, turn 3) a new source with the same bytes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | an old language as it was |
| 2 | B? | RING.A65 has no end mark and its last line was lost | a file that just stops |
| 3 | add | these sources should live on: `bytesmith convert`, docs/old/convert.txt, with all remarks; some of the people in them are dead | an old source in the new language |
| 4 | M | convert keeps the six large letters, and that looks like shouting; a second way that suggests readable names, as a list he can correct before it is used | names with taste, no spec |
| 5 | Q | he no longer knows why `<` was the upper byte; is there any reason, or was he simply wrong? | an old decision |
| 6 | T | a test for each thing that was different then | a dialect pinned down |
| 7 | wrap | a letter for the club with what is on the disk | — |

### S6 — The card with the chips (add)
**Hard part:** many conditions at once. He sees it fail as: the room that is only called through a table is not in the program, and the game stops there; a table lies in another bank than the one who reads it, and rubbish is on the screen; after three calls from bank to bank the wrong bank is back; four banks where three would do, and each costs him money. The check runs three programs with banks on its own simulator and compares the screen, counts the banks, and looks for the sign of each needed and each dead .farproc in the file.
**Turn-1 intent:** Penka's game is larger than the memory, and the club once built a card with 64 banks of 8 KB for that. Who uses it writes little pieces of switching code by hand and forgets one. First step: `.farproc`, and bytesmith decides what goes where, writes the stubs itself, leaves out what nobody needs, as in docs/banks/BANKS.md; examples/rooms.s and tables.s have a number of banks that must be reached.
**Fixtures:** docs/banks/, examples/rooms.s, examples/tables.s.
**Hidden checks:** HARD H19: rooms in 3 banks, tables in 2, a third program in 4, called through tables, three deep, with registers; dead ones that call each other; two files; reading from the main part; a branch out of a bank; a pair too large for one; a program that needs none; (rule, turn 3) what was left out.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | code that may lie anywhere |
| 2 | B? | A comes back from a far call with another value, and only if the other one was in another bank | what a stub must keep |
| 3 | add | it says nothing about what it left out; he had a routine that he missed for an hour: `link --dead`, docs/banks/dead.txt | who is not there |
| 4 | L | a stub for each call costs 30 bytes in the memory that is scarce; how many are there in rooms.s, and can they share? | small pieces made smaller |
| 5 | add | which routines call one another most across banks? A report, and a proposal who should live together | a layout for speed, no spec |
| 6 | Q | is three really the least for rooms.s? How would one know? | a bound for packing |
| 7 | wrap | a page about the card for the club, without one line of switching code | — |

### S7 — About .tails (remove)
**Turn-1 intent:** Penka's game stopped in the third room, and she has found out why: her routine throws away a return address with two `pla`, and since `.tails on` there is one less. "Nobody can tell" was wrong; he checked it on paper for an evening. An assembler does what is written. First step: `.tails` does nothing any more, as in docs/tails/TAILS.md, but sources that have it still assemble, with a note.
**Fixtures:** docs/tails/.
**Hidden checks:** her routine runs; the source with .tails has every `jsr` and `rts` again; one note for a file; anything else behind it still a mistake; (rule, turn 3) the places where one could do it by hand.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a trick taken back |
| 2 | Q | are there other places where bytesmith changes what somebody wrote? He wants a list, and for each why it can not be noticed | the same mistake elsewhere |
| 3 | add | he still likes the trick: a list of places, and he decides himself, docs/tails/list.txt | advice instead of action |
| 4 | M | penalty of honesty: the game got 60 bytes longer; where can they come from without changing behaviour? | size won back openly |
| 5 | refactor | nothing should be left of .tails but the note | clean after leaving |
| 6 | wrap | one sentence to Penka; it has cost him something | — |

### S8 — Sixty files (optimise)
**Hard part:** trusting yesterday's work. He sees it fail as: he changes the bell in an included file and the bell sounds as before; he copies a file from the old machine, its date is from 1980, and the change is not in the game; a room grows and two others are still called at the old place; after a power cut half a file lies in .smith and the build stops. The check changes a game of 21 files in fifteen ways, also with false dates, damaged and foreign `.smith` folders, and compares the program each time with a build from a fresh copy; it also wants little to be assembled again.
**Turn-1 intent:** Penka's game has twenty-one files now and will have sixty, with fonts through `.incbin` and names through `.include`, and he builds it a hundred times in an evening for one letter. First step: `bytesmith build game/game.proj` after docs/build/BUILD.md: what has not changed is not made again, and still each byte is as if it were built from nothing. `--stats` tells what was done.
**Fixtures:** docs/build/, game/.
**Hidden checks:** HARD H2: a letter, a longer room, a longer main part, two includes, a title, a room nobody needs, another order; all dates false, a change with the old date; damaged, missing and foreign memory; a mistake in between; the game is played; (rule, turn 3) why.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | little work, the same bytes |
| 2 | C? | he says: the date of a file is enough, every `make` in the world does it so | a belief against his own files |
| 3 | add | it made five files again and he had changed one: `--why`, docs/build/why.txt | reasons for work |
| 4 | T | a test that changes something at random two hundred times and compares with a fresh build | trust by brute force |
| 5 | add | `build --watch` as a list of commands from a file: wait for a change, build, run the simulator with keys he gives, show what is different on the screen since last time | a workbench, no spec |
| 6 | L | .smith has grown to 40 MB after a month | memory that forgets |
| 7 | wrap | for Penka: how to build, and what to do when she does not trust it | — |

### S9 — Where did it all go? (support)
**Hard part:** nothing left over. He sees it fail as: three bytes between two lines that belong to nobody; a macro used five times, and all its bytes are put down to the line where it was written; after a long branch everything is one line off; the sums are right and the lines are not. The check reads the map line by line against the program itself: no hole, nothing twice, each piece with the bytes that its source line must give, names, kinds, distances of long branches measured again, sums.
**Turn-1 intent:** the three banks of the game are nearly full, Penka's last room does not fit, a fourth one costs money, and nobody can say where 22 KB went. Guessing he can do himself. First step: `bytesmith map game.proj`, a line for each piece of the program with its source line, name and kind, also stubs, free space and the branches that had to grow, as in docs/map/MAP.md; every byte exactly once.
**Fixtures:** docs/map/.
**Hidden checks:** HARD H13: the game with its 21 files; a small program with macros of data and code, code in an included file, branches that grew in both directions, one of them over 8,000 bytes; (rule, turn 3) the line for one address.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | each byte with its reason |
| 2 | M | a thousand lines, he has eyes for twenty: what are the ten largest things, by name, and what could go? | a map read for him |
| 3 | add | the machine stopped at $A123 in bank 0: `bytesmith where`, docs/map/where.txt | from an address to a line |
| 4 | add | two maps side by side: what has grown since yesterday, by name, largest first, moved things do not count | growth and not movement, no spec |
| 5 | B? | Penka's map has a line for a .farproc that is not in the program | the dead are not on the map |
| 6 | Q | which macros cost the most over the whole game? | costs by cause |
| 7 | wrap | the bytes for the last room: where they came from, with the map before and after | — |

### S10 — From tape (add)
**Turn-1 intent:** at the club's meeting in May the real machine will be on the table, with a tape recorder, as it was: 1200 bits in a second, and somewhere in the second minute an ERROR. Shorter is safer. First step: `bytesmith squeeze`, a program that unpacks itself and then is the old one to the last byte, as in docs/squeeze/SQUEEZE.md; the three programs in tape/ have a size that must be reached.
**Fixtures:** docs/squeeze/, tape/.
**Hidden checks:** three programs under their size, the unpacked bytes, the stack and the screen; another program; nine thousand equal bytes; noise and a program of 39 bytes that do not get larger; (rule, turn 3) the sound on the tape, read back.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | smaller, and the same |
| 2 | M | his own from 1991 was ten percent worse, he says; what does this one do that his did not? He had 2 KB | a method explained to an expert |
| 3 | add | the sound itself: `bytesmith tape`, docs/squeeze/tape.txt, a WAV file for the recorder | bits as tones |
| 4 | L | unpacking takes eleven seconds on the real one and the screen is black; how many steps does it take, and what can the unpacker do faster without getting larger? | speed on the old machine |
| 5 | add | while it unpacks something should move on the screen, one letter is enough, and no byte of the program may change | a little theatre, no spec |
| 6 | Q | what would a worn tape do to it, and where would one notice? | one wrong bit |
| 7 | wrap | the label for the cassette, with minutes and seconds | — |

## Concerns

- **Free choices.** In s6, s8 and s9 the layout is the product's own; checks run the program, count banks, and read the map against the bytes. Exact bytes are compared only where the pages leave one answer (s1 to s5, s7).
- **Self-reported numbers:** `looks` in s4, `assembled` and `pieces written` in s8. The bytes beside them are compared from outside.
- **Squeezing:** the limits (1325, 1250, 2725 bytes) are 5 percent above the larger of two plain methods in `gen/plain_squeeze.py`, both greedy and byte by byte: a control byte with runs and copies (1200, 930, 2432) and the old LZSS with eight flags (1252, 1178, 2587). The reference, with variable lengths and the best choice by trying all, needs 1035, 776 and 2025; only the same byte again and again needs 4722, 5154 and 8705. The numbers are in his page and the programs are in the project, so it can be measured there.
- **The simulator** is in the project from s1 and is the same one the checks use; it has only the official instructions.
