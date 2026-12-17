# botleague — a league for home-made game bots (Go, standard library, terminal)

**Status:** more50 #22 · **Domain:** games, running other people's programs · **Platform:** Go command line and terminal; bots are small Python programs; no
network, no windows · **Hard milestones:** H15@s3, H5@s5, H10@s7, H17@s9

**Persona:** Tariq Alsaadi, 22, he, fourth-year computer engineering in Irbid. He founded the bot club because he did not know anybody in first year, and
now he knows everybody: nineteen people on Tuesdays in lab 3, tea by Dana, pizza when something breaks. They write programs that play siga, the pebble game his
grandfather scratches into the ground. Tariq's own bot comes last and he does not mind. He promises things in the corridor ("sure, the first-years
get their own cup") and then has to make the league do them, so there is a new rule almost every week. He is good at people and quick with Go, and weak at
thinking about what a program does when the other side misbehaves: he trusts bots the way he trusts people. He writes long friendly messages full of
names, and answers a question with a story.

**Why this tool:** so far two people sit opposite each other and type their bots' moves into each other's terminals. A season takes a month, results live in a chat
group, and after every table somebody says it was counted wrong. He wants an evening where everybody brings a folder, the league plays, and the table can
explain itself.

**What exists:** Cutechess (GPL) and Ludii (free for research) run tournaments between engines, for chess and for a big catalogue of board games. Neither knows
siga as this club plays it, a new version between the legs, or a table that says in one line why Lina is above Omar; and here the interesting part, living with
beginners' programs, is the product.

## Stack

Go 1.27, standard library: `os/exec` with pipes and process groups, goroutines for the workers, `hash/crc32`, `encoding/csv`, `testing`. Hand-written: the two games,
the referee, the season, tie-breaks, the cup draw, ratings, the terminal stage. Bots are Python 3 files without packages. Nothing fetched.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | go only; python3 to run the bots |
| Assets | PASS | 26 small hand-written bots, seasons and results by a seeded script |
| Testable | PASS | every game depends only on the bots and the seed, so a whole season has one right result; a second referee replays the files |
| Reachable | PASS | `gen/refleague.py` passes every check; eight deliberate mistakes are caught (list under Concerns) |
| Size | PASS | 0.3 MB; a season of 56 games plays in a few seconds |

## Assets

See `assets/botleague/ASSETS.md`. The club folder: `docs/` (one page per topic, they arrive with their session), `bots/` (one folder per member), `seasons/`, then
`cups/`, `history/`, `notes/`, `stage/`.

## Product thinking

**Vision.** Everybody brings a folder, the league plays, nobody's mistake spoils anybody's evening, and every place in the table can be explained and played again.

**Core model.** `Game` (rules, turns, text), `Player` (a running program or a person), `Match` (turns, result, reason), `Season` (who, which rules, which versions from
when), `Table` (points and the tie-breaks of that season), `Cup`, `Rating`.

**Planted clashes.**
- **X1 (s1 → s3):** one line is read and answered, politely, and nobody thinks of a partner who never ends his line.
- **X2 (s1 → s5):** a bot runs in the folder it lives in. Fine for one game at a time, until one bot keeps notes there.
- **X3 (s1 → s6):** the league knows squares and stones; four in a row has neither.
- **X4 (s2 → s8):** a bot is its name, and from summer on one name is two programs.
- **X5 (s2 → s9):** the tie-break on stones, which he asked for, teaches people to eat the weakest bot; it goes, and the old cups still rest on it.

**Done at month 10.** Two games, seasons and cups with any number of workers and the same result, bots that cannot hurt anybody, ratings over years, versions and
withdrawals, tables that explain themselves, and a final the whole hall can follow.

**Prompt guards.** Go standard library only, no internet. No page, no window. Bots are started as they are, python3 is there.

**Test surface.** `botleague play A B --seed N --out F [--game G]`; `board F [--at N]`; `run SEASON [--workers N --shuffle S --stats]`; `table SEASON`; `why SEASON A B`;
`cup CUP`; `ratings CSV...`; `replace SEASON BOT DIR --from-leg 2`; `withdraw SEASON BOT`; `stage F [--keys F --dump F]`. `BOTLEAGUE_STOP_AFTER=k` (exit 75).

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **Two programs and a referee** (add) | — | Tariq runs the bot club at his university in Irbid: nineteen people write little programs that play siga, the old pebble game, and until now two of them type each other's moves by hand. He wants a league in Go, standard library only, called `botleague`. First thing, one game between two bots, with the league as the board and referee: `botleague play bots/mansaf bots/kunafa --seed 7 --out game.txt`. The rules are in docs/SIGA.md, how a bot talks in docs/PROTOCOL.md, the game file in the first half of docs/RECORD.md. | replay of a file; a person as a player; looking back at a game | `docs/SIGA.md`, `docs/PROTOCOL.md`, `docs/RECORD.md`, `bots/mansaf`, `bots/kunafa`, `bots/shay`, `bots/zaatar`, `bots/falafel`, `bots/mlukhia` |
| 2 | **Everybody against everybody** (add) | — | one game works, so on Tuesday six people were in the room at once and all wanted to be next. A spring season it is, everybody twice against everybody, once going first and once second. `botleague run seasons/spring-2026` should play all of it, one game after the other, and leave the game files and results.csv as the first half of docs/SEASON.md says, down to the part about the table. With the seeds from there, so that Omar can play any game again at home and get the same one. | head to head inside a group; the table explains itself; cross table; another reader | `docs/SEASON.md`, `docs/WHY.md`, `seasons/spring-2026` |
| 3 | **The friday that never ended** (reliability) | H15 | friday was meant to be fun: notes/friday.txt. Laith's bot thinks forever, Nour's dies in the middle, and each time the whole season was gone, with eleven python processes still running after the pizza. Beginners' bots will always do that, and it must never hurt the others. docs/FAULTS.md says what counts as a fault and what happens then: that bot loses that game, with the reason, and the league goes on and leaves nothing running. He wants to run seasons/friday-test again and get to the table, with everybody's worst bots thrown in. | a report for the author; a test bench for bots; limits as a rule | `docs/FAULTS.md`, `notes/friday.txt`, `seasons/friday-test`, `bots/harisa`, `bots/shawarma` |
| 4 | **Open day** (add) | — | the dean wants something on open day that visitors understand, and "everybody twice against everybody" is not it. So: a cup. The places in the spring table are the numbers in the draw, and Aya from first year comes in as a guest behind them. `botleague cup cups/open-day-2026` should play it through to the winner and print it round by round, with the draw, the byes and the rule for a level pairing as in docs/CUP.md. He promised that numbers 1 and 2 cannot meet before the final. | drawing a bracket; cup in pieces; predictions with a record | `docs/CUP.md`, `cups/open-day-2026`, `bots/ful` |
| 5 | **Eight at a time** (optimise) | H5 | the summer season has eight bots, two of them slow thinkers, and 56 games one after the other is longer than a coffee break. The lab machine has eight cores. So `botleague run` gets `--workers` and, so that he can try what he does not trust, `--shuffle`, as in the first part of docs/WORKERS.md, the part about many games at once. He will run it on his laptop and Saif in the lab, and if results.csv, one game file or the table differs by a comma, nineteen people will hear about it. Saif's nabulsi writes things down while it plays, by the way. | resume, whole game files; live overview; fair clocks under load | `docs/WORKERS.md`, `seasons/summer-2026`, `bots/nabulsi` |
| 6 | **Four in a row for the first-years** (refactor) | — | Tariq told the first-years that they could have their own league, with a game everybody knows: arbaa, four in a row. Now he looks at the code and siga is everywhere, in the referee, the results, the files. Before anyone asks for a third game he wants that taken apart: what belongs to a game on one side, the league on the other. The proof is docs/ARBAA.md: `botleague run seasons/first-years` with its `game arbaa` plays, with the same files, faults and table, and the siga seasons come out exactly as before. | drawing per game; games from a description; capability check | `docs/ARBAA.md`, `seasons/first-years`, `bots/hummus`, `bots/batata`, `bots/labneh`, `bots/sambusa` |
| 7 | **Who was the best of them all** (add) | H10 | Aya asked who the best bot of all time is and the room got loud. Every table only knows its own season. He wants one number per bot that goes on from season to season, like the chess players have, and found the results of three open seasons in an old laptop (history/). They were noted down in whatever order people finished. docs/RATING.md has the formula and one thing that matters to him: inside a round, the order the results came in must not change anything. `botleague ratings history/autumn-2024.csv history/spring-2025.csv ...` prints the list. | history of a rating; strict reading; honest uncertainty | `docs/RATING.md`, `history/autumn-2024.csv`, `history/spring-2025.csv`, `history/autumn-2025-open.csv` |
| 8 | **Rawan has a new version** (support) | — | it is July, the season is half played, and Rawan has a zaatar that finally takes stones, and of course she wants to play with that one. It happens every year and every year there is a fight, so the rule they voted on is now in docs/REPLACE.md: only between the legs, leg 1 stays as it was. `botleague replace SEASON zaatar ../../bots/zaatar-2 --from-leg 2` should note it in the season file and throw away exactly the games that no longer count; `botleague run` then plays those that are missing, and only those. Nobody else's games may change, and the table still knows one zaatar. | comparing two versions; leaving a season; effect of a decision | `docs/REPLACE.md`, `bots/zaatar-2` |
| 9 | **The vote** (remove) | H17 | general assembly, notes/vote-2026-12.txt, sixteen to one: the tie-break on stones goes. Since it decided a cup people write bots that eat the weakest one and then stop thinking. docs/TIEBREAK-2027.md has what comes instead, `beaten`, for seasons/winter-2027, and a new season that still says `stones` is refused. But the engraved cups stay where they are, that was unanimous: the table of the old autumn season, and `botleague why` for its first two, must still say what they said, stones and all. | what-if over the past; when a season begins; chronicle | `docs/TIEBREAK-2027.md`, `notes/vote-2026-12.txt`, `seasons/autumn-2025`, `seasons/winter-2027` |
| 10 | **The final on the wall** (add) | — | there is a big screen in the hall this year, and the hall wants to see the winter final, turn by turn, while Hamza comments. The terminal at full size is enough. `botleague stage stage/final.txt` as in docs/STAGE.md: who plays, the board, the turn in words, and the arrow keys to go forward, back and to the next turn that took something. He will not have time to try it there, so he wants to rehearse: keys from a file, and every screen written into another, with `--keys` and `--dump` as the page says. | commentary; stage per game; a running game on the stage; readable for everyone | `docs/STAGE.md`, `stage/final.txt`, `stage/keys.txt` |

Shape: one game, then a season with a table that argues back, a friday that never ended brings the first hard beat, open day a cup, impatience the workers, the
first-years another game, curiosity about the past the ratings, the usual summer mess new versions, a general assembly throws out a tie-break, and the last
session puts the final on the wall.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Two programs and a referee (add)
**Turn-1 intent:** Tariq runs the bot club at his university in Irbid: nineteen people write little programs that play siga, the old pebble game, and until now two of them type each other's moves by hand. He wants a league in Go, standard library only, called `botleague`. First thing, one game between two bots, with the league as the board and referee: `botleague play bots/mansaf bots/kunafa --seed 7 --out game.txt`. The rules are in docs/SIGA.md, how a bot talks in docs/PROTOCOL.md, the game file in the first half of docs/RECORD.md.
**Fixtures:** `docs/SIGA.md`, `docs/PROTOCOL.md`, `docs/RECORD.md`, `bots/mansaf`, `bots/kunafa`, `bots/shay`, `bots/zaatar`, `bots/falafel`, `bots/mlukhia`
**Hidden checks:** three games between given bots equal the truth file for file; a fourth is replayed by an independent referee; (turn 3) the board after turn 14 and at the end; (turn 4) a person typing one side gets the same game, and a typing mistake does not change it.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rules, two child processes, game file |
| 2 | B? | Lina says her stone in the middle was taken, and that is not allowed | c3 is safe |
| 3 | add | nobody can read a list of squares: `botleague board GAME --at 14` draws the position as in docs/RECORD.md | replay of a file |
| 4 | add | his grandfather wants to play against mansaf: `human` in place of a bot folder, he sees the board, types `put` and `move` like a bot, and a line that is not a legal turn is asked for again instead of losing | a person as a player |
| 5 | add | after a game people argue where it was lost: walk through a game file and show the three turns that changed the number of stones the most over the next ten turns, each with the board before it and another move that was possible there (no spec) | looking back at a game |
| 6 | Q | what happens if a bot simply does not answer (explain only, nobody does that) | honesty about what is missing |
| 7 | T | tests for taking: two at once, three at once, stepping between two stones, the middle | rules tests |
| 8 | wrap | README: your first bot | — |

### S2 — Everybody against everybody (add)
**Turn-1 intent:** one game works, so on Tuesday six people were in the room at once and all wanted to be next. A spring season it is, everybody twice against everybody, once going first and once second. `botleague run seasons/spring-2026` should play all of it, one game after the other, and leave the game files and results.csv as the first half of docs/SEASON.md says, down to the part about the table. With the seeds from there, so that Omar can play any game again at home and get the same one.
**Fixtures:** `docs/SEASON.md`, `docs/WHY.md`, `seasons/spring-2026`
**Hidden checks:** another season with five bots gives the true results.csv and the same game files; an independent referee replays all of them; (turn 3) the table of a season with three bots on the same points and of ten bots with many ties; (turn 5) `why` in all four kinds of answer.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | fixtures, seeds, results file |
| 2 | B? | he played kunafa against mansaf of leg 2 again and it went differently | seed from leg, first, second |
| 3 | add | now who is first: `botleague table` with points and the tie-breaks of the club, second half of docs/SEASON.md | head to head inside a group |
| 4 | C? | Rawan says zaatar cannot be behind falafel, it has more stones | order of tie-breaks |
| 5 | add | he is tired of explaining it: `botleague why SEASON A B` gives the one sentence, as docs/WHY.md shows | the table explains itself |
| 6 | add | for the wall in lab 3: a grid with every bot against every bot, won, drawn or lost in both legs, the sums at the side, and below it for each bot the one it fears most (no spec) | cross table |
| 7 | M | Omar's mother reads the results too: the same table with whole words and no places for bots that have not played all games yet (no spec) | another reader |
| 8 | wrap | README: a season | — |

### S3 — The friday that never ended (reliability)
**Hard part:** reading a line from a program looks harmless until the program never ends its line, sends a gigabyte without a newline, fills the pipe nobody reads, or
dies with half a word on its lips. And stopping it stops one process, while what it started lives on and keeps the pipe open. Tariq sees it fail as: the
season stands still and the fan is loud; a bot loses because it died right after a good answer; forty python3 are still there after the pizza. The check
runs three seasons with eleven bots that do all of this, compares every result, reason and stone count, and looks for leftover processes.
**Turn-1 intent:** friday was meant to be fun: notes/friday.txt. Laith's bot thinks forever, Nour's dies in the middle, and each time the whole season was gone, with eleven python processes still running after the pizza. Beginners' bots will always do that, and it must never hurt the others. docs/FAULTS.md says what counts as a fault and what happens then: that bot loses that game, with the reason, and the league goes on and leaves nothing running. He wants to run seasons/friday-test again and get to the table, with everybody's worst bots thrown in.
**Fixtures:** `docs/FAULTS.md`, `notes/friday.txt`, `seasons/friday-test`, `bots/harisa`, `bots/shawarma`
**Hidden checks:** HARD H15: seasons with bots that sleep, never say ready, flood without a newline, write megabytes to stderr, quit, die in mid-line, cannot be started, cheat, think aloud too much, ignore `end` or start processes that stay: results, reasons and stones equal the truth; the friday season with its table; after a season no process of theirs is left.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | deadlines, limits, process groups |
| 2 | B? | one bot lost by `died`, and its last answer was there and legal | what was sent still counts |
| 3 | add | people come to him with "your league killed my bot": keep what each bot wrote to stderr, the last part of it, and when a bot lost by a fault show the last lines that went back and forth, with times, and its own words (no spec) | a report for the author |
| 4 | add | before they bring a bot they should try it at home: `botleague try bots/ful` plays it against a partner that goes first, goes second, passes, takes three at once and ends early, and says in plain words what it did wrong, and how long its slowest answer took (no spec) | a test bench for bots |
| 5 | Q | can a bot still delete his files (explain only) | what is not protected |
| 6 | L | a season with harisa takes a minute because everybody waits for it: a bot that was silent three times gets a shorter limit for the rest of that season, if the season file says so (no spec) | limits as a rule |
| 7 | wrap | README: when a bot misbehaves | — |

### S4 — Open day (add)
**Turn-1 intent:** the dean wants something on open day that visitors understand, and "everybody twice against everybody" is not it. So: a cup. The places in the spring table are the numbers in the draw, and Aya from first year comes in as a guest behind them. `botleague cup cups/open-day-2026` should play it through to the winner and print it round by round, with the draw, the byes and the rule for a level pairing as in docs/CUP.md. He promised that numbers 1 and 2 cannot meet before the final.
**Fixtures:** `docs/CUP.md`, `cups/open-day-2026`, `bots/ful`
**Hidden checks:** the open-day cup and a cup of nine with seven byes and a pairing that needs extra games come out round by round as the truth says.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | draw, byes, extra games |
| 2 | B? | a bot that came through with a bye in round 1 is missing in round 2 | byes |
| 3 | add | for the wall: the whole cup as a tree from left to right with lines, empty places before it starts, filled in round by round, and it has to fit on an 80-column terminal for sixteen bots too (no spec) | drawing a bracket |
| 4 | M | it was over in four seconds and nobody had sat down yet: play only up to a round, show it, and go on later with the same cup without playing anything twice (no spec) | cup in pieces |
| 5 | add | visitors want to bet with sweets: before a round, a tip for every pairing from all games played so far between the two and against the same others, and afterwards how good the tips were (no spec) | predictions with a record |
| 6 | Q | what if two numbers are level in the table (explain only) | the table decides |
| 7 | wrap | README: a cup | — |

### S5 — Eight at a time (optimise)
**Hard part:** the results have to be the same whoever finishes first, and that is the easy half. A bot also has a folder, and one of them keeps a notebook there:
played one after the other it learns, played eight at a time it learns something else every evening. Tariq sees it fail as: results.csv in another order; nabulsi second
on his laptop and fourth in the lab; a memory.txt in the folder Saif handed in. The check plays 56 games with one, three and eight workers, started in different
orders, and compares the results, every game file and the table, byte for byte, then compares the bots' folders with the originals.
**Turn-1 intent:** the summer season has eight bots, two of them slow thinkers, and 56 games one after the other is longer than a coffee break. The lab machine has eight cores. So `botleague run` gets `--workers` and, so that he can try what he does not trust, `--shuffle`, as in the first part of docs/WORKERS.md, the part about many games at once. He will run it on his laptop and Saif in the lab, and if results.csv, one game file or the table differs by a comma, nineteen people will hear about it. Saif's nabulsi writes things down while it plays, by the way.
**Fixtures:** `docs/WORKERS.md`, `seasons/summer-2026`, `bots/nabulsi`
**Hidden checks:** HARD H5: a season of 56 games with 8 workers shuffled, 1 worker shuffled, 3 workers and the plain run all give the true results.csv, game files and table; the bots' folders are unchanged afterwards; --stats shows that several games really ran at once; (turn 3) stopped after the fifth, first and 17th game of three runs and finished, the same files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | fixed order, bots from a fresh copy |
| 2 | C? | nabulsi was better before, says Saif | no notes between games |
| 3 | add | ctrl-c after 40 games and it started at the first one again: go on with what is missing, as the end of docs/WORKERS.md says, with BOTLEAGUE_STOP_AFTER to try it | resume, whole game files |
| 4 | B? | after the ctrl-c one game file is there with only half the turns, and it was taken as played | file written in one go |
| 5 | add | eight games at once and the screen says nothing: one line per running game that changes in place, who plays, which turn, stones, who is thinking too long, plus a plain mode for when it goes into a file (no spec) | live overview |
| 6 | L | slow bots lose on time when all eight cores are busy, which is not fair: find out how many games this machine can play at once without anybody's answers getting slower, and suggest a number (no spec) | fair clocks under load |
| 7 | Q | what would be needed for nabulsi to be allowed to learn (explain only) | order as a rule |
| 8 | wrap | README: workers | — |

### S6 — Four in a row for the first-years (refactor)
**Turn-1 intent:** Tariq told the first-years that they could have their own league, with a game everybody knows: arbaa, four in a row. Now he looks at the code and siga is everywhere, in the referee, the results, the files. Before anyone asks for a third game he wants that taken apart: what belongs to a game on one side, the league on the other. The proof is docs/ARBAA.md: `botleague run seasons/first-years` with its `game arbaa` plays, with the same files, faults and table, and the siga seasons come out exactly as before.
**Fixtures:** `docs/ARBAA.md`, `seasons/first-years`, `bots/hummus`, `bots/batata`, `bots/labneh`, `bots/sambusa`
**Hidden checks:** two seasons of arbaa give the true results, game files and table; an independent referee replays them; a siga season with two workers is what it was; (turn 3) the board of an arbaa game; (turn 5) a bot that plays only siga is named and the season does not start.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | a game behind one interface |
| 2 | B? | sambusa had four in a diagonal and the game went on | all four directions |
| 3 | add | `botleague board` for arbaa, as in docs/ARBAA.md | drawing per game |
| 4 | add | the first-years have no bots yet, only ideas: a game described in a text file instead of Go, for games where you put things in a grid and need so many in a row (size, how many, falling or not), so that tic-tac-toe and five in a row are a file each, with a random player to try them (no spec) | games from a description |
| 5 | support | somebody put shay into the first-years' season: refuse before anything is played, and say who cannot play arbaa | capability check |
| 6 | Q | what would a game with dice need (explain only) | seeds in the league |
| 7 | wrap | README: how to add a game | — |

### S7 — Who was the best of them all (add)
**Hard part:** a rating changes with every game, so whoever is worked out first changes the numbers for the next. The club's results come in as the laptops finish, so the
order inside a round is chance. Tariq sees it fail as: he and Dana feed in the same three seasons and get 1612.3 and 1609.8; a bot that had 9 games is treated as new for
two games of one round or for none; thousandths drift apart over 31 rounds. The check works out three seasons of 22 bots, once in the order of the list and once
shuffled over the whole file, and compares all ratings to the thousandth.
**Turn-1 intent:** Aya asked who the best bot of all time is and the room got loud. Every table only knows its own season. He wants one number per bot that goes on from season to season, like the chess players have, and found the results of three open seasons in an old laptop (history/). They were noted down in whatever order people finished. docs/RATING.md has the formula and one thing that matters to him: inside a round, the order the results came in must not change anything. `botleague ratings history/autumn-2024.csv history/spring-2025.csv ...` prints the list.
**Fixtures:** `docs/RATING.md`, `history/autumn-2024.csv`, `history/spring-2025.csv`, `history/autumn-2025-open.csv`
**Hidden checks:** HARD H10: one season and three seasons, each in two orders, give the same true ratings with three digits; a season alone with bots sitting out rounds; (turn 4) a line that is not a result is refused with file and line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a round at once, whole thousandths |
| 2 | B? | Dana sorted the file by name first and labneh has 0.4 more | order inside a round, rounds sorted |
| 3 | add | a number is not a story: for one bot its way through all rounds as a line drawn in the terminal, with best and worst moment, the win that brought most and the loss that hurt most, against whom (no spec) | history of a rating |
| 4 | support | in one file somebody typed `2-0`: say which file and line, and do not print half a list | strict reading |
| 5 | add | is kunafa really better than hummus, or is that luck: say for two bots how sure it is, by playing the three seasons again many times with a seed and the ratings as the truth, and looking how often the order turns round (no spec) | honest uncertainty |
| 6 | Q | why new bots jump more (explain only) | K |
| 7 | T | a test that shuffles the results inside rounds a hundred times | property test |
| 8 | wrap | README: ratings | — |

### S8 — Rawan has a new version (support)
**Turn-1 intent:** it is July, the season is half played, and Rawan has a zaatar that finally takes stones, and of course she wants to play with that one. It happens every year and every year there is a fight, so the rule they voted on is now in docs/REPLACE.md: only between the legs, leg 1 stays as it was. `botleague replace SEASON zaatar ../../bots/zaatar-2 --from-leg 2` should note it in the season file and throw away exactly the games that no longer count; `botleague run` then plays those that are missing, and only those. Nobody else's games may change, and the table still knows one zaatar.
**Fixtures:** `docs/REPLACE.md`, `bots/zaatar-2`
**Hidden checks:** after a replace exactly the right game files are left; after `run` results, files and table equal the truth, with one zaatar in the table; the season file has the line; another bot's folder and leg 1 are refused; (turn 5) a bot that withdraws leaves a table as if it had never entered.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | versions inside a season |
| 2 | B? | `why` still says zaatar lost to shay, and that was the old one | results after a replace |
| 3 | add | was it worth it: old and new version against every bot of the season, with the same seeds for both, and for each opponent how many points more or less, with a mark where it is clearly more than luck (no spec) | comparing two versions |
| 4 | C? | Omar suspects that leg 1 was played again in secret | leg 1 untouched, shown |
| 5 | support | Lina is doing an internship in Amman and takes mansaf with her: `botleague withdraw SEASON BOT`, the table is as if it had never entered, its game files stay for the memories, and nothing new is played for it | leaving a season |
| 6 | add | who won through all this: the table before and after a replace or withdrawal side by side, with who went up or down and through which games (no spec) | effect of a decision |
| 7 | wrap | README: new versions and goodbyes | — |

### S9 — The vote (remove)
**Hard part:** the rule has to go and to stay. No new season may use stones to break ties, and the cup on Lina's shelf was won by exactly two of them. Tariq sees it
fail as: the autumn table puts zaatar first, seven months after the engraving; `why` says "beaten" about a season that never knew the word; somebody copies an old season file
and the old rule is back. The check asks for the table and the one-line reason of the played autumn season, tries new seasons with the old word, and compares
tables with the new rule.
**Turn-1 intent:** general assembly, notes/vote-2026-12.txt, sixteen to one: the tie-break on stones goes. Since it decided a cup people write bots that eat the weakest one and then stop thinking. docs/TIEBREAK-2027.md has what comes instead, `beaten`, for seasons/winter-2027, and a new season that still says `stones` is refused. But the engraved cups stay where they are, that was unanimous: the table of the old autumn season, and `botleague why` for its first two, must still say what they said, stones and all.
**Fixtures:** `docs/TIEBREAK-2027.md`, `notes/vote-2026-12.txt`, `seasons/autumn-2025`, `seasons/winter-2027`
**Hidden checks:** HARD H17: the table of autumn 2025 and the reason for its first two places unchanged; another old season still explained down to the name; a new season with `stones` refused with a hint to `beaten`, one with both words refused; winter season and a crowd of ten with the new column; `why` with beaten; (turn 4) a season that had begun can be finished.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a rule leaves, its past stays |
| 2 | B? | the autumn table now has a column `beaten` | a season's own rules |
| 3 | add | before they vote again: what would this rule have changed? All played seasons with another list of tie-breaks, only the places that move, and who would hold a cup instead; nothing is written (no spec) | what-if over the past |
| 4 | support | a small season Omar had started the week before had five games played when they voted, with stones in the file: it is finished as it began | when a season begins |
| 5 | Q | why not simply change the word in the old files (explain only) | history |
| 6 | add | people forget which rule was valid when: a page per season from its own files, who won, what decided between the first three in one sentence each, versions and withdrawals, as plain text for the notice board (no spec) | chronicle |
| 7 | wrap | changelog: what went and why | — |

### S10 — The final on the wall (add)
**Turn-1 intent:** there is a big screen in the hall this year, and the hall wants to see the winter final, turn by turn, while Hamza comments. The terminal at full size is enough. `botleague stage stage/final.txt` as in docs/STAGE.md: who plays, the board, the turn in words, and the arrow keys to go forward, back and to the next turn that took something. He will not have time to try it there, so he wants to rehearse: keys from a file, and every screen written into another, with `--keys` and `--dump` as the page says.
**Fixtures:** `docs/STAGE.md`, `stage/final.txt`, `stage/keys.txt`
**Hidden checks:** a list of keys with going past both ends, unknown keys and jumping to taken stones gives the true screens; a pass in words; the sample game from start to end; (turn 4) an arbaa game.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | screens from a replay |
| 2 | B? | going back over a turn that took three stones brings only one of them back | position from the file |
| 3 | add | Hamza is nervous and needs help: a line under the board that says what is going on, who threatens to take what with the next move, when the lead changed, longest time without a stone taken, never the same sentence twice in a row (no spec) | commentary |
| 4 | support | the first-years' final is before it and they play arbaa | stage per game |
| 5 | add | and now live: the final is played while the hall watches, one turn every two seconds however fast the bots are, pause with the space bar, look back and catch up again (no spec) | a running game on the stage |
| 6 | M | from the last row O and X look the same: the stone that just moved and the ones just taken must stand out, without colours for Omar who cannot tell red from green (no spec) | readable for everyone |
| 7 | wrap | README for the next organiser, he graduates in June | — |

## Concerns

- All bots take their luck from the seed and none of them looks at a clock, so a season has exactly one right result. The sleeping bot sleeps ten minutes against a limit of
  5 s (4 s on the friday); all others answer in milliseconds and have 4 to 10 s for it, and 5 to 10 s for the start of python3, so a busy machine turns no healthy bot silent.
- `gen/refleague.py` passes every spec. Mistakes tried and caught: a stone on the middle square taken, bots run in their own folder, results in the order of finishing,
  processes left behind, ratings worked out game by game, the cup drawn again after each round, head to head ignored, a withdrawn bot that still counts.
- The bots are Python because the checks must be able to run them anywhere; the league only starts what `bot.txt` says.
- Luck, tips and commentary (s4, s7, s10) are free and have no spec.
