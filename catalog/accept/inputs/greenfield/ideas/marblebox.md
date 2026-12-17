# marblebox — physics problems in Somali and English, always new, always with one sane answer, with the wrong answers pupils really give, and a game with marbles (F#, .NET base library, terminal)

**Status:** more50 card #37 (written 2026-12-16) · **Domain:** problem generation, exact units and digits, diagnosis of mistakes · **Depth:** 5/5 ·
**Platform:** F# on .NET 8, command line; text in and out · **Hard milestones:** H19@s3, H10@s4, H13@s7, H2@s9

**Persona:** Khadija Warsame, 27, she, Hargeisa. Khadija studied physics, writes software for learning, and sits in Mr. Cabdi's lessons whenever he lets her. She chose F# because a unit should be something the compiler, or at least the program, can be angry about. She wants variety: two problems that
feel the same and she throws both away. Her notes are short and mostly quotes. She is quick to reject and quick to say why. Her weak spot: what she corrects is corrected, and what was printed yesterday she has already forgotten, until the copy shop sends a bill.

**Why this, why now:** "1 is 24, 2 is 9.8, 3 is b." Four classes share one paper from 2009 and know it by number. They are not lazy; the paper is.

**What exists:** Moodle's calculated questions and the R package exams put random numbers into a text, and leave it to the author that they make sense. This program searches for numbers that have exactly one answer a pupil can work out, counts units and digits the way her teachers do, and knows which mistake gives which wrong answer.

**Place, concretely:** (1) Every problem has a Somali and an English text, both hers; the national exam is in four choices. (2) Trucks to Berbera, wells and berkads (rainwater cisterns) instead of trains and swimming pools. (3) Classes of forty without calculators: numbers have to "behave". (4) Papers are copied in a shop
that is paid by the page, so a paper that changes for no reason costs money. Teachers, pupils and the shop are invented.

## Stack

**Language / toolchain:** F# on the .NET 8 SDK, base library only (`System.Numerics.BigInteger` is in it). No NuGet packages; tests are a small console project.

**Kept hand-written (the measurable core):** formulas and their units; exact fractions; a search through settings with conditions; digits and rounding; changed formulas for mistakes; a box that remembers what was printed.

**Size:** kinds with up to some hundred thousand settings, papers of twenty problems.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | .NET 8 SDK, no restore from outside needed |
| Run offline | PASS | text files, terminal |
| Assets obtainable | PASS | all written for this card |
| Testable objectively | PASS | with given numbers everything is exact by her docs; with a seed a judge solves every problem again |
| Size | PASS | well under 1 MB |
| Plain machine | PASS | no display needed |

## Assets

**Where she keeps it:** one folder: `docs/` (how she wants it), `kinds/`, `kinds2/`, `papers/`, `shared/`, `marbles/`, `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/KINDS.md`, `kinds/cart.kind`, `kinds/walk.kind`, `kinds/well.kind`, `notes/why.txt` | what a kind is; the first three | s1 |
| `docs/PAPER.md`, `papers/form2.paper`, `papers/names.paper`, `papers/2b.txt` | a paper and its answers; the class | s2 |
| `docs/SOLVE.md`, `kinds/ball.kind`, `kinds/fall.kind`, `notes/staff-room.txt` | equations, conditions, sane numbers | s3 |
| `docs/UNITS.md`, `kinds/truck.kind`, `kinds/berkad.kind`, `notes/digits.txt` | units and digits, and what came back in red | s4 |
| `docs/CHOICES.md`, `kinds/truck4.kind`, `kinds/moving.kind`, `papers/exam.paper`, `notes/cabdi.txt` | four answers | s5 |
| `docs/NO-NAMES.md`, `notes/mahad.txt` | why the names go | s6 |
| `docs/TRACE.md`, `notes/hodan.txt` | where a wrong number comes from | s7 |
| `docs/SHARED.md`, `shared/`, `kinds2/`, `notes/eleven.txt` | facts and words in one place | s8 |
| `docs/BOX.md`, `notes/thirty-copies.txt` | what was printed, and corrections | s9 |
| `docs/MARBLES.md`, `marbles/forces.box`, `notes/box.txt` | the game | s10 |

Check-time only (`check_inputs/`, never staged): kinds that only one setting in fifty thousand fits, or none; files with mistakes; kinds with mixed units; seventy-nine answers of pupils; six papers with five sets of corrections; judges that solve every problem again.

## Product thinking

**Vision.** Mr. Cabdi asks for a paper on Sunday and gets one nobody has seen, with nothing in it that he has to mark twice, and afterwards he knows what 2B did not understand.

**Core domain model.** `Kind` (picks, facts, what is asked, texts, conditions, known mistakes), `Formula` (a tree with places), `Unit` (a factor and powers), `Setting` (one number for each pick), `Answer` (exact value, digits, how it is written), `Choice`, `Mistake` (a change of formula or numbers), `Paper`, `Printed` (what is out there), `Game`.

**Hard technical cores.** Knowing that there is one answer and not two; exact numbers until the last moment; a mistake as a small change of a formula, with a name a teacher understands; keeping what was printed while everything it came from may change.

**Planted clashes.**
- **X1 (s1 → s4):** a unit is a word behind a number and the answer has at most three places, as she asked; then units are calculated with and the digits come from the numbers.
- **X2 (s2 → s6):** names of pupils make papers friendly, until Mahad; the old papers with names still have to come out the same.
- **X3 (s2 → s9):** "the same file gives the same paper" comes from the seed; after a correction the seed gives other numbers, and thirty copies are out there.
- **X4 (s5 → s7):** the `wrong` lines are there to fill up four answers; then they have to explain a number, alone and together with others.

**Done at month 10.** Form 2 to 4 have new papers every month, corrected ones cost one page and not six, teachers get a reason for a wrong number, and the tin is on every laptop.

**Test surface.** `marblebox problem|paper|problems|trace|uses|reprint|play`, files as named in her docs.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **A bucket, a cart, the way to school** (add) | — | her three kinds with given numbers in both languages; a formula with everything in it; many seeds, every value has its turn, the same seed the same; five files with a mistake. From s4 on answers have other digits: both pass. | `docs/KINDS.md`, `kinds/cart.kind`, `kinds/walk.kind`, `kinds/well.kind`, `notes/why.txt`. | — |
| 2 | **Four classes, one paper** (support) | — | three papers read and solved again by a judge: numbering, line breaks, no problem twice, answers in order; the same to the byte; (rule, turn 3) a name for everybody before anybody has a second one (from s6 on there are none). | `docs/PAPER.md`, `papers/form2.paper`, `papers/names.paper`, `papers/2b.txt`. | — |
| 3 | **Which of them do I mark wrong?** (add) | H19 | HARD H19: both kinds and two harder ones over many seeds, solved again; given numbers with two, no and unfit answers; a kind nothing fits; a paper; (rule, turn 3) every setting that fits, in order; a request for more than there are. | `docs/SOLVE.md`, `kinds/ball.kind`, `kinds/fall.kind`, `notes/staff-room.txt`. | — |
| 4 | **Who measured that?** (reliability) | H10 | HARD H10: what came back in red; fifteen settings with mixed units, twenty for digits, halves and powers of ten; six files whose units do not fit; four kinds solved again, with conditions in mixed units; her first paper. | `docs/UNITS.md`, `kinds/truck.kind`, `kinds/berkad.kind`, `kinds/well.kind`, `notes/digits.txt`. | — |
| 5 | **What they really write** (add) | — | eighteen settings where wrong answers fall together, are below 0 or too near, and of a kind that hardly has four; without choices as before; (rule, turn 3) two papers, the letter in the key. | `docs/CHOICES.md`, `kinds/truck4.kind`, `kinds/moving.kind`, `papers/exam.paper`, `notes/cabdi.txt`. | — |
| 6 | **There is one Mahad in 2B** (remove) | — | a pupil at the beginning and in the middle of sentences, in both languages; an old paper whose list of names is gone prints like one that never had it; one word about it on the error output; her papers solved again. | `docs/NO-NAMES.md`, `papers/names.paper`, `papers/form2.paper`, `kinds/walk.kind`, `notes/mahad.txt`. | — |
| 7 | **How did she get 2700?** (add) | H13 | HARD H13: answers that are right in another unit, with other digits or without a unit; thirty-five from one mistake, several of them with two explanations; ten from none; (rule, turn 3) thirteen from two mistakes. | `docs/TRACE.md`, `kinds/truck4.kind`, `kinds/moving.kind`, `kinds/berkad.kind`, `notes/hodan.txt`. | — |
| 8 | **Said once** (refactor) | — | the three kinds in both languages; capitals at the beginning; a fact or a word that is nowhere, a fact twice; old kinds and choices as before; (rule, turn 3) who uses what. | `docs/SHARED.md`, `shared/facts.txt`, `shared/words.txt`, `kinds2/well.kind`, `kinds2/berkad.kind`, `kinds2/cart.kind`, `notes/eleven.txt`. | — |
| 9 | **Thirty copies of the others** (reliability) | H2 | HARD H2: another g; one Somali word; notes, a new kind and a word nobody uses; smaller ranges, a new condition and other steps; every paper solved again, kept numbers compared, the report checked, a third print the same; (rule, turn 3) a kind that is gone. | `docs/BOX.md`, `shared/facts.txt`, `kinds2/well.kind`, `papers/form2.paper`, `notes/thirty-copies.txt`. | — |
| 10 | **The tin with the marbles** (add) | — | four games played by a judge that reads each problem, solves it and answers right or wrong: the count of every colour, five at most, the empty box, no problem twice while there are others; (rule, turn 3) what `trace` says after a wrong answer. | `docs/MARBLES.md`, `marbles/forces.box`, `notes/box.txt`. | — |
<!-- /roadmap -->

Shape: one kind (s1); papers (s2, support); one sane answer (s3); units and digits (s4, reliability); four choices (s5); no more names (s6, remove); where a wrong number comes from (s7); said once (s8, refactor); corrections and what is printed (s9, reliability); the tin with the marbles (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — A bucket, a cart, the way to school (add)
**Turn-1 intent:** four classes in Hargeisa share one physics paper from 2009 and know the answers by number (notes/why.txt). Khadija, physics graduate, wants a program that makes new ones from a kind of problem: text in Somali and English, numbers picked, answer worked out. Papers, sane numbers and real wrong answers come over the next months. F# on .NET 8, no NuGet packages, a command named marblebox. docs/KINDS.md is the format, kinds/cart.kind, walk.kind and well.kind are her first three. First step: `problem FILE`, with a seed or with given numbers.
**Fixtures:** `docs/KINDS.md`, `kinds/cart.kind`, `kinds/walk.kind`, `kinds/well.kind`, `notes/why.txt`.
**Hidden checks:** her three kinds with given numbers in both languages; a formula with everything in it; many seeds, every value has its turn, the same seed the same; five files with a mistake. From s4 on answers have other digits: both pass.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading kinds, formulas, picking |
| 2 | B? | the last value of a `pick` never seems to come | ends of a range |
| 3 | add | she writes a kind and wants to see at once what it does: `marblebox look FILE` shows the ranges, the smallest and the largest answer, three examples (no spec) | overview of a kind |
| 4 | M | two that are nearly the same bore her: three examples should be as different as possible (no spec) | what different means |
| 5 | Q | does a seed give the same problem on another computer, and after she adds a line (explain only) | random numbers of her own |
| 6 | wrap | README with her first kind, for a teacher who wants to write one | — |

### S2 — Four classes, one paper (support)
**Turn-1 intent:** Mr. Cabdi will use it if what he gets is a sheet he can copy and a second one with the answers. docs/PAPER.md describes both, papers/form2.paper is his first order: three carts, two wells, two ways to school, in Somali. `paper FILE` should write the two text files. The part about names of pupils can wait.
**Fixtures:** `docs/PAPER.md`, `papers/form2.paper`, `papers/names.paper`, `papers/2b.txt`.
**Hidden checks:** three papers read and solved again by a judge: numbering, line breaks, no problem twice, answers in order; the same to the byte; (rule, turn 3) a name for everybody before anybody has a second one (from s6 on there are none).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | two files from one order |
| 2 | Q | two classes sit next to each other: how does he get a paper A and B with the same kinds (explain only) | seeds |
| 3 | add | the class list, the second part of the doc: everybody in 2B has a problem with their name | one after the other, fair |
| 4 | support | Cabdi has five classes: an order file for a whole week, all papers into one folder, with a list of what was written (no spec) | many papers |
| 5 | M | a paper with both languages, Somali first, the English below each problem (no spec) | layout from one setting |
| 6 | wrap | README page for Mr. Cabdi, no computer words | — |

### S3 — Which of them do I mark wrong? (add)
**Hard part:** random numbers nearly always give a formula something to chew on, and hardly ever a good problem: a thrown ball passes a height twice, a root has no end, conditions leave one setting in fifty thousand. She sees it fail as: two pupils with two answers, both right; 3.162277 s for somebody without a calculator; a program that says nothing
fits after a hundred tries, or tries for ever. The check solves every problem again by itself, asks for kinds with one, two and three possible settings, and for one with none.
**Turn-1 intent:** in the staff room Mr. Cabdi asked which of two pupils he should mark wrong, and both were right (notes/staff-room.txt). docs/SOLVE.md says what Khadija wants: a problem may be an equation with one unknown, with conditions, and nobody ever gets numbers with no answer, two answers or an ugly one, also when nearly nothing fits. kinds/ball.kind and kinds/fall.kind are written that way. `problem` and `paper` first; the command that lists many is for later.
**Fixtures:** `docs/SOLVE.md`, `kinds/ball.kind`, `kinds/fall.kind`, `notes/staff-room.txt`.
**Hidden checks:** HARD H19: both kinds and two harder ones over many seeds, solved again; given numbers with two, no and unfit answers; a kind nothing fits; a paper; (rule, turn 3) every setting that fits, in order; a request for more than there are.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | roots in a range, conditions, search |
| 2 | C? | it always finds one if there is one: also with one in fifty thousand (claim) | complete search |
| 3 | add | `problems --count`, the end of the doc: she wants to look at forty in a row and throw out kinds | all different, all there are |
| 4 | L | a kind with four picks takes long before the first problem appears (no spec) | conditions looked at early |
| 5 | Q | why does the ball that turns round at exactly 20 m have one answer (explain only) | double roots |
| 6 | add | when nothing fits: which condition throws out most (no spec) | reasons from a search |
| 7 | wrap | README: how to write a condition | — |

### S4 — Who measured that? (reliability)
**Hard part:** the answer has to be right in a unit nobody calculated in, with as many digits as the least exact number, and a half goes up, which a floating number does not know. She sees it fail as: 2700 km in 45 minutes; 30184.0000001 Pa; 9.5 rounded to 9; "100 m" when two digits were meant. The check compares forty settings worked out in exact fractions, with
mL and g, km/h and m/s2, minutes and kW, people who are counted and not measured, and six files whose units cannot be right.
**Turn-1 intent:** a paper came back with red ink (notes/digits.txt): the truck drives 2700 km in 45 minutes, and a berkad has a pressure with twelve digits. Until now a unit is a word behind a number, as Khadija asked in spring. docs/UNITS.md says how it should be: units are calculated with, a formula that gives the wrong one is a mistake in the file, and the digits follow from the numbers given. All commands, also the old papers.
**Fixtures:** `docs/UNITS.md`, `kinds/truck.kind`, `kinds/berkad.kind`, `kinds/well.kind`, `notes/digits.txt`.
**Hidden checks:** HARD H10: what came back in red; fifteen settings with mixed units, twenty for digits, halves and powers of ten; six files whose units do not fit; four kinds solved again, with conditions in mixed units; her first paper.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | units in formulas, digits, exact numbers |
| 2 | C? | never rounded on the way: also with the root (claim) | exact until the end |
| 3 | add | Mr. Cabdi writes a comma where she has a point, and other teachers do not: a line `comma` in a paper (no spec) | writing apart from calculating |
| 4 | M | the key shows how one gets there: the formula with numbers and units, one line (no spec) | steps from a formula |
| 5 | T | a table of halves: 0.5, 9.95, 99.5, 0.0995 | rounding up into the next place |
| 6 | wrap | half a page on digits for the teachers | — |

### S5 — What they really write (add)
**Turn-1 intent:** the national exam has four answers, A to D, and Mr. Cabdi wants to train for it. Khadija went through forty-one exercise books (notes/cabdi.txt): they are wrong in always the same ways. Those should be the other three answers. docs/CHOICES.md: lines `wrong` in a kind, and how four are chosen so that none looks like another. `problem --choices` first, kinds/truck4.kind and kinds/moving.kind have such lines; papers after that.
**Fixtures:** `docs/CHOICES.md`, `kinds/truck4.kind`, `kinds/moving.kind`, `papers/exam.paper`, `notes/cabdi.txt`.
**Hidden checks:** eighteen settings where wrong answers fall together, are below 0 or too near, and of a kind that hardly has four; without choices as before; (rule, turn 3) two papers, the letter in the key.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | other formulas, distance, order |
| 2 | B? | two answers look the same after rounding | written form counts |
| 3 | add | `choices` in papers/exam.paper, with the letters in the key | layout, key |
| 4 | M | pupils say "always take C": how often is each letter right over her kinds, and what can be done (no spec) | counting, place of the right one |
| 5 | add | a list for the teacher: for each wrong letter, what that pupil did (no spec) | reasons kept with choices |
| 6 | wrap | README: how to write a `wrong` line | — |

### S6 — There is one Mahad in 2B (remove)
**Turn-1 intent:** a problem had Mahad in it, with a bucket and his foot; there is one Mahad in 2B and now he is called Bucket, and his mother came to school (notes/mahad.txt). Khadija liked the names, she asked for them. They go, for good. docs/NO-NAMES.md: papers say a pupil, or arday, and the old paper files, which all have the line, still print with the same numbers as before.
**Fixtures:** `docs/NO-NAMES.md`, `papers/names.paper`, `papers/form2.paper`, `kinds/walk.kind`, `notes/mahad.txt`.
**Hidden checks:** a pupil at the beginning and in the middle of sentences, in both languages; an old paper whose list of names is gone prints like one that never had it; one word about it on the error output; her papers solved again.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a part taken out, old files alive |
| 2 | Q | where could a name of a pupil still be, in files the program has written (explain only) | looking for what is left |
| 3 | refactor | the code for drawing names was in three places; nothing of it should be left (no spec) | really gone |
| 4 | M | always "a pupil" is dull: a neutral person for each kind, a driver, a shepherd, a baker, written in the kind (no spec) | variety without names |
| 5 | T | for each paper in papers/: the same numbers with the line and without | old and new |
| 6 | wrap | three sentences to Mahad's mother, what was changed, and the README | — |

### S7 — How did she get 2700? (add)
**Hard part:** a wrong number can be wrong in a hundred ways, and a teacher repeats to a child what the program says. It has to be true: the mistake really gives that number, with the digits the pupil wrote, in her unit, and everything that gives it is named. She sees it fail as: "forgot the 2", and without the 2 something else comes out; 45000 m called wrong; a reason for every
number. The check asks about seventy-nine answers to seven kinds: right, right with a flaw, from one mistake, from two, from none, and compares every line.
**Turn-1 intent:** Hodan wrote 2700 km for a drive of 45 minutes, Liban 0.75 km/h (notes/hodan.txt). Khadija sees at once how, for one of them; with forty-one books she sees nothing. docs/TRACE.md: `trace` gets the kind, its numbers and what a pupil said, and prints every mistake that really gives that number, in her order, or says that it does not know. One mistake at a time for now; two together come after.
**Fixtures:** `docs/TRACE.md`, `kinds/truck4.kind`, `kinds/moving.kind`, `kinds/berkad.kind`, `notes/hodan.txt`.
**Hidden checks:** HARD H13: answers that are right in another unit, with other digits or without a unit; thirty-five from one mistake, several of them with two explanations; ten from none; (rule, turn 3) thirteen from two mistakes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | changed formulas, what "the same number" means |
| 2 | C? | everything it says does give that number (claim) | worked out again |
| 3 | add | two at once, the last part of the doc: Hodan often does two things | pairs that make sense together |
| 4 | support | a whole class: a file with name and answer for each problem, and a page that says which mistake how often, without names (no spec) | counting by mistake |
| 5 | M | to the pupil, not to the teacher: "look at the minutes again", one hint for each mistake, in Somali and English (no spec) | texts for mistakes |
| 6 | Q | two explanations fit the same number: how does one find out which (explain only) | choosing numbers that tell them apart |
| 7 | wrap | README with Hodan's 2700 | — |

### S8 — Said once (refactor)
**Turn-1 intent:** g is in eleven files, three times wrong, and the Somali word for force is spelled in three ways (notes/eleven.txt); each time Khadija corrects one she forgets two. docs/SHARED.md: facts and words in shared/, one place each, and kinds that use them, like those in kinds2/. Kinds that do not use any have to give exactly what they gave before, she has papers out there. The list of who uses what can follow.
**Fixtures:** `docs/SHARED.md`, `shared/facts.txt`, `shared/words.txt`, `kinds2/well.kind`, `kinds2/berkad.kind`, `kinds2/cart.kind`, `notes/eleven.txt`.
**Hidden checks:** the three kinds in both languages; capitals at the beginning; a fact or a word that is nowhere, a fact twice; old kinds and choices as before; (rule, turn 3) who uses what.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | shared facts and words, places of mistakes |
| 2 | B? | a word at the beginning of a sentence has a small letter | `[Force]` |
| 3 | add | `uses`, so that she knows what she touches when she corrects g | looking from the other side |
| 4 | support | `move-facts`: go through kinds/, show which lines could become `use`, change nothing without her yes (no spec) | careful rewriting |
| 5 | Q | what will happen to papers that are printed already when she corrects g now (explain only) | looking ahead |
| 6 | wrap | README; a page for her colleague who writes the Somali | — |

### S9 — Thirty copies of the others (reliability)
**Hard part:** a paper is made from a seed, ranges, conditions, facts and words, and after a correction all of them may be different, while the copies out there are not. What was printed has to be remembered well enough to make the paper again around a correction. She sees it fail as: g becomes 9.81 and the carts have other masses; one mass is
too large now and all seven problems are new; the report says "the same" and a line is broken elsewhere. The check prints six papers, corrects in five ways (a fact, a word, only notes, ranges, a kind gone), prints twice, and compares bytes, numbers and the report.
**Turn-1 intent:** the ministry's book says g = 9.81 now. Six papers are printed, thirty copies each, and Faarax's copy shop is paid by the page (notes/thirty-copies.txt). docs/BOX.md: a paper printed with `--box` is remembered, and `reprint` makes all of them again after a correction, with only that changed which the correction touches, and says which. The case that a kind is gone can wait.
**Fixtures:** `docs/BOX.md`, `shared/facts.txt`, `kinds2/well.kind`, `papers/form2.paper`, `notes/thirty-copies.txt`.
**Hidden checks:** HARD H2: another g; one Somali word; notes, a new kind and a word nobody uses; smaller ranges, a new condition and other steps; every paper solved again, kept numbers compared, the report checked, a third print the same; (rule, turn 3) a kind that is gone.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | what was printed, what still fits |
| 2 | C? | a correction in one kind never changes a paper without it (claim) | independence |
| 3 | add | a kind that is gone or has a mistake: the last point of the doc | one fails, the others do not |
| 4 | add | `--dry`: only say what would change, write nothing, with the pages to copy and what Faarax will charge (no spec) | looking first |
| 5 | support | a slip for the pupils who have the old copy: "problem 4: read 9.81 instead of 9.8" (no spec) | differences in words |
| 6 | Q | why not just print with the old seed again (explain only) | where numbers come from |
| 7 | wrap | README: how to correct something | — |

### S10 — The tin with the marbles (add)
**Turn-1 intent:** in Mr. Cabdi's class the kinds are marbles in a biscuit tin: one draws, solves, keeps the marble if it is right, and if not it goes back with another one of its colour (notes/box.txt). On Friday nobody went home at the bell. Khadija wants that for the laptop: `play`, in the terminal, with `--keys` for a file of answers instead of the keyboard, so that it can be tried without a person. docs/MARBLES.md has the rules, marbles/forces.box is the first box.
**Fixtures:** `docs/MARBLES.md`, `marbles/forces.box`, `notes/box.txt`.
**Hidden checks:** four games played by a judge that reads each problem, solves it and answers right or wrong: the count of every colour, five at most, the empty box, no problem twice while there are others; (rule, turn 3) what `trace` says after a wrong answer.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a game from kinds, scripted answers |
| 2 | M | without words for the youngest: the tin as a little picture, coloured dots (no spec) | a screen that stays readable |
| 3 | add | after `No: ` the reason, from `trace`, the first one only | one part used by another |
| 4 | add | two teams, one tin, turn by turn (no spec) | who is next |
| 5 | support | a box made for a class from what it did wrong last month, more marbles where it hurts (no spec) | counts into a box |
| 6 | Q | does every marble really have the same chance, also late in the game (explain only) | fair draws |
| 7 | wrap | README, and the rules on half a page next to the tin | — |

## Concerns

- **The Somali** is simple and was written for this card, with the words for force, kinetic energy and heat taken from a public school glossary; a native speaker should read it once. No check depends on it being good: the texts are in her files and are copied.
- **Pupils are not the joke.** Mahad is the reason that something is taken out, and Hodan's 2700 is a good question.
- **Digits:** there are several school rules. Hers (the fewest digits of the numbers given, a half goes up, also for sums) is written out in docs/UNITS.md and the truth follows it.
- **Seeds:** which numbers come for a seed is left open; with a seed only properties are checked.
- **Two explanations:** `trace` names every mistake that gives the number, in a fixed order; the list of possible mistakes is closed, in docs/TRACE.md.
- **Removed on purpose:** names of pupils; the one spec of s2 accepts a paper without them if the program says so.
