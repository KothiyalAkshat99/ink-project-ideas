# sunhoard — runs the sun, the battery and the loads of one house in Bulawayo through power cuts: a simulator first, then a small controller with a deadline every second that survives its own death, rules from the refrigerator door, and a year planned from forecasts that lie a little (C, no web)

**Status:** more50 card #44 · **Domain:** home energy, small control systems · **Depth:** 5/5 · **Platform:** one C program built with CMake, text files in, text out; readings arrive on standard input; no network, no hardware needed ·
**Hard milestones:** H12@s3, H4@s5, H8@s7, H21@s9

**Persona:** Dumisani Sibanda, 62, he, Bulawayo, Zimbabwe. Dumisani spent thirty-four years with the instruments of a power station (invented) and retired with a pension that buys a battery every second year. He measures everything: his own clamp meter, his own light cell, his own books, in pencil. He wrote assembler for 8051s and C for protection relays, calmly and
with comments, and he expects to be told where a number was rounded. He is frugal: no library, no heap where an array will do, no file written that need not be. He explains how it was done in 1979 and then wants it better. What he is weak at is the rest of the house: he believes that a correct number settles a quarrel, gives his family an allowance of watt-hours, and has to be shown by a candle what that
means; and he would rather extend a thing than throw it out.

**Why now:** eighteen hours without ZESA yesterday, fourteen today; the panels are on the roof since March and everything is switched by hand, mostly too late. The secondhand battery will not survive another winter of that.

**What exists:** Home Assistant and Node-RED switch loads by rules that the owner must keep consistent himself; Victron's and OpenEMS's controllers are made for their own hardware; PVsyst and SAM simulate years but control nothing. None of them runs the same rules on paper first, guarantees the slowest second, says which two household rules contradict each other, or keeps its relay history byte for byte through a dying memory card.

**Place, concretely:** Bulawayo shapes it in five ways. (1) ZESA comes for some hours, at night or at noon, and the announced cuts are right most of the time. (2) The battery is secondhand lead, then lithium bought with savings; taking lead below half ruins it. (3) Kettle, iron and geyser together are more than the inverter carries, and the geyser is the great eater. (4) Water comes from a borehole pump that needs sun. (5) In October the dust of the Kalahari settles on the panels. The power station, the family and all measurements are invented.

## Stack

**Language / toolchain:** C (C17, GCC 13), CMake 3.28 and Ninja, the C library and nothing else. One binary `build/sunhoard`; tests with CTest.

| Package | Why | From |
|---|---|---|
| — | nothing | — |

**Size:** days of 1440 minutes, readings of days at one per second, years of 8760 hours.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | one C program, no hardware: the meter is a small seeded tool |
| Assets | PASS | Dumisani's house by hand, days, rules, years and October's log from `gen/make.py` |
| Testable objectively | PASS | whole numbers and fixed rounding for days; counted steps and kept entries for the controller; plans are lived through again by a separate tool |
| Reachable | PASS | `gen/ref.py` does all ten sessions; its plans need 27 to 32 % fewer points than the better simple way, plain greedy ones 10 to 30 %; 5 % are asked |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/DAY.md`, `docs/ZESA.md`, `house.txt`, `days/`, `notes/why.txt` | the minute as he wants it counted; ZESA and the inverter; the house; three days | s1 |
| `docs/SHED.md`, `house-ranks.txt`, `notes/sunday-evening.txt` | ranks, shedding, rest | s2 |
| `docs/CONTROL.md`, `house-controller.txt`, `notes/under-the-stairs.txt` | guards over windows of readings; what a step is | s3 |
| `docs/ASK.md`, `house-rooms.txt`, `notes/ironing.txt` | can, when, allowances | s4 |
| `docs/POWERLESS.md`, `notes/box-died.txt` | what must survive; the cheap card | s5 |
| `docs/LIGHT-HAND.md`, `house-wait.txt`, `notes/homework.txt` | allowances that only inform; better times | s6 |
| `docs/WORDS.md`, `door/rules.txt`, `notes/door.txt` | rules in words, clashes, stronger rules | s7 |
| `docs/BATTERY.md`, `new-battery/`, `notes/lithium.txt` | a battery described in a file | s8 |
| `docs/YEAR.md`, `year/`, `notes/noon.txt` | the hourly year, points, three ways | s9 |
| `docs/LEARN.md`, `october/readings.csv`, `notes/dust.txt` | four days of measurements | s10 |

Check-time only (`check_inputs/`): seeded houses, days and rule lists; `tools/meter.py`, which makes readings of any length from a seed; three years (`s9`) and `tools/yearcheck.py`, which lives through a plan; three logs with known dust and capacity (`s10`).

## Product thinking

**Vision.** First on paper, then under the stairs. The same house file is simulated for a day, controlled for a second and planned for a year, and every answer can be followed with a pencil.

**Who uses it.** Dumisani with his books; MaNcube, who asks whether she can iron; Thando with her homework; the box, which nobody looks at.

**Core model.** `House` (battery, inverter, loads, ranks), `Minute` (what is on, what ran, what is stored, in whole watt-minutes), `Guard` (a window of readings and a limit), `Kept` (what the box needs to go on), `Rule` (a box of minutes by battery percent), `Year` (hours, forecast, jobs, points).

**Hard cores.**
- Lowest, highest and average over long windows with a limit for the worst second, not the usual one (H12).
- A controller that dies anywhere, on a card that loses the end of the last file, and whose history shows no trace of it (H4).
- Rules in words, and all pairs that contradict each other found before the house finds them, with the first moment (H8).
- A plan from lying forecasts that beats the two sensible habits in years it has not seen (H21).

**Planted clashes (X).**
- **X1 (s1 → s8): lead is everywhere.** "Half" and "85 of 100" are the rule in s1; seven sessions later they are one battery among others, and the old house must print the same lines.
- **X2 (s3 → s5): readings live in memory.** The windows of s3 are arrays; s5 needs them back after a death, from something at most 300 seconds old.
- **X3 (s4 → s6): peace by allowance.** He asks for it himself; after the candle it goes, and the old lines only inform.
- **X4 (s2 → s7): order by rank against rules in words.** A rank can shed what a rule wants on; the rules say so openly instead.

**Done at month 10.** A day can be tried on paper, the box has not missed a second or a switching, the door's rules do not contradict each other, the lithium battery is a file, the geyser runs when the year says so, and it was the dust.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | A day on paper (add) | — | the minute, the battery, dark minutes; bad lines; ZESA and the inverter |
| 2 | The fridge last (add) | — | ranks and shedding; a log; a compressor that rests |
| 3 | The box under the stairs (optimise) | H12 | guards over windows, a limit per second; half a day |
| 4 | Can I iron now (support) | — | yes or no with a reason; the earliest start; allowances |
| 5 | Tuesday, 3:12 (reliability) | H4 | going on after death; fewer writes |
| 6 | A candle (remove) | — | allowances switch nothing; better times instead |
| 7 | The refrigerator door (add) | H8 | rules in words; what holds now; stronger rules |
| 8 | Lithium (refactor) | — | the battery becomes a file; limits and steps |
| 9 | Before tomorrow (add) | H21 | a year, two habits and a plan |
| 10 | Dust (support) | — | what panels and battery really give; hanging meters |

Shape: pencil and paper (s1), a dark Sunday (s2), a box that became slow (s3), his wife's only question (s4), a box that died (s5), a candle (s6), his wife's rules (s7), a new battery (s8), a year of books (s9), and October's dust (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — A day on paper (add)
**Turn-1 intent:** Dumisani wants a program to run his solar house through ZESA's power cuts, and before it may switch anything he wants to see a day on paper, as they did at the power station. It is sunhoard, in C with CMake, nothing but the C library. First step: `sunhoard day HOUSE DAY` for house.txt and days/monday.txt, the battery at every full hour and the dark minutes, counted in whole watt-minutes by the rules of docs/DAY.md; without ZESA for now.
**Fixtures:** `docs/DAY.md`, `docs/ZESA.md`, `house.txt`, `days/`, `notes/why.txt`.
**Hidden checks:** his Monday; three seeded houses and days (lead below half, sun in a dark minute, full battery); (R_bad) four kinds of bad line; (R_zesa) Tuesday and two days with ZESA, charger and an inverter that trips.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | whole numbers, rounding down, floor |
| 2 | C? | his pencil says the battery is at half at 22:34; show him that minute and the one after | explain one minute |
| 3 | add | a typing mistake in a house file burns a house: every bad line stops it, file, number, exit code 2 | strict input |
| 4 | Q | why watt-minutes and not floating point? he knows, he wants to hear it | reasoning |
| 5 | add | now ZESA: carries the loads, charges the battery, is bought; and without it the inverter trips (docs/ZESA.md) | second source, order of rules |
| 6 | T | one day worked out by hand, sixteen minutes of it, as a test | hand-made oracle |
| 7 | wrap | README with Monday | — |

### S2 — The fridge last (add)
**Turn-1 intent:** Sunday 21:10 the house went dark with the iron, the TV and the fridge together, and only the fridge matters (notes/sunday-evening.txt). First step: loads with ranks, and ranks that are shed below one battery level and come back at a higher one, in `sunhoard day`, as the first part of docs/SHED.md says; house-ranks.txt has the ranks he wants.
**Fixtures:** `docs/SHED.md`, `house-ranks.txt`, `notes/sunday-evening.txt`.
**Hidden checks:** three days with shedding, one with ZESA; a house without ranks as before; (R_log) every change with its minute; (R_rest) two days and the Sunday with a compressor that waits.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | two levels, states |
| 2 | B? | at 60 % the TV goes on and off every minute | between the levels nothing changes |
| 3 | add | he wants to see it in the books: `--log`, each change with its minute, before the table | events in order |
| 4 | M | two houses, one day, side by side: which would have been darker (no spec) | compare |
| 5 | add | the fridge's compressor must not start right after it stopped: rest, whatever stopped it (docs/SHED.md, "Rest") | memory per load |
| 6 | C? | it waited at 18:10; who switched it off at 18:08? | trace a cause |
| 7 | wrap | — | — |

### S3 — The box under the stairs (optimise)
**Hard part:** (H12) every second is a deadline, so the slowest tick counts, not the average. Dumisani sees it fail as: the box is quick all morning and then, when the volts fall after an hour of rising, it walks through thousands of readings in one second; after the meter has slept it throws away an hour of readings one by one; with a window of twelve hours everything gets slower; or the memory grows with the days.
The check feeds 50.000 to 60.000 seeded readings with clouds and sleeps, compares every switching with the exact one, and reads the printed worst tick and the entries kept (at most 120 steps per guard and tick, the reference needs about 20) and the peak memory. A queue that is quick on average only fails.
**Turn-1 intent:** his first box kept all readings in a list and after two days needed four seconds for one second (notes/under-the-stairs.txt). First step: `sunhoard control HOUSE < readings`, the guards of house-controller.txt over the last minutes of volts and sun, each switching printed at once, exactly as docs/CONTROL.md says, within its limits for steps per tick and for what is kept, shown by `--stats`.
**Fixtures:** `docs/CONTROL.md`, `house-controller.txt`, `notes/under-the-stairs.txt`.
**Hidden checks:** HARD H12: a list worked out by hand, two long streams, their worst tick and entries; (R_long) six guards with windows up to twelve hours.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | bounded worst case, exact average |
| 2 | Q | what is the worst second it can meet? he wants the readings that cause it | adversarial input |
| 3 | add | windows of half a day, and the highest as well as the lowest; same limits | no growth with the window |
| 4 | M | he wants to change a limit while it runs: the house file is read again on a line `reload` in the readings, without losing the windows (no spec) | live change |
| 5 | add | `--watch`: instead of only switchings one line a minute with volts, sun, what is on, and how much of the limit the worst tick used (no spec) | bounded reporting |
| 6 | T | a test that builds the worst second itself | regression on steps |
| 7 | wrap | — | — |

### S4 — Can I iron now (support)
**Turn-1 intent:** his wife MaNcube does not want graphs, she wants to know whether she can iron now, forty minutes, and whether the lights will last (notes/ironing.txt). First step: `sunhoard can HOUSE DAY LOAD MINUTES --at HH:MM`, yes with the battery at the end of the day, or no with the first thing that goes wrong, as the first part of docs/ASK.md says.
**Fixtures:** `docs/ASK.md`, `house-rooms.txt`, `notes/ironing.txt`.
**Hidden checks:** six questions with yes, shedding, ZESA and the inverter; an unknown load; (R_when) four earliest starts; (R_allow) three days with rooms and allowances (after s6 the informing form passes too).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | day with and without, first difference |
| 2 | B? | it says no, dark at 22:35, and it is dark then anyway | compare, not judge |
| 3 | add | and if not now, when? `when`, the earliest whole ten minutes | search |
| 4 | L | the answers in a size MaNcube can read without glasses, and no percent sign | plain words |
| 5 | add | peace in the house: each room its allowance in watt-hours, then its loads are off (docs/ASK.md, "Allowances") | per-room counting |
| 6 | Q | how much is one kettle, in minutes of Thando's lamp? | relation |
| 7 | wrap | a card for the kitchen wall | — |

### S5 — Tuesday, 3:12 (reliability)
**Hard part:** (H4) the box dies with the house, at any second, and its cheap card loses the end of the file written last. Dumisani sees it fail as: after the power is back the geyser is "switched on" a second time, or stays on because the box thinks it is off; a switching is missing in relays.log, or half of one is in the middle; the kept state is torn and the box starts from nothing. The check runs the controller in up to ten lives over one stream, dies
at chosen seconds, also in the second of a switching and in the first minutes, shortens the last written file by up to 512 bytes, and compares relays.log byte for byte with that of a box that never died. Keeping one file only fails four specs.
**Turn-1 intent:** Tuesday 3:12 the box went dark with everything else, and at 5:40 it started from zero with a corrupt card and a geyser that had been on all the time (notes/box-died.txt). First step: `sunhoard control HOUSE --keep FOLDER` goes on after any death as if nothing had been, with relays.log as the complete history, under the conditions of docs/POWERLESS.md; the wear of the card comes later.
**Fixtures:** `docs/POWERLESS.md`, `notes/box-died.txt`.
**Hidden checks:** HARD H4: one death, nine deaths, nine torn files, deaths in the first minutes and at switchings, a busy house with a lost end of relays.log; (R_files) files written.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | two copies, checksums, replaying 300 seconds |
| 2 | Q | which file is written last, at every moment? he wants it as a list | order of writing |
| 3 | optimise | the card dies of writing: count the files written, and stay under 3000 a day | batching within 300 s |
| 4 | T | kill it after every single write of one hour, each time going on | systematic deaths |
| 5 | add | after a long death (more than the meter repeats) it should say so: one line with from and until in a file of its own, and begin its windows anew (no spec) | honest gap |
| 6 | C? | if both copies are gone, what does it do to the geyser? | safe start |
| 7 | wrap | — | — |

### S6 — A candle (remove)
**Turn-1 intent:** Thando sat in the dark over her mathematics because "study" had used its watt-hours, with the battery at 81 %, and MaNcube put a candle next to her without a word (notes/homework.txt). The allowances stop switching anything off, everywhere; what old house files say about them is only information at the end of `day`, as the first part of docs/LIGHT-HAND.md says.
**Fixtures:** `docs/LIGHT-HAND.md`, `house-wait.txt`, `notes/homework.txt`.
**Hidden checks:** three days with the informing lines; an old house file; `can` without allowances; (R_tips) four days of better times.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | remove a behaviour, keep the lines |
| 2 | B? | `when` still avoids the time after the allowance was used | leftovers |
| 3 | add | instead of forbidding, a better time: `tips` for loads that can wait (docs/LIGHT-HAND.md, end) | search per stretch, order of wishes |
| 4 | C? | the pump better at 23:00? nobody pumps at 23:00 | a wish it does not know |
| 5 | add | quiet hours for loads that can wait, and tips that respect them (no spec) | constraint |
| 6 | refactor | the counting per room goes out of the minute and is done from the log of what ran | untangle |
| 7 | wrap | — | — |

### S7 — The refrigerator door (add)
**Hard part:** (H8) rules in words, read exactly, and every contradiction found before it happens. Dumisani sees it fail as: numbers 3 and 7 clash only below 30 % and it says nothing, or it reports two rules that never meet because one ends where the other begins; a rule past midnight is cut in two and half of it forgotten; "only ... when" is turned round wrongly; or of three bad lines it names one. The check
compares all clashes, with their first minute and lowest battery, for MaNcube's door and for three seeded lists of up to 34 rules, one list that only looks contradictory, and one with four lines that are no rules.
**Turn-1 intent:** MaNcube has written the rules of the house on the refrigerator door, in words, and two of them cannot both be kept; she says the program should have noticed (notes/door.txt, door/rules.txt). First step: `sunhoard rules FILE` reads them and names every clash with its first moment, or every line it does not understand, as docs/WORDS.md says up to "Now".
**Fixtures:** `docs/WORDS.md`, `door/rules.txt`, `notes/door.txt`.
**Hidden checks:** HARD H8: the door, three seeded lists, no clashes, four misunderstood lines; (R_now) six moments; (R_strong) a list with strong rules, three moments.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | language, regions of minute and battery |
| 2 | B? | 2, 5 and 6 together clash? he sees only pairs | together rules need three |
| 3 | add | what holds at half past six with 40 %? `now`, each load with the number of its rule | reasons |
| 4 | Q | MaNcube: which of my rules never does anything? | a rule covered by others |
| 5 | add | some rules are stronger, she puts an exclamation mark behind them | two levels, giving way |
| 6 | add | the simulator lives by the door: `day HOUSE DAY --door FILE`, rules before ranks, clashes as free (no spec) | one engine |
| 7 | T | every moment of a day by every percent, tried one by one, against the quick way | brute force as oracle |
| 8 | wrap | — | — |

### S8 — Lithium (refactor)
**Turn-1 intent:** the new battery is lithium and may go down to 10 %, and in the code "50" stands in nine places and "85" in six (notes/lithium.txt). First step: the battery moves into a file that the house file names, with capacity, lowest and stays, as docs/BATTERY.md says, used by everything that works out a day; a house with the old line and one with lead in a file print exactly what they printed before.
**Fixtures:** `docs/BATTERY.md`, `new-battery/`, `notes/lithium.txt`.
**Hidden checks:** lead from a file and the old line, with log, ZESA and `can`, as before; (R_limits) lithium on three days with its limits and steps, a battery with three steps, tips.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one place, same output |
| 2 | C? | is there any 50 left? he will search himself | leftovers |
| 3 | add | it does not take more than 2500 W, gives no more than 3000, and near full it takes it unwillingly: limits and steps | spill after losses, dark by limit |
| 4 | Q | is it worth it to keep the lead battery as a second one? | think before building |
| 5 | add | two batteries: the second is used only when the first is at its lowest, and filled only when the first is full (no spec) | ordered stores |
| 6 | refactor | `can`, `when` and `tips` ask one function for a day, not three copies of the minute | dedupe |
| 7 | wrap | — | — |

### S9 — Before tomorrow (add)
**Hard part:** (H21) a plan made at midnight from forecasts that lie, better than habit over a whole year. Dumisani sees it fail as: it is good in the year it was tuned on and no better than noon in another; it heats at six because ZESA promised to be there and was not; it saves points by not heating at all and pays 3000 each time; or it is excellent because it looked at what really happened. The check lives
through three seeded years with the printed plans, recomputes the points with its own tool, and asks for at least 5 % fewer than the better of "early" and "noon" (the reference reaches 27 to 32 %); then it changes everything that happens from a certain day on, and the plan up to that day must stay the same.
**Turn-1 intent:** a year of books says that heating water at noon is better than at five, but not on cloudy days, and not when ZESA is there at six and gone at nine (notes/noon.txt). First step: `sunhoard year FOLDER --way early|noon|plan` as docs/YEAR.md says, the two simple ways exactly, and a plan for each day made at midnight from the forecast and the past that needs clearly fewer points over the year in year/.
**Fixtures:** `docs/YEAR.md`, `year/`, `notes/noon.txt`.
**Hidden checks:** HARD H21: both simple ways to the point, three unseen years with at least 5 % fewer; (R_blind) two altered futures.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | planning under uncertainty, points |
| 2 | C? | how does he know it did not look at tomorrow? he asks for a proof, not a promise | causality |
| 3 | add | why did it heat at 13 on day 41? `--why DAY`: the starts it compared and what it expected of each, in points (no spec) | reasons for a plan |
| 4 | Q | how wrong is the weather service, in his numbers? | error of the forecast |
| 5 | add | the two liars are not equal: it keeps its own books on how often forecast and ZESA were right, by hour, and uses them from then on; show the gain over the year (no spec, the 5 % must stay) | learning from the past |
| 6 | T | a year without clouds and one without ZESA, where the best plan is obvious | sanity years |
| 7 | wrap | a page for his book: three ways, three years | — |

### S10 — Dust (support)
**Turn-1 intent:** October, the panels look brown, and the battery is eleven months old; Dumisani cut ZESA off for four days and wrote down every minute (notes/dust.txt, october/readings.csv). First step: `sunhoard learn HOUSE READINGS`, what the panels give of what they should and what the battery really holds, within 2 and 4 in 100, as docs/LEARN.md says.
**Fixtures:** `docs/LEARN.md`, `october/readings.csv`, `notes/dust.txt`.
**Hidden checks:** two logs with known dust and capacity within 2 and 4 %; (R_glitch) a log in which the meter hangs in many minutes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | estimating from measurements |
| 2 | B? | near noon the panels give less than at ten. Dust does not know the time | charger holds back when full |
| 3 | reliability | the meter hangs some minutes and writes 0 or ten times too much; they must not count, and he wants to know how many there were | outliers |
| 4 | Q | how sure is it? with only the first day, and with all four | spread |
| 5 | add | he washes the panels on Saturday: before and after in one log, find the day by itself and say what washing gained (no spec) | change point |
| 6 | support | the numbers go into the house file with the date and the old ones stay as a remark | careful edit of his file |
| 7 | wrap | what the house can do now, one page, for whoever looks after it when he is not there | — |

## Concerns

- **No real hardware:** it is a simulator and a controller that reads numbers and prints switchings; nothing is wired, no advice about mains is given.
- **Real names:** ZESA is the public supplier and is only "there" or "not there"; the power station, people and measurements are invented.
- **Counted steps:** the program counts itself; the rule says what a step is, the switchings are compared separately, and peak memory is measured from outside.
- **Free planning:** any method may be used in s9; points are recomputed from the printed plan. The reference is a few lines of search over each day's starts with three guesses of the sun.
- **Later changes:** s4's specs with allowances accept the informing lines from s6 on.
