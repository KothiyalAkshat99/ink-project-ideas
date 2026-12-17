# signscore — sign language on paper: a notation for two hands, face and timing, stick figures in image files, signs found by what they look like, arms that move like a person's, a second notation that does not care which hand is strong, and stories told in space (C++, standard library, command line)

**Status:** more50 card #34 (written 2026-12-16) · **Domain:** sign notation, geometry, similarity search · **Depth:** 5/5 ·
**Platform:** C++20, g++ 13 and CMake; text in, text and SVG files out · **Hard milestones:** H8@s3, H18@s5, H10@s7, H3@s9

**Persona:** Valentina Cárdenas, 33, she, Bogotá. Valentina is deaf, her first language is Colombian Sign Language, her second is written Spanish, her third C++, and English comes after that. She writes software for
elevators (an invented firm) and on Thursdays she sits in Doña Marta's sign class for parents, where she is the one who writes things down. She looks before she reads: a wrong angle in a figure she sees in half a second, a paragraph about it she
does not finish. Her messages are short and direct, with Spanish where Spanish is quicker. She has strong opinions: no avatars with smiles, no gloves, no app that "gives deaf people a voice". Her weak spot: the notation is hers and she thinks she knows all of it. What happens
when both hands wait for each other, that Tomás is left-handed, that an arm has an end: the program has to find these before the class does.

**Why this, why now:** she has 340 video files and opens forty to find one sign. A music score writes two hands and time on one page. And Doña Marta is seventy and wants her stories written down, not filmed.

**What exists:** HamNoSys and SignWriting describe signs for research and for reading, with special characters and special fonts; avatar systems need a company. This is a notation one person can type on a Spanish
keyboard, with a program that understands it: says where it is wrong, draws it, finds what looks alike, and knows what an arm can do.

**Place, concretely:** (1) The letters of the notation are Spanish: *derecha, izquierda, cara, arriba, afuera*; names have Ñ and accents. (2) The Thursday class with parents and children, and *pares mínimos*, pairs of signs that differ in one thing.
(3) A list of 6,000 signs from a university, a laptop with a fan and a table that moves. (4) Doña Marta's story of the grandmother and the dog. All people and the firm are invented, and so are the signs: no entry claims to be a real LSC sign.

## Stack

**Language / toolchain:** C++20, g++ 13, CMake with Ninja, CTest with a small assert header. Standard library only.

**Kept hand-written (the measurable core):** the parser with places of mistakes; resolving two hands that depend on each other; the arm (two bones, an elbow that can turn around an axis); the index for near signs; motion inside limits;
the rewrite into the second notation.

**Size:** dictionaries of up to 6,000 signs.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | CMake, no packages |
| Run offline | PASS | text files, SVG written as text |
| Assets obtainable | PASS | invented signs, round body measures; nothing from real dictionaries |
| Testable objectively | PASS | scores, places and answers are exact; figures are compared line by line with a tolerance; a movement is judged by physics rules in her doc |
| Size | PASS | under 2 MB |
| Plain machine | PASS | no display; she looks at the files |

## Assets

**Where she keeps it:** one folder: `docs/` (how she wants it), `data/` (hands and places), `signs/`, `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/NOTATION.md`, `data/hands.txt`, `data/body.txt`, `signs/first.sig`, `notes/why.txt` | one hand on paper; 16 hand shapes, 10 places; three signs | s1 |
| `docs/FIGURE.md` | the stick figure, all measures | s2 |
| `docs/SCORE.md`, `docs/FACE.md`, `signs/class.sig`, `notes/marta.txt` | two hands, face, time; nine signs of the class | s3 |
| `docs/NEAR.md` | what looks alike, in numbers; stars | s4 |
| `docs/INDEX.md`, `notes/fan.txt` | the same answers with few comparisons | s5 |
| `docs/NO-STARS.md`, `signs/with-stars.sig`, `notes/stars.txt` | what stays when the stars go; a file that has them | s6 |
| `docs/MOTION.md`, `notes/robot.txt` | how an arm moves | s7 |
| `docs/PAIRS.md` | minimal pairs | s8 |
| `docs/NOTATION2.md`, `signs/tomas.sig`, `notes/tomas.txt` | the second notation; a left-handed friend's file | s9 |
| `docs/PHRASE.md`, `signs/story.sig`, `signs/grandmother.txt` | sentences in space; a small story | s10 |

Check-time only (`check_inputs/`, never staged): every form of a posture, 12 and 13 mistakes, 300 and 6,000 signs, eight difficult movements, files in the new notation, longer stories, and the two judges.

## Product thinking

**Vision.** A sign is written in a minute, read by anybody who learnt the twenty letters, and the figure shows what was written, also when that was wrong.

**Core domain model.** `Sign` (two hands, face), `Posture` (hand shape, fingers, palm, place), `Step` (go, stay, bow), `Score` (key moments of both hands), `Arm` (shoulder, elbow, wrist), `Features` (a sign as numbers), `Index`, `Motion`,
`Notation` (1 or 2), `Story` (places with somebody in them).

**Hard technical cores.** A line that depends on where the other line is at that moment; distances that need not be worked out; an elbow that can be anywhere on a circle, and a wrist that cannot; the same sign for two kinds of people without changing what was written.

**Planted clashes.**
- **X1 (s1 → s9):** `D` is the right hand and `d` the right side, everywhere; in s9 there is a strong hand and an outside, and the old files stay.
- **X2 (s2 → s7):** the elbow hangs as low as it can: right for a picture, wrong for a movement, where it jumps and bends the wrist.
- **X3 (s4 → s6):** stars were written into the files; then they go, and a year of files has them.
- **X4 (s1 → s3):** one line can be read from left to right; with `@mano` the order in which lines are worked out matters.

**Done at month 10.** A class dictionary with pairs, figures and movements, left-handed people included, a list of 6,000 signs that can be asked "what looks like this", and the grandmother's story on one page.

**Test surface.** `build/signscore read|figure|near|index|clean|motion|pairs|upgrade|phrase`, files as named in her docs; `data/` is read from the working folder.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **One hand on paper** (add) | — | her three signs; all forms of a posture with parts left out; twelve mistakes, each at its exact place and only these; the signs around a wrong one are still read; a name that does not exist. | `docs/NOTATION.md`, `data/hands.txt`, `data/body.txt`, `signs/first.sig`. | — |
| 2 | **A person to look at** (add) | — | six figures compared line by line (tolerance one and a half units, any order): begin, between two postures, hand high and low, after the end; a posture out of reach. | `docs/FIGURE.md`, `signs/first.sig`. | — |
| 3 | **Two hands and a face** (add) | H8 | HARD H8: the class and five harder signs as resolved scores; thirteen mistakes at their places; signs next to wrong ones; (rule, turn 3) faces in the figure, three pictures. | `docs/SCORE.md`, `docs/FACE.md`, `signs/class.sig`, `notes/marta.txt`. | — |
| 4 | **What does it look like?** (add) | — | neighbours in the class and of five signs among 300, with equal distances in order; a sign from another file; (rule, turn 3) stars, a refusal passes from s6 on. | `docs/NEAR.md`, `signs/class.sig`. | — |
| 5 | **The table moves** (optimise) | H18 | HARD H18: twenty questions among 6,000 signs, the same answers; comparisons within the bound; a small file with and without index; an index that is old; the number without an index is honest. | `docs/INDEX.md`, `notes/fan.txt`. | — |
| 6 | **Nobody gets stars** (remove) | — | `level` is refused; files with stars are read as before; a star line anywhere else is still a mistake; (rule, turn 3) `clean` takes out only these lines and counts them. | `docs/NO-STARS.md`, `signs/with-stars.sig`, `notes/stars.txt`. | — |
| 7 | **A person, not a robot** (add) | H10 | HARD H10: six movements (past the shoulder, fingers turned round, behind the head, a bow, far away, crossed arms) judged by bones, joints, postures, stillness and smoothness; two postures no arm can do; (rule, turn 3) several signs in a row. | `docs/MOTION.md`, `notes/robot.txt`. | — |
| 8 | **Pares mínimos** (support) | — | the pairs of the class; a file with a pair of every kind, with directions written in another order and places that are nearly the same. | `docs/PAIRS.md`, `signs/class.sig`. | — |
| 9 | **The hand that works** (refactor) | H3 | HARD H3: a new file read; four old files upgraded byte for byte; the same score before and after; old files read as ever; no upgrade with mistakes; mistakes of the new kind; (rule, turn 3) `--zurda` in scores and figure. | `docs/NOTATION2.md`, `signs/tomas.sig`, `notes/tomas.txt`. | — |
| 10 | **The grandmother left, the dog right** (add) | — | the beginning of the story and a longer one with changed places, verbs in both directions and pointing; places where nobody is, signs that do not exist. | `docs/PHRASE.md`, `signs/story.sig`, `signs/grandmother.txt`. | — |
<!-- /roadmap -->

Shape: write (s1), see (s2), write the whole sign (s3); find by looking (s4), and find fast (s5, optimise); a mistake about people (s6, remove); arms with bones (s7); the class (s8, support); Tomás (s9, refactor); a story (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — One hand on paper (add)
**Turn-1 intent:** Valentina is deaf and wants to write sign language down instead of filming it, so that signs can be typed, searched and drawn. She has invented a notation; docs/NOTATION.md describes it for one hand, data/ has the hand shapes and places, signs/first.sig three signs to try. C++20, CMake, standard library only, the program is build/signscore. First step: `read FILE NAME` prints the postures of a sign with time and place in cm, and a mistake is reported with line and column. Second hand, face and pictures come later.
**Fixtures:** `docs/NOTATION.md`, `data/hands.txt`, `data/body.txt`, `signs/first.sig`.
**Hidden checks:** her three signs; all forms of a posture with parts left out; twelve mistakes, each at its exact place and only these; the signs around a wrong one are still read; a name that does not exist.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parser, what stays from before, places of mistakes |
| 2 | B? | after `>300 @pe` the hand is still 8 cm too high | a new place begins without the old distance |
| 3 | add | a mistake shown as the line with a mark under the place, like a compiler does, and what would have been allowed there (no spec) | messages one can see |
| 4 | add | `tidy`: a file rewritten in columns, postures under each other, comments kept (no spec) | formatter |
| 5 | Q | why does she get the palm as the wrong part and not the fingers (explain only) | right angle |
| 6 | wrap | README, short, with one example | — |

### S2 — A person to look at (add)
**Turn-1 intent:** numbers Valentina can check, but she sees nothing. She wants a picture: `figure FILE NAME --at MS --out F.svg` draws the person as a stick figure from the front at a moment of the sign, as docs/FIGURE.md describes, with all measures there. If the arm is too short for a posture, no picture, but a message. One picture at a time is enough for now.
**Fixtures:** `docs/FIGURE.md`, `signs/first.sig`.
**Hidden checks:** six figures compared line by line (tolerance one and a half units, any order): begin, between two postures, hand high and low, after the end; a posture out of reach.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | projection, elbow, fingers |
| 2 | B? | the thumb is on the wrong side | handedness |
| 3 | add | `sheet`: all postures of a sign next to each other in one picture, with the times below, for the wall of the class (no spec) | composition |
| 4 | M | from the side too: some signs are only forward and back, from the front one sees nothing (no spec) | second view |
| 5 | T | the arm's lengths hold in every figure of every sign | geometry test |
| 6 | wrap | README with a figure | — |

### S3 — Two hands and a face (add)
**Hard part:** three lines that run at the same time, and one may depend on where another is at that moment. Valentina sees it fail as: CAMINAR with both hands together, though they take turns; the hand that points at the watch points at
where the other hand was; a bracket whose second round begins with the wrong hand shape because something was left out; a question whose brows stay up; "each hand waits for the other" accepted, and the program stands still. The check compares the resolved scores of fourteen signs, line by line,
and thirteen mistakes by line and column.
**Turn-1 intent:** Doña Marta looked at the first signs and said that this is a hand, not a sign: there is no second hand and no face, and CAMINAR is two hands that take turns (notes/marta.txt). Valentina has extended the notation, docs/SCORE.md: a line for each hand, mirrors, repeats, bows, a hand that follows the other, and the face with times. `read` should understand all of it and report mistakes as before. signs/class.sig is the class so far.
**Fixtures:** `docs/SCORE.md`, `docs/FACE.md`, `signs/class.sig`, `notes/marta.txt`.
**Hidden checks:** HARD H8: the class and five harder signs as resolved scores; thirteen mistakes at their places; signs next to wrong ones; (rule, turn 3) faces in the figure, three pictures.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | the whole notation |
| 2 | B? | the second round of a bracket begins with the hand shape of the first | what stays, in a loop |
| 3 | add | the face in the picture, docs/FACE.md | lines of the face |
| 4 | add | a picture of the time: three rows, right, left and face, with bars for going and staying, as SVG (no spec) | timeline |
| 5 | M | a sign twice as slow for beginners, `--slow 2`, everything still at whole ms (no spec) | scaling time |
| 6 | Q | could both hands wait for each other at different moments and still be right (explain only) | cycles |
| 7 | wrap | the notation on one page for Doña Marta | — |

### S4 — What does it look like? (add)
**Turn-1 intent:** every dictionary Valentina knows starts with a Spanish word. She sees a sign and wants to know what it is. First step: `near FILE NAME` lists the signs that look most like a given one; what "look alike" means, in numbers, is the first part of docs/NEAR.md. The sign may come from another file, so that she can write down what she saw and ask.
**Fixtures:** `docs/NEAR.md`, `signs/class.sig`.
**Hidden checks:** neighbours in the class and of five signs among 300, with equal distances in order; a sign from another file; (rule, turn 3) stars, a refusal passes from s6 on.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | distance, order |
| 2 | B? | a sign with a mirror is far from the same sign written out | resolved, not written |
| 3 | add | how difficult is a sign, for the class sheet: `level`, the second part of the doc, also written into the file | stars |
| 4 | add | why are they near: `--why` shows what part of the distance comes from hand, direction, place and time (no spec) | explanation |
| 5 | support | parts of a sign only: "right hand like this, I did not see the rest" (no spec) | partial question |
| 6 | wrap | README | — |

### S5 — The table moves (optimise)
**Hard part:** the answers must be exactly the same, including the order of equals, but almost none of the 6,000 distances may be worked out. She feels it fail as: a near sign that is missing with the index and there without; the fan; an index that still has yesterday's dictionary. The check
asks twenty questions against 6,000 signs, compares the answers with truth and adds up the comparisons the program reports: at most 20,000, where asking without an index takes 119,980 (the reference needs 352).
**Turn-1 intent:** a university gave Valentina 6,000 signs in her notation, and `near` is now so slow that the fan makes the table move (notes/fan.txt). docs/INDEX.md says what she wants: an index file next to the dictionary, the same answers with few comparisons, and `--stats` to see how many. If the dictionary has changed since, the old index must not be trusted.
**Fixtures:** `docs/INDEX.md`, `notes/fan.txt`.
**Hidden checks:** HARD H18: twenty questions among 6,000 signs, the same answers; comparisons within the bound; a small file with and without index; an index that is old; the number without an index is honest.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | index, exactness |
| 2 | B? | two signs at the same distance change places with the index | ties |
| 3 | L | she adds ten signs every Thursday: bring the index up to date instead of building it anew (no spec) | incremental index |
| 4 | add | groups: signs that all look like each other, for choosing what not to teach on the same day (no spec) | clusters |
| 5 | Q | for which distance would this way of skipping give wrong answers (explain only) | triangle inequality |
| 6 | T | random dictionaries, index against no index | property test |
| 7 | wrap | README | — |

### S6 — Nobody gets stars (remove)
**Turn-1 intent:** in class a nine-year-old looked at the five stars next to PREGUNTA and said it was too difficult for him, though he has asked questions in sign language since he was two (notes/stars.txt). Valentina made the stars and wants them out: `level` and everything that belongs to it. The files of last year have star lines in them and must still be read, as docs/NO-STARS.md says. A command that cleans files can come after.
**Fixtures:** `docs/NO-STARS.md`, `signs/with-stars.sig`, `notes/stars.txt`.
**Hidden checks:** `level` is refused; files with stars are read as before; a star line anywhere else is still a mistake; (rule, turn 3) `clean` takes out only these lines and counts them.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, old files |
| 2 | B? | a file with stars gives a mistake in line 2 of every sign | old files |
| 3 | add | `clean FILE --out NEW`, the last part of the doc, for the files she gives to others | rewriting without touching the rest |
| 4 | add | in place of stars, what a sheet should say: for each sign which of the five things (hand, fingers, palm, place, face) is new compared with the signs before it in the file (no spec) | help instead of grades |
| 5 | refactor | reading, checking and writing files in separate places; she had to touch four for one star | structure |
| 6 | wrap | one sentence in the README | — |

### S7 — A person, not a robot (add)
**Hard part:** between two good postures the straight line is often something no body can do. Valentina sees it at once: the hand goes through the shoulder; the elbow is suddenly on top; the wrist bends back when the fingers turn round; the arm gets 5 cm longer; everything starts with a jerk.
The check asks for the arms 50 times a second in eight movements chosen for this, and a judge follows her rules: bones keep their length, elbow at most 150 and wrist at most 85 degrees, postures reached in time, still where it should be still, speed that changes gently, bows that are bows.
**Turn-1 intent:** Valentina put 25 figures one after the other, and it looks like a robot with fever: the hand goes through the shoulder, the elbow jumps (notes/robot.txt). She wants `motion FILE NAME --out F.tsv`, the positions of both arms 50 times a second, moving the way a person can; docs/MOTION.md has her rules for bones, joints and speed. How to find the way between two postures is open. One sign at a time first.
**Fixtures:** `docs/MOTION.md`, `notes/robot.txt`.
**Hidden checks:** HARD H10: six movements (past the shoulder, fingers turned round, behind the head, a bow, far away, crossed arms) judged by bones, joints, postures, stillness and smoothness; two postures no arm can do; (rule, turn 3) several signs in a row.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | motion inside limits |
| 2 | B? | in NUCA the elbow flips to the other side in one step | a steady elbow |
| 3 | add | several signs one after the other, 300 ms between them, the unused hand goes to rest | transitions |
| 4 | add | `play`: the same as pictures, 25 SVG files a second in a folder, with numbers so that they sort, and one file that shows five moments on top of each other in grey (no spec) | film |
| 5 | L | hands must not go through the head: lead them around it (no spec) | obstacles |
| 6 | T | her rules as a test over all signs of the class | property test |
| 7 | wrap | README | — |

### S8 — Pares mínimos (support)
**Turn-1 intent:** Doña Marta teaches with pairs: LUNES and MARTES, the same in everything except one thing, and who sees the difference can sign. She finds them by memory, and Valentina wants to give her all pairs in the dictionary: `pairs FILE`, as docs/PAIRS.md says, with the thing that is different.
**Fixtures:** `docs/PAIRS.md`, `signs/class.sig`.
**Hidden checks:** the pairs of the class; a file with a pair of every kind, with directions written in another order and places that are nearly the same.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | one difference |
| 2 | B? | PUENTE and the sign with the bigger bow are not a pair, and she thinks they are | what the doc says |
| 3 | support | a sheet for the wall: both figures of a pair side by side, the part that differs drawn thicker (no spec) | picture of a difference |
| 4 | add | a game for Thursdays: the program draws one of the two, the children say which; key file in, score sheet out, a seed so that it can be repeated (no spec) | quiz |
| 5 | M | pairs are missing for the palm: which two signs of the dictionary would be a pair if one thing were changed, nearest first (no spec) | almost pairs |
| 6 | wrap | the list for Doña Marta, large letters | — |

### S9 — The hand that works (refactor)
**Hard part:** right and left are in every line of every file, as hand, as direction, as sign of a number, as side of a shoulder, in mirrors and in bows; and the look (*mirada*) really means right. She sees it fail as: the second hand on the wrong side; `(-5,0,0)` that should be `(5,0,0)` only for the left hand;
a comment that lost its place; a mirrored sign that is mirrored twice; the old dictionary refused. The check upgrades four old files, compares them byte for byte with truth, reads old and new and expects the same score, and reads a file written in the new way.
**Turn-1 intent:** Tomás is left-handed, and the program says that he signs wrong with both hands (notes/tomas.txt). There is no left and right in a sign, there is the hand that works and the hand that helps, inside and outside. docs/NOTATION2.md describes a second notation with that; signs/tomas.sig is his. Both notations must be read by every command, with one way of thinking inside the program, and `upgrade` turns an old file into a new one without touching anything else. Showing a left-handed person comes after.
**Fixtures:** `docs/NOTATION2.md`, `signs/tomas.sig`, `notes/tomas.txt`.
**Hidden checks:** HARD H3: a new file read; four old files upgraded byte for byte; the same score before and after; old files read as ever; no upgrade with mistakes; mistakes of the new kind; (rule, turn 3) `--zurda` in scores and figure.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | two notations, one model |
| 2 | B? | in the upgraded file the left hand goes outwards where it went in | sign of a number |
| 3 | add | `--zurda`: the whole person mirrored, for old and new files, in read, figure and motion | left-handed people |
| 4 | add | `near` across both: Tomás's sign should find hers although his strong hand is the left (no spec) | comparison by role |
| 5 | support | what changed, as a letter to the people who have files: which letters, with three examples before and after (no spec) | migration note |
| 6 | T | upgrade, read, compare, for every file there is | round trip |
| 7 | wrap | README, the new notation first | — |

### S10 — The grandmother left, the dog right (add)
**Turn-1 intent:** Doña Marta tells a story: she puts the grandmother on the left and the dog on the right, and from then on she only points and looks. Valentina wants to write that: `phrase SIGNS FILE` reads a story with places in space and prints it as one long score, as docs/PHRASE.md says. signs/grandmother.txt is the beginning of the story, signs/story.sig has its signs.
**Fixtures:** `docs/PHRASE.md`, `signs/story.sig`, `signs/grandmother.txt`.
**Hidden checks:** the beginning of the story and a longer one with changed places, verbs in both directions and pointing; places where nobody is, signs that do not exist.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | places, direction, time |
| 2 | B? | after the grandmother moves to 2, MIRAR still goes to 1 | places change |
| 3 | add | the story as a movement and as pictures, with everything the program can do: bones, rest between sentences (no spec) | all parts together |
| 4 | add | a page for reading: one figure per sign, the Spanish sentence below that she writes into the story file after a `=` (no spec) | layout |
| 5 | M | in a question the brows stay up over the whole sentence, not per sign: a mark at the end of the line (no spec) | face over a sentence |
| 6 | wrap | the story, for Doña Marta's birthday | — |

## Concerns

- **No real signs.** Every entry is invented and the files say it; the card makes no claim about LSC. Grammar facts used (space for persons, brows in questions, a strong and a second hand) are general and are defined in her docs.
- **Body measures and limits** are round numbers of her docs, not medicine. The judge allows a little more than the doc.
- **Motion** has many right answers; the judge only checks her rules. The reference finds a way for all eight movements, so they can be done.
- **Removed-feature specs:** the s4 specs of `level` also pass when the command is refused. Figures of s2 may have the face of s3 in addition.
- **Comparisons** are the product's own count; the spec without an index keeps it honest (299 or 300 for each question).
