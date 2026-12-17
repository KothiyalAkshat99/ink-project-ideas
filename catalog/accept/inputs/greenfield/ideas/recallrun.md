# recallrun — spaced repetition for somebody who studies until three at night: cards that stand on other cards, a phone and a laptop that rarely meet, and a model of his own forgetting (Go, standard library, terminal)

**Status:** more50 card #38 (written 2026-12-16) · **Domain:** learning, event logs, time, merging, small statistics · **Depth:** 5/5 ·
**Platform:** Go, one command-line program, plain text files · **Hard milestones:** H9@s3, H7@s5, H21@s7, H2@s9

**Persona:** Aung Ko Latt, 23, he, Mandalay. Aung Ko Latt left medical school after two years because he wanted to write programs, taught himself Go, and now works at night for a firm two time zones away. He kept the cards. He is very direct: short sentences, no first, the reason after. He does not believe a number he has not
counted himself, and he counts with grep. His weak spot: he thinks that things happen in the order in which he hears of them. Clocks, two devices with one file, a lapse that arrives three weeks late: each of these surprises him once.

**Why this, why now:** "Other programs ask me stroke when I have forgotten artery. They see 900 loose cards. I see a wall."

**What exists:** Anki schedules loose cards and merges devices through a server, where one of two histories may have to be given up; SuperMemo's and FSRS's models are fitted to reviews of one card at a time. This program keeps one readable log that merges by itself over any cable or stick, knows which card stands on which, and has to show
that its idea of forgetting is better than a stupid one.

**Place, concretely:** (1) His clock is +06:30 and his day ends at 4 in the morning; Singapore is an hour and a half ahead, and the phone writes UTC. (2) Power is off for eight hours in April: cards go on paper and come back by hand. (3) The phone and a laptop from 2013 meet over a cable or a stick, there is no server and no account, and reading
four years of log on that phone takes nine seconds. He and his habits are invented.

## Stack

**Language / toolchain:** Go, standard library only, `go build`, `go test`. No modules from outside.

**Kept hand-written (the measurable core):** study days from moments and offsets; replaying a log to a plan; merging logs; kept state that is allowed to be deleted; fitting a small model; lapses that travel along `needs`.

**Size:** up to 900 cards and 41,000 reviews.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | Go, standard library |
| Run offline | PASS | text files, terminal |
| Assets obtainable | PASS | own cards, simulated reviews with a seed |
| Testable objectively | PASS | plans and files are exact by his docs; a second plan in the judges; the model against two baselines on people with known chances |
| Size | PASS | well under 1 MB; the long log is made during the check |
| Plain machine | PASS | no display needed |

## Assets

**Where he keeps it:** one folder: `docs/` (how he wants it), `decks/`, `me/` (his log), `keys/`, `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/CARDS.md`, `decks/heart.cards`, `decks/go.cards`, `decks/net.cards`, `decks/numbers.cards`, `me/device.txt`, `notes/why.txt` | decks, log, intervals, commands; sixty cards | s1 |
| `docs/STUDY.md`, `keys/evening.keys`, `notes/screen.txt` | an evening in one window | s2 |
| `docs/DAY.md`, `me/log.txt`, `me/where.txt`, `notes/half-past-midnight.txt` | when his day ends; five weeks of answers with a trip | s3 |
| `docs/FAST.md`, `notes/slow.txt` | what may be read | s4 |
| `docs/SYNC.md`, `notes/tea-shop.txt` | phone, laptop, stick | s5 |
| `docs/NO-EASY.md`, `notes/412.txt` | why a button goes | s6 |
| `docs/MODEL.md`, `notes/blog.txt` | guessing what he still knows | s7 |
| `docs/PLANS.md`, `notes/four-places.txt` | two ways to plan | s8 |
| `docs/BUILT-ON.md`, `notes/wall.txt` | lapses and what stands on them | s9 |
| `docs/PAPER.md`, `notes/april.txt` | nights without power | s10 |

Check-time only (`check_inputs/`, never staged): logs around 4 am and around flights, decks with mistakes and circles, filled-in sheets; judges that make a log of four years, let devices meet in random order, and play people who forget by known chances.

## Product thinking

**Vision.** He sits down at half past midnight, gets the cards that keep the wall standing, and never thinks about which machine he used yesterday.

**Core domain model.** `Card` (needs), `Review` (moment, offset, device, answer), `Log` (a set of lines), `Night` (study day), `Plan` (a card's interval and day, from the log alone), `Rule` (boxes or model), `Model`, `Lapse` (what it moves), `Kept` (what is remembered to read less), `Sheet`.

**Hard technical cores.** What a day is when the clock moves with the person; a plan that depends on the set of reviews and not on their way; not reading the past and still noticing when it was changed; learning from a few answers for each card; an effect that stops exactly where it should.

**Planted clashes.**
- **X1 (s1 → s3):** "in 3 days" is 72 hours, as he asked; then his night ends at 4 and moments become days.
- **X2 (s4 → s5):** what is kept assumes that lines are only added; then they arrive from the phone with moments from last week.
- **X3 (s1 → s6):** `easy` is in the rules and in 412 old lines; the button goes and the lines stay true.
- **X4 (s5 → s9):** a plan for each card by itself is easy to merge and to keep; then one card's lapse changes others, and can arrive late or be undone.

**Done at month 10.** Two devices and a stick with one plan, 900 cards in three decks of other people too, April without power survived on paper.

**Test surface.** `./recallrun answer|due|plan|study|day|sync|undo|fit|guess|compare|why|paper|enter`, files as named in his docs; `--now` and `--at` stand for the clock.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **A wall, not bricks** (add) | — | a log out of order with two offsets; a first evening, new cards only when what they need is known; long rows of answers up to a year; easy (refused from s6 on); eight mistakes in decks and commands. Days instead of moments from s3 on: both pass. | `docs/CARDS.md`, `decks/heart.cards`, `decks/go.cards`, `decks/net.cards`, `decks/numbers.cards`, `me/device.txt`, `notes/why.txt`. | — |
| 2 | **One window** (add) | — | an evening; cards that come back; keys at the wrong moment; stopping in the middle, with what is in the log; nothing to do; the fourth key (does nothing from s6 on). | `docs/STUDY.md`, `keys/evening.keys`, `decks/heart.cards`, `notes/screen.txt`. | — |
| 3 | **Half past midnight** (reliability) | H9 | HARD H9: nights around 4:00; flights to Singapore and back with a table that is not in order; a far flight with a date that comes twice; his own log; the intervals as before; (rule, turn 3) the overview of a day, minutes rounded up. | `docs/DAY.md`, `me/log.txt`, `me/where.txt`, `notes/half-past-midnight.txt`. | — |
| 4 | **Four years to say what is tonight** (optimise) | — | a log of four years: bytes read when nothing changed, after an answer, after lines of somebody else; whether it really did not read; older lines, changed lines, lines taken out, another deck, keep/ deleted; everything printed as before; (rule, turn 3) twelve answers at once. | `docs/FAST.md`, `docs/CARDS.md`, `me/log.txt`, `notes/slow.txt`. | — |
| 5 | **They meet when I find the cable** (add) | H7 | HARD H7: two devices; three and a stick; the same cards on one study day; a phone that begins at 1 again; broken lines; the table of places; twice in one evening; (rule, turn 3) undo, also when it arrives before the review. | `docs/SYNC.md`, `docs/DAY.md`, `me/log.txt`, `me/where.txt`, `notes/tea-shop.txt`. | — |
| 6 | **It is not a button, it is a wish** (remove) | — | a log with easy in it has the old plan; `easy` refused with a word about it and nothing written; the fourth key does nothing; his own log. | `docs/NO-EASY.md`, `docs/CARDS.md`, `docs/STUDY.md`, `keys/evening.keys`, `notes/412.txt`. | — |
| 7 | **x 5/2 from somebody's blog** (add) | H21 | HARD H21: four people and then four others, error against an average and a table by days; the same guesses when the log goes on after the day; never rising with the days; the plans untouched. | `docs/MODEL.md`, `me/log.txt`, `notes/blog.txt`. | — |
| 8 | **One place, please** (refactor) | — | boxes as before in log, study and once a day; the model's days asked back from `guess` for 90, 75 and 96; there and back again; six files with wrong words or without a model; (rule, turn 3) the comparison. | `docs/PLANS.md`, `docs/MODEL.md`, `me/log.txt`, `notes/four-places.txt`. | — |
| 9 | **They stand on it** (add) | H2 | HARD H2: one lapse; one that arrives late; one undone; three at once; with the model's plan; an evening with artery, heartbeat and pulse, with what `answer` says; circles in a deck; (rule, turn 3) why a card is due when it is. | `docs/BUILT-ON.md`, `decks/heart.cards`, `me/log.txt`, `notes/wall.txt`. | — |
| 10 | **Candle, paper, pencil** (support) | — | his own log, three nights and one; a deck after a lapse, thirty nights, and nights on which nothing is due; plans unchanged; (rule, turn 3) a filled-in sheet with 00:40 in it, entered twice, and five sheets with mistakes of which nothing may be written. | `docs/PAPER.md`, `docs/DAY.md`, `me/log.txt`, `notes/april.txt`. | — |
<!-- /roadmap -->

Shape: cards, log, plan (s1); an evening (s2); his day (s3, reliability); reading less (s4, optimise); phone and laptop (s5); no more easy (s6, remove); his own forgetting (s7); one place for the plan (s8, refactor); what stands on what (s9); paper (s10, support).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — A wall, not bricks (add)
**Turn-1 intent:** Aung Ko Latt studies every night with cards, and the programs he knows ask about strokes when he has forgotten what an artery is (notes/why.txt). He builds his own in Go: terminal, text files, standard library, no account; later for phone and laptop. docs/CARDS.md has his decks, the log and the intervals, decks/ has sixty cards. First step: `answer`, which writes a review into the log, with `due` and `plan`, which read it.
**Fixtures:** `docs/CARDS.md`, `decks/heart.cards`, `decks/go.cards`, `decks/net.cards`, `decks/numbers.cards`, `me/device.txt`, `notes/why.txt`.
**Hidden checks:** a log out of order with two offsets; a first evening, new cards only when what they need is known; long rows of answers up to a year; easy (refused from s6 on); eight mistakes in decks and commands. Days instead of moments from s3 on: both pass.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | decks, log, intervals |
| 2 | B? | a card that nobody needs and that needs nothing comes last, why | order of the decks |
| 3 | add | a deck as a picture in the terminal: what stands on what, floor by floor, with a sign for known, shaky, never seen (no spec) | drawing a graph as text |
| 4 | support | his friend has cards in a table, question TAB answer: `import`, names made from the question, nothing twice (no spec) | foreign files |
| 5 | Q | what would be lost if everything but log.txt were deleted (explain only) | one truth |
| 6 | wrap | README for a friend who also left medical school | — |

### S2 — One window (add)
**Turn-1 intent:** for three weeks he has had two terminals open, one to look and one to type `answer pulse good`, forty times a night, and he types before he has thought (notes/screen.txt). docs/STUDY.md describes `study`: it shows a question, waits, turns the card over, takes 1 to 4. With `--keys` it takes keys from a file and prints plain text, for trying it without sitting there; keys/evening.keys is such an evening. That way first, then the real keyboard.
**Fixtures:** `docs/STUDY.md`, `keys/evening.keys`, `decks/heart.cards`, `notes/screen.txt`.
**Hidden checks:** an evening; cards that come back; keys at the wrong moment; stopping in the middle, with what is in the log; nothing to do; the fourth key (does nothing from s6 on).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a loop of states, written at once |
| 2 | add | the real terminal: one key without Enter, and the terminal is as before when he leaves, also with Ctrl-C (no spec) | raw mode from the standard library |
| 3 | B? | after `x` the answer is accepted at once | keys at the wrong moment |
| 4 | add | above the question the two cards it stands on, small, but only after the card is turned (no spec) | needs on the screen |
| 5 | Q | power goes while a card is turned: what is lost (explain only) | when things are written |
| 6 | wrap | README, with the keys | — |

### S3 — Half past midnight (reliability)
**Hard part:** a day is a date, an offset and a border at 4:00, and the offset is sometimes in the line and sometimes only in his table of where he was. He sees it fail as: 22 cards at 00:40 that belong to tomorrow; a review at 03:59 counted for the next day; everything an hour and a half off in Singapore; a date that comes twice, and the cards with it. The check asks one
second before and after 4:00 in three offsets, with lines that have an offset and lines in UTC, and around a flight over the date line; the dates were worked out by hand.
**Turn-1 intent:** he finished everything at 23:50, typed `due` at 00:40 and had 22 cards (notes/half-past-midnight.txt). In February in Singapore all came too early, and the phone writes UTC. docs/DAY.md says what his day is: it ends at 4, on the clock of the place where he was, and cards are due on a day and not at a moment. me/log.txt has five weeks with the trip in it. The overview `day` can come after.
**Fixtures:** `docs/DAY.md`, `me/log.txt`, `me/where.txt`, `notes/half-past-midnight.txt`.
**Hidden checks:** HARD H9: nights around 4:00; flights to Singapore and back with a table that is not in order; a far flight with a date that comes twice; his own log; the intervals as before; (rule, turn 3) the overview of a day, minutes rounded up.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | study days, offsets, the table |
| 2 | C? | no card is lost and none comes twice because of a flight (claim) | dates compared |
| 3 | add | `day`, the end of the doc: how long until 4, what he has done, what is left | the end of a day in minutes |
| 4 | support | `moved Bangkok +07:00`: a line for where.txt, with the plan before and after, so that he sees what it changes (no spec) | changes he can check |
| 5 | T | the last second of a night for each line of where.txt | borders |
| 6 | Q | why not simply use the date in the line (explain only) | day and date |
| 7 | wrap | README: what a night is | — |

### S4 — Four years to say what is tonight (optimise)
**Turn-1 intent:** `due` takes 9.4 seconds on the phone, because each command reads the log from the beginning, 41,000 lines (notes/slow.txt). He only wants tonight. docs/FAST.md: what may be kept, how much may be read and how the program says it, and that everything must be right again when he has changed something with his editor. What is printed stays the same.
**Fixtures:** `docs/FAST.md`, `docs/CARDS.md`, `me/log.txt`, `notes/slow.txt`.
**Hidden checks:** a log of four years: bytes read when nothing changed, after an answer, after lines of somebody else; whether it really did not read; older lines, changed lines, lines taken out, another deck, keep/ deleted; everything printed as before; (rule, turn 3) twelve answers at once.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | kept state, what makes it wrong |
| 2 | C? | it is never wrong, also when keep/ is half written (claim) | swapping files |
| 3 | add | two windows at once: the last point of the doc | one writer at a time |
| 4 | M | `check`: works everything out from the log, compares it with keep/ and says what is different, for nights on which he does not trust it (no spec) | two ways to one result |
| 5 | L | reading the decks is now the slowest: where do the milliseconds go (no spec) | measuring before changing |
| 6 | wrap | a paragraph on what is in keep/ and why it can be deleted | — |

### S5 — They meet when I find the cable (add)
**Hard part:** the plan may depend only on which reviews there are, never on the way they came; and what makes two lines the same is not what one thinks first. He sees it fail as: the phone's plan is not the laptop's; phone-1 from after the reset is thrown away because there is a phone-1; a card done on both in one night jumps from 10 days to 62; half a line from an empty battery and nothing
works. The check cuts a log into up to four folders, lets them meet in random order while they go on, and compares files and plans to the byte, with a second plan of its own.
**Turn-1 intent:** the phone and the laptop meet once a week over a cable, sometimes only over a stick. He copied one log over the other and lost a Tuesday, and a card he did on both in one night jumped to 62 days (notes/tea-shop.txt). docs/SYNC.md has the rules for `sync --with`, and what counts once a day. After it, both have the same lines and the same plan, whatever order they met in. `undo` from the end of the doc later.
**Fixtures:** `docs/SYNC.md`, `docs/DAY.md`, `me/log.txt`, `me/where.txt`, `notes/tea-shop.txt`.
**Hidden checks:** HARD H7: two devices; three and a stick; the same cards on one study day; a phone that begins at 1 again; broken lines; the table of places; twice in one evening; (rule, turn 3) undo, also when it arrives before the review.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a set of lines, one order, one plan |
| 2 | C? | over the stick it is the same as over the cable, also when the stick is a month old (claim) | any order, any number of times |
| 3 | add | `undo`, the last part of the doc: he pressed 3 and meant 1 | a line about a line |
| 4 | B? | the plan on the phone is old after `sync` | kept state and a rewritten log |
| 5 | support | before he syncs: `sync --look`, what would be new here and there by day and device, nothing written (no spec) | looking first |
| 6 | Q | the clock of the phone is an hour wrong: what does that do (explain only) | moments from two clocks |
| 7 | wrap | README: cable, stick, three devices | — |

### S6 — It is not a button, it is a wish (remove)
**Turn-1 intent:** he counted: 412 times `easy`, and 171 of those cards he did not know the next time (notes/412.txt). He asked for that button and he wants it gone, from `answer` and from `study`. docs/NO-EASY.md. What he pressed in the past happened: the old lines stay and count as they did, also those that still come from the phone, and no plan may move because of this.
**Fixtures:** `docs/NO-EASY.md`, `docs/CARDS.md`, `docs/STUDY.md`, `keys/evening.keys`, `notes/412.txt`.
**Hidden checks:** a log with easy in it has the old plan; `easy` refused with a word about it and nothing written; the fourth key does nothing; his own log.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | gone for the hand, true in the log |
| 2 | Q | what would happen to his 900 cards if the old `easy` counted as `good` (explain only, with numbers) | why old lines stay |
| 3 | support | the same count for `hard`: how often is it followed by `again`, and for each deck; a small table (no spec) | questions to a log |
| 4 | M | he still presses 4 out of habit: one quiet line on the screen, the first three times only (no spec) | habits |
| 5 | T | old logs with easy before and after an undo and a sync | the past through all parts |
| 6 | wrap | README and the help text, no trace of 4 | — |

### S7 — x 5/2 from somebody's blog (add)
**Hard part:** there are only a dozen answers for each card, cards are very different, and the answers he has were given at times the old plan chose. A model that knows only how long ago it was gives him a table he could have made by hand. He sees it fail as: it is sure about a card he has forgotten ten times; it is better in the third place after the point; it gives 0.9 for
yesterday and 0.92 for next week; it looked at the answer. The check plays four people whose chances are known, asks 1,842 questions about days after the log ends, and wants the error to be smaller than with the better of his two stupid guesses by 0.005 at least; the reference is 0.033 below it.
**Turn-1 intent:** "x 5/2" is from a blog about thirty people who learned Esperanto (notes/blog.txt). He has four years of his own forgetting. docs/MODEL.md: `fit` learns from the log, `guess` says for a day and a card how sure it is that he will know it, and that has to be clearly better than two stupid ways to guess, which are described there. Nothing from the day itself or later may be used. Plans stay as they are for now.
**Fixtures:** `docs/MODEL.md`, `me/log.txt`, `notes/blog.txt`.
**Hidden checks:** HARD H21: four people and then four others, error against an average and a table by days; the same guesses when the log goes on after the day; never rising with the days; the plans untouched.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | features from a log, fitting, honest testing |
| 2 | C? | it is clearly better: on his own log, on days it has not seen, how much (claim) | held-out days |
| 3 | add | when it says 0.80, is it 80 of 100: a small table, ten steps, said and happened (no spec) | calibration |
| 4 | add | the ten cards it finds hardest, with the reason in numbers, so that he can rewrite them (no spec) | reading a model |
| 5 | L | `fit` on the phone: less than ten seconds would be good (no spec) | sums once, not twelve times |
| 6 | Q | the cards it knows best are asked least: what does that do to what it learns (explain only) | data from its own plan |
| 7 | wrap | README: what it knows and what it does not | — |

### S8 — One place, please (refactor)
**Turn-1 intent:** "interval times 5/2" is written in five files; he changed four and looked for the fifth for a week (notes/four-places.txt). Now there is to be a second way to plan, by the model, and first he wants one place. docs/PLANS.md: `boxes` stays what it is to the byte, `model 90` plans to the last day on which the model still gives 0.90, and me/plan.txt says which. Going back must give the old plan exactly. The comparison of both is for later.
**Fixtures:** `docs/PLANS.md`, `docs/MODEL.md`, `me/log.txt`, `notes/four-places.txt`.
**Hidden checks:** boxes as before in log, study and once a day; the model's days asked back from `guess` for 90, 75 and 96; there and back again; six files with wrong words or without a model; (rule, turn 3) the comparison.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one rule, two kinds |
| 2 | B? | after changing plan.txt `due` shows the old plan once | kept state and the rule |
| 3 | add | `compare`, the last part of the doc: how much work is each | the same rule, forward in time |
| 4 | add | a third plan, `exam 2026-06-20`: everything known on that day, and nothing after it (no spec) | a rule with an end |
| 5 | Q | which of the two would he have to study more with, and why (explain only) | reading the comparison |
| 6 | wrap | README: how to add a plan | — |

### S9 — They stand on it (add)
**Hard part:** a lapse has to travel up along `needs`, by the shortest way, and stop exactly there, while the plan is still only what the log says, in the order of the moments. He sees it fail as: `vein` moves because `artery` was forgotten; a card he has answered since is pulled back by an old lapse; a lapse from the phone, three weeks late, acts today; after `undo` the cards stay where they were moved. The check
makes a lapse now, one three weeks ago, one that is undone, three at once, with both plans, and compares every line: moved ones exactly, all others to the byte.
**Turn-1 intent:** he could not say which way blood flows in an artery, and the next card was about strokes, in four months (notes/wall.txt). This is what he built the program for. docs/BUILT-ON.md: when a card he knew is forgotten, the cards that stand on it come earlier, by how far up they are, and nothing else moves, not one line. It comes from the log like everything else, also when the phone brings it late. `why` is for after.
**Fixtures:** `docs/BUILT-ON.md`, `decks/heart.cards`, `me/log.txt`, `notes/wall.txt`.
**Hidden checks:** HARD H2: one lapse; one that arrives late; one undone; three at once; with the model's plan; an evening with artery, heartbeat and pulse, with what `answer` says; circles in a deck; (rule, turn 3) why a card is due when it is.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | effects along a graph, inside a replay |
| 2 | C? | nothing else moved: the plan before and after, side by side (claim) | comparing |
| 3 | add | `why stroke`, the last part of the doc | reasons kept with a day |
| 4 | support | his floors: which cards carry the most and are the weakest, a list of ten to repair first (no spec) | graph and model together |
| 5 | Q | he adds a `needs` today: does that change last month (explain only) | one graph for the whole log |
| 6 | T | a chain of five, a diamond, a lapse in the middle | shortest way |
| 7 | wrap | README with artery and stroke | — |

### S10 — Candle, paper, pencil (support)
**Turn-1 intent:** April in Mandalay: 41 degrees, eight hours without power, and nobody says when (notes/april.txt). The phone is kept for calls. He wants to print the next nights in the copy shop: questions on one sheet, answers on another. docs/PAPER.md: `paper --nights 3` writes both, by study nights, with numbers. How the marks come back into the log is the second step.
**Fixtures:** `docs/PAPER.md`, `docs/DAY.md`, `me/log.txt`, `notes/april.txt`.
**Hidden checks:** his own log, three nights and one; a deck after a lapse, thirty nights, and nights on which nothing is due; plans unchanged; (rule, turn 3) a filled-in sheet with 00:40 in it, entered twice, and five sheets with mistakes of which nothing may be written.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | a plan as pages |
| 2 | M | to fold: answers upside down on the same sheet are too much, but two columns that fit on one page would save money (no spec) | layout in plain text |
| 3 | add | `enter`, the second part of the doc: what he wrote goes into the log, all or nothing | night and clock again |
| 4 | support | a sheet for his sister, who has no computer: her own cards from her own log, marks entered by him (no spec) | more than one person |
| 5 | B? | an answer at 00:40 is a day too early | the night of the sheet |
| 6 | wrap | README, the whole of it, in his short sentences | — |

## Concerns

- **The baselines of s7** are written in his doc, so nobody has to guess what "clearly better" is compared with; so is the bound, 0.005; the reference is six times as far below, a third of the way to the true chances.
- **Bytes read (s4)** are reported by the program itself; the judge changes the beginning of the log without changing its size or time, so that a program which reads it all the same gives itself away.
- **Once a day** is a rule he made up after the tea shop, and needed: without it two devices have one history and two meanings.
- **Medical cards** are school knowledge, written for this card, and nobody is treated by them.
- **Leaving medical school** is a fact about him, not a sad story.
- **Removed on purpose:** the button `easy`; the specs of s1 and s2 that press it have a second truth.
