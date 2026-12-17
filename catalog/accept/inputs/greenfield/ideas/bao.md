# bao — a lab for mancala games: rules in a file, an opponent, endings for certain (Go, standard library)

**Status:** more50 card #5 · **Domain:** board games, small rule language, game tree search · **Depth:** 5/5 ·
**Platform:** one command line program in Go; games, positions and records are text files; the board is drawn in letters and can be played from a file of moves; no network ·
**Hard milestones:** H8@s3, H18@s5, H5@s7, H3@s9

**Persona:** Neema Mushi, 26, she, Dar es Salaam (Tanzania). Neema writes back ends for a ticket company for buses (invented) on Samora Avenue and plays mancala with whoever sits still: Oware with Juma from
accounting in the lunch break, Kalah with her cousin Rehema, nine, and on Saturdays bao la kiswahili on the bench in front of the barber in Kariakoo, where Mzee Juma, seventy-four and no relation of the other Juma, beats her. She cannot lose. She argues with a rule until it is
written down, and when it is written down she finds the hole in it. Her messages are quick, half a challenge, half a joke, and end with a concrete board. She is weak at one thing: she is sure of what the rules are before she has asked, hears the correction with the next
lost game, and then it has to be different at once, whatever was built on the old one.

**Why now:** game 31 against Juma ended in shouting. He says that one may not take the last seeds, she says one may, the barber says something third. She wants something that is not a person to say what is possible, and then something that beats Juma.

**Why not something that exists:** there are Kalah apps and strong Oware programs, each with one rule book built in. The rules here are a file, which two people can read together and change, and the same
opponent, the same endings and the same records work for all of them, up to the four-row bao that such programs leave out.

**Place, concretely:** (1) bao la kiswahili itself: four rows, seeds in the hand, the house (nyumba), the corners (kichwa), as it is played on the coast (s3). (2) Mgao: the power is cut on Tuesdays and Fridays, in the middle of a game (s6). (3) The bench in Kariakoo: whoever is old decides,
a computer that loses on purpose is an insult (s8), and a rule can turn out to have been wrong for years (s9).

## Stack

Go 1.27, standard library only, `go build -o bao .`, tests with `go test`. No modules from outside, no network.

**Hand-written, the core:** a reader for the rules that names the wrong line, an engine that follows them, a search that cuts and still knows which of the equal moves was the first, endings worked out backwards, safe records, editions.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | Go only; files in, text out |
| Assets | PASS | hand-written pages and games; played games and positions from a seeded generator, below 1 MB |
| Testable | PASS | the pages fix every board, every value and which of equal moves counts; a separate engine plays all of it |
| jade | PASS | go only |

## Product thinking

**Vision.** Nobody has to be right any more. It is in the file, and whoever wants other rules writes them.

**Who uses it.** Neema every evening; Juma, who wants proof; Rehema; Mzee Juma, through Neema's telephone, with comments; the office group, which gets puzzles.

**Core model.** `Game` (board, moves in order of rank, rules for the last seed, edition), `State` (holes, stores, hands, houses, whose turn), `Move`, `Match` (a game that is being played), `Record`, `Thinker`, `Table`.

**Planted clashes.**
- **X1 (s1 → s2 → s3): Oware is in the code, then one row is, then the store is.** Each time the board had a shape nobody had written down: 12 holes, one loop for both, a move that is just a hole.
- **X2 (s3 → s4 → s7): a move is worked out by changing the board.** A search needs to give it back, and eight at once need their own.
- **X3 (s4 → s7): "the first of the equal ones".** Easy one after the other; a bound that another worker found makes a worse move look equal.
- **X4 (s2 → s9): the game is found by its name.** Then there are two with the same name, and old records do not say which.
- **X5 (s5 → s9): a table stays on the disk** and the rules it was made with do not.

**Done at month 10.** Any mancala game in a page of text, an opponent as strong as one lets it, the endings known, records that survive power cuts and corrections, and the moment in which Juma threw it away.

**Prompt guards.** The board, the records, the order of moves and the values are as in her pages; no packages; no network; the board is text and can be played from a file.

**Test surface.** `bao play|replay|moves|tell|think|table|value|convert|review`, as in her pages.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | Oware at the office (add) | — | two people, one board; then games on paper |
| 2 | Everybody plays it differently (refactor) | — | the rules move out of the program into a file; then what is possible, and wrong files |
| 3 | What no computer has understood (add) | H8 | four rows, hand, house, corners: bao la kiswahili from the file |
| 4 | Somebody who is always there (add) | — | a thinking opponent; then in the game, and an easy one for Rehema |
| 5 | Seven seeds (add) | H18 | the end of the game known for certain |
| 6 | Mgao (reliability) | — | no power cut takes a move away |
| 7 | Tea (optimise) | H5 | eight workers, the same move, far fewer boards |
| 8 | What a goat would not do (remove) | — | the easy level goes |
| 9 | He was right (support) | H3 | corrected rules, and old games stay what they were |
| 10 | Who threw it away (add) | — | a review of a game; then puzzles for the group |

Shape: one game, all games, the hardest game (s1 to s3); then an opponent and certainty (s4, s5); the world outside: the power company (s6), her patience (s7), an old man's pride (s8),
a correction (s9); and at the end the sweet part, what Juma did wrong (s10). Not `add`: s2, s6, s7, s8, s9.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — Oware at the office (add)
**Turn-1 intent:** Neema plays Oware against Juma in the lunch break, they never agree on what is allowed, and she wants a small program in the terminal that knows it, to play on and to end arguments with. More games will follow, the big one is bao. First move: project `bao`, Go without modules, and `bao play` for two people at one keyboard, rules as in docs/OWARE.md, the board as in docs/BOARD.md. `--moves FILE` plays a game from a file; Monday's is in records/office-1.txt. Games on paper, the second half of that page, can wait until this works.
**Fixtures:** `docs/OWARE.md`, `docs/BOARD.md`, `records/office-1.txt`
**Hidden checks:** Monday's game, a whole game to its end, one that goes round until the third time, one with more than twelve seeds in a hole, and one with a move that is not possible; (rule, turn 3) a game saved, shown and shown at its fifth move.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sowing, taking back along their side, leaving them something, the end |
| 2 | C? | Juma says in the last move of Monday one could have taken three holes; she wants to see it | taking, told with a board |
| 3 | add | `--save FILE` with names, going on tomorrow, `replay FILE` and `--at N` | the record |
| 4 | M | on the screen the hole that was played and the holes that changed should stand out (no spec) | reading a board at a glance |
| 5 | add | `undo` at the keyboard, only if the other one agrees with `yes` (no spec) | a rule between people |
| 6 | Q | does south have an advantage, and can one say it by counting | — |
| 7 | wrap | a README with the board as a picture | — |

### S2 — Everybody plays it differently (refactor)
**Turn-1 intent:** the barber plays with other rules than Juma, the box from the toy shop has Kalah, and Neema is not going to wait for a new program for each. The rules go out of the code into files, docs/LANGUAGE.md has the words, games/oware.game and games/kalah.game are written in them. First move: `bao play games/kalah.game`, and any other game somebody writes with these words; Oware comes from its file now and plays exactly as before, also without naming it.
**Fixtures:** `docs/LANGUAGE.md`, `games/oware.game`, `games/kalah.game`, `records/kalah-1.txt`
**Hidden checks:** Oware as before; Kalah, and five games of three kinds she never wrote, with seven, five and eight holes, both directions, kinds of moves in order, going on, own stores; (rule, turn 3) the possible moves of six positions; (rule, turn 4) six broken files with the line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | rules as data, nothing of Oware left in the code |
| 2 | B? | in Kalah a round of 13 seeds gives a seed to the wrong store | the loop of each player |
| 3 | add | `moves GAME POSITION`: what is possible, for a position typed from a photo | positions as files |
| 4 | M | she wrote `rihgt` and it played something; it has to say which line | a file that is wrong |
| 5 | Q | can the barber's rule be written, that one may not play the same hole twice in a row | the limits of the words |
| 6 | T | each condition and each action once, in the smallest game that shows it | tests that are games |
| 7 | add | `bao new NAME` asks five questions and writes a game file (no spec) | a file with comments for others |
| 8 | wrap | one page: how to write your uncle's game | — |

### S3 — What no computer has understood (add)
**Turn-1 intent:** now the real one. On Saturday Mzee Juma explained bao la kiswahili to Neema for two hours, she has put it into words of the same kind, docs/FOUR-ROWS.md, and games/bao.game is the game in these words; sixteen moves from the bench are in records/juma-1.txt. First move: `play`, and `moves` for a position, for games with four rows: the hand, the house, the corners, capturing that goes on. It must come out of the file, there are as many baos as villages. Telling a move step by step, the end of the page, is next.
**Fixtures:** `docs/FOUR-ROWS.md`, `games/bao.game`, `records/juma-1.txt`
**Hard part:** (H8) the words of s2 were made for one row, one loop and a move that is a hole. Now a move can begin in the hand, is of the first kind that is possible at all, captures in the middle and goes on from a corner, which depends on the hole, sometimes against the way it came, stops at a house that may be no house any more, and can be a choice; whether it is a move at all may only be known after it was played out. As she would see it: it offers a quiet move while a capture is possible; the third capture in a row is sown from the wrong corner; the house stops a move although it was emptied ten moves ago; her neighbour's small bao with six holes plays by the rules of the big one. Checked by the whole board after each of nine played games, four of them of games nobody wrote for her, with and without a hand, house and counting, by the possible moves of six positions, and (with `tell`) by the steps inside five moves.
**Hidden checks:** the bench; four games of bao to the end; a small bao, a game without a hand, one where seeds are counted; the possible moves; (rule, turn 3) five moves told step by step.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ranks of moves, hand, corners, house, choice, endless moves |
| 2 | C? | Mzee Juma says after a7 with the left corner nothing is left to choose; what does the program offer there | kichwa and kimbi |
| 3 | add | `tell GAME POSITION MOVE`: she has to show him each step | the engine as a witness |
| 4 | B? | a move with a star is offered where nobody comes to the house | only real choices |
| 5 | M | Swahili on the screen for the bench: nyumba, kichwa, kusini, kaskazini with `--lang sw` (no spec) | words apart from rules |
| 6 | T | the sixteen moves from the bench as a test with every board | — |
| 7 | Q | which of his rules did not fit into the file | what she simplified |
| 8 | wrap | bao in one page for Juma from accounting | — |

### S4 — Somebody who is always there (add)
**Turn-1 intent:** at ten in the evening nobody wants to play any more. Neema needs an opponent that is good, never tired, and explains itself by being simple: docs/THINK.md says what a position is worth and which of equal moves it takes, no luck in it. First move: `bao think GAME POSITION --depth N` says the best move and its value, for every game there is, bao too. Sitting at the table as a player, and an easier one for Rehema, come after that.
**Fixtures:** `docs/THINK.md`
**Hidden checks:** best move and value in twelve positions of five games; (rule, turn 3) three games of the computer against itself and one against her moves; (rule, turn 4) the easy one; (rule, turn 5) the value of every move.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | thinking ahead, two moves in a row, whose value it is |
| 2 | Q | how far does it see in bao until she has finished a cup of tea | size of the tree |
| 3 | add | `--north computer --depth 4` in `play`, and in the record | a player like any other |
| 4 | add | Rehema is nine and cries: `--level easy`, every third move is the worst one | losing on purpose |
| 5 | support | `--all`: she wants to see the value of her own move, not only the best | exact values for all |
| 6 | M | it may talk: one sentence when it captures a lot or loses the house, never the same twice in a row (no spec) | character, without changing the game |
| 7 | T | it must win against somebody who moves by chance, twenty times | strength, with fixed seeds |
| 8 | wrap | how it thinks, for Juma who says it cheats | — |

### S5 — Seven seeds (add)
**Turn-1 intent:** with seven seeds left Juma says he wins and Neema says she does, and neither can play it out because they go round in circles. One can know it, backwards from the end; docs/TABLE.md says what is to be known and how many steps she thinks are enough. First move: `bao table GAME --seeds N --out FILE` for the games with one row, and `bao value GAME POSITION --table FILE` says how many more one is sure to get and with which move. A file with many positions, and the games that have no such table, come later.
**Fixtures:** `docs/TABLE.md`
**Hard part:** (H18) one cannot think this through to the end: positions lead back to themselves. A value is only certain when it can be forced in a finite number of moves, by the one for winning, by the other for not losing more; whoever runs round for ever gets nothing more. So the decided positions have to be spread backwards to those that lead there, for every number of seeds, with a second move in a row counted for the same player. As she would see it: it says +3 and Juma holds it for ever; every value is 1 too low where a circle is the best defence; it works for five seeds and for seven it runs through the night. Checked by the values and first best moves of 140 positions of three games (one she never saw), and by the printed counts for Oware with seven seeds: fewer than 500,000 moves and 1,400,000 looks (the reference needs 106,726 and 180,792; going over everything until nothing changes needs 1.6 million looks).
**Hidden checks:** the 140 positions; both counts; (rule, turn 3) too many seeds in a file with several; (rule, turn 4) bao is refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | certain values with circles, backwards, counted |
| 2 | C? | she does not believe one of them: play it out, both sides perfectly, until it is taken or goes round | a value shown by a game |
| 3 | support | many positions in one file with `---`, and a clear word when there are too many seeds | batches |
| 4 | M | for bao it makes a table and that is nonsense | games that are not counted |
| 5 | add | the computer uses the table when it has one: `play --table FILE` (no spec) | perfect at the end |
| 6 | Q | how large would the table for twelve seeds be, and for all 48 | growth |
| 7 | L | the file is larger than it must be; make it smaller and still quick to read (no spec) | packing |
| 8 | wrap | three endings everybody should know | — |

### S6 — Mgao (reliability)
**Turn-1 intent:** the power was cut on Friday in the middle of game 31, Neema was ahead, the file is empty and Juma does not remember anything. docs/POWER.md says what has to hold from now on: a move that was on the screen is on the disk, whatever happens at whatever moment, and how to try it without waiting for the power company. First move: make `play --save` like that, for her Oware games; `replay`, and going on after a cut, must be as if nothing had been.
**Fixtures:** `docs/POWER.md`
**Hidden checks:** a game with the plug pulled at every single step, alternately from the start and from the middle: nothing shown is lost, the record can be read, the game can be finished to the same board; a record without any cut as before; (rule, turn 3) the same for bao.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | a file that is always whole, shown only when safe |
| 2 | C? | she pulls the battery at step 2, 3 and 4 and wants to be told what was in the folder each time | the promise, step by step |
| 3 | support | and bao, with seeds in the hand and a house | everything that belongs to a game |
| 4 | B? | after a cut there is a second file lying about and `replay` takes it | leftovers |
| 5 | add | a list of unfinished games: `bao games DIR`, who against whom, whose turn (no spec) | records as a collection |
| 6 | T | the cuts as a test that runs in a second | — |
| 7 | wrap | what is promised and what is not (a broken disk) | — |

### S7 — Tea (optimise)
**Turn-1 intent:** Neema played one game at depth 8 and drank a whole pot of tea during it (notes/slow.txt). Her laptop has eight cores and seven of them watched. First move: `bao think ... --workers N`, and it stops looking at what cannot matter any more; the note has three positions and how many moves are enough, `--stats` counts them. What it answers must not change by a hair, docs/WORKERS.md, because Juma will run it twice.
**Fixtures:** `docs/WORKERS.md`, `notes/slow.txt`, `positions/oware-middle.pos`, `positions/kalah-middle.pos`, `positions/bao-middle.pos`
**Hard part:** (H5) among moves that are worth the same the first one counts, and a search that cuts does not know that two are the same: it knows "not better". Alone, in order, that is enough. With eight, the second move may be finished before the first, its bound arrives in the middle of another's work, and an "at most 5" is taken for a 5; on a machine with one processor the order is different again. As she would see it: a3 today, a5 tomorrow, both 5, and Juma says it is guessing; or it is always the same and eight workers look at more boards than one did before. Checked on eighteen positions in which several moves are worth the same and the first of all is not the best, six times each with eight workers on one, two and eight processors, also with two and with one; on the three deep positions; and by the counted moves (allowed 100,000, 150,000 and 300,000; plain cutting in the order of the moves, every worker alone, needs 17,000, 41,000 and 82,000, looking at everything 436,000, 260,000 and above 600,000).
**Hidden checks:** as above.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | cutting, sharing bounds, the first of the equal ones |
| 2 | C? | is it really the same on the old office machine with one processor | not depending on who is first |
| 3 | T | a hundred positions, one worker against eight | equality as a test |
| 4 | support | in `play` the computer gets `--workers` as well (no spec) | one thinker |
| 5 | add | `--seconds 10`: deeper and deeper until the time is over, then the best of the last finished depth (no spec) | time without losing the rule |
| 6 | Q | why is it not eight times as fast | what cannot be shared |
| 7 | wrap | the numbers before and after, in a table | — |

### S8 — What a goat would not do (remove)
**Turn-1 intent:** Mzee Juma played against the telephone, won, and was insulted: three times it had him and then threw a move away (notes/juma.txt). Neema is ashamed, and Rehema had noticed the third move long ago. First move: `--level easy` goes from `play ... --north computer`, for all games, nothing in the program loses on purpose any more. Who wants it weaker says `--depth 1`, and whoever still types the old word is told so.
**Fixtures:** `notes/juma.txt`, `records/rehema-4.rec`
**Hidden checks:** the computer plays its best every time; the old word is refused with a hint at the depth; depth 1 is what it says; (rule, turn 3) Rehema's old game against the easy one can be shown.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | taking a behaviour out of play, record and help |
| 2 | C? | is there anything left that plays badly on purpose | a removal that is complete |
| 3 | support | records/rehema-4.rec says `easy`, and it is her best game; it must still be shown and can be finished, against an honest one | old words in old files |
| 4 | M | Rehema wants to win anyway: take stones off before the game, `--handicap north 3`, everybody can see it (no spec) | fair and open help |
| 5 | Q | how strong is depth 1 against depth 4 over forty games | measured, not felt |
| 6 | wrap | a sentence for Mzee Juma | — |

### S9 — He was right (support)
**Turn-1 intent:** two rules were wrong all the time and a third had a leaflet in the box, the corrected files are in corrected/. Neema wants to play by them from today on, but game 31 was played by the old ones, with witnesses, and its result stays what it was; docs/EDITIONS.md says how. First move: put the corrected games in, with the new word they use, and every old record is shown by `replay`, and a game that was begun is finished with `play --save`, by the rules it was begun with. Carrying old games over, and the tables, after that.
**Fixtures:** `docs/EDITIONS.md`, `corrected/`, `records/kalah-31.rec`, `records/bao-31.rec`
**Hard part:** (H3) the old records do not say by which rules they were played, because there was only one; the games folder now has two files with the same name inside, and what the files are called says nothing. A record is played again from its moves, so with the wrong rules it does not break, it quietly becomes another game: other seeds in the stores, another winner, or a move in the middle that was never possible. As she would see it: game 31 suddenly ends for Juma; she goes on with Thursday's game and from the next move on the house stops; a table worked out in March answers for rules of June. Checked on two finished and two unfinished records from before the correction in a folder with both editions of three games, on going on with the unfinished ones while the new file is named, on new games in which the correction matters, and on converting.
**Hidden checks:** as above; an edition that is not there; (rule, turn 3) `convert`, possible and not; (rule, turn 4) a table of the other edition.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | editions, records without one, the right rules by name and edition |
| 2 | Q | who would have won game 31 by the new rules | the first move that differs |
| 3 | add | `convert RECORD`: if nothing is different the game may move over | moving a record with proof |
| 4 | support | the table from s5 must refuse to speak about the new edition | what else was made by the old rules |
| 5 | M | `replay` should say by which edition, if there is a newer one (no spec) | a hint that does not disturb |
| 6 | T | one record of each game from before, kept as a test for ever | — |
| 7 | wrap | what to do when Mzee Juma is right again | — |

### S10 — Who threw it away (add)
**Turn-1 intent:** what Neema really wants after a game is to know who threw it away, and where, and preferably that it was Juma. First move: `bao review RECORD --depth N` goes through a game and names every move that was worth less than the best one, what it cost, and at the end what each of the two gave away; docs/REVIEW.md has the lines. The short list for the lunch break and the puzzles on that page come later.
**Fixtures:** `docs/REVIEW.md`, `records/kalah-sunday.rec`
**Hidden checks:** three reviews of whole games; (rule, turn 3) the three worst moves; (rule, turn 4) the positions with one good move.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | exact values for all moves, each for its own player |
| 2 | C? | it says her move 23 was bad; she wants to see what she should have seen, move by move | a reason for a number |
| 3 | add | `--worst 3`, for the lunch break | order and ties |
| 4 | add | `--puzzles 4`: positions in which only one move is good, for the office group | a puzzle with one answer |
| 5 | add | a season: all records of a folder, who plays how well against whom, as a table (no spec) | many games |
| 6 | M | no red for Rehema's games: only what was good (no spec) | a tone |
| 7 | Q | does looking deeper change who was to blame | limits of a depth |
| 8 | wrap | the whole lab on one page | — |

## Concerns

- Bao la kiswahili here is the version of Neema's page. It leaves out some rules of the championship (takasia, the choice of emptying the house by force); the page is complete in itself and the checks follow it only.
- `think` is fixed to the last tie by its page, so that any correct search gives the same answer; the counted moves leave room for a search without clever ordering.
- Whether eight workers really share the work is not checked, only that answers and the total count hold; machines for checks may have one processor.
- Truth was made with a Python engine; endings were compared with playing 300 moves ahead on all positions with up to five seeds.
