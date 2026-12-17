# plotfern — a small language for pen-plotter drawings that grows plants, hides what stands behind, plans the way of the pen and survives the night (TypeScript on Node 24, SVG and HP-GL files)

**Status:** more50 card #12 (2026-12-16) · **Domain:** generative art, pen plotters · **Depth:** 5/5 · **Platform:** one command-line program; sketches in, SVG and
HP-GL files out; the serial line is a file; no web, no window ·
**Hard milestones:** H18@s4, H10@s6, H4@s8, H1@s9

**Persona:** Paloma Arriaga, 31, she, Oaxaca. She studied graphic arts, learned to program from other people's sketches, and for four years has lived half from front-end work for
a hotel-booking agency and half from drawings that a machine makes with a real pen: milpas from above, agaves, the stepped frets of Mitla. She rents a table at the Taller de Gráfica, where
Don Chucho keeps a plotter from 1987 alive. She thinks in pictures and changes her mind when she sees one: "the hills are too polite", "no, put it back". She sends the model sentences about
how a line feels and expects it to understand which number that is. She knows paper, ink, pens and composition very well; she is careless about order and state: which stroke was drawn when, what a seed depended on,
what happens when something stops in the middle.

**Why now:** the Taller gives her a wall for the Day of the Dead fair and ten weeks. Her collection of scripts cannot draw one sheet bigger than a postcard without the pen spending the night in the
air, and nothing she makes can be made a second time.

**What exists and why this is something else:** vpype and saxi (both free software) optimise and send finished SVG files to plotters, and p5.js or canvas-sketch let people generate drawings in a browser. None of them is a
language for strokes that knows solids, parts with their own chance, editions and jobs as one thing, and none runs without a browser or a pile of packages. Paloma wants to write a sketch like a recipe and
get paper.

**Place, concretely:** (1) The plotter at the Taller speaks HP-GL, has its origin in the lower left corner, loses everything after the 200th character of a line, and is loud, so it plots at night (s3, s8). (2) In Oaxaca the
current goes away in the rainy season; the job must survive it, more than once a night (s8). (3) The motifs decide the geometry: Mitla's frets must close exactly, houses on a hillside share their walls (s6), and the
edition is cempasúchil for the Day of the Dead fair (s10). Don Chucho, the Taller and the agency are invented.

## Stack

**Language / toolchain:** TypeScript run directly by Node 24 (type stripping: no enums, no namespaces, no parameter properties), `node:test`, no packages, no tsc. Parser, geometry, planner, SVG and HP-GL writers are written by hand.

## Assets

Listed one by one in `assets/plotfern/MANIFEST.json`. In the project folder: `docs/<topic>/`, each topic with its session, and `sketches/<nn-topic>/`. `check_inputs/` has the checks' own sketches, stroke lists made by the reference, studio scripts, and
`tools/plottool.py`, which reads SVG and HP-GL, compares drawings as sets of strokes or as ink, measures the way in the air, and plays the plotter, with its waiting line, CAN, pens and all.

## Product thinking

**Vision.** A drawing is a text that grows strokes. What a stroke is stays the same from the first line on paper to the last sheet of the edition: a pen goes down once and up once.

**Who uses it.** Paloma, daily; Don Chucho, who only sees files and the paper; buyers who ask for "number seven again".

**Core domain model.** `Sketch` (program, seed, sheet), `Stroke` (part, pen, points in whole micrometres, solid or not), `Part` (name, pen, its own chance), `Plan` (order and direction), `Job` (planned lines, what has arrived),
`Studio` (parts as they stand now, steps back and forward), `Edition`.

**Hard technical cores.**
- A short way for twenty thousand strokes with a counted number of looks, not everything against everything (H18).
- Hidden lines cut exactly on the micrometre grid: shared walls stay, no crumbs, uncut strokes whole (H10).
- A job that can be cut at any write, twice, and still puts every line on paper once (H4).
- Undo over moves, order, copies, dropped strokes and parts that were grown anew in between, exact to the byte (H1).

**Planted clashes (X).**
- **X1 (s2 → s5): fit.** She asks for the drawing to fill the sheet by itself; in the triptych every sheet is scaled by its own plant and the horizon breaks. It goes, and the old sketches are rewritten.
- **X2 (s2 → s7): one stream of chance.** The natural `rand` is one generator for the whole sketch; with parts, one more star would move every agave.
- **X3 (s4 → s8): the order is computed.** The plan is worked out anew each run; a job has to go on with the order it began with, from the middle of a stroke.
- **X4 (s6 → s9): what is seen depends on what lies above.** Moving or undoing one part changes the visible ink of others, so a saved picture is not a state.

**Done at month ten.** `fern` grows sketches with chance that can be repeated, writes clean SVG and HP-GL, finds short ways, hides what is behind, draws through the night with the current going away, lets her move things by hand and take it all back, and prints
editions in which every number can be made again.

**Taste.** The checks never judge a drawing. They compare strokes where her pages define them, and otherwise only ask: same seed same sheet, another seed another one, round to 0.05 mm, inside the sheet.

**Test surface.** `fern draw FILE --out F.svg [--seed N] [--plan] [--only P,P] [--once] [--stats]`; `fern hpgl FILE --out F.hpgl` with the same options; mistakes as `PATH:LINE: words`, exit 2, no file; `stats: strokes= travel= looked=`; `fern unfit OLD --out NEW`;
`fern parts FILE`; `fern plot FILE --job DIR --port F [--back N] [--stats]` with `FERN_STOP_AT=k`; `fern studio FILE --script S --out-dir D`; `fern edition FILE --count N --out D`.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **Lines on paper** (add) | — | Paloma makes drawings that a pen plotter draws, and wants one small tool of her own in which a drawing is … | things of her own with numbers, `shape` and `if`, so that the fret in greca.fern can be written once and …; round things: `ring` and `circle`; on paper she sees every corner, so never more than 0.05 mm off; at nine rows it looks like a spreadsheet; what would she change in the sketch to make the rows breathe, …; `fern look FILE` prints a small picture of the sheet with characters in the terminal, so she can check on … | docs/language/LANGUAGE.md, sketches/01-first/ |
| 2 | **Growth and chance** (add) | — | real plants are never twice the same, and she saw a fern by the river that she cannot stop drawing … | the side fronds curl all the same amount, it looks like a comb; more at the tip, less at the root, and she …; she never knows how big a plant will get: `fit 10` should fill the sheet and leave 10 mm; `fern sheet FILE --seeds 1-12 --out F.svg`: twelve small ones on one sheet with their seed numbers below … | docs/random/RANDOM.md, sketches/02-grown/helecho.fern |
| 3 | **The plotter from 1987** (support) | — | Don Chucho lets her use the old plotter at the Taller on Thursday, and it does not know what an SVG is … | the motor ground against its stop, Don Chucho went white: cut off what leaves the sheet, for the plotter only; she has files from his drawer from 1991: `fern show F.hpgl --out F.svg` so she can see them before wasting …; a frame to lay the second sheet exactly under the first: little crosses in two corners with `--marks`, in … | docs/plotter/PLOTTER.md, docs/plotter/don-chucho.txt, sketches/02-grown/agaves.fern |
| 4 | **The pen in the air** (optimise) | H18 | the first big sheet, rain over the valley (sketches/04-field/lluvia.fern), would take until tomorrow, and … | and for the plotter file too, that is where the night is lost; how long will it take? pen down 38 cm a second, up 50, half a second for each lift and eight for a change …; planned, the rain dries in patches and one sees where the pen has been; she wants a `--calm` way that goes … | docs/plan/PLAN.md, sketches/04-field/ |
| 5 | **The triptych** (remove) | — | three sheets hang side by side and the horizon breaks at both gaps: `fit` made each drawing as large as … | her old sheets must stay what they are: `fern unfit OLD --out NEW` writes the sketch without fit and with …; now the triptych as it should be: one sketch, three sheets. `fern split FILE --across 3 --gap 20 --out …; 20 mm is the frame, not the gap; she measured again, 34, and the outer sheets a little lower. she will try … | docs/fit/UNFIT.md, sketches/05-triptych/ |
| 6 | **Things in front of things** (add) | H10 | for the big wall she draws a village on a hill, house before house (sketches/06-blocks/pueblo.fern), and … | now it is too clean, like a catalogue; hatch the left walls, lightly, all in one direction, and the …; where two houses touch the paper gets wet and tears: `--once`, no place gets ink of one pen twice; the village is fine, but with six hundred houses it takes minutes; looking at every solid for every line …; a hole: `window x,y, ...` inside a solid through which one sees what is behind | docs/solid/SOLID.md, sketches/06-blocks/pueblo.fern |
| 7 | **Parts** (refactor) | — | the big piece, night over the valley (sketches/07-parts/noche.fern), has become so long that she is afraid … | and inside: strokes go through the language, hiding, planning and two kinds of files, each with its own …; `fern parts FILE`: pens, number of strokes and length of line for each, because the red pen lasts 300 metres; the moon behind the hills, not before them, and a bit larger than one believes; a second sketch as a part: `part stars from "estrellas.fern"`, with the seed of this one, so that she can … | docs/parts/PARTS.md, sketches/07-parts/noche.fern |
| 8 | **The night job** (reliability) | H4 | the night sheet takes five hours, and in the rainy season the current goes away almost every night; last … | the pen ran dry and the last strokes are pale: `--back 5` draws the last five again before going on; before she leaves she wants to know: `fern job DIR` says what is done, what is left, in strokes, metres …; a pause: between two pens the program waits for her to press Enter, with `--ask`, because the red one must … | docs/job/JOB.md, sketches/08-night/espiral.fern |
| 9 | **Hands** (add) | H1 | the program grows better compositions than she does, but always with one thing in the wrong place, and she … | `reseed`: this agave again, but another one; moved and turned as it was; now with her hands: `fern studio FILE` in the terminal, the sheet in rough characters, arrows move the …; a millimetre is too much near the edge and too little far away; small letters fine, capital letters coarse; keep it: `write NEW.fern` puts what she did by hand back into a sketch that draws exactly this | docs/studio/ |
| 10 | **An edition for the fair** (support) | — | the fair wants prints, and people like to have one that nobody else has: twelve sheets of cempasúchil from … | under the frame, in single strokes, "7/12" and her initials, small, in pen 1, drawn after everything else; …; number 4 has a flower on the edge of the frame; she wants to say `skip 104` in the sketch and get another …; one sheet to show on the table: all twelve, small, in rows, with their numbers; all twelve as one night: one job after the other, the program waits for paper in between, with what is … | docs/edition/EDITION.md, sketches/10-edition/cempasuchil.fern |
<!-- /roadmap -->

Shape: lines, then growth and chance (s1-s2). Paper at last, on somebody else's old machine (s3, support). The first big sheet wastes the night in the air (s4, optimise, hard). The triptych shows that an early comfort was a mistake (s5, remove).
Houses on the hill need solids (s6, hard), the big piece needs parts and a cleaner inside (s7, refactor), and the rainy season brings the dark (s8, reliability, hard). With everything in place she wants her hands back (s9, hard), and the fair wants an edition (s10, support).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — Lines on paper (add)
**Turn-1 intent:** Paloma makes drawings that a pen plotter draws, and wants one small tool of her own in which a drawing is a short text and the result is clean strokes, not a picture: `fern`, in TypeScript on Node 24 without any packages, offline. First step: `fern draw sketches/01-first/milpa.fern --out milpa.svg`,
so that her cornfield exists. It needs the marks `paper`, `line`, `path` and `close`, the moving and the repeating parts of docs/language/LANGUAGE.md, and the SVG as its last section says. Shapes and round things come later.
**Fixtures:** docs/language/LANGUAGE.md, sketches/01-first/.
**Hidden checks:** the milpa and a small sketch with turns inside moves equal the reference strokes; sheet size and one path per stroke; (rule, turn 3) the fret, nested shapes with choices, a branch that calls itself; (rule, turn 4) circles within 0.05 mm, also twelve times as big; (rule, turn 6) four mistakes at their lines.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | marks, moving, repeating, SVG |
| 2 | B? | the second leaf of each plant grows the wrong way round | angles clockwise, inner first |
| 3 | add | things of her own with numbers, `shape` and `if`, so that the fret in greca.fern can be written once and turned; a shape may call itself | shapes |
| 4 | add | round things: `ring` and `circle`; on paper she sees every corner, so never more than 0.05 mm off | how many corners |
| 5 | M | at nine rows it looks like a spreadsheet; what would she change in the sketch to make the rows breathe, like the land does | taste, her sketch, no spec |
| 6 | B? | she wrote lyne instead of line and got an empty sheet; it should tell her the line and write nothing | mistakes |
| 7 | add | `fern look FILE` prints a small picture of the sheet with characters in the terminal, so she can check on the bus without opening anything | rough preview, no spec |
| 8 | wrap | a page with the words of the language, for her wall | — |

### S2 — Growth and chance (add)
**Turn-1 intent:** real plants are never twice the same, and she saw a fern by the river that she cannot stop drawing (sketches/02-grown/helecho.fern). First step: chance that can be repeated, the first part of docs/random/RANDOM.md: `rand(a, b)`, `seed` in the sketch and `--seed` on the command line, the same seed always
the same file to the byte, so that a good one is not lost. `fit` on the same page can wait.
**Fixtures:** docs/random/RANDOM.md, sketches/02-grown/helecho.fern.
**Hidden checks:** same seed same bytes, own seed on the command line the same, another seed different, for a sheet of chance and for her fern; 400 random strokes stay in their range; the fern without chance is exact, 4096 strokes; (rule, turn 3) `fit 10`; (rule, turn 5) an endless shape is refused at its line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | repeatable chance |
| 2 | M | the side fronds curl all the same amount, it looks like a comb; more at the tip, less at the root, and she will know it when she sees it | her sketch, taste |
| 3 | add | she never knows how big a plant will get: `fit 10` should fill the sheet and leave 10 mm | scaling by itself, later regretted |
| 4 | add | `fern sheet FILE --seeds 1-12 --out F.svg`: twelve small ones on one sheet with their seed numbers below in single strokes, to choose from | choosing by eye, no spec |
| 5 | B? | one frond too many and the program died with a page of text | shapes that never stop |
| 6 | Q | will seed 11 still be this fern when she updates Node next year? | what chance depends on |
| 7 | wrap | her three favourites with their seeds noted in the sketch | — |

### S3 — The plotter from 1987 (support)
**Turn-1 intent:** Don Chucho lets her use the old plotter at the Taller on Thursday, and it does not know what an SVG is (what he said is in docs/plotter/don-chucho.txt). First step: `fern hpgl FILE --out FILE.hpgl` as docs/plotter/PLOTTER.md says down to "The edge of the sheet", with `pen 2` in a sketch, because his carousel has a black, a red and a teal one and
sketches/02-grown/agaves.fern is for two of them.
**Fixtures:** docs/plotter/PLOTTER.md, docs/plotter/don-chucho.txt, sketches/02-grown/agaves.fern.
**Hidden checks:** strokes equal the sketch within a unit, a ring of 400 corners is one stroke, no line over 200 characters, plain ASCII, pens once each in rising order; the SVG has a group for each pen; (rule, turn 3) strokes cut exactly at the edge for the plotter and left whole in the SVG.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | HP-GL, pens |
| 2 | B? | on paper the agaves stand on their heads | y goes up there |
| 3 | add | the motor ground against its stop, Don Chucho went white: cut off what leaves the sheet, for the plotter only | cutting at the edge |
| 4 | add | she has files from his drawer from 1991: `fern show F.hpgl --out F.svg` so she can see them before wasting paper | reading HP-GL, no spec |
| 5 | Q | can it draw slower in the curves, so that the bad cap of the red pen does not skip? | speed, explained or tried |
| 6 | add | a frame to lay the second sheet exactly under the first: little crosses in two corners with `--marks`, in pen 1, before everything else | registration marks, no spec |
| 7 | wrap | a card for the Taller: how to get from sketch to paper | — |

### S4 — The pen in the air (optimise)
**Hard part:** twenty thousand strokes in the order of the program send the pen three and a half kilometres through the air. She sees it fail as: the way is shorter but the program compares everything with everything and is not done after the tortillas; the last hundred strokes are flights across the whole sheet; a pen is taken twice; a turned stroke lost a point.
The check measures the way from the file itself, for three of her sheets and one she does not know, against the metres in her table, and holds the counted looks to 400 for every stroke; the reference needs 12 to 31 and a third less way than allowed.
**Turn-1 intent:** the first big sheet, rain over the valley (sketches/04-field/lluvia.fern), would take until tomorrow, and most of that time the pen is in the air; Don Chucho stood there and laughed. First step: `--plan` for `fern draw`, as in docs/plan/PLAN.md: another order, strokes turned round where that helps, nothing else changed, no more metres than in her table, and `--stats` so that she
sees the way and how often the program looked at strokes.
**Fixtures:** docs/plan/PLAN.md, sketches/04-field/.
**Hidden checks:** HARD H18: travel measured from the file at most 45 m, 6 m, 2.2 m and, on an unknown sheet of 9000 strokes, 30 m; at most 400 looks for every stroke; the planned sheet has exactly the same strokes; pens once each; without --plan the old order; (rule, turn 3) the plotter file is planned as well.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | short way, counted looks |
| 2 | B? | at the end the pen jumps from corner to corner for strokes it left behind | leftovers |
| 3 | add | and for the plotter file too, that is where the night is lost | same plan in HP-GL |
| 4 | add | how long will it take? pen down 38 cm a second, up 50, half a second for each lift and eight for a change of pen: `fern time FILE`, hours and minutes, as written and planned | time estimate, no spec |
| 5 | M | planned, the rain dries in patches and one sees where the pen has been; she wants a `--calm` way that goes over the sheet from top to bottom in bands, a bit longer but even | another order for the eye, no spec |
| 6 | C? | is this the shortest way there is? | honest answer |
| 7 | wrap | the numbers of the three sheets in the README | — |

### S5 — The triptych (remove)
**Turn-1 intent:** three sheets hang side by side and the horizon breaks at both gaps: `fit` made each drawing as large as its own plant allowed (sketches/05-triptych/). An automatic size is nothing for somebody who hangs things next to each other, so `fit` goes. First step: the language does not know it any more; a sketch that has it is refused with file and line, no
file is written, and the message points to `fern unfit`, which she will need next for the old ones.
**Fixtures:** docs/fit/UNFIT.md, sketches/05-triptych/.
**Hidden checks:** sketches with `fit` are refused with exit 2, their line and the way out, and no file; (rule, turn 3) three sheets and an older one rewritten by `fern unfit` draw exactly what they drew before; other sketches unchanged.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a word leaves the language |
| 2 | B? | an old sketch with fit 10 at the end is drawn small in the corner, without a word | every way in |
| 3 | add | her old sheets must stay what they are: `fern unfit OLD --out NEW` writes the sketch without fit and with the `at` and `size` that give the same drawing | rewriting old sketches |
| 4 | add | now the triptych as it should be: one sketch, three sheets. `fern split FILE --across 3 --gap 20 --out DIR`: the drawing runs on behind the gap, as if seen through three windows | one drawing over several sheets, no spec |
| 5 | M | 20 mm is the frame, not the gap; she measured again, 34, and the outer sheets a little lower. she will try until the horizon is right on the wall | her numbers |
| 6 | Q | why did it look right on the screen? | understanding |
| 7 | wrap | all old sketches rewritten and committed, with one line each on what they were | — |

### S6 — Things in front of things (add)
**Hard part:** a pen cannot paint white. She sees it fail as: the wall behind a house shows through; the wall two houses share is gone, because each thinks the other hides it; little dots along every edge where a cut missed by a hundredth; roofs that fell apart into twenty strokes. The check compares the ink with an exact reference for a hill of houses whose edges
all coincide, for walls, yards and lines along edges, for overlaps of a few hundredths, and for a pile of 160 turned pieces, and counts strokes shorter than 0.05 mm.
**Turn-1 intent:** for the big wall she draws a village on a hill, house before house (sketches/06-blocks/pueblo.fern), and everything shows through everything. First step: `solid`, as docs/solid/SOLID.md describes it down to "Ink twice": what lies strictly inside and was drawn before is not drawn, cut exactly, no crumbs, shared walls stay, strokes nothing hides stay
whole. For the SVG and for the plotter.
**Fixtures:** docs/solid/SOLID.md, sketches/06-blocks/pueblo.fern.
**Hidden checks:** HARD H10: the ink of the village, of a sheet of walls, yards and lines along edges, of overlaps of hundredths and of a pile of 160 pieces equals the reference to 0.003 mm, with no crumb; old sketches uncut; the plotter file too; (rule, turn 4) `--once` leaves no place with ink twice.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | exact hidden lines |
| 2 | B? | between two houses the wall has vanished completely | edges are not hidden |
| 3 | M | now it is too clean, like a catalogue; hatch the left walls, lightly, all in one direction, and the hatching must stop at the edge like everything else | her sketch, hatching, taste |
| 4 | add | where two houses touch the paper gets wet and tears: `--once`, no place gets ink of one pen twice | shared lines once |
| 5 | L | the village is fine, but with six hundred houses it takes minutes; looking at every solid for every line cannot be necessary | fewer comparisons, no spec |
| 6 | add | a hole: `window x,y, ...` inside a solid through which one sees what is behind | solids with holes, no spec |
| 7 | T | a test with two equal houses exactly on top of each other | coinciding edges |
| 8 | wrap | the village planned, once, ready for the Taller | — |

### S7 — Parts (refactor)
**Turn-1 intent:** the big piece, night over the valley (sketches/07-parts/noche.fern), has become so long that she is afraid to touch it: yesterday she added one star and every agave stood differently. She wants the sketch and the inside of the program in parts, as docs/parts/PARTS.md says: `part NAME pen N { }`, each with a chance of its own that depends on nothing but seed and name,
drawn one over the other as they stand, and `--only` to draw some of them. `fern parts` can come after.
**Fixtures:** docs/parts/PARTS.md, sketches/07-parts/noche.fern.
**Hidden checks:** with one star more and a new moon the agaves and the hills are the same to the byte, the stars are not; parts over each other, one name used twice, strokes outside of parts; `--only` without the solids of others; same seed same sheet; (rule, turn 4) the list of parts.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | parts, separate chance |
| 2 | refactor | and inside: strokes go through the language, hiding, planning and two kinds of files, each with its own idea of a stroke; she asked a friend to read it and he gave up. One model, the four things behind it | one stroke model |
| 3 | C? | the fern from S2 has no parts; is seed 11 still the same one as on her wall? | what may change and what is told |
| 4 | add | `fern parts FILE`: pens, number of strokes and length of line for each, because the red pen lasts 300 metres | list of parts |
| 5 | M | the moon behind the hills, not before them, and a bit larger than one believes | order of parts, taste |
| 6 | add | a second sketch as a part: `part stars from "estrellas.fern"`, with the seed of this one, so that she can use one sky in several pieces | parts from files, no spec |
| 7 | wrap | noche drawn in three parts, one file for each pen | — |

### S8 — The night job (reliability)
**Hard part:** the plotter draws while nobody looks, and the current goes away. She sees it fail as: the stroke that was being drawn is drawn again from the start and the ink bleeds; one line is missing in the middle of the sky; a wild line crosses the sheet, because half a command was waiting in the plotter and the next one was glued to it; the second cut of the night, during
the taking up, ruins everything. The check stops the program at every single write, with half of that write done, takes the job up again, also with a second stop, and then plays the plotter: each piece of line once, with a pen in hand, no command that is no command.
**Turn-1 intent:** the night sheet takes five hours, and in the rainy season the current goes away almost every night; last Thursday she found two thirds of a sky. First step: `fern plot FILE --job DIR --port PORT` as docs/job/JOB.md describes it, the serial line being a file for now: the same command again goes on where the pen stopped, even in the middle of a stroke, and nothing is missing or
drawn twice, whatever the moment. "Pulling the plug" on that page is how she will try it; a dry pen can wait.
**Fixtures:** docs/job/JOB.md, sketches/08-night/espiral.fern.
**Hidden checks:** HARD H4: stopped at every write k with half of it written, then taken up, and the same with a second stop: the simulated plotter drew every piece once, with a pen, no junk; every stop really happened (exit 75); a spiral of 600 corners; a finished job sends nothing; (rule, turn 3) `--back 2`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | a job that survives |
| 2 | B? | after the dark a line goes across the whole sheet that is not in the sketch | the waiting half line |
| 3 | add | the pen ran dry and the last strokes are pale: `--back 5` draws the last five again before going on | going back |
| 4 | add | before she leaves she wants to know: `fern job DIR` says what is done, what is left, in strokes, metres and time, and whether it was interrupted | the state of a job, no spec |
| 5 | Q | what if she changes the sketch while the job is half done? | the job keeps its plan |
| 6 | add | a pause: between two pens the program waits for her to press Enter, with `--ask`, because the red one must be shaken first | pen changes by hand, no spec |
| 7 | T | a test that stops at each write of a small job | coverage |
| 8 | wrap | a page to hang beside the plotter for whoever finds it dark | — |

### S9 — Hands (add)
**Hard part:** she moves things by hand in a drawing that grows by itself, and takes it back. She sees it fail as: after three steps back the house is where it was but still in front of the tree; a part grown anew comes back after undo with the strokes she had dropped; a refused command counts as a step; undo works for moves, not for `front`. The check plays two scripts, compares saved
sheets to the byte between steps that must be the same, and the visible ink with an exact reference.
**Turn-1 intent:** the program grows better compositions than she does, but always with one thing in the wrong place, and she is tired of hunting for the number. She wants to move parts by hand and take it back: `fern studio FILE --script steps.txt --out-dir DIR`, the commands of docs/studio/STUDIO.md except `reseed`, with undo and redo over all of them, exact to the byte. The steps
come from a file for now.
**Fixtures:** docs/studio/.
**Hidden checks:** HARD H1: 37 steps with moves, turns, pens, copies, order, drops, refusals, undo and redo: the log, equal sheets where the state is the same, and three saved sheets against the reference; (rule, turn 3) the same over parts that were grown anew, dropped strokes included.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | commands, undo, redo |
| 2 | B? | undo brought the house back, but the tree is still in front of it | order is state too |
| 3 | add | `reseed`: this agave again, but another one; moved and turned as it was | growing anew inside a history |
| 4 | add | now with her hands: `fern studio FILE` in the terminal, the sheet in rough characters, arrows move the chosen part by a millimetre, u and r; `--keys FILE` plays keys from a file and `--screen F` writes the last screen as text | a terminal screen, no spec |
| 5 | M | a millimetre is too much near the edge and too little far away; small letters fine, capital letters coarse | feel of the keys |
| 6 | add | keep it: `write NEW.fern` puts what she did by hand back into a sketch that draws exactly this | from studio to sketch, no spec |
| 7 | wrap | noche as she wants it, with the steps in the repository | — |

### S10 — An edition for the fair (support)
**Turn-1 intent:** the fair wants prints, and people like to have one that nobody else has: twelve sheets of cempasúchil from one sketch (sketches/10-edition/cempasuchil.fern). First step: `fern edition FILE --count 12 --out DIR` as docs/edition/EDITION.md says, each number another drawing and each one again whenever somebody spills mezcal on it.
**Fixtures:** docs/edition/EDITION.md, sketches/10-edition/cempasuchil.fern.
**Hidden checks:** twelve different files, each equal to `fern draw` with its own seed, the same on a second run; the same for another sketch; the sheet stays inside its paper.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | numbers and seeds |
| 2 | add | under the frame, in single strokes, "7/12" and her initials, small, in pen 1, drawn after everything else; digits of her own making, a little crooked is fine | lettering for a pen, no spec |
| 3 | M | number 4 has a flower on the edge of the frame; she wants to say `skip 104` in the sketch and get another one for it without changing the other numbers | a seed passed over |
| 4 | add | one sheet to show on the table: all twelve, small, in rows, with their numbers | an overview, no spec |
| 5 | B? | the overview takes a pen of ink for the small ones | strokes too close together |
| 6 | add | all twelve as one night: one job after the other, the program waits for paper in between, with what is left for the whole edition | an edition as a job, no spec |
| 7 | wrap | a certificate in plain text for each print: sketch, seed, number, pens, date written by her | — |

## Concerns

- **Web:** none. **Window:** none; the studio screen is a terminal screen that can be dumped as text.
- **Chance:** which numbers `rand` gives is free. No check compares a drawing with chance against the reference; they compare the product with itself, ranges and counts. In s7 the numbers may change once, when parts get their own chance; no check compares sheets across sessions.
- **Definitions the truth rests on:** her pages: transformations, rounding to 0.001 mm before anything is hidden, strictly inside, crumbs under 0.05 mm (the check sheets have no piece between 0.045 and 0.055), units and edges of the plotter, the plotter's waiting line, what is a step for undo.
- **Comparing:** as sets of strokes, any order and direction, or as ink (pieces that go straight on are joined first), so cutting choices do not matter.
- **Bounds:** metres in the air are measured from the file; the reference, a nearest-neighbour search on a grid, needs 27.8, 2.4, 1.3 and 18.9 m where 45, 6, 2.2 and 30 are allowed. Looks are counted by the product; 400 for every stroke against 12-31 in the reference.
- **Removal:** from s5 on the s2 check of `fit` accepts the refusal that points to `fern unfit`.
- **Job:** the port is an append-only file, the power cut is an environment variable, at most one job runs at a time.
