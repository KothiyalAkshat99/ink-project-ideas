# punchroom — a punched-card office that works as it did: holes, one-column sorting, boards with wires, counters that print 0 CR, and a desk to run the deck backwards (Python, standard library, terminal)

**Status:** more50 card #40 (written 2026-12-16) · **Domain:** machine simulation, small languages, fixed-width arithmetic, scheduling · **Depth:** 5/5 ·
**Platform:** Python 3.12, one package, text files and SVG · **Hard milestones:** H8@s3, H10@s5, H20@s7, H5@s9

**Persona:** Constance Abernathy, 72, she, Dayton. Constance Abernathy wired boards in a card room at twenty-three, then wrote programs for mainframes for thirty-one years, and now has a table at a small museum on Saturdays. She tells a story for every rule, with the year and the name of the man who signed for the damage, and
she is strict: if the machine printed something silly, the program prints it too. When a letter proves her wrong she changes the program the same week. Her weak spot: she knows so much of it in her fingers that she forgets to say it, and then it surprises her that nobody did it.

**Why this, why now:** "The sign says early computer. It is NOT an early computer. It's the thing that did the work for sixty years before there was one."

**What exists:** there are card viewers and keypunch pages that turn a line of text into a picture, and full-system emulators such as Hercules or SIMH treat card readers as input for a computer. This project is the office without a computer: sorters, a collator and tabulators that only do what wires and wheels can do, with their
mistakes, and whole jobs carried between them.

**Place, concretely:** (1) Dayton's card rooms, its firms on the cards, a museum with a sorter behind glass and another one in Kettering with a smaller tabulator. (2) Forty-one children on a Saturday, with names from everywhere, each of whom gets a card. (3) A box lot with a deck and its listing from March 1961. (4) Ruth, 94, who writes
in pencil and is right. All of them are invented.

## Stack

**Language / toolchain:** Python 3.12, standard library only, `python3 -m punchroom`, `unittest`.

**Kept hand-written (the measurable core):** cards as twelve rows of holes; stable one-column passes; a board as an electrical net in every state of its selectors; eight wheels with nines and a carry that goes around; places to begin again from; a shop in which trays and machines are used by one at a time.

**Size:** decks of up to 6,000 cards, jobs of thirty lines.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Python, standard library |
| Run offline | PASS | text files, SVG as text |
| Assets obtainable | PASS | own decks with a seed |
| Testable objectively | PASS | everything exact by her docs; a second tabulator and a replay of logs in the judges |
| Size | PASS | under 2 MB |
| Plain machine | PASS | no display needed |

## Assets

**Where she keeps it:** one folder: `docs/` (how it worked), `data/`, `decks/`, `boards/`, `paper/`, `jobs/`, `shops/`, `notes/` (stories).

| File | What it is | First session |
|---|---|---|
| `docs/CARDS.md`, `data/sales.csv`, `data/sales.layout`, `data/returns.csv`, `notes/why.txt` | what a card is; sixty sales | s1 |
| `docs/SORTER.md`, `decks/sales.deck`, `decks/stairs.deck`, `notes/sorter.txt` | the sorter and the collator; a deck that fell down the stairs | s2 |
| `docs/BOARD.md`, `boards/list.board`, `boards/smoke.board`, `notes/smoke.txt` | wires; a good board and the one that smoked | s3 |
| `docs/NO-NUMBERS.md`, `notes/ruth.txt` | why the numbers go | s4 |
| `docs/COUNTERS.md`, `boards/totals.board`, `decks/returns.deck`, `notes/zero.txt` | counters, totals, nines | s5 |
| `docs/HOLES.md`, `decks/upstate1.holes`, `decks/upstate3.holes`, `notes/upstate.txt` | decks read by a real reader | s6 |
| `docs/DESK.md`, `decks/march61.deck`, `boards/march61.board`, `paper/march61.txt`, `notes/march61.txt` | a deck, its board and its wrong listing | s7 |
| `docs/SOUVENIR.md`, `notes/saturday.txt` | cards for children | s8 |
| `docs/JOB.md`, `jobs/month.job`, `jobs/sales.deck`, `jobs/returns.deck`, `jobs/list.board`, `jobs/totals.board`, `notes/monthend.txt` | a month end | s9 |
| `docs/SHOP.md`, `shops/dale.shop`, `notes/dale.txt` | another museum's machines | s10 |

Check-time only (`check_inputs/`, never staged): boards with one fault each, decks that send the wheels around, papers with one slip each, a job of thirty lines, shops; a second tabulator; a judge that replays the log of a job; a judge that reads a card from its picture.

## Product thinking

**Vision.** A child asks how it adds, and this time she can show it, wheel by wheel, and then print the customer's letter about 0 CR.

**Core domain model.** `Card` (eighty columns of twelve holes), `Code` (an opinion about holes), `Deck` (order matters, and is lost by sorting), `Pass`, `Board` (hubs, wires, selectors), `Net` (what is connected, when), `Counter` (wheels), `Cycle` (card, minor, major, final), `Desk`, `Job` (lines on trays), `Shop`.

**Hard technical cores.** Finding a short circuit that exists only for some cards; arithmetic that is wrong in the right way; going back one card without going through them all; a result that does not depend on who was quicker.

**Planted clashes.**
- **X1 (s1 → s4):** she has every card numbered in 73 to 80; a letter shows that no office did that, and those columns were needed.
- **X2 (s1 → s6):** a deck is a file of letters; then decks arrive whose holes are no letters, or other letters.
- **X3 (s3 → s5):** a board is true for one moment, a card; then there are four moments, and two wires may meet at one and not at another.
- **X4 (s1-s9 → s10):** 80, 120, 8, 10 and 650 are written wherever they were needed; then Dale's machine has other numbers.

**Done at month 10.** An office with six machines, a desk where March 1961 was solved, and a second museum that uses it.

**Test surface.** `python3 -m punchroom punch|show|read|sort|merge|tab|board|odd|desk|souvenir|run|fits`, files as named in her docs.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **The holes are the fact** (add) | — | names, numbers and minus signs punched by three layouts; pictures of cards with all characters; nine mistakes with line or column; (rule, turn 3) numbers in 73 to 80 (refused from s4 on); (rule, turn 4) pictures read back by their holes. | `docs/CARDS.md`, `data/sales.csv`, `data/sales.layout`, `data/returns.csv`, `notes/why.txt`. | — |
| 2 | **Last column first** (add) | — | sixty cards into pockets, with and without zones; three decks sorted by fields, equal ones in the order they came; passes, cards and minutes; (rule, turn 3) names in the order of the machine; (rule, turn 4) two decks merged, and two that are not in order. | `docs/SORTER.md`, `docs/CARDS.md`, `decks/sales.deck`, `decks/stairs.deck`, `notes/sorter.txt`. | — |
| 3 | **That smell** (add) | H8 | HARD H8: thirteen boards with wires and selectors, her own two among them; lines that cannot be read; pickups; three listings, one through two selectors; a bad board prints no card; sorting as before. | `docs/BOARD.md`, `docs/CARDS.md`, `boards/list.board`, `boards/smoke.board`, `decks/sales.deck`, `notes/smoke.txt`. | — |
| 4 | **What Ruth wrote** (remove) | — | `--number` refused with her words and no file; a layout over all eighty columns; the deck from the stairs shown and sorted by its numbers; everything else punched as before. | `docs/NO-NUMBERS.md`, `docs/CARDS.md`, `decks/stairs.deck`, `data/sales.layout`, `notes/ruth.txt`. | — |
| 5 | **Zero dollars, credit** (add) | H10 | HARD H10: eleven decks through one counter; totals at three levels, kept and cleared, with and without the cards; 4,000 and 3,000 cards against a second tabulator; lists as before; (rule, turn 3) nine boards with counters. | `docs/COUNTERS.md`, `docs/BOARD.md`, `boards/totals.board`, `decks/sales.deck`, `decks/returns.deck`, `notes/zero.txt`. | — |
| 6 | **Eleven decks from upstate** (reliability) | — | odd columns and a lace card shown, printed, totalled, sorted and put into pockets with all their holes; letters to holes and back; three files that must be refused; (rule, turn 3) the engineers' code, read, written and named when it is the wrong one; (rule, turn 4) a list of all odd columns. | `docs/HOLES.md`, `docs/CARDS.md`, `decks/upstate1.holes`, `decks/upstate3.holes`, `notes/upstate.txt`. | — |
| 7 | **March 1961** (add) | H20 | HARD H20: seven cards with totals at three levels, in all directions; March 1961 with its paper, with a right one and a short one; 6,000 cards in 450 steps, and with a wrong total, cards passed counted; listings as before; (rule, turn 3) the suspects for six papers. | `docs/DESK.md`, `docs/COUNTERS.md`, `decks/march61.deck`, `boards/march61.board`, `paper/march61.txt`, `notes/march61.txt`. | — |
| 8 | **Forty-one children** (support) | — | four cards read back by the places of their holes, with the line along the top, the printed digits and the cut corner, one of them eighty columns long; cards and decks from before; (rule, turn 3) fourteen names from everywhere, and three for which she has to ask. | `docs/SOUVENIR.md`, `docs/CARDS.md`, `notes/saturday.txt`. | — |
| 9 | **Four women, six machines** (add) | H5 | HARD H5: her month end with three shops and twelve seeds each; a job of thirty lines; logs replayed: one tray, one machine, nobody waits with work in front of her; nine jobs that cannot be done; sorting as before; (rule, turn 3) jams. | `docs/JOB.md`, `docs/SORTER.md`, `jobs/month.job`, `jobs/sales.deck`, `jobs/returns.deck`, `jobs/list.board`, `jobs/totals.board`, `notes/monthend.txt`. | — |
| 10 | **Dale in Kettering** (refactor) | — | minutes for three shops; eleven decks through six wheels with two kinds of minus; the desk with six wheels; three boards at Dale's; five files with mistakes; wheels, hubs and the month end as before; (rule, turn 3) which lines of fifteen boards and shops do not fit. | `docs/SHOP.md`, `docs/COUNTERS.md`, `docs/SORTER.md`, `shops/dale.shop`, `boards/totals.board`, `notes/dale.txt`. | — |
<!-- /roadmap -->

Shape: cards (s1); sorter (s2); boards (s3); no more numbers (s4, remove); counters (s5); other people's holes (s6, reliability); backwards (s7); a card for every child (s8, support); the job (s9); another shop (s10, refactor).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — The holes are the fact (add)
**Turn-1 intent:** Constance Abernathy wired tabulators in Dayton when she was young, and the museum calls its sorter an early computer (notes/why.txt). She builds the whole card office in Python, standard library, terminal, for the museum and because she misses it. docs/CARDS.md says what a card is: holes first, letters second. First step: `punch`, which makes a deck from data/sales.csv and its layout, and `show`, which draws one card with its holes.
**Fixtures:** `docs/CARDS.md`, `data/sales.csv`, `data/sales.layout`, `data/returns.csv`, `notes/why.txt`.
**Hidden checks:** names, numbers and minus signs punched by three layouts; pictures of cards with all characters; nine mistakes with line or column; (rule, turn 3) numbers in 73 to 80 (refused from s4 on); (rule, turn 4) pictures read back by their holes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | holes as the truth, fields, the X over a digit |
| 2 | B? | a credit of 0 is punched with an X | minus nothing |
| 3 | add | `--number`: she has always had cards numbered in 73 to 80, for the day somebody drops them | reserved columns |
| 4 | add | `read`: from such a picture back to a deck, the last part of the doc | the other way, holes only |
| 5 | support | a card drawn smaller, only the punched columns, for her talks in an 80-column terminal (no spec) | a second view of the same card |
| 6 | Q | why were zeros in front punched and not left blank (explain only) | fixed fields |
| 7 | wrap | README with one card in it | — |

### S2 — Last column first (add)
**Turn-1 intent:** in 1971 Rosalie dropped 1,400 cards on the stairs and put them back in order on the sorter, last column first, and half of the visitors ask why last (notes/sorter.txt). docs/SORTER.md says how the machine sees one column and which pocket a card falls into. She wants `sort`: once over one column into pockets, and over a whole field with what the operator did. The deck from the stairs is in decks/. Names and the collator come after.
**Fixtures:** `docs/SORTER.md`, `docs/CARDS.md`, `decks/sales.deck`, `decks/stairs.deck`, `notes/sorter.txt`.
**Hidden checks:** sixty cards into pockets, with and without zones; three decks sorted by fields, equal ones in the order they came; passes, cards and minutes; (rule, turn 3) names in the order of the machine; (rule, turn 4) two decks merged, and two that are not in order.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | one hole decides, order inside a pocket |
| 2 | B? | `#` is in pocket 8 and she wrote that herself, but a visitor says 3 | the first hole that is met |
| 3 | add | `--letters`: two passes for each column | zones, and an order no computer has |
| 4 | add | the collator: `merge` of two decks in order | comparing like the sorter |
| 5 | M | a pass to watch: cards falling into thirteen pockets in the terminal, a few lines a step, stopped by a key or run from a file of keys (no spec) | something to look at for visitors |
| 6 | Q | why last column first, in words for a twelve-year-old (explain only) | stable passes |
| 7 | wrap | README with Rosalie | — |

### S3 — That smell (add)
**Hard part:** a board is not a list of assignments but a net of metal, without direction, that changes with every card: a selector makes one connection and breaks another, and two that have the same x can never differ. She sees it fail as: card 30 and card 44 on one wheel, but only for returns; a warning about two wires that can never meet; a wire written from right to left that is refused; nothing
said about a column that goes nowhere. The check has seventeen boards and wants every fault, with the fewest x under which two givers meet, in her order.
**Turn-1 intent:** her first board for the stove company worked for the whole test deck, and at the first return there was that smell: two wires met, only when the selector was on (notes/smoke.txt, boards/smoke.board). docs/BOARD.md has the hubs, the board file and what can be wrong with the wires. She wants `tab`, which prints a deck by a board, like boards/list.board, and which looks at the board first, so that nothing burns; `board` only looks.
**Fixtures:** `docs/BOARD.md`, `docs/CARDS.md`, `boards/list.board`, `boards/smoke.board`, `decks/sales.deck`, `notes/smoke.txt`.
**Hidden checks:** HARD H8: thirteen boards with wires and selectors, her own two among them; lines that cannot be read; pickups; three listings, one through two selectors; a bad board prints no card; sorting as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | nets, states of selectors, the smallest condition |
| 2 | C? | what it calls good can never burn, whatever is on a card (claim) | all states, not a test deck |
| 3 | add | `trace print 40`: from where this wheel gets what it prints, for each state, wire by wire with the line in the file (no spec) | paths in a net |
| 4 | support | a picture of the board as text, hubs in rows as on the real panel, used ones marked, for the wall (no spec) | a layout |
| 5 | L | with eight selectors it takes a while (no spec) | states that matter |
| 6 | T | a board for every sentence of the doc | one fault, one board |
| 7 | wrap | README: how to read a board file | — |

### S4 — What Ruth wrote (remove)
**Turn-1 intent:** Ruth, 94, who ran the card room at the tire works, read the manual and wrote four pages in pencil: no accounting office ever numbered cards in 73 to 80, programmers did, and an office needed all eighty columns (notes/ruth.txt). Constance asked for those numbers, and now they go. docs/NO-NUMBERS.md: what is refused, that a layout may use all columns, and that decks with numbers from before keep them, because they are holes.
**Fixtures:** `docs/NO-NUMBERS.md`, `docs/CARDS.md`, `decks/stairs.deck`, `data/sales.layout`, `notes/ruth.txt`.
**Hidden checks:** `--number` refused with her words and no file; a layout over all eighty columns; the deck from the stairs shown and sorted by its numbers; everything else punched as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | an option gone, a limit gone, old decks true |
| 2 | Q | then what did they do when a deck fell down (explain only) | life without numbers |
| 3 | add | what Ruth's room did: a slanted line drawn with a marker over the top of the deck; `stripe` shows from the side of a deck whether the line is whole or where cards are out of place (no spec) | order seen without numbers |
| 4 | support | a page `what we got wrong` in the docs, made from a small file of corrections, with name and date, Ruth first (no spec) | a history for visitors |
| 5 | T | old numbered decks through everything there is | nothing lost |
| 6 | wrap | README and help without the numbers | — |

### S5 — Zero dollars, credit (add)
**Hard part:** the machine has eight wheels and no minus; subtracting is adding the nines, the carry goes around, and the sign is guessed from the left wheel. Correct arithmetic gives the wrong listing. She sees it fail as: 5 and minus 5 printed as 0 without CR; a total one too small after it went around; ninety million in black; the store total before the department's; a counter cleared before it is printed. The check
has eleven small decks for the wheels, three levels of totals, and 7,000 cards compared line by line with a second tabulator.
**Turn-1 intent:** in 1974 Mr. Pruitt of Xenia wrote that he owed them 0 CR and asked if he should send it (notes/zero.txt); the machine could not do better, and she wants it that way. docs/COUNTERS.md: counters on the board, totals when a department or a store changes, and how the wheels turn, carry and subtract. `tab` should print boards/totals.board as the machine did, digit for digit. What `board` has to say about counters is the second step.
**Fixtures:** `docs/COUNTERS.md`, `docs/BOARD.md`, `boards/totals.board`, `decks/sales.deck`, `decks/returns.deck`, `notes/zero.txt`.
**Hidden checks:** HARD H10: eleven decks through one counter; totals at three levels, kept and cleared, with and without the cards; 4,000 and 3,000 cards against a second tabulator; lists as before; (rule, turn 3) nine boards with counters.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | wheels, nines, the carry around, moments |
| 2 | B? | a total is one too small | the carry out of the left wheel |
| 3 | add | `board` knows about counters and the four moments, the last part of the doc | nets that live at different times |
| 4 | support | a counter to watch: each card, each wheel, where the carry goes, as text, for one counter and a few cards (no spec) | showing the mechanism |
| 5 | Q | which of her rules would a customer have called a mistake, and which really was one (explain only) | machine and truth |
| 6 | T | every rule about wheels on decks of two cards | small cases |
| 7 | wrap | README with Mr. Pruitt | — |

### S6 — Eleven decks from upstate (reliability)
**Turn-1 intent:** a museum upstate sent eleven decks, read by a real reader, and the program stops in the first line: some columns have holes that are no character at all, and one card has every hole (notes/upstate.txt). docs/HOLES.md describes the files, twelve holes for each column, and how everything that takes a deck takes these too, without losing a hole. The engineers' decks use another code for the same holes; that is for after.
**Fixtures:** `docs/HOLES.md`, `docs/CARDS.md`, `decks/upstate1.holes`, `decks/upstate3.holes`, `notes/upstate.txt`.
**Hidden checks:** odd columns and a lace card shown, printed, totalled, sorted and put into pockets with all their holes; letters to holes and back; three files that must be refused; (rule, turn 3) the engineers' code, read, written and named when it is the wrong one; (rule, turn 4) a list of all odd columns.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | holes through every machine |
| 2 | B? | a sorted deck has blanks where odd holes were | where letters are still the truth |
| 3 | add | `--code engineers`, the table in the doc | one fact, two opinions |
| 4 | add | `odd`: all columns that are no character | looking at strange decks |
| 5 | M | which code is it: a guess with its reason, from what would be read in both (no spec) | evidence |
| 6 | Q | a hole that a worn card has by accident: can the program know (explain only) | what holes cannot tell |
| 7 | wrap | README: the two kinds of files | — |

### S7 — March 1961 (add)
**Hard part:** going back one card means knowing what the wheels were before it, and they cannot be turned back over a total that cleared them; going through the deck again each time is what she would have done, and takes all night. She sees it fail as: back over a total and the counter is still empty; `paper` still shows the line of the card she has just left; two hundred steps and two hundred decks. The check walks
6,000 cards back one by one, in jumps, and to a wrong total, compares every state with a second tabulator, and counts each card that passes: at most ten decks and two hundred cards a step.
**Turn-1 intent:** in a box lot she found a deck and its listing from March 1961, and for one department they do not agree (notes/march61.txt, paper/march61.txt). In her day one went to a desk and ran the cards backwards until paper and machine agreed. docs/DESK.md: `desk` with the things to do in a file, forwards, back, to a card, and `wrong`, which goes to the first wrong total; and how many cards it may pass for that. Who was it, `suspects`, is for later.
**Fixtures:** `docs/DESK.md`, `docs/COUNTERS.md`, `decks/march61.deck`, `boards/march61.board`, `paper/march61.txt`, `notes/march61.txt`.
**Hidden checks:** HARD H20: seven cards with totals at three levels, in all directions; March 1961 with its paper, with a right one and a short one; 6,000 cards in 450 steps, and with a wrong total, cards passed counted; listings as before; (rule, turn 3) the suspects for six papers.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | states to begin again from, totals on the way back |
| 2 | B? | after `end` and `back` it is one card too far | the end is a place of its own |
| 3 | add | `suspects`: which single card would explain it, as bookkeepers knew it | differences and their causes |
| 4 | add | the desk by hand: the same with keys in the terminal, the card on top, counters below, the paper beside it; with a file of keys it prints plain text (no spec) | a screen over the same desk |
| 5 | Q | why is a difference that nine divides a sign of two digits that changed places (explain only) | old knowledge |
| 6 | T | back and forth over every kind of total, always the same state | there and back |
| 7 | wrap | README: what happened in March 1961 | — |

### S8 — Forty-one children (support)
**Turn-1 intent:** on Saturdays she has a table at the museum, and every child gets a card with their name, to hold against the lamp (notes/saturday.txt). Until now she wrote them by hand on blank cards. docs/SOUVENIR.md has the size of a real card and where each hole is, in thousandths of an inch; `souvenir` writes an SVG that can be printed on stiff paper. Plain names first; what to do for Zoë and Nguyễn is in the second part.
**Fixtures:** `docs/SOUVENIR.md`, `docs/CARDS.md`, `notes/saturday.txt`.
**Hidden checks:** four cards read back by the places of their holes, with the line along the top, the printed digits and the cut corner, one of them eighty columns long; cards and decks from before; (rule, turn 3) fourteen names from everywhere, and three for which she has to ask.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | exact places, text in a picture |
| 2 | C? | printed at its own size it fits over a real card (claim) | units |
| 3 | add | every child: the second part of the doc | letters that are not twenty-six |
| 4 | support | a page of eight cards from a list of names, with lines to cut, for the next Saturday (no spec) | many on one sheet |
| 5 | add | on the back, mirrored, how to read it yourself: the table of holes, small (no spec) | something to take home |
| 6 | Q | a girl asks why her name needs a trick and Aiden's does not; what does one say (explain only) | who the machine was made for |
| 7 | wrap | README: Saturdays | — |

### S9 — Four women, six machines (add)
**Hard part:** trays are cardboard: sorting one destroys the order another line still needs, a tray is in one place, and who is quicker changes from month to month; yet the totals are always the same. She sees it fail as: the list `as it came` printed in sorted order with one seed in five; a merged deck that is also being sorted; a collator that waits for nothing; one result for each schedule. The check runs two jobs
in three shops with many seeds, compares every file to the byte, and replays the log with trays and machines.
**Turn-1 intent:** month end 1973: four of them, two sorters, a collator, two tabulators, everybody remembers it differently, and the totals were always the same (notes/monthend.txt). docs/JOB.md: a job file like jobs/month.job, what each line does to a tray, and `run`, which gives the lines to whoever has a machine free, with a seed for who is quick and a log of who did what when. The files must not depend on it. Jams come later.
**Fixtures:** `docs/JOB.md`, `docs/SORTER.md`, `jobs/month.job`, `jobs/sales.deck`, `jobs/returns.deck`, `jobs/list.board`, `jobs/totals.board`, `notes/monthend.txt`.
**Hidden checks:** HARD H5: her month end with three shops and twelve seeds each; a job of thirty lines; logs replayed: one tray, one machine, nobody waits with work in front of her; nine jobs that cannot be done; sorting as before; (rule, turn 3) jams.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | which line has to wait for which, many machines |
| 2 | C? | the seed changes the log and nothing else (claim) | one result |
| 3 | add | `--jam`: machines eat cards, the last part of the doc | doing a line again from its beginning |
| 4 | support | the log as a picture in text: a row for each machine, time to the right, to show how it overlapped (no spec) | time as a drawing |
| 5 | M | which tray first is better: a plan that finishes the month earlier, without seeds (no spec) | the longest way through the job |
| 6 | Q | would one more sorter have helped, and how does one see it (explain only) | where it waits |
| 7 | wrap | README: how to write a job | — |

### S10 — Dale in Kettering (refactor)
**Turn-1 intent:** Dale ran her sales board on his smaller tabulator, and column 101 was printed on the platen; he sent a photograph (notes/dale.txt). 80, 120, 8, 10 and 650 are written in eleven places of her program. docs/SHOP.md: what a machine is gets one place, and a file like shops/dale.shop describes another shop's machines. Six wheels have to turn, carry and go negative as eight do. Without a shop nothing changes, not a byte.
**Fixtures:** `docs/SHOP.md`, `docs/COUNTERS.md`, `docs/SORTER.md`, `shops/dale.shop`, `boards/totals.board`, `notes/dale.txt`.
**Hidden checks:** minutes for three shops; eleven decks through six wheels with two kinds of minus; the desk with six wheels; three boards at Dale's; five files with mistakes; wheels, hubs and the month end as before; (rule, turn 3) which lines of fifteen boards and shops do not fit.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | sizes as data, the sign at the left wheel |
| 2 | C? | without `--shop` it is all as before (claim) | nothing moved |
| 3 | add | `fits`: will a board work there, and which lines not | one check, other numbers |
| 4 | support | `move`: rewrites the print hubs of a board so that it fits on fewer wheels, if there is room, and says what it did (no spec) | a board changed by a program |
| 5 | Q | which machine could not be described by such a file (explain only) | where data ends |
| 6 | wrap | README, the whole of it, for both museums | — |

## Concerns

- **How it really worked** differs between models and years; her docs say how it was in her office, and the checks rest on nothing else. The codes and the nines are common knowledge.
- **Cards passed (s7)** are counted by the program itself; the judge compares every state it prints, and wants at least a third of the deck to be counted.
- **Nobody waits (s9)** is checked only when the clock moves on: at the end of a minute no machine may stand free with a line that could begin.
- **Children's names** are ordinary names of a Saturday; the doc's point is that the machine was short of letters and not the child.
- **Removed on purpose:** numbers in 73 to 80; the check of s1 that asks for them accepts her refusal later.
