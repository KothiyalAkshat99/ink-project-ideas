# rulerproof — ruler and compass, exactly (Python, terminal)

**Status:** more50 #27 · **Domain:** geometry, exact arithmetic, proof · **Platform:** Python command line and terminal; no network, no windows · **Hard milestones:**
H10@s3, H2@s5, H13@s7, H18@s9

**Persona:** Tshering Lhamo, 45, she, Thimphu. She lectures in mathematics at a college, three groups of thirty, and draws with string and nails on the yard when it does not rain. She learned to program from her students and writes tidy, slow Python. She is patient and
dry, answers questions with "why?", and does not let a decimal pass as an answer. Geometry and algebra she knows by heart. What she underestimates is size and bookkeeping: that exact numbers grow, and that a program has to remember which thing was made from which.

**Why this tool:** the programs she has seen decide "equal" by twelve digits, and her students believe them. She wants the language of the book, an answer that is true, and then the reason for it.

**What exists:** GeoGebra (free for teaching, source under GPL with limits) and Kig (GPL) draw with decimals, Euclidea is a closed game, Coq and Lean prove but nobody in her class can read them. None of them is a text file with one step per line
that says exactly whether two points are the same, proves it with nine reasons a student knows, or shows the place where it is false.

## Stack

Python 3.12, standard library: `fractions`, `math`, `unittest`, `curses` for the live board only. Hand-written: numbers with nested square roots, the language and its tools, what depends on what, the proofs, the board. No sympy, nothing to install.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | python only |
| Assets | PASS | short text files, written by a script |
| Testable | PASS | a second machine with 400 decimals works out every answer; a proof is checked step by step, whatever way it goes |
| Reachable | PASS | `gen/refruler.py` passes every check, the slowest file takes two seconds |
| Size | PASS | about 0.2 MB |

## Assets

See `assets/rulerproof/ASSETS.md`. Her folder: `docs/` (a page per topic, with their sessions), single files for lessons, folders by topic.

## Product thinking

**Vision.** Write down what Euclid would do, ask, and get the truth with its reason.

**Core model.** `Number` (exact, with roots inside roots), `Thing` (point, line, circle, made from others), `Construction` (steps in order, who depends on whom), `Tool`, `Claim`, `Fact` with its reason, `Place` (where the free points stand).

**Planted clashes.**
- **X1 (s1 → s3):** decimals are enough to print six places and so they become the numbers of the program.
- **X2 (s1 → s5):** a file is carried out from top to bottom once; moving needs to know what was made from what, inside tools too.
- **X3 (s4 → s8):** `near` chooses by distance, and a moved point makes it choose the other side in the middle of a lesson.
- **X4 (s3 → s9):** every square root as a new root is right and simple, and doubles the size of all numbers each time.
- **X5 (s3 → s7):** true where the points stand is not true always.

**Done at month 10.** A folder of lessons with exact answers, proofs a student can read, and a puzzle every Friday which the program marks fairly.

**Prompt guards.** Python standard library only, no sympy, no browser, no window. Never an answer by tolerance.

**Test surface.** `./rulerproof run FILE [--stats]`; `move FILE --moves M [--stats]`; `play FILE [--keys K --dump D]`; `prove FILE`; `upgrade FILE`; `puzzle PUZZLE ANSWER`.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **A ruler and a compass** (add) | — | Tshering teaches mathematics in Thimphu and draws Euclid's constructions with string and nails on the school yard. She wants to write them down as he does, one step per line, and have them carried out: `./rulerproof run first.ruler`, which is the first one of the book, and flag.ruler, which is the diagonal of the flag. Python, nothing to install, in the terminal. docs/LANGUAGE.md has the few words of the language and what is printed. | drawing with care; text from steps | `docs/LANGUAGE.md`, `first.ruler`, `flag.ruler` |
| 2 | **Let it be cut in two** (add) | — | Euclid shows once how to cut a line in two and from then on he just says "let it be cut in two". She writes the same seven lines for the middle in every file. So she wants her own tools: basic.ruler has four of them, lesson.ruler uses them for the three lines in a triangle that meet in one point, with `use` and `tool` as in docs/TOOLS.md. | cost of a construction; recognising a pattern of steps; the other way | `docs/TOOLS.md`, `basic.ruler`, `lesson.ruler` |
| 3 | **Dorji's nine corners** (reliability) | H10 | Dorji says that he can draw nine equal corners, which nobody can with a ruler and a compass. His file is exact/dorji.ruler; the program prints 10.000000 for the first corner and the last one, and he is very proud. She has told him that it is not equal and the program does not support her. `ask` has to give the truth, not the first twelve places of it, and she wants to see the numbers as they are, with their roots. docs/EXACT.md. | size of a difference; a beautiful form | `docs/EXACT.md`, `exact/dorji.ruler`, `exact/two-roads.ruler`, `numbers.ruler` |
| 4 | **Thirty pieces of homework** (support) | — | thirty students have sent their files, and most of what comes back is a page of Python. Circles that do not meet, lines that never meet, a name that was never made. She wants to send each of them one line which says where and what, the way she would write it in the margin: homework/dorji.ruler and homework/pema.ruler are two of them, the list of sentences is in docs/WRONG.md, first part. A line that only touches a circle is not a mistake. | choosing by distance; marking a class; helpful mistakes | `docs/WRONG.md`, `homework/dorji.ruler`, `homework/pema.ruler`, `near.ruler` |
| 5 | **One corner moves** (optimise) | H2 | what she likes most on the yard is to pull one nail and look what stays. With the program she changes a number in the file and starts again, and for lesson/pond.ruler, where each class has its own corner, that takes so long that the class starts to talk. She wants to give it a list of moves and see only what has changed, and nothing should be worked out again that has nothing to do with the moved point. docs/MOVE.md, with `--stats` to see it. | showing dependencies; exact turning points; history | `docs/MOVE.md`, `lesson/pond.ruler`, `lesson/pond.moves` |
| 6 | **The board** (add) | — | there is one computer in the lecture room and it has a terminal. She wants to show it there: points as letters, she pulls one with the arrow keys, and below it stand the answers and change while she pulls. docs/BOARD.md says how the screen looks: `./rulerproof play play.ruler`. So that she can prepare a lesson and look at it at home it should also take its keys from a file and write all the screens, `--keys` and `--dump`, as in keys/first.txt. | drawing with letters; another window on the plane; a script for teaching | `docs/BOARD.md`, `play.ruler`, `keys/first.txt` |
| 7 | **Always, or only here?** (add) | H13 | Pema asked the right question at last: it is equal here, but is it always? The program can only say yes for where the points stand. For prove/first.ruler and the others in that folder she wants either a proof, step by step with reasons a student knows, or a place for the points where it is false. Which reasons there are, and how it is written down, is in docs/PROOF.md; everything that is always true in that folder can be shown with them. | a proof a person reads; more geometry; checking someone else's proof | `docs/PROOF.md`, `prove/first.ruler`, `prove/middle.ruler`, `prove/lucky.ruler` |
| 8 | **Which side of the school** (remove) | — | in front of the whole class she pulled a nail, and the point jumped to the other side of the line. It was the `near` she had put in for the students in the first term: near the school, and then the other one was nearer. A word whose meaning changes while one looks does not belong in geometry. `near` goes, docs/NONEAR.md, and since thirty students have files with it, there has to be an `upgrade` that puts the right word there, for the usual files first. | one line, many uses; orientation made visible; one place for the choice | `docs/NONEAR.md`, `near.ruler` |
| 9 | **The snail** (optimise) | H18 | the snail of Theodorus, sixteen triangles with a side of one, is what her students like best, they have painted it on the yard. long/snail.ruler stops answering around the tenth triangle, and long/halving.ruler, from six corners to ninety-six, is not better. She believes that it invents new roots all the time which are not new at all. docs/LONG.md says what is counted and how much she would accept. | the tower made visible; reuse between runs; a famous test | `docs/LONG.md`, `long/snail.ruler`, `long/halving.ruler` |
| 10 | **Friday puzzles** (add) | — | on Fridays she writes a puzzle on the board, make the middle in as few steps as you can, and then she checks thirty answers by hand and by eye. Last week half of the class had found something that only works for her drawing. Now the program should mark them: `./rulerproof puzzle puzzles/middle.puzzle friday/pema.ruler` says whether it is solved, and in how many steps. docs/PUZZLE.md; first for answers that play by the rules. | rules of the game; search from where they are; results over weeks; making puzzles | `docs/PUZZLE.md`, `puzzles/middle.puzzle`, `puzzles/square.puzzle`, `friday/pema.ruler` |

Shape: the language; her own tools as Euclid uses his; Dorji's nine corners that are not nine, the first hard beat; a pile of homework; a point that moves; the board; the question why; a word she regrets; a snail that is too long; and Friday.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — A ruler and a compass (add)
**Turn-1 intent:** Tshering teaches mathematics in Thimphu and draws Euclid's constructions with string and nails on the school yard. She wants to write them down as he does, one step per line, and have them carried out: `./rulerproof run first.ruler`, which is the first one of the book, and flag.ruler, which is the diagonal of the flag. Python, nothing to install, in the terminal. docs/LANGUAGE.md has the few words of the language and what is printed.
**Fixtures:** `docs/LANGUAGE.md`, `first.ruler`, `flag.ruler`
**Hidden checks:** five constructions: places, distances and all five questions, with crooked lines, fractions, circles in both orders and lines in both directions.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading, meeting points, left and right |
| 2 | B? | on the line from B to A the first point is the same as from A to B | direction |
| 3 | add | her students have paper: `paper FILE` writes an SVG of one page with compass arcs only as long as needed, names that do not lie on lines, free points as small circles (no spec) | drawing with care |
| 4 | add | Euclid in words: the construction as sentences she can print, "With centre A and through B draw the circle c", in the order of the file, in English and with places for a Dzongkha version (no spec) | text from steps |
| 5 | Q | why may a point not be put "somewhere on the line" (explain only) | free points |
| 6 | T | tests with the first five constructions of the book | unit tests |
| 7 | wrap | README for students | — |

### S2 — Let it be cut in two (add)
**Turn-1 intent:** Euclid shows once how to cut a line in two and from then on he just says "let it be cut in two". She writes the same seven lines for the middle in every file. So she wants her own tools: basic.ruler has four of them, lesson.ruler uses them for the three lines in a triangle that meet in one point, with `use` and `tool` as in docs/TOOLS.md.
**Fixtures:** `docs/TOOLS.md`, `basic.ruler`, `lesson.ruler`
**Hidden checks:** her lesson; tools in tools with the same names inside and outside and two results; the same tool file used twice, from another folder; files without tools.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | own names, results, files |
| 2 | B? | two tools both have a `c`, and the second finds the first one's | names inside |
| 3 | add | what does a step cost: count lines and circles, tools opened, for the whole file and per tool, because the class competes for the fewest (no spec) | cost of a construction |
| 4 | refactor | a student sends forty lines without any tool: find the places where one of her tools is hidden in them, and write the file with the tools (no spec) | recognising a pattern of steps |
| 5 | support | opening: the same file with all tools written out, names made unique, so that it runs without basic.ruler (no spec) | the other way |
| 6 | Q | could a tool use itself (explain only) | recursion |
| 7 | wrap | README: tools | — |

### S3 — Dorji's nine corners (reliability)
**Hard part:** a point of the second circle already has a root in it, the next one a root of that, and equal numbers look different: the root of 5 + 2√6 is √2 + √3. One has to bring every number into a form in which equal means equal, or to prove that a difference is nothing, and no tolerance
will do. Tshering sees it fail as: Dorji's nine corners close; the root on two roads is two points; it says no where Ptolemy says yes. The check has seven files with sums of roots, roots in roots and the nine points on a circle, and works out every exact answer itself.
**Turn-1 intent:** Dorji says that he can draw nine equal corners, which nobody can with a ruler and a compass. His file is exact/dorji.ruler; the program prints 10.000000 for the first corner and the last one, and he is very proud. She has told him that it is not equal and the program does not support her. `ask` has to give the truth, not the first twelve places of it, and she wants to see the numbers as they are, with their roots. docs/EXACT.md.
**Fixtures:** `docs/EXACT.md`, `exact/dorji.ruler`, `exact/two-roads.ruler`, `numbers.ruler`
**Hidden checks:** HARD H10: Dorji's corners, the same point on two roads, two sums that agree for fourteen places and differ, Shanks's identity with roots three deep, the nine-point circle, Ptolemy's five corners against the cook's; exact values read and worked out, whole numbers and fractions written as such.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | exact numbers with roots |
| 2 | C? | it says `no` for two points with the same six decimals, and Dorji laughs | a true no |
| 3 | add | then she wants to tell him by how much: how many places two points agree, and the difference as a size, "less than one part in ten to the fourteen", without ever saying equal (no spec) | size of a difference |
| 4 | add | exact values she can write on the board: the shortest way to write them, √12 as 2√3, no root below a line, roots in order, and the root of 5 + 2√6 as √2 + √3 (no spec) | a beautiful form |
| 5 | Q | why can one not draw nine equal corners (explain only, for Dorji) | cube roots |
| 6 | T | the identities she knows by heart as tests | unit tests |
| 7 | wrap | README: what equal means | — |

### S4 — Thirty pieces of homework (support)
**Turn-1 intent:** thirty students have sent their files, and most of what comes back is a page of Python. Circles that do not meet, lines that never meet, a name that was never made. She wants to send each of them one line which says where and what, the way she would write it in the margin: homework/dorji.ruler and homework/pema.ruler are two of them, the list of sentences is in docs/WRONG.md, first part. A line that only touches a circle is not a mistake.
**Fixtures:** `docs/WRONG.md`, `homework/dorji.ruler`, `homework/pema.ruler`, `near.ruler`
**Hidden checks:** seven files with one mistake each, the sentence and the line; a mistake inside a tool in a tool; lines and circles that touch; (turn 3) choosing a point by `near`, until s8.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | mistakes with a place |
| 2 | B? | a circle and its tangent: "do not meet" | touching, exactly |
| 3 | add | left and right confuse them, they want to say "the one near the school", second part of the page, near.ruler | choosing by distance |
| 4 | add | all thirty at once: a folder, one line per file with its answers against hers, and those with the same mistake together, because some have copied (no spec) | marking a class |
| 5 | support | "did you mean": for a name that is not known the closest one, and for circles that do not meet, how much is missing, exactly (no spec) | helpful mistakes |
| 6 | Q | why are two equal circles a mistake and not "everywhere" (explain only) | degenerate cases |
| 7 | wrap | README: what the sentences mean | — |

### S5 — One corner moves (optimise)
**Hard part:** a thing depends on others, through tools and tools in tools, and only what hangs on the moved point may be worked out again, in the right order, also when it disappears for a while because circles have come apart. Tshering sees it fail as: the whole pond is worked
out for one corner; a line still goes through the old place of a point; after the circles have come together again the point stays lost. The check counts what depends on each move itself, and compares all answers.
**Turn-1 intent:** what she likes most on the yard is to pull one nail and look what stays. With the program she changes a number in the file and starts again, and for lesson/pond.ruler, where each class has its own corner, that takes so long that the class starts to talk. She wants to give it a list of moves and see only what has changed, and nothing should be worked out again that has nothing to do with the moved point. docs/MOVE.md, with `--stats` to see it.
**Fixtures:** `docs/MOVE.md`, `lesson/pond.ruler`, `lesson/pond.moves`
**Hidden checks:** HARD H2: thirty moves in a file with 400 things, three in hers, nine in one that comes apart: all answers that change, and far less worked out than everything again (988 things are needed, 3,517 allowed, 12,524 for everything); lost things and their return.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | dependencies, also through tools |
| 2 | B? | it stops with "c and d do not meet" in the middle of the moves | lost is no mistake here |
| 3 | add | what hangs on what: for a point everything made from it as a tree, and for an answer the free points it depends on (no spec) | showing dependencies |
| 4 | add | where does it change: move a point along a line from here to there and find the exact places where an answer turns from no to yes or a point is lost (no spec) | exact turning points |
| 5 | support | moves can be taken back, also many at once, with names for places, "as on the board" (no spec) | history |
| 6 | Q | why does P jump when K crosses a certain line (explain only, with near.ruler) | the first doubt about near |
| 7 | wrap | README: moving | — |

### S6 — The board (add)
**Turn-1 intent:** there is one computer in the lecture room and it has a terminal. She wants to show it there: points as letters, she pulls one with the arrow keys, and below it stand the answers and change while she pulls. docs/BOARD.md says how the screen looks: `./rulerproof play play.ruler`. So that she can prepare a lesson and look at it at home it should also take its keys from a file and write all the screens, `--keys` and `--dump`, as in keys/first.txt.
**Fixtures:** `docs/BOARD.md`, `play.ruler`, `keys/first.txt`
**Hidden checks:** screens for three files of keys: moving in large and small steps, changing the point, going home, points that leave the board or are lost, letters on the same place.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | places to signs, keys, redraw |
| 2 | B? | a point exactly between two places goes left one time and right the other | rounding by the rule |
| 3 | add | lines and circles too, as thin signs, without hiding points, switched on and off (no spec) | drawing with letters |
| 4 | M | on a projector: twice as large, around a point she chooses, and back (no spec) | another window on the plane |
| 5 | add | a lesson as a file: show up to step 4, wait, say a sentence, next step, pull B to there slowly (no spec) | a script for teaching |
| 6 | T | her lesson for Monday as a test | recorded keys |
| 7 | wrap | README: the board | — |

### S7 — Always, or only here? (add)
**Hard part:** that two lengths are equal where the points stand is a calculation; that they are equal always needs reasons, found among all facts that follow from the construction, and written so that each step follows from earlier ones. And if it is false, a place has to be found where it
is, with exact numbers. Tshering sees it fail as: "proved" for something that is only true in her drawing; a step whose reason does not give it; thirty steps where three would do, and half of them used by nobody. The check takes every proof apart and works out every counterexample.
**Turn-1 intent:** Pema asked the right question at last: it is equal here, but is it always? The program can only say yes for where the points stand. For prove/first.ruler and the others in that folder she wants either a proof, step by step with reasons a student knows, or a place for the points where it is false. Which reasons there are, and how it is written down, is in docs/PROOF.md; everything that is always true in that folder can be shown with them.
**Fixtures:** `docs/PROOF.md`, `prove/first.ruler`, `prove/middle.ruler`, `prove/lucky.ruler`
**Hidden checks:** HARD H13: 28 claims in nine files, six of them new: the circle through three points, Thales, uprights that never meet, things that are only true in the drawing; every step, every place and both exact sides checked; one claim that is true and has no proof with these reasons.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | facts, reasons, exact counterexamples |
| 2 | C? | "proved", and she sees that step 4 uses step 6 | order of a proof |
| 3 | add | in words, for the board: "Because C lies on the circle round A, AC is as long as AB", with "likewise" where two steps are the same for another letter (no spec) | a proof a person reads |
| 4 | add | three more reasons: triangles with three equal sides have equal angles, two sides and the angle, and the angles below equal sides; with `ask angle A B C D E F` and what they need on the page (no spec) | more geometry |
| 5 | add | a student's own proof in the same form, with a gap: find the first step that does not follow and say what is missing for it (no spec) | checking someone else's proof |
| 6 | Q | is there something true that it can never prove (explain only) | limits |
| 7 | wrap | README: what a proof is here | — |

### S8 — Which side of the school (remove)
**Turn-1 intent:** in front of the whole class she pulled a nail, and the point jumped to the other side of the line. It was the `near` she had put in for the students in the first term: near the school, and then the other one was nearer. A word whose meaning changes while one looks does not belong in geometry. `near` goes, docs/NONEAR.md, and since thirty students have files with it, there has to be an `upgrade` that puts the right word there, for the usual files first.
**Fixtures:** `docs/NONEAR.md`, `near.ruler`
**Hidden checks:** the sentence for old files; upgraded files with all comments and spaces, the same points as before, that run; a file without it; (turn 3) tools in which all uses agree, and one in which they do not.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | taking a word out of a language |
| 2 | B? | after the upgrade her comments are gone | changing one word |
| 3 | support | some students have it in their tools, last point of the page | one line, many uses |
| 4 | add | left and right still confuse them: `hint FILE` draws the two points as small pictures in words, for each meet, "left is the upper one here", and warns where moving the free points a little would exchange upper and lower (no spec) | orientation made visible |
| 5 | refactor | the choice of a point is made in three places, when running, moving and proving: one, please, and it should be impossible to ask for the distance there (no spec) | one place for the choice |
| 6 | wrap | changelog, with the reason in one sentence | — |

### S9 — The snail (optimise)
**Hard part:** each square root doubles the length of every number if it is taken as something new, and most of them are not: √6 is √2 times √3, √(3 + 2√2) is 1 + √2. The program has to find out whether a root is already there before it adds one, also for roots in roots, and without trying
everything. Tshering sees it fail as: ten triangles of the snail are quick and the eleventh takes a minute, the twelfth never ends; it is quick and calls the last corner of the polygon "no". The check has five long files with their answers and a limit on products.
**Turn-1 intent:** the snail of Theodorus, sixteen triangles with a side of one, is what her students like best, they have painted it on the yard. long/snail.ruler stops answering around the tenth triangle, and long/halving.ruler, from six corners to ninety-six, is not better. She believes that it invents new roots all the time which are not new at all. docs/LONG.md says what is counted and how much she would accept.
**Fixtures:** `docs/LONG.md`, `long/snail.ruler`, `long/halving.ruler`
**Hidden checks:** HARD H18: the snail, the polygon, five roots added in two orders, a walk of 140 triangles, Shanks again: all answers exact, at most 3,000,000 products (reference 2,000 to 434,000).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | recognising roots |
| 2 | C? | `products=40` for the snail | counting where it happens |
| 3 | add | show the roots: which ones a construction really needs, in the order in which they come, and at which step each is new (no spec) | the tower made visible |
| 4 | L | moving a point in the snail works out roots again that have not changed, and `prove` tries sixty places from nothing each time: share what can be shared, with numbers before and after (no spec) | reuse between runs |
| 5 | add | Gauss's seventeen corners: a file for it, exact, with the proof that it closes as an `ask`, and how many products it takes (no spec) | a famous test |
| 6 | Q | why does a cube root never turn up (explain only) | what the tools can do |
| 7 | wrap | README: how the numbers are kept | — |

### S10 — Friday puzzles (add)
**Turn-1 intent:** on Fridays she writes a puzzle on the board, make the middle in as few steps as you can, and then she checks thirty answers by hand and by eye. Last week half of the class had found something that only works for her drawing. Now the program should mark them: `./rulerproof puzzle puzzles/middle.puzzle friday/pema.ruler` says whether it is solved, and in how many steps. docs/PUZZLE.md; first for answers that play by the rules.
**Fixtures:** `docs/PUZZLE.md`, `puzzles/middle.puzzle`, `puzzles/square.puzzle`, `friday/pema.ruler`
**Hidden checks:** four puzzles with right answers, shorter and longer than the best known, one that is only right on the board and one by eye, with a place where it is wrong; (turn 3) a point written down, a tool used, a missing name.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | right everywhere, steps |
| 2 | B? | Karma's answer is right and counted with a step that is nowhere used | counting as on the page |
| 3 | support | and those who cheat: a point just written down, her own tools, the wrong name, as on the page | rules of the game |
| 4 | add | a hint without giving it away: from a student's unfinished file the fewest steps that are still missing, and only the next one on request (no spec) | search from where they are |
| 5 | add | the table of the year: who solved what in how many steps, first solver, shortest answer, from the folder of answers, names as they sign (no spec) | results over weeks |
| 6 | add | make her a puzzle: a random short construction, whose result is not trivial and cannot be had in fewer steps than she wishes (no spec) | making puzzles |
| 7 | wrap | README for the class, and a page for the next teacher | — |

## Concerns

- `truth/` was made with 400 decimals, where two values count as equal if they agree for 250. No pair of numbers in the files comes anywhere near that without being equal; the exact reference agrees on every answer.
- The nine reasons are a small part of geometry, chosen so that the claims in `prove/` can be shown. A program that knows more reasons has to keep to those on the page; the tool accepts any proof with them, not only the reference's.
- `products` and `made` are counted by the program itself. The tool works out how many things a move touches and refuses a number below that of the file; a wrong `products` would only be seen if it is absurdly small.
- Mistakes tried and caught: equal by tolerance, everything worked out again after a move, only the given place tried for counterexamples, a reason left out, puzzles marked in one place only, every root new, `near` kept.
