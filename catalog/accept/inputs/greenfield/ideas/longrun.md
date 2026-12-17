# longrun — a running coach that reads the watch's own files, also the broken ones, counts fit and tired, and makes a plan that never breaks its limits whatever she missed or overdid; for one runner, then for the group (Go, no web)

**Status:** more50 card #45 · **Domain:** endurance training · **Depth:** 4/5 · **Platform:** one Go binary over folders of binary watch files; terminal, plain text; no network, no maps ·
**Hard milestones:** H15@s3, H2@s5, H19@s7, H18@s9

**Persona:** Chebet Rotich, 26, she, Eldoret, Kenya. Chebet is a junior mobile developer at a small agency (invented) that builds shop apps for other people, and at six in the morning she runs at 2100 metres with people who are faster than she is. She learned Go on the matatu, from one good book and many bad videos. She writes short messages, with capitals when it matters, wants everything today, and is
driven in a way that makes her good and makes her ill: she does not believe in rest days, runs with fever so that a number does not break, and knows it ("I will also run when it says rest"). She is weak at leaving things out, on the road and in programs. Coach Barmasai, 71, does everything on paper and is right more often than the watch.

**Why now:** the half marathon in Kapsabet is on 22 November, the watch maker wants 12 dollars a month to show her her own runs, and last year she was ill three weeks before the start.

**What exists:** GoldenCheetah (GPL) draws fitness and fatigue from clean files on a desktop; Golden Cheetah, intervals-type services and the watch makers' apps plan by templates that go on with week 3 when week 2 was missed. None of them salvages a torn recording record by record and says what it left out, or treats the limits of a careful coach as something a plan is checked against every day.

**Place, concretely:** Eldoret shapes it in five ways. (1) Altitude and hills: pace alone says little, so load goes by heart beats with borders per runner. (2) The long rains: watches die at kilometre 17 and files arrive with holes. (3) Running happens in a group at six, with goats and a junction where everybody waits, so pauses matter. (4) Data bundles end on the 20th and some phones have buttons: the
Sunday message is one SMS. (5) Malaria is an ordinary reason for a week in bed. Runners, coach and races are invented.

## Stack

**Language / toolchain:** Go 1.27, standard library, `go test`. One binary `longrun`. It writes only `form.book` (its own memory) and files she asks for.

| Package | Why | From |
|---|---|---|
| — | nothing: the Go standard library | — |

**Size:** a run has 100 to 15.000 points; ten years are 160 runs with 130.000 points in the checks.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | Go without modules from outside |
| Assets | PASS | the watch format is invented and fully described; runs come from a small seeded maker |
| Testable objectively | PASS | whole numbers and stated rounding everywhere; plans are held against the limits by a tool, not compared; work is counted |
| Reachable | PASS | `gen/ref.py` does all ten sessions; its best search looks at 14 points per point, 50 are allowed |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/WATCH.md`, `watch/`, `notes/start.txt` | the watch's records and `show`; four mornings | s1 |
| `docs/WEEKS.md`, `season/`, `notes/weeks.txt` | weeks, pauses, days in a row; 34 runs of July and August with two days of malaria | s2 |
| `docs/DAMAGED.md`, `rain/`, `notes/rain.txt` | what counts in a broken file; three of them | s3 |
| `docs/FITNESS.md`, `notes/tired.txt` | load, fit, tired | s4 |
| `docs/BOOK.md`, `notes/heart.txt` | what may be remembered, what is counted | s5 |
| `docs/REST.md`, `notes/fever.txt` | days in a row go; the other way round | s6 |
| `docs/COACH.md`, `notes/november.txt` | the limits of a plan | s7 |
| `docs/LIMITS.md`, `group/`, `notes/group.txt` | limits per runner; five runners | s8 |
| `docs/BEST.md`, `abel/`, `drawer/`, `notes/fastest.txt` | the fastest stretch anywhere; Abel's Saturday; old runs | s9 |
| `docs/MESSAGE.md`, `notes/sunday.txt` | the Sunday message | s10 |

Check-time only (`check_inputs/`): runs for every rule of `show`, eighteen files damaged in nine ways and five that are no runs (`s3`), a year and a half with corrections (`s5`), ten runners' pasts (`s7`), a group (`s8`), `tools/makeruns.py`, which writes ten years of runs at check time, and `tools/plancheck.py`, which holds a plan against the limits.

## Product thinking

**Vision.** What the watch recorded is what happened; everything else is worked out from it, as far as it has changed, and the plan is worked out new each day from what she really did.

**Who uses it.** Chebet at six in the morning and too late at night; Coach Barmasai, who reads the numbers and not the program; from s8 five more runners.

**Core model.** `Record` (a frame with its check), `Run` (good points, pauses, running time), `Split`, `Load` (kilometres by heart borders), `Day` (load, fit, tired), `Book` (fingerprints and days), `Limits` (per runner), `Plan` (days with kind and kilometres), `Stretch` (the fastest of a distance).

**Hard cores.**
- A stream with holes, lies and repeats, from which every good record comes out and nothing else (H15).
- One corrected run of last winter, and only the days from then on are new (H2).
- A plan that is checked against what hurt her, after every kind of past (H19).
- The fastest five kilometres between any two moments of ten years, exactly, in one walk along each run (H18).

**Planted clashes (X).**
- **X1 (s1 → s3): a file is right or it is not a run.** In s1 a strict reader is what she wants; in the rains it throws her longest run away.
- **X2 (s2 → s6): days in a row.** She asks for the number, and the number makes her run with fever. Its file of excuses turns into the record of days in bed.
- **X3 (s4 → s5 → s8): form from the first day on.** Simple and slow; then a book; then runners with other heart borders, for whom the same book is wrong.
- **X4 (s1 → s9): the fastest kilometre is a line of `show`.** It is not; it begins anywhere.
- **X5 (s7 → s8): the limits are the program.** They are hers, not Kiprop's.

**Done at month 10.** No run is lost to the rain, March can be corrected in a second, there is no number to keep alive any more, the plan has not once told her something Coach would not, the group has its own limits, Abel knows how fast he was, and on Sunday one SMS goes out with nobody at the top.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | My run (add) | — | the watch format, kilometres, pace, heart |
| 2 | A lot is not a number (add) | — | weeks; pauses; days in a row |
| 3 | Rain (reliability) | H15 | what is good in a broken file; mending; folders with broken files |
| 4 | Two numbers (add) | — | load, fit, tired, every day |
| 5 | I changed March (optimise) | H2 | only what changed; runs found and deleted |
| 6 | The shoes (remove) | — | no more days in a row; rest days instead |
| 7 | The plan that knows me (add) | H19 | every day a plan within the limits |
| 8 | The group (refactor) | — | limits out of the program; the group at a glance; heart borders |
| 9 | Show me (add) | H18 | the fastest stretch anywhere, in ten years |
| 10 | One SMS on Sunday (support) | — | a message for phones with buttons |

Shape: a cold morning (s1), a coach's question (s2), the long rains (s3), a bad night (s4), 27 corrected files (s5), a fever and a mother who takes the shoes (s6), a race date (s7), a brother's knees (s8), a boast (s9), and Sunday evening (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — My run (add)
**Turn-1 intent:** Chebet runs at six before work and the watch maker wants 12 dollars a month to show her her own run; she took the file format apart and wants longrun, a Go command line program with only the standard library, that becomes her coach until the half marathon on 22 November. First step: `longrun show FILE` for the files in watch/, distance, time, pace, heart and every kilometre, exactly as docs/WATCH.md says.
**Fixtures:** `docs/WATCH.md`, `watch/`, `notes/start.txt`.
**Hidden checks:** four of her mornings; five runs at the edges (exactly 5 km, under 1 km, over an hour, no heart, points a minute apart); a photo and an empty file are no runs.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | frames, check bytes, moments between points |
| 2 | B? | the watch says 5:12 for km 1 and the program 5:11 | rounding of the moment |
| 3 | add | `--chart`: a bar per kilometre, faster is longer, and the metres climbed beside it, in 60 columns (no spec) | drawing in text |
| 4 | Q | what is in the records of the other type? (she thinks the battery) | looking at bytes |
| 5 | add | compare two runs of the same way side by side, kilometre by kilometre, who was faster where: this Monday and the last (no spec) | aligned runs |
| 6 | wrap | README with one morning | — |

### S2 — A lot is not a number (add)
**Turn-1 intent:** Coach asks how much she ran last week, and "a lot" is not a number (notes/weeks.txt). First step: `longrun weeks FOLDER`, runs, kilometres and time for every week of a folder, also the weeks without a run, as the first part of docs/WEEKS.md says; season/ has her July and August.
**Fixtures:** `docs/WEEKS.md`, `season/`, `notes/weeks.txt`.
**Hidden checks:** six weeks; (R_pause) weeks over New Year, two runs with pauses, a pause nobody ended; (R_streak) three days of a season with short jogs and excused days (after s6: the refusal).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ISO weeks, empty weeks |
| 2 | L | the running week on top, please | order, or why not |
| 3 | add | the junction! The clock stops when she presses pause; pace, splits, weeks, all of it (docs/WEEKS.md, "Pauses") | running time everywhere |
| 4 | B? | one run has 41 minutes of pause. She forgot to press | open pause |
| 5 | add | DAYS IN A ROW. With the best one. And a file for days on which she really could not (docs/WEEKS.md, end) | streak, exceptions |
| 6 | M | all folders below this one, one table (no spec) | recursion |
| 7 | wrap | — | — |

### S3 — Rain (reliability)
**Hard part:** (H15) a recording with holes, rubbish, repeats and lies gives up everything that is good in it and nothing that is not. Chebet sees it fail as: the 21 km in the rain are "not a run"; after the hole the program follows a broken length and swallows four good minutes; a flipped bit that passed the check makes her the fastest woman in the world; a file of rubbish makes it crash or eat all memory.
The check shows three files from the rain and eighteen seeded ones, damaged in nine ways and combinations, and compares distance, splits and the count of what was skipped and left out; five files that are no runs must be refused quietly within 256 MB. Trusting lengths fails two of these specs, believing every good check another two.
**Turn-1 intent:** the long rains: the watch died at km 17 of 21 and the program says "not a run" (notes/rain.txt, rain/). First step: `show` reads what is good in a broken file, by the rules of docs/DAMAGED.md up to "mend", says how much was skipped and left out, and never crashes on anything.
**Fixtures:** `docs/DAMAGED.md`, `rain/`, `notes/rain.txt`.
**Hidden checks:** HARD H15: three rain files, eighteen damaged, five that are no runs; healthy files without the last line; (R_mend) all eighteen mended; mending over an existing file refused; (R_all) weeks of a damaged folder.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | resynchronising, plausibility |
| 2 | C? | which 4 bytes were skipped? show her | trace |
| 3 | add | a clean copy: `mend`, so that her brother's old program can read it too, and never over an existing file | writing the format |
| 4 | Q | what would a worse watch do that this does not catch? | limits |
| 5 | add | `weeks` too! One broken file and there are no weeks; say which file is no run and go on | folder commands |
| 6 | T | every file of hers cut at every byte, and with every byte wrong once | systematic damage |
| 7 | wrap | — | — |

### S4 — Two numbers (add)
**Turn-1 intent:** Chebet slept badly, ran 12 hard and felt like stone; Coach says there are two numbers in her, fit and tired, and she looks only at one (notes/tired.txt). First step: `longrun form FOLDER --to DATE`, load, fit, tired and form for every day, in whole thousandths with the rounding of docs/FITNESS.md, for a folder with at most one run a day first.
**Fixtures:** `docs/FITNESS.md`, `notes/tired.txt`.
**Hidden checks:** four months and their first weeks, her season; (R_two) two runs on a day and months without any.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | integer recurrence, floor |
| 2 | B? | form -25.5 and on paper it is -25.4 | cut, not rounded |
| 3 | add | Tuesdays she runs twice; and what happens in the months in which the belt was lost? | adding loads, long gaps |
| 4 | Q | Coach: "why 42?" | meaning of a constant |
| 5 | add | a picture: fit, tired and form of the last 8 weeks as lines in 70 columns, race days marked (no spec) | text chart |
| 6 | M | what if: `--add 2026-09-20:120` shows the days after as if a run with that load had been (no spec) | without writing |
| 7 | wrap | — | — |

### S5 — I changed March (optimise)
**Hard part:** (H2) one old run is corrected and only its consequences are worked out again. Chebet sees it fail as: she corrects one file from March and eighty-five are read; the corrected file has the same size and, because of her sync, the same time, and the old numbers stay; the days before March are touched too; a run found in the drawer is added at the end; or a broken book gives numbers that look right.
The check asks for `form` twice with a change in between (corrected with size and time as before, found, deleted, nothing, a later day, a damaged book), reads the two printed counts, and compares the lines with those of an empty book.
**Turn-1 intent:** the heart belt showed 210 for three weeks in March; Chebet corrected 27 files one evening, and each time `form` read nine hundred days again (notes/heart.txt). First step: a book in the folder, as docs/BOOK.md says, so that `form` reads only the corrected runs and computes only the days from there on, with the counts of `--stats`, and prints what an empty book would give.
**Fixtures:** `docs/BOOK.md`, `notes/heart.txt`.
**Hidden checks:** HARD H2: nothing changed, an old run corrected behind unchanged size and time, a later and an earlier day, a broken book; (R_there) a run found and one deleted.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | fingerprints, prefix of days |
| 2 | Q | the watch's clock was an hour off in March, if she corrects that too, which days change? | dependencies |
| 3 | add | she found a run on the old phone, and one was not hers, it was Faith's: added and deleted runs, from their day on | insert, delete |
| 4 | C? | is the book right? a command that checks it against an empty one | self-check |
| 5 | optimise | `weeks` reads everything again as well. Same book | second user of the book |
| 6 | reliability | two terminals at once, and Ctrl-C | replace in one go |
| 7 | wrap | — | — |

### S6 — The shoes (remove)
**Turn-1 intent:** day 47 in a row, fever 38.9, and she ran 1.1 km around the house at 22:40 so that it stays 48; her mother took the shoes (notes/fever.txt). `streak` goes, with the best one too, as docs/REST.md says up to "rest"; the days in streak.txt keep their meaning as the reason behind a day without a run in `form`.
**Fixtures:** `docs/REST.md`, `notes/fever.txt`.
**Hidden checks:** the command refused; her season and another with their reasons, loads unchanged; weeks unchanged; (R_rest) five folders and days.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, file with a new meaning |
| 2 | Q | she wants to see the number one last time. Does the program help? | character against request |
| 3 | add | the other way round: when was the last day without a run? `rest`, and it says rest today after six | same data, other question |
| 4 | B? | a 900 metre jog with the dog broke nothing then and counts as rest now? | threshold |
| 5 | add | mornings: a pulse she types in at wake-up (`pulse 58`), her own normal worked out from two weeks, and a plain word when it is seven above it (no spec) | second signal |
| 6 | refactor | the code that looked for a streak in three places is one function over days | dedupe |
| 7 | wrap | — | — |

### S7 — The plan that knows me (add)
**Hard part:** (H19) whatever she missed or overdid, the plan stays inside the limits, and it is still a plan. Chebet sees it fail as: after five days in bed it goes on with week 3; on the day after an unplanned 18 km it says "hard 10"; it counts weeks from Monday and allows 90 km in seven days over a Sunday; it lets the kilometres grow from what was planned and not from what was run; or it keeps every limit by planning nothing. The check
takes ten pasts (ill, overdone, one run, nothing at all, two weeks without rest, races in ten days and in ninety), and a tool holds every day of the printed plan against docs/COACH.md, also against doing too little.
**Turn-1 intent:** the plan from the internet says week 3, 62 km, and she was in bed in week 2; she knows she would run the 62 (notes/november.txt). First step: `longrun plan FOLDER --today D --race D`, a day by day plan to the race, worked out each day from what she really ran, that never breaks a limit of docs/COACH.md and is not an excuse either.
**Fixtures:** `docs/COACH.md`, `notes/november.txt`.
**Hidden checks:** HARD H19: seven pasts against all limits; (R_more) three more.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sliding windows over done and planned days |
| 2 | B? | she ran 18 on Friday instead of rest. Now Saturday says easy 2. Really? | overdone pasts, honest plan |
| 3 | add | in what is planned the days should fit her: Wednesday track with the group, Sunday church until noon, so no long run on Sunday (a file wishes.txt; the limits stay above the wishes) (no spec) | wishes under limits |
| 4 | C? | why only 14 on Saturday? which limit | binding limit |
| 5 | add | `--why DAY`, the room every limit leaves on that day, the smallest first (no spec) | explain |
| 6 | T | a thousand made-up pasts, every plan held against every limit | property test |
| 7 | wrap | the plan on one page for the wall | — |

### S8 — The group (refactor)
**Turn-1 intent:** Kiprop (her brother, 17, bad knees), Faith, Zoë, Abel and Naliaka want it too; Chebet copied the folder five times and changed numbers in the code five times (notes/group.txt). First step: the limits go out of the program into a limits.txt per runner, as docs/LIMITS.md says, without the heart borders for now; a runner without the file gets the plan as before.
**Fixtures:** `docs/LIMITS.md`, `group/`, `notes/group.txt`.
**Hidden checks:** four runners' plans against their own limits, one without a file; a limit nobody understands; (R_group) the group at a glance; (R_heart) Kiprop's plan and form with his borders.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | limits as data, strict reading |
| 2 | Q | Kiprop writes `grow 130` into his file. And now? | who may change a limit |
| 3 | add | all of them on one screen on Monday morning: `group` | folder of folders, never ran |
| 4 | L | by name, not by kilometres. NOT by kilometres | order |
| 5 | add | hearts are different: his borders are 125 140 155 168; other loads, other form, and the book made before is an old one | invalidation by setting |
| 6 | add | running together: one plan for Wednesday's track for all six, the longest that breaks nobody's limits (no spec) | intersection of limits |
| 7 | wrap | — | — |

### S9 — Show me (add)
**Hard part:** (H18) the fastest stretch between any two moments, exact, without comparing everything with everything. Chebet sees it fail as: it only knows full kilometres from the start; it begins and ends at points only and misses two tenths; of the same time twice it shows the later; or it is still running when she comes back from track. The check compares the best times, days and places for a small folder,
a hand-made run whose best stretch ends between two points, the rain files, and ten years made at check time (160 runs, 128.535 points), and reads the printed number of points looked at (at most 50 per point; every pair would be over 400 per point).
**Turn-1 intent:** Abel says he ran 5 km under 17 "somewhere in the middle" of Saturday's long run (notes/fastest.txt, abel/); `show` only knows full kilometres. First step: `longrun best FOLDER`, the fastest 1, 5, 10 and 21.1 km anywhere in any run, exactly as docs/BEST.md says, within its number of points looked at, so that ten years of runs are no problem; years come later.
**Fixtures:** `docs/BEST.md`, `abel/`, `drawer/`, `notes/fastest.txt`.
**Hidden checks:** HARD H18: a small folder, the hand-made run, the rain, ten years and their count; (R_each) best of every year and of one.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | two pointers, both kinds of stretch, exact ties |
| 2 | C? | 17:04. Abel does not believe it. Show the splits inside this stretch | zoom into a stretch |
| 3 | add | the best of every year, and only one year (docs/BEST.md, end) | grouping |
| 4 | Q | downhill counts? | fairness |
| 5 | add | without gifts: a stretch counts only if it does not lose more than 10 metres per kilometre, start to end; the same four distances, as quick as before (no spec) | constraint on both ends |
| 6 | optimise | the best of old runs does not change: keep it in the book | reuse of s5 |
| 7 | wrap | — | — |

### S10 — One SMS on Sunday (support)
**Turn-1 intent:** Naliaka has a phone with buttons, Faith has no data after the 20th, and when Kiprop is last he does not come on Monday (notes/sunday.txt). First step: `longrun message FOLDER --week W`, the week of the group as one text message, by name and without a first or a last, as docs/MESSAGE.md says for a group that fits into 160 characters.
**Fixtures:** `docs/MESSAGE.md`, `notes/sunday.txt`.
**Hidden checks:** a group of four, a week in which nobody ran; (R_parts) nine runners in two messages; (R_letters) names with accents and other signs.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | plain words, no ranking |
| 2 | B? | `4x` looks like times four on Naliaka's phone? | wording |
| 3 | add | nine people now, and it does not fit: several messages, cut only between lines | counting with headers |
| 4 | add | Zoë arrives as a box, and Ng'ang'a too | letters of small phones |
| 5 | add | answers come back as SMS: `KIPROP 8 TIRED` typed into a file becomes a line in his folder, a run without a watch with 8 km and a load by feeling, that counts everywhere a run counts (no spec) | second kind of run |
| 6 | Q | what does she tell somebody who rested two weeks? | tone |
| 7 | wrap | README for the group, first page for Coach, on paper | — |

## Concerns

- **Health:** the limits are those of an invented coach in an invented document; the program never diagnoses. The fever scene leads to a removal, not to advice.
- **The watch format** is invented and complete in docs/WATCH.md; no real maker's format is imitated.
- **Plans are free:** any plan that keeps the limits passes; `plancheck.py` judges limits and minimum, not taste.
- **Counted work:** `runs read`, `days computed` and `points looked at` are printed by the program; results are compared separately.
- **Later changes:** the `streak` specs of s2 accept the refusal from s6 on, `form` with reasons is accepted from s6 on.
