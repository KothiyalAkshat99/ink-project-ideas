# kolamgrid — kolams as puzzles with exactly one solution (Python, standard library)

**Status:** more50 card #4 · **Domain:** puzzle making, constraint search, folk geometry · **Depth:** 5/5 ·
**Platform:** one command line program in Python; pictures are letters, drawings are SVG, sheets are PDF files it writes itself; the player is a terminal with a scripted mode; no network ·
**Hard milestones:** H19@s3, H18@s5, H13@s7, H10@s9

**Persona:** Meenakshi Sundaresan, 61, she, Madurai (Tamil Nadu, India). Meenakshi taught mathematics at a girls' school near the Teppakulam for thirty-four
years and learned Python in the last five of them, from the pupils she was supposed to teach it to. At a quarter to five every morning she sweeps the step, sprinkles water and draws a kolam
with rice flour, as her mother did, and while she draws she counts. She writes short, complete sentences, and she corrects other people's definitions before she answers their questions. The
word "random" makes her suspicious: what is random cannot be made again, and what cannot be made again cannot be marked. She asks for a proof, or for a counterexample, and is content with either. Her weak side is
that she takes her own words for everybody's: what "the same", "difficult" or "finished" means was clear to her for thirty-four years, and only a class with paper in its hands shows her that
there was something she had not said.

**Why now:** her grandson Arjun, eight, finds kolams boring and number puzzles wonderful. She scribbled him a kolam with the line left out and numbers at some dots, and he was quiet for an hour. Then he found a second
solution, and she was not prepared for that.

**Why not something that exists:** programs that draw kolams exist, and number puzzles with a single closed line exist on square paper. Nobody makes the puzzle out of the kolam itself, where the
line crosses at every place or turns back, goes round every dot and must be one; and nobody gives a teacher a thousand different ones with the proof that each has one answer.

**Place, concretely:** (1) Margazhi, the month when every street in Madurai competes with its kolams; a puzzle on cloth hangs on the wall of the ration shop and is solved with chalk on the road (s5).
(2) Kolams are drawn by pulli, "one to seven and back", in diamonds and bows, not in boxes; small ones for Pillaiyar, large ones for a wedding (s8). (3) Mr. Pandian's print shop, whose machine swallows 40 points on every side (s4),
and schools where a sheet is turned round, held against the window, and typed in by volunteers (s9, s10).

## Stack

Python 3.12, standard library only, `python3 kolamgrid.py`, tests with `unittest`. No packages, no network. PDF and SVG are written as text.

**Hand-written, the core:** following the line through crossings and bars, a search that sees closed lines before they are finished, taking away clues while one solution remains, a
solver that thinks like a pupil, the smallest form of a kolam under turning and mirroring, a PDF writer.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | Python only; files in, text, SVG and PDF out |
| Assets | PASS | hand-written pages and notes; kolams, puzzles and typed answers from a seeded generator, below 1 MB |
| Testable | PASS | every puzzle is solved again by a judge of our own; drawings and PDF are read back; steps are followed one by one |
| jade | PASS | python3 only |

## Product thinking

**Vision.** A kolam puzzle for every child in the class, each with one answer, and a teacher who can say why.

**Who uses it.** Meenakshi in the morning; Arjun at the kitchen table; three schools; Senthil's stencil machine; Lakshmi in Thanjavur, who does not draw boxes; a whole street in Margazhi.

**Core model.** `Kolam` (dots, places, at each place a crossing or a bar), `Lines` (how many closed ones), `Puzzle` (some numbers, some places given), `Solver` (all solutions, up to two; guesses counted), `Maker` (seed to puzzle),
`Pupil` (count, loop, try), `Sheet`, `Book`, `Marking`.

**Planted clashes.**
- **X1 (s1 → s8): a kolam is a list of rows with the same length.** Diamonds have a first column that is not the first dot of every row.
- **X2 (s2 → s3 → s5): the solver fills the places one after the other and looks at the line when all are full.** Right for 4 by 5, hopeless for 24 by 24.
- **X3 (s3 → s6 → s7): stars are in the file.** They are printed, listed and counted, then they go, and old books still have them; another measure takes their place.
- **X4 (s3 → s9): the seed and the order of a `set`.** A single puzzle hides it, a book made in two runs does not.
- **X5 (s1 → s10): the reader is strict.** Right for her own files, wrong for what volunteers type.

**Done at month 10.** Puzzles of any shape and level with one solution, the way a pupil would go, sheets, a wall for the street, a book of a thousand different ones, and the marks.

**Prompt guards.** The picture in letters and the lines the program says are as in her pages; no packages; no network; nothing drawn with a window; the screen can be scripted.

**Test surface.** `kolamgrid show|draw|check|play|make|solve|list|sheet|steps|book|mark`, as in her pages. Started as `python3 kolamgrid.py`.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | One line or several (add) | — | read a kolam in letters and count its lines; then the stencil drawing |
| 2 | A puzzle for Arjun (add) | — | what is wrong in an answer; then at the keyboard |
| 3 | Exactly one (add) | H19 | puzzles with one solution and no clue too many; then solving, and stars |
| 4 | Mr. Pandian's machine (add) | — | a sheet as PDF; then answers, more on a page |
| 5 | The wall of the ration shop (optimise) | H18 | 24 rows in fewer than ten thousand guesses |
| 6 | What are the stars for (remove) | — | the stars go; old sheets stay readable |
| 7 | How would a pupil do it (add) | H13 | a path of human steps and an honest level; then puzzles of a level |
| 8 | Lakshmi does not draw boxes (support) | — | diamonds and bows by rows of pulli |
| 9 | Kavitha and Arun (add) | H10 | a thousand sheets, no two the same however they are turned |
| 10 | What came back (reliability) | — | typed answers marked, also when the paper was upside down |

Shape: four sessions of building while one child, then one class uses it; then the street asks for something large (s5), a colleague takes an idea apart (s6) and something
better takes its place (s7); an old friend widens what a kolam is (s8); three schools order (s9) and send back (s10). Not `add`: s5, s6, s8, s10.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — One line or several (add)
**Turn-1 intent:** Meenakshi draws a kolam every morning and wants to make puzzles out of them for her grandson, who likes numbers more than flour. Before there can be a puzzle the program has to know what a kolam is. A good one is a single closed line, and on Wednesday hers was not. First move: project `kolamgrid`, Python without packages, and `kolamgrid show FILE`, which reads the kolams of kolams/notebook.txt as docs/KOLAM.md describes them, prints each one again and under it `lines: 1`, or how many there are.
**Fixtures:** `docs/KOLAM.md`, `kolams/notebook.txt`, `docs/DRAW.md`
**Hidden checks:** her seven kolams and seven others, with their heads, `---` between them and the number of lines; (rule, turn 3) two drawings are followed along the path and have the right dots, crossings, bars and closed lines.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading the picture, following the line round dots, crossings and bars |
| 2 | Q | with only crossings, 3 rows of 4 are one line and 4 of 6 are two; is there a rule, and does the program agree up to 12 by 12 | the greatest common divisor, and whether the count can be trusted |
| 3 | add | her nephew Senthil cuts stencils: `draw KOLAM --out FILE.svg`, the first half of docs/DRAW.md | each line one closed path, round, in the right places |
| 4 | M | `show --trace`: number the dots in the order in which her hand comes past them the first time (no spec) | the line as an order |
| 5 | C? | Wednesday's has three lines; which dots does the smallest one go round | lines as things, not only a number |
| 6 | wrap | a README that a mathematics teacher can follow | — |

### S2 — A puzzle for Arjun (add)
**Turn-1 intent:** the puzzle is now a definition and no longer a scribble: docs/PUZZLE.md, with Arjun's first one in puzzles/arjun.txt. He fills in the picture in a text file and wants to know whether he is right, and Meenakshi wants him to hear everything that is wrong and not only the first thing. First move: `kolamgrid check PUZZLE ANSWER`, with the sentences and the order of that page.
**Fixtures:** `docs/PUZZLE.md`, `puzzles/arjun.txt`, `docs/PLAY.md`
**Hidden checks:** a right answer, one with every kind of mistake, one half finished, one with all numbers right and two lines, and the answer of another sheet; (rule, turn 3) three games with keys from a file.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | numbers that cannot come right any more, places that were given, lines |
| 2 | B? | he changed a printed x and it said nothing about it | given places |
| 3 | add | a file is not a game: `play PUZZLE` at the keyboard, with `--keys FILE` for her, as in docs/PLAY.md | moving between places, undo, the line under the picture |
| 4 | M | on his screen a wrong number should be red, and the place he is on easy to find (no spec) | a screen for an eight-year-old |
| 5 | add | he wants to know how long he took, and his best three times are kept beside the puzzle (no spec) | a small record file |
| 6 | T | tests for `check` that begin with a right answer and spoil it in one way each | one mistake at a time |
| 7 | wrap | a card with the keys, in large letters | — |

### S3 — Exactly one (add)
**Turn-1 intent:** Arjun found a second solution to one that Meenakshi had made by hand, and Mr. Rafiq in the staff room found a third. From now on the program makes them: `kolamgrid make 5x6 --seed 12`, exactly one solution, no clue that is not needed, and the same seed gives the same puzzle for ever; docs/MAKE.md says it precisely. "I did not find a second one" is not an answer. The program's own way to show her solutions can come after this, and stars too.
**Fixtures:** `docs/MAKE.md`
**Hard part:** (H19) to say "exactly one" the program has to have excluded every other one, for each puzzle and again after each clue it takes away; the numbers alone often leave two, because two kolams can have the same numbers everywhere, so some places have to be given; and a filling with all numbers right is no solution when it is two lines. As she would see it: sheet 9 has a second solution and Mr. Rafiq holds it up; a digit stands there that nobody needs; the search gives up on the larger ones after a while and calls it one. Checked by a solver of our own on 71 puzzles from 3x3 to 6x6 that the program makes: each has one solution, and on 31 of them every digit and every given place is taken away once and there must be two.
**Hidden checks:** the puzzles above; the same puzzle in two processes; (rule, turn 3) thirty puzzles solved, one with several solutions and one with none; (rule, turn 4) stars and `list`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a search that is complete, clues taken away one at a time |
| 2 | C? | show her that every clue of sheet 12 is needed: take each away and say how many solutions there are then | the claim, checked in front of her |
| 3 | add | `solve FILE`, and if there is more than one she wants to see two of them | the solution in the same picture |
| 4 | add | stars on the sheet, one to five, by how many dots have no number, and `list FILE` for a whole book | a measure, as the page defines it |
| 5 | Q | why are some places given at all, would numbers not be enough | two kolams with the same numbers, as an example |
| 6 | L | 6 by 6 takes as long as her coffee; say where the time goes before anything is changed | measuring |
| 7 | wrap | her definition of a fair puzzle in three sentences | — |

### S4 — Mr. Pandian's machine (add)
**Turn-1 intent:** the twelve puzzles of books/first-test.txt go to two classes, and Mr. Pandian's print shop wants a PDF, nothing else. Last time his machine swallowed the lowest row of dots. First move: `kolamgrid sheet FILE --out FILE.pdf`, two puzzles on a page, written by the program itself as the second half of docs/DRAW.md says, so plain that he can open it in an editor. The answers, and more or fewer on a page, when the first proof has come out of his machine.
**Fixtures:** `docs/DRAW.md`, `books/first-test.txt`
**Hidden checks:** the PDF is read byte by byte: cross-references, lengths, page size, everything drawn inside the 40 points, the number over each puzzle, the line at the foot; titles with brackets and a backslash, a 9 by 9 and a 3 by 7; (rule, turn 3) answers; (rule, turn 4) one and six on a page.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a correct PDF by hand, scale, margins |
| 2 | B? | the title "Arjun (8), again" is cut off at the bracket | strings in a PDF |
| 3 | add | `--answers`, at the end, small, for the teacher | solved kolams as curves |
| 4 | add | `--per-page 1`, 4 and 6: one for the wall, six to save paper | the same picture at any size |
| 5 | M | a line for the name of the child and the date under each puzzle (no spec) | room on the page |
| 6 | Q | can he print it on A3, or is it then blurred | what a curve is in a PDF |
| 7 | wrap | what Mr. Pandian has to set on his machine | — |

### S5 — The wall of the ration shop (optimise)
**Turn-1 intent:** for Margazhi the street wants a puzzle on cloth, with 16, 20 and 24 rows (puzzles/street-*.txt), and Meenakshi will not hang up anything whose single solution is not proved. `solve` ran on one of them all night. notes/street.txt says what she counts instead of minutes: a guess is a place that is filled without knowing, `--stats` prints how many there were, and for each of the three it has to be fewer than 20,000. The answers must stay what they were.
**Fixtures:** `notes/street.txt`, `puzzles/street-16.txt`, `puzzles/street-20.txt`, `puzzles/street-24.txt`
**Hard part:** (H18) a kolam of 24 by 24 has 1,104 places. What saves the search is to know early: a number that has its crossings settles what is round it, one that needs all of them too, and a line that would close while other dots are still outside settles a place without any guess, so the ends of every open line have to be known at every moment and given back when a guess was wrong. As she would see it: 16 rows work and 20 do not; the count is small because only some of the guesses are counted; it is quick and the answer has two lines. Checked by the three solutions, by the printed count below 20,000 (plain orders of guessing need 100 to 3,600; without the closed lines it is still searching after 100,000), and by six other puzzles whose answers are compared.
**Hidden checks:** the solutions of 16 and 24 rows; the count for all three; six others from 2x14 to 8x8; (rule, turn 4) a puzzle of 10 by 10 made and solved again by the judge.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | spreading what must be, open lines with their ends, taking back |
| 2 | Q | what exactly is counted as a guess; she wants to see one wrong guess and what it broke on | an honest count |
| 3 | T | old and new way side by side on two hundred small puzzles, the answers must be equal | proof by comparison |
| 4 | support | and now `make 10x10`, which nobody could wait for before | the maker uses the same solver |
| 5 | M | while it thinks: a line on stderr with rows that are certain already, not a wheel that turns (no spec) | progress that means something |
| 6 | add | cut the large one into pages that can be glued together, with marks (no spec) | one picture on several pages |
| 7 | wrap | for the street committee: why there is only one solution, without the word algorithm | — |

### S6 — What are the stars for (remove)
**Turn-1 intent:** Mrs. Selvi's class needed forty minutes for a sheet with two stars and five for the one with three (notes/stars.txt). Meenakshi has counted empty dots and called it difficulty, and she does not want to see that number on paper again. First move: the stars go, from `make`, from the sheets and from the program, and nothing takes their place for now. The books that are in the schools have the line `stars:` in them, and must still be shown, checked, solved and printed as they were.
**Fixtures:** `notes/stars.txt`
**Hidden checks:** new puzzles without stars; the book of the first test is printed and shown as it stands; (rule, turn 3) the list calls them old stars.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | taking out a feature and not the files that have it |
| 2 | C? | is there really nothing left of it, in the help, in the tests, in the README | a removal that is complete |
| 3 | M | Mrs. Selvi looks for "the two-star one" in her notes: `list` says `old stars 2` at the end of the line when a file has it | what old data still means |
| 4 | Q | from the twelve puzzles and Mrs. Selvi's minutes: is there anything in a sheet that would have told her | thinking before measuring again |
| 5 | add | `kolamgrid minutes FILE`: teachers write how long a class took beside a sheet, and it is kept and shown in `list` (no spec) | evidence, before a theory |
| 6 | wrap | a letter to the staff room: what was wrong about the stars | — |

### S7 — How would a pupil do it (add)
**Turn-1 intent:** Meenakshi has watched Kavitha solve one and written down what she did: there are three things a pupil does, and the hardest one she needs is how difficult the sheet is. docs/STEPS.md has the three and their order. First move: `kolamgrid steps PUZZLE` writes the whole way as a pupil could go it, step by step, each one following from what is on the paper then, and the level at the end. Making sheets of a certain level is for afterwards.
**Fixtures:** `docs/STEPS.md`
**Hard part:** (H13) the program knows the solution, and that is the danger: a step is only good if it follows from what is there, by the rule that it names, and only if nothing easier was possible anywhere. `try` goes on with the two easy things alone and has to end in something broken. As she would see it: step 11 is true and nobody can say why; it tries in pencil while a 2 in the corner is still waiting; a sheet is called hard because the program likes to try. Checked by following the path: every step is made again by a judge with the rules of the page, with nothing easier left at that moment, up to the last place or up to where the three give no more; the level is compared on six puzzles, and on every one the program makes for a level.
**Hidden checks:** six paths, easy to beyond, one of them in a diamond; (rule, turn 3) puzzles made as medium, hard and easy have that level and one solution.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | three ways of reasoning, the easiest first, a level |
| 2 | C? | at step 7 she sees a dot where one could still count; is that so | nothing easier left |
| 3 | add | `make --level easy`, and `level:` on every new sheet under the seed | making with a wish |
| 4 | Q | does the level change when one begins at another corner | why the order does not matter |
| 5 | support | in `play`, the key `h` gives Arjun one step and its reason, not the answer (no spec) | steps for a half-filled picture |
| 6 | M | compare the levels of the twelve old sheets with Mrs. Selvi's forty minutes (notes/stars.txt) | whether the new measure is better |
| 7 | wrap | the three things, for the wall of the classroom | — |

### S8 — Lakshmi does not draw boxes (support)
**Turn-1 intent:** Lakshmi in Thanjavur, who studied with Meenakshi, says boxes are for engineers (notes/lakshmi.txt). She writes a kolam as its rows of pulli, "1 3 5 7 5 3 1", and docs/PULLI.md explains how they stand. First move: `kolamgrid make --pulli "1 3 5 7 5 3 1" --seed 4`, and such kolams can also be shown and drawn like the others, the large one for a wedding is to go to Senthil's machine. Rows that cannot stand like that, and the printed sheet, come after it.
**Fixtures:** `docs/PULLI.md`, `notes/lakshmi.txt`
**Hidden checks:** fourteen puzzles of two shapes have one solution and no clue too many; five kolams in shapes, one with a hole, counted; the wedding drawing followed along its path; (rule, turn 3) rows that do not fit are refused with 2; (rule, turn 4) her large one on a sheet with its answer.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | dots that are a set and not a box |
| 2 | Q | with only crossings, for which diamonds is it one line | counting on new shapes |
| 3 | M | 4 under 3 does not work, and it has to say which row, not draw something | refusing with a reason |
| 4 | support | the diamond on the A4 sheet, as large as it goes, and its answer | scale for another outline |
| 5 | add | all four corners alike: `--even` makes kolams that look the same when turned by a quarter (no spec) | symmetry while making |
| 6 | B? | `play` goes to a place where there is no dot | keys on a ragged picture |
| 7 | wrap | a page for Lakshmi, who does not use a computer | — |

### S9 — Kavitha and Arun (add)
**Turn-1 intent:** three schools order a thousand sheets, one for every child, and last year Kavitha noticed that Arun's was hers upside down (notes/school.txt). Meenakshi's first order: `kolamgrid book --plan PLAN --seed N --out FILE` makes them all in one file, for a plan with lines like `300 of 4x4`, and no two of them are the same in the sense of docs/BOOK.md, however the paper is turned or held against a window. Same plan and seed, same file. Lines with a level or with rows of pulli can follow.
**Fixtures:** `docs/BOOK.md`, `notes/school.txt`, `books/schools.plan`
**Hard part:** (H10) two puzzles with different numbers can have the same answer, and the same answer has up to eight faces; a 4 by 5 turned is a 5 by 4; among the smallest there are not many at all, 35 for nine dots, so that duplicates are not rare but normal, and at some point there is nothing left and the program has to say so. And all of it must come out the same in every run, whatever order a set has that day. As she would see it: two children with one answer; a book whose answers belong to another print; a program that looks for the thirty-sixth small one all night. Checked on a book of 1,000 sheets and one of 130 small ones: the judge solves each sheet, brings each answer into its smallest form over the eight and counts the different ones; two runs with different hash seeds give the same bytes.
**Hidden checks:** both books; the numbers and heads; a plan that wants more than exist; (rule, turn 3) single sheets made again from their seed; (rule, turn 4) a plan with levels and pulli.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | one form for eight faces, seeds, the same file every time |
| 2 | C? | she wants to see one pair that was thrown out, side by side | that it compares answers and not numbers |
| 3 | support | tea on sheet 412: `make` with what stands on the sheet gives exactly that sheet | seeds that mean something in a book |
| 4 | add | the plan of notes/school.txt has levels, and rows of pulli for class 5 | the rest of the plan |
| 5 | L | a thousand take long; may it use all cores and still give the same file (no spec) | parallel and equal |
| 6 | Q | how many different 3 by 4 are there, can it know | counting all of them |
| 7 | wrap | what stands on a sheet and what it is for | — |

### S10 — What came back (reliability)
**Turn-1 intent:** the sheets are back, and volunteers have typed what the children drew, each in his own way: typed/class-5a.txt, with plus signs for crossings, the letter l for a bar, pictures pushed to the right, empty lines. The program reads none of it, because it was only ever given Meenakshi's own files. docs/MARK.md says what may be typed and what a child is told. First move: `kolamgrid mark BOOK ANSWERS`, a line per answer, the book is books/returned.txt. Sheets that were held the wrong way round are a matter for after that, class 5a drew all of them upright.
**Fixtures:** `docs/MARK.md`, `typed/class-5a.txt`, `typed/class-6.txt`, `books/returned.txt`
**Hidden checks:** class 5a and another class with other habits, with missing places, wrong numbers, two lines, a changed printed place, a wet paper and a sheet that does not exist; (rule, turn 3) two classes that turned their paper.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | reading by meaning, saying the first thing that fits |
| 2 | B? | Joseph left two places open and it says he cannot be read | open places as blanks |
| 3 | support | class 6 turned the paper: upside down, left, right, and their kolams are right all the same | the same picture from four sides |
| 4 | M | "wrong" is not a word for a child: `--kind` gives a sentence for each, in her words (no spec) | a tone of voice |
| 5 | add | a page per class: how many had which sheet right, and the sheets nobody had (no spec) | the book seen from the answers |
| 6 | T | her own typing as a test: every habit on the page once | tolerance that is written down |
| 7 | Q | a child found an answer that is not the one in the book and is right; can that be | exactly one, again |
| 8 | wrap | what she would do differently next year | — |

## Concerns

- The judge has its own solver, written for this card and compared with trying out all fillings on small puzzles; the product's puzzles are free, only their properties are judged.
- A guess is counted by the program itself. The definition is in her note, and the count on 24 rows cannot be reached by trying out; a product that counts wrongly on purpose would have to show a solution it cannot have found.
- `make --level hard` may need several starts for a seed; the pages allow any way as long as the seed decides.
- Books of 1,000 take the reference under a minute; checks allow fifty.
