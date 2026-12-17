# speakboard — a talking board for a girl with one switch: a light that goes over rows and cells, boards that put her own sentences two hits away, words that are there before she spells them, a line that survives the power cut, her cousin's voice, and no transcript of what she says (Go, standard library, terminal)

**Status:** more50 card #35 (written 2026-12-16) · **Domain:** single-switch communication, layout optimisation, word prediction · **Depth:** 5/5 ·
**Platform:** Go 1.27, terminal; text, WAV and plain-text charts out · **Hard milestones:** H12@s3, H21@s5, H4@s7, H17@s9

**Persona:** Andre Thibodeaux, 39, he, Lafayette, Louisiana. Andre writes backends for a company that tracks pipes and valves (invented) and has a nine-year-old daughter, Josie, who cannot speak or use her hands much and has one very reliable hit with the side of her head. She is the funniest person
in the house and has been told to wait all her life. He builds in the evening, she tests at the kitchen table, and her verdict is a look. He writes fast, warm, a little breathless, with a number he counted himself. His weak spot: he thinks like a service: retry it, log it, ship it.
That a hit at exactly 900 ms belongs to the next row, and that a log of everything is a diary somebody else keeps, he learns from Josie.

**Why this, why now:** "can i have a popsicle" took 46 hits and almost four minutes, and by then her brother had eaten it. The tablet that would do it better costs $7,400 and wants her to use her eyes.

**What exists:** open boards such as Cboard and OptiKey are made for touch, a mouse or the eyes, with scanning as one more setting, and commercial tablets cost thousands. This one begins with one switch:
the time of the light is exact, the layout comes out of what this girl really says, and every hit is counted.

**Place, concretely:** (1) Three places with three boards: the kitchen, school, and Maw Maw's house, where "all done" was missing and she got more gumbo. (2) Storms in August take the power away, the laptop goes onto the truck battery. (3) Boudin, beignets, the bayou and a dog called Boudreaux are on the board because she talks about them.
(4) Ms. Guidry, the speech therapist at school, who wants one page a week, and cousin Kayla, who lends her voice. Everybody is invented.

## Stack

**Language / toolchain:** Go 1.27, `go build`, `go test ./...`. Standard library only.

**Kept hand-written (the measurable core):** the scan with its clock; the search for good boards; the model of her words; writing that survives being cut at any byte; reading, trimming and joining WAV samples; boxes on paper.

**Size:** a few thousand sentences; boards of at most 8 × 8 cells.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Go standard library, no modules |
| Run offline | PASS | terminal, text and WAV files |
| Assets obtainable | PASS | invented talk from a seeded grammar; the voice is tones |
| Testable objectively | PASS | time is data: hits come from a file; work is counted in hits, lights and letters; plugs are numbered writes |
| Size | PASS | under 2 MB |
| Plain machine | PASS | no sound device, no switch needed: `show` prints the screen as text |

## Assets

**Where he keeps it:** one folder: `docs/` (how he wants it), `boards/`, `talk/`, `voice/`, `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/BOARD.md`, `boards/kitchen.board`, `boards/breakfast.hits`, `notes/tablet.txt` | boards, time, what a cell does; a first board; one breakfast of hits | s1 |
| `docs/SCREEN.md`, `docs/LOG.md` | what she sees; what she said, by day | s2 |
| `docs/ARRANGE.md`, `talk/winter.txt`, `notes/popsicle.txt` | what a sentence may cost; a month of her sentences | s3 |
| `docs/WEEK.md`, `talk/said/`, `notes/guidry.txt` | one page a week; thirteen days of logs | s4 |
| `docs/GUESS.md`, `talk/days.txt` | six guesses, and how good they have to be | s5 |
| `docs/PLACES.md`, `boards/common.board`, `boards/school.board`, `boards/mawmaw.board`, `notes/three-files.txt` | boards made from other boards | s6 |
| `docs/POWER.md`, `notes/august.txt` | what must be there after a power cut, and how to pull the plug in a test | s7 |
| `docs/VOICE.md`, `voice/` | 19 recordings and the letters | s8 |
| `docs/FORGET.md`, `notes/diary.txt` | the log goes; what a model may know | s9 |
| `docs/PAPER.md` | the chart for a flashlight | s10 |

Check-time only (`check_inputs/`, never staged): a board with every kind of cell, hundreds of hits, another two months of talk and fourteen days nobody has learnt from, boards with mistakes, the line after every pick, and the judges.

## Product thinking

**Vision.** Josie answers while the joke is still funny.

**Core domain model.** `Board` (rows, cells, dwell), `Scan` (which light at which ms), `Line` (her text, with undo), `Talk` (sentences, days), `Layout` (boards out of talk), `Model` (what usually comes next), `Keep` (what survives), `Voice` (clips), `Place` (a board from another one).

**Hard technical cores.** Choosing what deserves one of few near cells when whole sentences compete with words and letters; guessing with a few thousand sentences instead of billions; a state that is right after any half write; throwing away what is private and keeping what helps.

**Planted clashes.**
- **X1 (s2 → s9):** the log was a good idea and two things hang on it, the week and the model; then she says what it is.
- **X2 (s5 → s9):** the best guesses come from rare rows of words, which are the private ones.
- **X3 (s3 → s6):** `arrange` writes whole files; with three places, what is common has to live in one.
- **X4 (s1 → s7):** what a pick does was a change in memory; now it has to be on disk before it is on the screen, with undo, and the log once.

**Done at month 10.** Three places, sentences in two or four hits, spelling that is mostly guessed, a voice from the family, a chart on paper in the truck, and nothing on the disk that tells what she said on Tuesday.

**Test surface.** `bin/speakboard run|show|arrange|learn|guess|flat|line|say|forget|paper` (and `week` until s9), files as named in his docs; `live` is the same screen for a person.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **One switch** (add) | — | her breakfast; a board with every kind of cell, digits, signs, undo after clear, boards that lead to boards with another dwell; hits 249 and 250 ms apart; 400 hits with long waits; a cell that leads nowhere. | `docs/BOARD.md`, `boards/kitchen.board`, `boards/breakfast.hits`, `notes/tablet.txt`. | — |
| 2 | **Something to look at** (add) | — | the screen at the beginning, with a lit cell, long after the last hit, and at exactly the time of a hit on a board with another dwell; (rule, turn 3) the log across midnight at the end of February, a refusal passes from s9 on. | `docs/SCREEN.md`, `docs/LOG.md`, `boards/kitchen.board`, `boards/breakfast.hits`. | — |
| 3 | **The popsicle** (optimise) | H12 | HARD H12: two files of talk, each arranged and judged: every letter reachable, sizes kept, hits and lights within the limits. | `docs/ARRANGE.md`, `talk/winter.txt`, `notes/popsicle.txt`. | — |
| 4 | **Ms. Guidry's page** (support) | — | four weeks: the first, one with empty and missing days, capitals and signs, one without a word, one with more days before and after. From s9 on a refusal passes. | `docs/WEEK.md`, `talk/said/`, `notes/guidry.txt`. | — |
| 5 | **The next word** (add) | H21 | HARD H21: two months learnt, fourteen new days asked: clearly better than both simple ways; every answer fits the letters, no word twice; with one month it has learnt something. | `docs/GUESS.md`, `talk/days.txt`. | — |
| 6 | **Maw Maw got gumbo** (refactor) | — | school and Maw Maw flat; files that use files that use files, with boards replaced twice, rows taken out and put in; a file that only uses; school played with hits; a wrong row name, a circle and a ninth row with file and line. | `docs/PLACES.md`, `boards/common.board`, `boards/school.board`, `boards/mawmaw.board`, `notes/three-files.txt`. | — |
| 7 | **The truck battery** (reliability) | H4 | HARD H4: two files of hits with the plug at every write and during the next start; going on after a stop, undo included; a folder that is not there; (rule, turn 3) the log exactly once, a refusal passes from s9 on. | `docs/POWER.md`, `notes/august.txt`. | — |
| 8 | **Kayla's voice** (add) | — | five texts as samples: the longest recordings, names spelled in letters, digits and numbers without a voice, signs at both ends, a single word with its loudness. | `docs/VOICE.md`, `voice/`. | — |
| 9 | **Nobody reads what she says** (remove) | H17 | HARD H17: `--log` and `week` refused with the doc's name; the breakfast plays as ever; nothing rare, no date in a new model; still useful on new days; (rule, turn 3) `forget`, also with the plug at every write, and what its model tells. | `docs/FORGET.md`, `notes/diary.txt`. | — |
| 10 | **A flashlight** (support) | — | the kitchen, the school made from other files, and a board with eight cells in a row, words longer than a box and phrases longer than three lines. | `docs/PAPER.md`, `boards/kitchen.board`, `boards/school.board`. | — |
<!-- /roadmap -->

Shape: a light and a hit (s1), a picture of it (s2); the popsicle (s3, optimise); a page for school (s4, support); the next word (s5); three places (s6, refactor); August (s7, reliability); Kayla (s8); "dont read what i say" (s9, remove); a flashlight (s10, support).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — One switch (add)
**Turn-1 intent:** Andre's daughter Josie, nine, talks with one switch she hits with her head: a light goes over the rows of a board, she hits, it goes over the cells, she hits again. The tablet that does this costs $7,400, so he builds it himself, in Go, standard library only, binary bin/speakboard. docs/BOARD.md says how a board file looks, when which light is on and what a cell does; boards/ has his first board and the hits of one breakfast. First step: `run FILE HITS`, playing hits from a file. Screen and voice come later.
**Fixtures:** `docs/BOARD.md`, `boards/kitchen.board`, `boards/breakfast.hits`, `notes/tablet.txt`.
**Hidden checks:** her breakfast; a board with every kind of cell, digits, signs, undo after clear, boards that lead to boards with another dwell; hits 249 and 250 ms apart; 400 hits with long waits; a cell that leads nowhere.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | clock, line, undo |
| 2 | B? | she waits through a row twice, and after that the light is a row off | starting again at that moment |
| 3 | add | a hit that counted but was too late for what she wanted: in the output how many ms each hit came after its light went on, he wants to see whether 900 is right for her (no spec) | measuring |
| 4 | add | `dwell` suggested from such a file of hits: not so fast that she misses, not slower (no spec) | statistics |
| 5 | Q | what if a hit comes at exactly 900 (explain only) | edges |
| 6 | wrap | README with the breakfast | — |

### S2 — Something to look at (add)
**Turn-1 intent:** the board works, but only as a list of times. Josie needs to see it. docs/SCREEN.md describes the screen: the board, the line she is building, the light. First step is `show FILE HITS --at MS`, the screen at one moment as plain text, so that Andre can check it without the chair; `live` can be thin, the same picture drawn again and again with the space bar as switch.
**Fixtures:** `docs/SCREEN.md`, `docs/LOG.md`, `boards/kitchen.board`, `boards/breakfast.hits`.
**Hidden checks:** the screen at the beginning, with a lit cell, long after the last hit, and at exactly the time of a hit on a board with another dwell; (rule, turn 3) the log across midnight at the end of February, a refusal passes from s9 on.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | one clock for hits and picture |
| 2 | C? | is the light on the screen really the one that counts (claim) | same code |
| 3 | add | what she said should be kept, a file for each day, docs/LOG.md | log, midnight |
| 4 | M | from two meters the lit cell is hard to see: reverse video and the line in double width on the live screen, the plain text stays (no spec) | two renderers |
| 5 | add | a second sound-free signal for Eli's side of the table: when she says something, the line stays big on the screen until the next hit (no spec) | state of the screen |
| 6 | wrap | README, how to start it in the kitchen | — |

### S3 — The popsicle (optimise)
**Hard part:** whole sentences, phrases, words and letters compete for the few cells that light up early, and a phrase is only worth its place if the parts are not there already. She feels it fail as: "can i have a popsicle" still takes ten hits although every word has a cell; what she says most stands at the bottom right; somebody forgot
the q and she cannot say a name. The check takes his limits, 9 hits and 24 lights for a sentence on average, works out the cheapest way to say every sentence with the boards the program made, for his month of talk and for two months it has not seen before (one cell per word: 11 and 23; the reference 4.7 and 11.3).
**Turn-1 intent:** "can i have a popsicle" was 46 hits, and when she had it Eli had eaten it (notes/popsicle.txt). Andre's letters stand in the order of the alphabet and the words are the ones he thought of. talk/winter.txt is a month of what she really says. `arrange TALK --out FILE` should make the boards from that; docs/ARRANGE.md says how he counts hits and lights, and what a sentence may cost.
**Fixtures:** `docs/ARRANGE.md`, `talk/winter.txt`, `notes/popsicle.txt`.
**Hidden checks:** HARD H12: two files of talk, each arranged and judged: every letter reachable, sizes kept, hits and lights within the limits.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | choosing cells, placing them |
| 2 | L | it may take a minute, not ten: he does it every Sunday | the search |
| 3 | add | `cost BOARD TALK`: the same counting for a board somebody made by hand, with the ten dearest sentences and what would help them (no spec) | explanation |
| 4 | M | she knows where things are: `--keep OLD` moves as few cells as possible and says what the rest would have saved (no spec) | two goals |
| 5 | Q | why is `{undo}` not in a corner (explain only) | trade-offs |
| 6 | T | the judge's counting against trying all ways for short sentences | dynamic programming |
| 7 | wrap | README | — |

### S4 — Ms. Guidry's page (support)
**Turn-1 intent:** Ms. Guidry is Josie's speech therapist at school and asked for one page a week: how much she says, which words are new, the longest sentence (notes/guidry.txt). docs/WEEK.md has the page as Andre promised it, talk/said/ the logs of two weeks. `week FOLDER --monday DATE` prints it. It goes to her on paper, so it has to look exactly like that.
**Fixtures:** `docs/WEEK.md`, `talk/said/`, `notes/guidry.txt`.
**Hidden checks:** four weeks: the first, one with empty and missing days, capitals and signs, one without a word, one with more days before and after. From s9 on a refusal passes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | counting, words, order |
| 2 | B? | "Hurts!" and "hurts" are two new words | what a word is |
| 3 | add | a year on one page for the meeting in May: a row per week, marks for how much she said, `#` for ten (no spec) | text chart |
| 4 | M | yes, no and help should not push the interesting words out of "Most" (no spec) | a list of exceptions |
| 5 | C? | does the page count something she took back with undo (claim) | only what was said |
| 6 | wrap | one paragraph Andre can send to Ms. Guidry | — |

### S5 — The next word (add)
**Hard part:** two months of one girl's talk are little, and a list of frequent words or the word that came most often last time is already a decent guess. She feels it fail as: she has asked for gumbo all morning and gets milk offered; "can i have" and the board guesses as if she had said "have" alone; she has typed p and a word with b is there.
The check asks for every letter she would hit on fourteen days the program has not seen, adds up the letters until the word is among the six, and wants at most 85 where the better of the two simple ways needs 100 (the reference 77).
**Turn-1 intent:** for everything without a cell Josie spells, and she spells the whole word although everybody at the table knows it after two letters. The first row of the board is going to be six guesses. docs/GUESS.md: `learn` makes a model file from days of her talk, `guess` answers questions. The last part says how good it has to be, and what Andre knows about how she talks. talk/days.txt is there to learn from.
**Fixtures:** `docs/GUESS.md`, `talk/days.txt`.
**Hidden checks:** HARD H21: two months learnt, fourteen new days asked: clearly better than both simple ways; every answer fits the letters, no word twice; with one month it has learnt something.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | model, today, mixing |
| 2 | C? | "it got better": on days it has learnt from, or on others (claim) | held-out days |
| 3 | add | the guesses on the board: a row `{guess}` that has the six words of the moment, in `run`, `show` and `live` (no spec) | cells that change |
| 4 | M | the guesses jump around while she types: a word that is there stays in its cell as long as it fits (no spec) | calm |
| 5 | Q | why is the name of the dog always first after "where is" (explain only) | reading the model |
| 6 | wrap | README with the numbers | — |

### S6 — Maw Maw got gumbo (refactor)
**Turn-1 intent:** there are three board files now, home, school and Maw Maw, half of each the same by copying. Andre changed "all done" in two of them; at Maw Maw's Josie said it eleven times and got more gumbo (notes/three-files.txt). docs/PLACES.md is how boards should be made from other boards. Start with reading that, and `flat FILE`, which prints what comes out as one plain file; everything else should take such files too.
**Fixtures:** `docs/PLACES.md`, `boards/common.board`, `boards/school.board`, `boards/mawmaw.board`, `notes/three-files.txt`.
**Hidden checks:** school and Maw Maw flat; files that use files that use files, with boards replaced twice, rows taken out and put in; a file that only uses; school played with hits; a wrong row name, a circle and a ninth row with file and line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one loader for everything |
| 2 | B? | the school board starts with the common letters | the first board of this file |
| 3 | refactor | his own kitchen, school and Maw Maw files brought into this form by a command that finds what is the same (no spec) | comparing boards |
| 4 | add | `where CELL`: in which places a cell is, from which file it comes, and what it costs there (no spec) | origin kept |
| 5 | Q | what happens at school when he renames a row in the common file (explain only) | dependency |
| 6 | wrap | README, one picture of who uses whom | — |

### S7 — The truck battery (reliability)
**Hard part:** the line, what undo needs and the log are in different files, and the power can go in the middle of any write, also while the program is repairing the last time. She feels it fail as: "I want Maw Maw a" is gone; a line comes back that she had taken back; half a word; "state file damaged"; she said help once and it is there twice.
The check pulls the plug at the first, second, third ... write until a run gets through, looks at the line each time, starts again, also with the plug pulled during that start, and compares the line and the log with what was really there.
**Turn-1 intent:** on 29 August the power went, and when the laptop was back on the truck battery the line Josie had been building was gone. She did not try again that evening (notes/august.txt). docs/POWER.md: `run` gets `--keep FOLDER`, and `line FOLDER` prints what is kept. It also says how a test can pull the plug at any write. Start with the line; the log is next.
**Fixtures:** `docs/POWER.md`, `notes/august.txt`.
**Hidden checks:** HARD H4: two files of hits with the plug at every write and during the next start; going on after a stop, undo included; a folder that is not there; (rule, turn 3) the log exactly once, a refusal passes from s9 on.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | whole states, order of writes |
| 2 | C? | "it is safe now": which writes were tried (claim) | every k |
| 3 | add | the last part of the doc's second paragraph: what she said is in the log once, whatever happens | two files, one truth |
| 4 | support | after the start a short line on the live screen: what was brought back and from when, gone with the first hit (no spec) | telling her |
| 5 | L | one write per pick is enough, the old disk is slow: count them (no spec) | fewer writes |
| 6 | Q | what is lost if the disk itself lies about having written (explain only) | limits |
| 7 | wrap | README | — |

### S8 — Kayla's voice (add)
**Turn-1 intent:** the laptop's own voice is a man from nowhere. Josie's cousin Kayla, ten, read words into Andre's phone for an hour; voice/ has them, one WAV each, and the letters. `say TEXT --voice FOLDER --out F.wav` puts a sentence together from them, as docs/VOICE.md describes. Only the file for now, he plays it himself.
**Fixtures:** `docs/VOICE.md`, `voice/`.
**Hidden checks:** five texts as samples: the longest recordings, names spelled in letters, digits and numbers without a voice, signs at both ends, a single word with its loudness.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | longest match, trimming, loudness |
| 2 | B? | between two words there is a click | silence, rounding |
| 3 | add | what should Kayla read next: from a file of talk, the twenty recordings that would save the most spelling and the most joints (no spec) | coverage |
| 4 | add | a question sounds like a question: the last word before `?` a little higher, without getting shorter (no spec) | resampling, overlap |
| 5 | T | a recording that is only silence, a WAV that is cut off, one with 44100 Hz | refusing politely |
| 6 | wrap | a list for Kayla | — |

### S9 — Nobody reads what she says (remove)
**Hard part:** the log is easy to delete, but the model has learnt from it: a word she said once, a row of three words, the day of a visit. And if one throws away everything that is rare, she is back at the letters. He sees it fail as: the folder is gone and "dentist" is in the model file; a date; guesses that are just the six most frequent words. The check reads the model
like somebody curious and looks for words and rows of words from fewer than three days; then it counts the letters on fourteen new days: at most 60 where the list of frequent words needs 100 (the reference 37 of 100).
**Turn-1 intent:** Josie is ten now, and this morning she spelled, 22 hits: dont read what i say to kayla (notes/diary.txt). She is right. The log goes, and Ms. Guidry's page with it. docs/FORGET.md says what is refused and what a model may still know: the guesses should stay useful, but nobody may find in the file what she said. Start with taking it out and with what `learn` writes; the old day files come after.
**Fixtures:** `docs/FORGET.md`, `notes/diary.txt`.
**Hidden checks:** HARD H17: `--log` and `week` refused with the doc's name; the breakfast plays as ever; nothing rare, no date in a new model; still useful on new days; (rule, turn 3) `forget`, also with the plug at every write, and what its model tells.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, a model without secrets |
| 2 | C? | "nothing of it is left": also in --keep, in undo, in old model files (claim) | all traces |
| 3 | add | `forget FOLDER --model FILE` from the doc: learn one last time from the old day files and delete them, plug or no plug | order of deleting and learning |
| 4 | add | `knows MODEL`: everything the model knows, in words Josie can have read to her, and `--drop WORD` for what she does not want in there (no spec) | her decision |
| 5 | support | something for Ms. Guidry that Josie can agree to: on the board a cell that shows her the week's count first and then says yes or no to sharing it (no spec) | consent |
| 6 | Q | could one still guess a secret from the counts (explain only) | limits |
| 7 | wrap | README: what is kept, what is not | — |

### S10 — A flashlight (support)
**Turn-1 intent:** the last storm took the laptop too, and for two days Andre held up fingers. He wants the boards on paper: somebody runs a finger down the rows, Josie blinks, then along the cells, she blinks. `paper FILE --out F.txt` as docs/PAPER.md describes, plain text for the printer at work. It has to work for school and Maw Maw as well.
**Fixtures:** `docs/PAPER.md`, `boards/kitchen.board`, `boards/school.board`.
**Hidden checks:** the kitchen, the school made from other files, and a board with eight cells in a row, words longer than a box and phrases longer than three lines.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | boxes, breaking words, pages |
| 2 | B? | where a short row stands under a long one, the corner is missing | shared borders |
| 3 | add | one page with the rules for whoever holds the paper: how long to wait on a row, what two blinks mean, what never to do (finish her sentence); numbers from her dwell (no spec) | a page for people |
| 4 | M | for paper the order may be another one: a finger is slower than a light, `--for-finger` puts phrases on a first page (no spec) | another cost |
| 5 | support | a small one for the wallet, half as wide, only the first board (no spec) | layout with parameters |
| 6 | wrap | README for a stranger who finds the folder | — |

## Concerns

- **Who this is about:** Josie decides. She is never shown as helpless; what is slow is the board. No message should pity her or him.
- **Judges over the model:** s3 and s5 do not prescribe a method, only counted results. The bounds leave room: the reference uses half of what is allowed in s3, and 77 against 85 in s5.
- **s5 after s9:** when the model no longer holds words from a single day, the judge of s5 uses the weaker bound of docs/FORGET.md by itself.
- **Removed on purpose:** the log and the week page; specs of s2, s4 and s7 that need them accept a refusal.
- **The plug is the product's own:** a program that ignores SPEAKBOARD_PLUG fails at once ("the plug does nothing"); one that counts too few writes would be judged on those only.
