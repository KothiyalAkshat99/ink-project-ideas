# stepwise — a language for thirteen-year-olds that shows every step, says where a mistake is in words they know, walks backwards through a run, answers "why is total 12?" with what really happened, and makes an endless loop something to look at (TypeScript, standard library, terminal)

**Status:** more50 card #36 (written 2026-12-16) · **Domain:** teaching language, interpreter, time-travel debugging · **Depth:** 5/5 ·
**Platform:** TypeScript on Node 24, command line; text in and out · **Hard milestones:** H8@s3, H20@s5, H13@s7, H15@s9

**Persona:** Emefa Dzokoto, 48, she, Ho, Volta Region, Ghana. Emefa has taught programming for twenty years, at the moment to class 2B, forty-one pupils with twelve laptops, and she has a notebook in which she writes what they say when something goes wrong. She is patient and
precise, with a dry humour that her pupils notice a day later. She argues from their side: not "is the message correct" but "what will Elorm do after he has read it". In the evening she writes TypeScript. Her weak spot: she thinks in programs of ten lines. That Kwame's sort takes three million
steps, and that going back means something must have been kept, is news to her; and she once made zeros free because it was easier for the first hour.

**Why this, why now:** "Madam, it says SyntaxError. What did I do to it?" The languages at hand show the end of a program and never the way, and pupils who could do the sum on the blackboard believe they cannot program.

**What exists:** Scratch avoids mistakes in writing by having blocks, Python Tutor shows steps forwards and back in a browser for short runs, and Hedy localises keywords. This is one small program for a laptop without internet that does all of it for a language whose rules she decides:
exact numbers, messages with the right place, a way back through millions of steps, and reasons taken from the run.

**Place, concretely:** (1) Exercises from the market, the trotro to Kpando and a susu round; prices in cedis and pesewas, so 0.1 + 0.2 has to be 0.3. (2) Forty-one pupils, twelve old laptops with 2 GB and days without power, for which the program prints tables to fill in by hand.
(3) In the break they explain programs to each other in Ewe, and two girls come from Lomé and think in French: the words of the language can be theirs. (4) Thousands are written 1,000 at the market, and that is a mistake she sees every week. Teacher, pupils and school are invented.

## Stack

**Language / toolchain:** TypeScript run directly by Node 24 (types are stripped, so only erasable syntax), `node --test`. No packages, no build step.

**Kept hand-written (the measurable core):** reader and messages; numbers with six exact places; a machine that can be stopped after any step, saved and started again; the record of what was read for what; noticing that a state came back; printing tables.

**Size:** programs of up to a hundred lines, runs of up to five million steps.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | nothing to build, nothing to install |
| Run offline | PASS | text files, terminal |
| Assets obtainable | PASS | invented programs of invented pupils |
| Testable objectively | PASS | output, steps, places, states and reasons are exact by her docs; memory and repeated steps have limits |
| Size | PASS | well under 1 MB |
| Plain machine | PASS | no display needed |

## Assets

**Where she keeps it:** one folder: `docs/` (how she wants it), `lessons/`, `pupils/`, `words/`, `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/LANGUAGE.md`, `lessons/milk.step`, `lessons/trotro.step`, `lessons/trotro.txt`, `lessons/basket.step`, `notes/first-lesson.txt` | the language; three programs of the first weeks | s1 |
| `docs/STEPS.md` | what a step is and how it is shown | s2 |
| `docs/MISTAKES.md`, `pupils/` | rules for messages, what she sees most; ten programs with a mistake | s3 |
| `docs/OWN.md`, `lessons/room.step` | own words, dice | s4 |
| `docs/TOUR.md`, `lessons/milk.go`, `notes/kwame.txt` | walking through a run and back | s5 |
| `docs/NO-ZERO.md`, `pupils/selorm.step`, `notes/selorm.txt` | names without a value | s6 |
| `docs/WHY.md` | the question of every lesson | s7 |
| `docs/SHEET.md`, `lessons/susu.step`, `notes/power.txt` | tables to fill in | s8 |
| `docs/ENDLESS.md`, `notes/spoiled.txt` | what is said when a program does not stop | s9 |
| `docs/WORDS.md`, `words/ewe.words`, `words/french.words`, `lessons/milk_ewe.step`, `notes/words.txt` | the language in their words | s10 |

Check-time only (`check_inputs/`, never staged): twenty-seven more mistakes with their places, a sort of 2,000 numbers, programs that use themselves, programs that never end, nearly never end, and only look like it.

## Product thinking

**Vision.** A pupil who is stuck asks the program, gets a true answer she can read, and goes on.

**Core domain model.** `Program` (lines, blocks, own words), `Mistake` (place, sentence, help), `Number` (six places, exact), `Machine` (where it is, open words, names, what was asked), `Step`, `Picture` (a machine saved), `Tour`, `Origin` (which step gave this thing its value, what was read), `Words` (what the words of the language are called).

**Hard technical cores.** Finding which block has no `end` from the way they indent; going back without keeping everything and without running everything again; reasons that follow one thing in a list, through copies and own words; saying "never" only when it is certain.

**Planted clashes.**
- **X1 (s1 → s6):** a name without a value is 0, as she asked; then Selorm believes a wrong bill, and the old programs need their zeros.
- **X2 (s1 → s5):** running straight through the program text is the natural way to begin, also with words inside words; then the machine has to stop, be saved and go on from the middle of `area(3, 4) + area(2.5, 2)`.
- **X3 (s4 → s9):** words may use themselves, nobody said how deep.
- **X4 (s3 → s10):** the messages are full of `say`, `end` and `is`, and then these words have other names.

**Done at month 10.** Class 2B writes in Ewe or English, reads its mistakes, walks back to where it went wrong, asks why, and works on paper when there is no power.

**Test surface.** `node src/main.ts run|steps|tour|zeros|why|sheet|translate`, files as named in her docs; `walk` is the tour with keys for a person.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **Three tins of milk** (add) | — | her three programs; numbers with six places, rounding, signs; comparing, not, and, or; loops over lists that change; answers that are numbers or texts; a name without a value (a refusal passes from s6 on); a program written wrong, and one that stops on the way. | `docs/LANGUAGE.md`, `lessons/milk.step`, `lessons/trotro.step`, `lessons/trotro.txt`, `lessons/basket.step`, `notes/first-lesson.txt`. | — |
| 2 | **What is it doing?** (add) | — | the three lessons; loops with no round and lists that get longer; what was heard; long values cut; a program that stops with a mistake. | `docs/STEPS.md`, `lessons/milk.step`, `lessons/trotro.step`, `lessons/basket.step`. | — |
| 3 | **What the thirteen-year-olds read** (reliability) | H8 | HARD H8: her ten pupils; twelve mistakes of writing and names; six with blocks without end and ends without block; nine that show while it runs; two mistakes in a line. | `docs/MISTAKES.md`, `pupils/`. | — |
| 4 | **Own words** (add) | — | words used before they are explained, inside each other and by themselves; lists as copies; giving back from the middle of loops; the steps; four mistakes with their places; (rule, turn 3) the dice, same game for everybody. | `docs/OWN.md`, `lessons/room.step`. | — |
| 5 | **And what was it before?** (add) | H20 | HARD H20: the milk; the sort, states, memory and repeated steps; a word that uses itself; answers on the way back; a program that stopped; (rule, turn 3) back to the last change of a name, also far back. | `docs/TOUR.md`, `lessons/milk.step`, `lessons/milk.go`, `notes/kwame.txt`. | — |
| 6 | **No more free zeros** (remove) | — | Selorm's bill; a name made from itself, a list that is nowhere, inside an own word; programs that are right run as before; (rule, turn 3) the zeros written into old programs, only where a way without value exists, and the old programs say the same. | `docs/NO-ZERO.md`, `pupils/selorm.step`, `notes/selorm.txt`, `lessons/milk.step`. | — |
| 7 | **Why is total 12?** (add) | H13 | HARD H13: total at the end and after step 6; a bill from two branches; names inside an own word; one thing in a list, in a copy, out of a loop; (rule, turn 3) deeper; (rule, turn 4) why a line was not done. | `docs/WHY.md`, `lessons/milk.step`. | — |
| 8 | **Without a computer** (support) | — | the milk, the susu with a list, the room with own words, the trotro with a question; a program too long and one too wide for a page; (rule, turn 2) her page with the answers. | `docs/SHEET.md`, `lessons/milk.step`, `lessons/susu.step`, `notes/power.txt`. | — |
| 9 | **It is not spoiled** (reliability) | H15 | HARD H15: the forgotten line; a loop through an own word; one that grows, one that comes back late; a word without end, 999 deep is fine; a loop in a loop that is not endless; walking back from the end, why at the end. | `docs/ENDLESS.md`, `notes/spoiled.txt`, `lessons/milk.step`. | — |
| 10 | **In their own words** (refactor) | — | the milk in Ewe, with steps; a French program in which `if` is a name; why; help in Ewe, an old word that is gone; files with wrong words; English programs as before; (rule, turn 3) translating there and back, with a clash of names. | `docs/WORDS.md`, `words/ewe.words`, `words/french.words`, `lessons/milk_ewe.step`, `notes/words.txt`. | — |
<!-- /roadmap -->

Shape: run (s1), see every step (s2); messages for pupils (s3, reliability); own words (s4); back (s5); no free zeros (s6, remove); why (s7); paper (s8, support); it is not spoiled (s9, reliability); their own words (s10, refactor).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — Three tins of milk (add)
**Turn-1 intent:** Emefa teaches programming to thirteen-year-olds in Ho and is tired of languages that say SyntaxError to them (notes/first-lesson.txt). She is making a small one herself, Step, later with every step shown and a way back. TypeScript, run directly by Node 24, no packages, started as node src/main.ts. docs/LANGUAGE.md is the language, lessons/ has three programs of the first weeks. First step: `run FILE` runs a program. Good messages come later; for now the line is enough.
**Fixtures:** `docs/LANGUAGE.md`, `lessons/milk.step`, `lessons/trotro.step`, `lessons/trotro.txt`, `lessons/basket.step`, `notes/first-lesson.txt`.
**Hidden checks:** her three programs; numbers with six places, rounding, signs; comparing, not, and, or; loops over lists that change; answers that are numbers or texts; a name without a value (a refusal passes from s6 on); a program written wrong, and one that stops on the way.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reader, numbers, lists |
| 2 | C? | is 1 / 3 * 3 really 0.999999, and would a pupil understand that (claim) | exact places |
| 3 | add | a line typed alone, without a file: `try` reads one line after the other and runs it at once, names stay (no spec) | parts of a program |
| 4 | M | `say` with a number of cedis should be able to show two places: 37.50; she wants to see a proposal that fits into the language (no spec) | language design |
| 5 | Q | why does changing `b` not change `a` after `set b to a` (explain only) | boxes |
| 6 | wrap | README for a colleague at another school | — |

### S2 — What is it doing? (add)
**Turn-1 intent:** pupils see what a program says and never what it does. On the blackboard Emefa writes a line for every step: price is 12.5, total is 0, round 1 of 3. `steps FILE` should print this for any program; docs/STEPS.md says exactly what counts as a step and what stands in the line.
**Fixtures:** `docs/STEPS.md`, `lessons/milk.step`, `lessons/trotro.step`, `lessons/basket.step`.
**Hidden checks:** the three lessons; loops with no round and lists that get longer; what was heard; long values cut; a program that stops with a mistake.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | steps as a record |
| 2 | B? | a loop that is over has no line | the last look |
| 3 | add | only some names or some lines: `--only total`, `--line 5` (no spec) | filters |
| 4 | add | the same as a picture in the terminal: the program left, an arrow at the line, the names right, one key for each step (no spec) | a screen fed by steps |
| 5 | T | the numbers of steps in loops inside loops | counting |
| 6 | wrap | README, with the milk | — |

### S3 — What the thirteen-year-olds read (reliability)
**Hard part:** the place a reader gets stuck is often not the place of the mistake, above all when an `end` is missing: the count is wrong at the last line, and only the indentation shows where. She sees it fail as: Mawuena gets a message about the last line when the `if` in line 5 has no end; Yayra is told about an unknown sign and not that her quote came from a phone;
three messages at once and the pupil reads none. The check runs thirty-seven wrong programs; the places were worked out by hand; each has to give exactly one place, the help she asked for, and no word from a computer science book.
**Turn-1 intent:** pupils/ has ten programs from Thursday, each with one mistake, and what the program says to them now is of no use. "They are thirteen", it begins in docs/MISTAKES.md: one mistake at a time, the right place to the letter, words they know, and what they probably meant. The table there is what Emefa sees most often. She wants the messages to follow that, for mistakes in writing and for those while a program runs.
**Fixtures:** `docs/MISTAKES.md`, `pupils/`.
**Hidden checks:** HARD H8: her ten pupils; twelve mistakes of writing and names; six with blocks without end and ends without block; nine that show while it runs; two mistakes in a line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | places, help, sentences |
| 2 | C? | "it finds the block without an end": also when a pupil does not indent at all (claim) | the rule with blanks |
| 3 | add | `--try`: the program with the help put in, shown with the change marked, never written into the file (no spec) | from help to edit |
| 4 | add | a count for the teacher, over a folder of programs: which mistakes, how often, whose; names only on her own page (no spec) | kinds of mistakes |
| 5 | M | some sentences are too long for Senam, who reads slowly: none longer than twelve words (no spec) | all sentences in one place |
| 6 | Q | why was this mistake in line 3 not found before it ran (explain only) | reading and running |
| 7 | wrap | README | — |

### S4 — Own words (add)
**Turn-1 intent:** the programs of 2B get long because the same four lines stand in them five times. Time for own words: `to area(w, h)` ... `end`, and then `area(3, 4)` as if it had always been there. docs/OWN.md has the rules, what a word sees and what it gives back, and what its steps look like. lessons/room.step is the first one they will write.
**Fixtures:** `docs/OWN.md`, `lessons/room.step`.
**Hidden checks:** words used before they are explained, inside each other and by themselves; lists as copies; giving back from the middle of loops; the steps; four mistakes with their places; (rule, turn 3) the dice, same game for everybody.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | calls, names, steps inside |
| 2 | B? | after a word was used, the program's own `i` has another value | names of their own |
| 3 | add | `dice(6)` and `--dice`, the end of the doc: ludo on Friday, the same throws for everybody | exact random numbers |
| 4 | add | `use room.step`: words from another file, for the five she gives them (no spec) | places in two files |
| 5 | Q | can a word change a list of the program at all (explain only) | copies |
| 6 | wrap | README | — |

### S5 — And what was it before? (add)
**Hard part:** going back means either keeping every state, which is gigabytes for Kwame's sort, or running from the beginning for every step back, which is a minute each time; and the machine can be in the middle of a value, inside three own words, with the dice thrown and questions asked. She sees it fail as: "one back" shows the list as it was two
steps ago; the dice shows something else on the way forward; the laptop stands still. The check tours a sort with 2,998,929 steps, compares every state with truth, allows 500 MB, and at most 5 of 100 steps run again for one instruction.
**Turn-1 intent:** Kwame asked what total was before it was wrong (notes/kwame.txt), and Emefa could only run it again. docs/TOUR.md describes a walk through a run, forwards and back, from a file of instructions, and what is printed at every stop. It has to work for his sort of 2,000 numbers on a laptop with 2 GB; the last part says how much memory and how much running again is allowed. `back to NAME` can wait.
**Fixtures:** `docs/TOUR.md`, `lessons/milk.step`, `lessons/milk.go`, `notes/kwame.txt`.
**Hidden checks:** HARD H20: the milk; the sort, states, memory and repeated steps; a word that uses itself; answers on the way back; a program that stopped; (rule, turn 3) back to the last change of a name, also far back.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | pictures of the machine, running again |
| 2 | C? | is it the same state, coming from the left and from the right (claim) | exact state |
| 3 | add | `back to total`: the last step that gave the name a value, the end of the doc | searching backwards |
| 4 | add | `walk`: the same with keys on the screen, and a line that shows where in the run we are (no spec) | a person's hands |
| 5 | L | the first run of the sort feels long: where does the time go, and a sign that it is working (no spec) | measuring |
| 6 | Q | why not simply keep the changes (explain only) | trade-offs |
| 7 | wrap | README with Kwame's sort | — |

### S6 — No more free zeros (remove)
**Turn-1 intent:** Selorm wrote `totl` in one line, the bill said 0, and he believed it, because a name without a value is 0 in Step. That was Emefa's own idea, for an easy first hour (notes/selorm.txt). It goes. docs/NO-ZERO.md says what a pupil is told instead. First the mistake itself, everywhere a name is read; what happens to last year's programs is the next thing.
**Fixtures:** `docs/NO-ZERO.md`, `pupils/selorm.step`, `notes/selorm.txt`, `lessons/milk.step`.
**Hidden checks:** Selorm's bill; a name made from itself, a list that is nowhere, inside an own word; programs that are right run as before; (rule, turn 3) the zeros written into old programs, only where a way without value exists, and the old programs say the same.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | no value is a mistake |
| 2 | Q | which of her lessons would stop now (explain only) | looking before changing |
| 3 | add | `zeros FILE --out NEW` from the doc, for a year of old programs | ways through a program |
| 4 | M | a name that nearly exists: here too say that Selorm probably meant `total` (no spec) | help at run time |
| 5 | refactor | reading a name happens in six places now; she wants one (no spec) | structure |
| 6 | wrap | a paragraph for colleagues: what changed and why | — |

### S7 — Why is total 12? (add)
**Hard part:** the answer must be what happened in this run: the step that gave the value, what was really read for it, each thing from the step it came from, and the one condition that let it happen. She sees it fail as: the last line with `set total` in the text, which was not done this time; `h` of the program instead of `h` of the own word; a thing in a list explained by the last change of
another thing; "because line 5" when line 5 said no. The check compares the answers for a program with a loop, conditions, an own word that changes what it was given, and a copied list, at the end and in the middle.
**Turn-1 intent:** "Madam, why is it 12?" It is the question of every lesson, and Emefa answers it with a finger on the blackboard going up line by line. `why FILE NAME`, and with `--at STEP`, should do what her finger does: which step gave the value, what was read for that and where it came from, and what it depended on. docs/WHY.md has the form of the answer; the two parts marked "later" are for later.
**Fixtures:** `docs/WHY.md`, `lessons/milk.step`.
**Hidden checks:** HARD H13: total at the end and after step 6; a bill from two branches; names inside an own word; one thing in a list, in a copy, out of a loop; (rule, turn 3) deeper; (rule, turn 4) why a line was not done.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | origins |
| 2 | B? | right of `or` something is named that was never looked at | what was really read |
| 3 | add | `--deeper N`, the first of the later parts | the same question again, nothing twice |
| 4 | add | why was line 8 not done, the other one | conditions from outside to inside |
| 5 | M | for the youngest: the same answer as a sentence, "total is 25 because ..." (no spec) | wording from facts |
| 6 | Q | when is "because of line 4" not the whole truth (explain only) | limits of an answer |
| 7 | wrap | README with one answer explained | — |

### S8 — Without a computer (support)
**Turn-1 intent:** on days without power the pupils are the computer, and Emefa draws the tables by hand, forty-one times (notes/power.txt). `sheet FILE --out F.txt` should make the page: the program, below it a table with a line for every step, the first ones filled in, gaps where the pupils have to think. docs/SHEET.md shows it. Plain text, for the printer in the office.
**Fixtures:** `docs/SHEET.md`, `lessons/milk.step`, `lessons/susu.step`, `notes/power.txt`.
**Hidden checks:** the milk, the susu with a list, the room with own words, the trotro with a question; a program too long and one too wide for a page; (rule, turn 2) her page with the answers.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | table from steps |
| 2 | add | `--answers`, the page for her; both have to fit when one lies on the other | same widths |
| 3 | add | a page as a file of what a pupil filled in, and the first line where it is wrong, with a word of praise for what is right (no spec) | comparing, tone |
| 4 | M | harder and easier ones: how many lines are filled in, `--help-lines 6`, and a gap for a line of the program instead of a value (no spec) | kinds of gaps |
| 5 | B? | a list in the first line has the values it gets later | state at that step |
| 6 | wrap | README | — |

### S9 — It is not spoiled (reliability)
**Hard part:** one may say "this never ends" only if it is certain, and a pupil trusts that word. That needs the whole state, with the rounds of the loops around it, the open words and the dice, looked at each time without making everything slow. She sees it fail as: the laptop hangs; a lesson with a loop in a loop is called endless; "Maximum call stack size exceeded"; and
afterwards nothing can be looked at. The check runs programs that come back to the same state, that grow, that come back too late to be noticed, that only look like it, and words that open a thousand words; then it walks back from the end, also after five million steps.
**Turn-1 intent:** Dela pressed run, nothing came back, she closed the laptop and said she had spoiled it; she did not touch one for two weeks (notes/spoiled.txt). docs/ENDLESS.md: a program that does not stop is stopped, gently, with what can be said about it and nothing that is not certain, and then it can be walked and questioned like any other run.
**Fixtures:** `docs/ENDLESS.md`, `notes/spoiled.txt`, `lessons/milk.step`.
**Hidden checks:** HARD H15: the forgotten line; a loop through an own word; one that grows, one that comes back late; a word without end, 999 deep is fine; a loop in a loop that is not endless; walking back from the end, why at the end.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | certain, probable, too deep |
| 2 | C? | does looking for it make normal programs slower, and how much (claim) | cost of watching |
| 3 | support | for a loop that was stopped: the first, second and last three rounds as a small table, so that Dela sees what does not change (no spec) | rounds from a run |
| 4 | add | a question to the pupil instead of an answer: "what would have to change so that x > 0 is no?", with the names of the condition (no spec) | conditions and names |
| 5 | Q | can one always know whether a program ends (explain only) | limits |
| 6 | wrap | README, and one sentence for the wall | — |

### S10 — In their own words (refactor)
**Turn-1 intent:** in the break they explain programs to each other in Ewe, then come back and misspell `repeat`; and since January there are Afi and Mawuena from Lomé, who think in French. Class 2B voted on words (notes/words.txt, words/). Today the English words are all over the program: in the reader, in the messages, in yes and no. docs/WORDS.md says how it should be: one table, a first line `words ewe.words`, and help that speaks the pupils' words. Rewriting programs into other words comes later.
**Fixtures:** `docs/WORDS.md`, `words/ewe.words`, `words/french.words`, `lessons/milk_ewe.step`, `notes/words.txt`.
**Hidden checks:** the milk in Ewe, with steps; a French program in which `if` is a name; why; help in Ewe, an old word that is gone; files with wrong words; English programs as before; (rule, turn 3) translating there and back, with a clash of names.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one table of words |
| 2 | B? | the help suggests `say` to somebody who writes `gblɔ` | messages from the table |
| 3 | add | `translate`, the last part of the doc: programs of 2B for the other class and back | rewriting without touching the rest |
| 4 | add | the sentences of the messages from a file too, so that Madam Akosua can write them in Ewe; what is missing stays English (no spec) | sentences with gaps |
| 5 | T | there and back again gives the same file, for every program in the folder | round trip |
| 6 | wrap | README in which somebody finds out how to add Twi | — |

## Concerns

- **Pupils are never the joke.** They are right to be confused; the program is what has to change. Dela, Selorm and Kwame are clever.
- **Places by hand:** the list for s3 was written from the doc and the reference had to agree; where the doc leaves room (what exactly a sentence says) only place, help and forbidden words are checked.
- **Limits on memory and work (s5)** do not prescribe how: pictures of the machine, a list of changes, or both. 500 MB leaves room for Node itself; the number of repeated steps is reported by the program.
- **Ewe and French:** the word files are what an invented class agreed on, not a standard; names, texts and notes stay as they are.
- **Removed on purpose:** free zeros; the one spec of s1 that needs them accepts a refusal.
