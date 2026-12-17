# swarmgrid — ways for many robots, and how good they are (C#, .NET 8, terminal)

**Status:** more50 #25 · **Domain:** robotics, search, planning · **Platform:** .NET console program; no network, no windows · **Hard milestones:**
H19@s3, H18@s5, H2@s7, H21@s9

**Persona:** Obinna Ezeudu, 29, he, Enugu. He writes the software between the warehouse system and the robots in a hall in Emene. He works systematically, numbers his points and draws
aisles on squared paper; the first thing he does with anything new is to put two robots nose to nose. He knows graphs and shortest ways well, has read about planning for many robots and never written it.
He does not trust "it works": he wants a number, and how far that number is from the best. Dry and friendly, except about the chief, who wants "his" robot to be first.

**Why this tool:** the bought system reserves whole aisles, and eleven robots wait for one. He wants to see what is possible with the same robots, try floors and teams of his own, and bring a plan with a number to the meeting.

**What exists:** libMultiRobotPlanning (MIT), the solvers around the MAPF benchmarks (EECBS, LaCAM; research licences or MIT) and OR-Tools (Apache 2.0) solve pieces of this in C++. None repairs a running plan with the fewest changed ways,
none speaks of closings, arrows and orders in his small files, and there is nothing of the kind for .NET.

## Stack

.NET 8, base library only: `PriorityQueue`, `HashSet`, records. Hand-written: the reading of floors, search in space and time, the planner for many, the assignment of orders, the bound, the shift. A console project as test runner.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | dotnet only, no restore from a server needed |
| Assets | PASS | small text files, seeded |
| Testable | PASS | a plan can be walked by a program that does not know how it was made; the best plans and the smallest repairs were confirmed by a second, different search |
| Reachable | PASS | `gen/refgrid.cpp` passes every check in under 10 s each session; nine deliberate mistakes are caught (list under Concerns) |
| Size | PASS | about 0.1 MB |

## Assets

See `assets/swarmgrid/ASSETS.md`. His folder: `docs/` (a page per topic, they arrive with their session), `floors/`, `teams/`, then `orders/`, `plans/`.

## Product thinking

**Vision.** A floor, a team, some orders, and a plan that can be defended: nobody meets anybody, and this is how far it is from the best.

**Core model.** `Floor` (squares, closings, arrows), `Robot` (start, squares to visit), `Way` (square per time), `Plan` (ways, steps), `Meeting`, `Order`, `Bound` (what has been proved).

**Planted clashes.**
- **X1 (s1 → s3):** everybody for himself is a search over squares; together it is one over squares and times, and an arrived robot is still there.
- **X2 (s1 → s4):** distances are the same there and back until the arrows come.
- **X3 (s3 → s5):** any plan that works, found one after the other, is not a first step towards the best one.
- **X4 (s5 → s7):** the best new plan changes half the team; the fewest changes may need a robot that was never in the way.
- **X5 (s6 → s8):** `first` lives in the planner and in the team file, and old files keep the mark.

**Done at month 10.** Three hours of orders planned for the whole hall, with waiting times; any plan checked, pictured, repaired and measured against what is possible.

**Prompt guards.** No packages, no internet, no window. All moves at the same speed, one square per step.

**Test surface.** `swarmgrid alone|plan FLOOR TEAM --out PLAN [--best | --within W] [--stats]`; `meets PLAN`; `show PLAN --at T`; `assign FLOOR TEAM ORDERS --out TEAM`; `repair PLAN --broken NAME@T --out PLAN`;
`shift FLOOR TEAM ORDERS --out PLAN --log LOG`. Floors with `.closed`.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **Everybody for himself** (add) | — | Obinna writes software for robots in a warehouse hall in Enugu where the aisles are one robot wide. Before he plans anything he wants to see the trouble: every robot takes its shortest way as if it were alone, and then a list of who runs into whom. A C# program, `swarmgrid`, .NET 8 without packages: `swarmgrid alone floors/small.txt teams/monday.txt --out alone.txt`, then `swarmgrid meets alone.txt`. The files are in docs/FLOOR.md, the two commands in docs/ALONE.md; notes/hall.txt is what he saw on his first day. | density of a plan; picture; playback from keys | `docs/FLOOR.md`, `docs/ALONE.md`, `floors/small.txt`, `teams/monday.txt`, `notes/hall.txt` |
| 2 | **Who takes what** (add) | — | so far the team file says who goes where, and he typed that himself, at random. In the hall it is different: there are orders, from one square to another, and somebody has to decide who takes which. The old system gives each order to the nearest robot and later ones get whatever is left. He wants the split in which all ways together are shortest: `swarmgrid assign floors/hall.txt teams/hall-12.txt ORDERS --out new.txt`, docs/ORDERS.md. First for the case that there are enough robots. | unequal sides; price of another choice; forbidden pairs | `docs/ORDERS.md`, `orders/tuesday.txt`, `floors/hall.txt`, `teams/hall-12.txt` |
| 3 | **Nobody meets anybody** (add) | H19 | now together. `swarmgrid plan floors/small.txt teams/monday.txt --out plan.txt` should give a plan in which nobody ever meets anybody, by the two rules that `meets` already uses. He has seen programs that plan one robot after the other, and he knows the corner where that breaks: floors/pocket.txt with teams/pocket.txt, behind the cold room, where two stood nose to nose twice in June. docs/TOGETHER.md has what it prints. | no way at all; reading a plan; given ways | `docs/TOGETHER.md`, `floors/pocket.txt`, `teams/pocket.txt`, `teams/hall-25.txt` |
| 4 | **The real floor** (reliability) | — | he took the plan for floors/emene.txt into the hall and it was wrong after eight steps. There is a cleaning machine that blocks the middle for a while every morning, from step 40 there is a new shelf, and Kelechi has painted arrows on two aisles. None of that is in the floor. docs/CLOSED.md is how he wrote it down, in a file next to the floor, emene.closed. `alone` and `plan` have to go by it; a floor without such a file stays as it is. | old plans on a new floor; experiments with floors; a state that runs out | `docs/CLOSED.md`, `floors/emene.txt`, `floors/emene.closed`, `teams/emene.txt` |
| 5 | **As good as it gets** (optimise) | H18 | at the meeting somebody asked whether 420 steps is good, and he had no answer. He wants to know the best plan there is, proved and not hoped, at least for small rooms: `swarmgrid plan floors/rooms/room-1.txt teams/rooms/room-1.txt --best --stats`. docs/BEST.md says what is counted and how much it may be. There are six rooms, the sixth took his own attempt with all robots at once a whole night, and then the memory was full. | better lower bounds; all solutions of a size; another aim | `docs/BEST.md`, `floors/rooms/room-1.txt`, `teams/rooms/room-1.txt`, `floors/rooms/room-6.txt`, `teams/rooms/room-6.txt` |
| 6 | **The chief's robot** (support) | — | the chief wants two robots to be first, ama and zainab, because they bring the parcels for the customers who shout. He has argued and lost. A mark in the team file, `ama!`, and such a robot takes its shortest way and waits for nobody; the others arrange themselves around it. docs/FIRST.md, and teams/first.txt is his team with the two marks. `plan` should do that now; without a mark nothing changes. | an order among them; price of a wish; deadlines | `docs/FIRST.md`, `teams/first.txt` |
| 7 | **Efe stands still** (reliability) | H2 | on Thursday, at step 14, obi's wheel blocked, dust, and he stood in the aisle. Everybody stopped. They could have gone on, but nobody could say who has to go another way, and every new way has to be sent over a radio that swallows half of it, with Kelechi running after the robot. So: `swarmgrid repair plans/thursday.txt --broken obi@14 --out after.txt`, and as few changed ways as possible, the fewest and not just few. docs/BROKEN.md has the rest. | impossible, with a name; weak spots of a plan; events over time; differences between plans | `docs/BROKEN.md`, `plans/thursday.txt` |
| 8 | **Nobody is first** (remove) | — | by November fifteen of twenty robots are first, because every head of a department wanted the same as the chief, and the plan for teams/november.txt is seventy steps longer than without any mark. He took the two numbers to the meeting and nobody said a word. So `first` goes, altogether. Old team files with the mark must stay readable, the robots in them are like all others, and one line says so, docs/NOFIRST.md. | weighted sums; one search; cleaning up files | `docs/NOFIRST.md`, `teams/november.txt` |
| 9 | **Good enough, and how good** (optimise) | H21 | Christmas. There will be fifty and sixty robots on the new floor, floors/big/, and `--best` would still be running at Easter. He does not need the best plan. He needs one that is at most a tenth longer than the best, and a number that proves it, because he will be asked: `--within 1.1`. docs/FAST.md has what it prints, how he will check the promise, and how much may be looked at. | better over time; sharing distances; capacity of a floor | `docs/FAST.md`, `floors/big/big-1.txt`, `teams/big/big-1.txt`, `floors/big/big-2.txt`, `teams/big/big-2.txt` |
| 10 | **A whole shift** (add) | — | all plans so far begin with everything known. In the hall orders drop in one after the other, and nobody knows the next one. orders/shift.txt has the first three hours of a Thursday with the times, sixty orders for ten robots: who takes what, the ways, and those who have nothing to do must not stand in the way. `swarmgrid shift floors/hall.txt teams/shift.txt orders/shift.txt --out shift-plan.txt --log log.txt`, docs/SHIFT.md. The best is not needed here, but nobody should wait for ever. | experiments with parking; breakdown and orders together; why something was slow; cost per step | `docs/SHIFT.md`, `orders/shift.txt`, `teams/shift.txt` |

Shape: see the trouble first (everybody for himself), hand out the work, then the first hard beat; the real floor with its machine and arrows; the best plan; the chief's wish; a breakdown; the chief's wish taken back, with numbers;
fifty robots and an honest bound; and a whole shift.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Everybody for himself (add)
**Turn-1 intent:** Obinna writes software for robots in a warehouse hall in Enugu where the aisles are one robot wide. Before he plans anything he wants to see the trouble: every robot takes its shortest way as if it were alone, and then a list of who runs into whom. A C# program, `swarmgrid`, .NET 8 without packages: `swarmgrid alone floors/small.txt teams/monday.txt --out alone.txt`, then `swarmgrid meets alone.txt`. The files are in docs/FLOOR.md, the two commands in docs/ALONE.md; notes/hall.txt is what he saw on his first day.
**Fixtures:** `docs/FLOOR.md`, `docs/ALONE.md`, `floors/small.txt`, `teams/monday.txt`, `notes/hall.txt`
**Hidden checks:** shortest ways on two floors with several squares to visit, checked step by step; lists of meetings for plans that cross, change places and drive over somebody who has arrived; (turn 4) the picture.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading, shortest ways, meetings |
| 2 | B? | two of them change places and the list is silent | `between` |
| 3 | add | where does it hurt: the floor with the busiest squares as darker signs, for one plan or several together, and the five worst squares with who is there when (no spec) | density of a plan |
| 4 | add | he wants to see one moment, `show`, docs/SHOW.md | picture |
| 5 | add | and all moments one after the other in the terminal, a step per half second, stop and back with keys; the same from a file with keys, and the screens written to a file, so that it can be tried without sitting there (no spec) | playback from keys |
| 6 | Q | why is it no meeting when one moves onto the square another leaves (explain only) | the rule |
| 7 | wrap | README: the files and the first two commands | — |

### S2 — Who takes what (add)
**Turn-1 intent:** so far the team file says who goes where, and he typed that himself, at random. In the hall it is different: there are orders, from one square to another, and somebody has to decide who takes which. The old system gives each order to the nearest robot and later ones get whatever is left. He wants the split in which all ways together are shortest: `swarmgrid assign floors/hall.txt teams/hall-12.txt ORDERS --out new.txt`, docs/ORDERS.md. First for the case that there are enough robots.
**Fixtures:** `docs/ORDERS.md`, `orders/tuesday.txt`, `floors/hall.txt`, `teams/hall-12.txt`
**Hidden checks:** the smallest sum for seven orders and two teams, every line consistent with the new team file; (turn 3) fourteen and thirty-three orders, more than robots, with the list of those left.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | assignment with the smallest sum |
| 2 | B? | his own pencil split for three orders is two steps better | nearest first is not best |
| 3 | add | Tuesday has fourteen orders for twelve robots: which two wait, as docs/ORDERS.md says | unequal sides |
| 4 | add | the chief asks why ama did not get the order next to her: for an order and a robot say what the sum would be if she had it, and who would have to take what instead (no spec) | price of another choice |
| 5 | M | some orders are heavy and only four robots can carry them, and bisi cannot go into the cold room: a file with who can do what, and an order nobody can do is named (no spec) | forbidden pairs |
| 6 | Q | smallest sum, or the last one done as early as possible, is that the same (explain only) | two aims |
| 7 | wrap | README: orders | — |

### S3 — Nobody meets anybody (add)
**Hard part:** the ways are found in space and time together, and no order of the robots, one after the other, is always enough: somebody has to make room for somebody who comes later, and go back. Obinna sees it fail as: the corner behind the cold room has "no plan"
although he can push two coins past each other on paper; twenty-five robots and somebody drives over one that arrived long ago; two change places in a one-wide aisle. The check walks every plan with a program of its own, from two robots to thirty, square by square and step by step.
**Turn-1 intent:** now together. `swarmgrid plan floors/small.txt teams/monday.txt --out plan.txt` should give a plan in which nobody ever meets anybody, by the two rules that `meets` already uses. He has seen programs that plan one robot after the other, and he knows the corner where that breaks: floors/pocket.txt with teams/pocket.txt, behind the cold room, where two stood nose to nose twice in June. docs/TOGETHER.md has what it prints.
**Fixtures:** `docs/TOGETHER.md`, `floors/pocket.txt`, `teams/pocket.txt`, `teams/hall-25.txt`
**Hidden checks:** HARD H19: plans for 2, 3, 4, 12, 25 and 30 robots, in corners where one has to step aside and go back, walked by a separate program: no shared square, no change of places, everybody at all his squares and staying at the last; (turn 3) a robot that is walled in.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | planning for many, making room |
| 2 | B? | ngozi has arrived and efe drives over her | arrived is not gone |
| 3 | support | chidi stands behind a wall and the program searches through lunch: it should say who, exit code 2 | no way at all |
| 4 | add | which of them pays: for every robot how long it waits and how long its detour is, for whom, and the plan as lines over time for one aisle on paper (no spec) | reading a plan |
| 5 | add | he wants to try it by hand: move one robot's way himself in a file, the others fixed, and the program plans only around it (no spec) | given ways |
| 6 | C? | two plans for the same files are not the same | choices that depend on luck |
| 7 | Q | does his corner have a name in the books (explain only) | background |
| 8 | wrap | README: how it plans, with the corner as an example | — |

### S4 — The real floor (reliability)
**Turn-1 intent:** he took the plan for floors/emene.txt into the hall and it was wrong after eight steps. There is a cleaning machine that blocks the middle for a while every morning, from step 40 there is a new shelf, and Kelechi has painted arrows on two aisles. None of that is in the floor. docs/CLOSED.md is how he wrote it down, in a file next to the floor, emene.closed. `alone` and `plan` have to go by it; a floor without such a file stays as it is.
**Fixtures:** `docs/CLOSED.md`, `floors/emene.txt`, `floors/emene.closed`, `teams/emene.txt`
**Hidden checks:** shortest ways for twelve and sixteen with waiting for the machine and the right way round the arrows; plans together, walked; a floor without the file; (turn 3) `meets` on a plan from before the arrows.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | time windows, one-way moves, distances there and back |
| 2 | B? | efe goes to where the shelf will be and parks there | closings after arrival |
| 3 | add | `meets` should say it too, for plans he made before: closed and wrong way | old plans on a new floor |
| 4 | add | are the arrows good: try every aisle with an arrow to the left, to the right and without, for a given team, and list what each changes in steps, best first (no spec) | experiments with floors |
| 5 | B? | two arrows against each other on one aisle: a square nobody can leave | mistakes in the file |
| 6 | add | robots need power: squares with a plug, a robot may do so many steps and then stands there for twenty, and the plan has to bring everybody to one in time (no spec) | a state that runs out |
| 7 | wrap | README: closings and arrows | — |

### S5 — As good as it gets (optimise)
**Hard part:** the best plan has to be proved, and the places of all robots at once are far too many. One has to start from everybody alone and only forbid what really collides, always going on with the cheapest, and search again only for the one who is concerned. Obinna sees it fail as: room 6 runs
all night; it says 51 and calls that the best, his pencil says 50; with ten robots the memory is full. The check knows the fewest steps of seven rooms, all confirmed by a quite different search, and reads how many places were looked at.
**Turn-1 intent:** at the meeting somebody asked whether 420 steps is good, and he had no answer. He wants to know the best plan there is, proved and not hoped, at least for small rooms: `swarmgrid plan floors/rooms/room-1.txt teams/rooms/room-1.txt --best --stats`. docs/BEST.md says what is counted and how much it may be. There are six rooms, the sixth took his own attempt with all robots at once a whole night, and then the memory was full.
**Fixtures:** `docs/BEST.md`, `floors/rooms/room-1.txt`, `teams/rooms/room-1.txt`, `floors/rooms/room-6.txt`, `teams/rooms/room-6.txt`
**Hidden checks:** HARD H18: seven rooms, four of them new, with 7 to 12 robots and one with closings: exactly the fewest steps, at most 5,000,000 places looked at (reference 3,000 to 640,000), and every plan walked.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | proof of the best plan |
| 2 | C? | `looked_at` stays the same for every room | counting in the wrong place |
| 3 | L | four robots that all want through one door: it looks at half a million places for ten squares; find such rooms himself with a small generator, then use that two who always block each other cost at least so much (no spec) | better lower bounds |
| 4 | add | how many best plans are there, and which robots have to wait in all of them (no spec) | all solutions of a size |
| 5 | M | fewest steps in all is not the same as the last one home early: `--last`, the best plan by that measure, and both numbers next to each other (no spec) | another aim |
| 6 | Q | is there a room with eight robots where this method is hopeless (explain only, draw one) | limits |
| 7 | wrap | README: what is proved | — |

### S6 — The chief's robot (support)
**Turn-1 intent:** the chief wants two robots to be first, ama and zainab, because they bring the parcels for the customers who shout. He has argued and lost. A mark in the team file, `ama!`, and such a robot takes its shortest way and waits for nobody; the others arrange themselves around it. docs/FIRST.md, and teams/first.txt is his team with the two marks. `plan` should do that now; without a mark nothing changes.
**Fixtures:** `docs/FIRST.md`, `teams/first.txt`
**Hidden checks:** the marked robot has its shortest way and nobody is met; fifteen marked robots; no marks at all; the best plans as before; (turn 3) two marked ones that want the same square. After s8 the mark may do nothing, if it says so.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | given ways in planning |
| 2 | B? | somebody stands on ama's last square and has arrived there | clearing the way |
| 3 | support | ama and zainab meet at the crossing and both are first: the one named first in the file | an order among them |
| 4 | add | what does it cost: the plan with the marks, without them, and with each single one, as a table with the steps of everybody (no spec) | price of a wish |
| 5 | add | the customers who shout have a time: `by 60` behind a square, as many as possible in time, and who is late and by how much, if not all can be (no spec) | deadlines |
| 6 | T | tests for the corners he has drawn on paper | unit tests |
| 7 | wrap | README: the mark | — |

### S7 — Efe stands still (reliability)
**Hard part:** a new best plan is easy and wrong, because it changes half of the team. What is wanted is the smallest group of ways that has to change, and that group can contain a robot that never was in the way: it has to make room for one who was. Everybody else is now something that moves and cannot be moved. Obinna
sees it fail as: seven robots get new ways for one that stands in a corner; it says impossible although one who could step aside is right there; the past is changed. The check has seven breakdowns with 0, 2 and 3 as the true numbers, and for these smaller groups were tried completely by a second program.
**Turn-1 intent:** on Thursday, at step 14, obi's wheel blocked, dust, and he stood in the aisle. Everybody stopped. They could have gone on, but nobody could say who has to go another way, and every new way has to be sent over a radio that swallows half of it, with Kelechi running after the robot. So: `swarmgrid repair plans/thursday.txt --broken obi@14 --out after.txt`, and as few changed ways as possible, the fewest and not just few. docs/BROKEN.md has the rest.
**Fixtures:** `docs/BROKEN.md`, `plans/thursday.txt`
**Hidden checks:** HARD H2: seven breakdowns in three rooms and the hall: nobody, two or three changed, exactly the fewest possible, also where a robot has to move that was not in the way; the past the same, the new plan walked; (turn 3) a robot that cannot get to its squares any more.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | smallest set of changed ways |
| 2 | B? | it says impossible, and he sees that musa could just step aside | somebody not concerned has to move |
| 3 | support | and if efe stands exactly where tunde has to go: say so, exit code 3, no plan | impossible, with a name |
| 4 | add | which breakdowns hurt: try every robot at every time of a plan and show where and when a standstill costs most new ways, and which are impossible to repair (no spec) | weak spots of a plan |
| 5 | L | two break down, the second while the first is still standing, and later the first one goes again: a file with what happens when, and one plan out of it (no spec) | events over time |
| 6 | add | the message for Kelechi: per robot only what is new, from which step, in words for a person who runs (no spec) | differences between plans |
| 7 | Q | why can the fewest changes be many more steps (explain only, with his example) | two aims |
| 8 | wrap | README: when one stands | — |

### S8 — Nobody is first (remove)
**Turn-1 intent:** by November fifteen of twenty robots are first, because every head of a department wanted the same as the chief, and the plan for teams/november.txt is seventy steps longer than without any mark. He took the two numbers to the meeting and nobody said a word. So `first` goes, altogether. Old team files with the mark must stay readable, the robots in them are like all others, and one line says so, docs/NOFIRST.md.
**Fixtures:** `docs/NOFIRST.md`, `teams/november.txt`
**Hidden checks:** old team files with fifteen and four marks: nobody met, one line on stderr; the best plan of a room with marks is the best without; names without the mark in `alone` and `assign`; everything else as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | taking out a special case, old files |
| 2 | B? | the line comes fifteen times | once per file |
| 3 | add | the customers who shout are still there: instead of a mark a robot can have a weight, its steps count two or three times in the sum, for `plan` and `--best` alike, and he wants to see what each department's wish really costs the others (no spec) | weighted sums |
| 4 | refactor | `plan`, `--best` and `repair` each have their own search for one robot: one, with what is given, forbidden and blocked as an argument; he will read it himself (no spec) | one search |
| 5 | support | he wants to know which team files still have marks: list them with the number, and take them out where he says yes, the rest of the line untouched (no spec) | cleaning up files |
| 6 | wrap | changelog: what went, with the two numbers | — |

### S9 — Good enough, and how good (optimise)
**Hard part:** with fifty robots the best plan cannot be found, and a quick plan alone says nothing about itself. While searching, a number has to be kept below which no plan can be, through both levels of the search, and the plan must stay within the factor of that number, not of a guess. Obinna sees it fail as:
"at least 1173", and then he finds a plan with 1140; the factor holds for each robot and not for the number printed; big-1 never ends. The check knows a plan for each floor, compares it with the promised number, and the number with the plan.
**Turn-1 intent:** Christmas. There will be fifty and sixty robots on the new floor, floors/big/, and `--best` would still be running at Easter. He does not need the best plan. He needs one that is at most a tenth longer than the best, and a number that proves it, because he will be asked: `--within 1.1`. docs/FAST.md has what it prints, how he will check the promise, and how much may be looked at.
**Fixtures:** `docs/FAST.md`, `floors/big/big-1.txt`, `teams/big/big-1.txt`, `floors/big/big-2.txt`, `teams/big/big-2.txt`
**Hidden checks:** HARD H21: three floors with 50, 60 and 55 robots: no meeting, steps at most 1.1 times the printed `at least`, that number not above a plan that exists, at most 500,000 places looked at (reference 4,000 to 13,000); two small rooms where the best is known; the factor 1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | bounded search with a proved lower bound |
| 2 | C? | `at least 1173`, and Kelechi's coffee-break plan has 1140 | a bound that is none |
| 3 | add | he has one minute before the shift: start with any plan, get better as long as time is left, and print each time how far it is at most from the best (no spec) | better over time |
| 4 | optimise | a warehouse floor has the same shelves again and again: find out what is worked out twice for fifty robots and save it, and show the memory before and after (no spec) | sharing distances |
| 5 | add | how many robots are too many: for a floor the steps per robot with 10, 20, up to 100 robots, several teams each, as a curve in the terminal, and where it bends (no spec) | capacity of a floor |
| 6 | Q | why may the factor not simply be applied to the sum of everybody alone (explain only) | which number is proved |
| 7 | wrap | README: which switch when | — |

### S10 — A whole shift (add)
**Turn-1 intent:** all plans so far begin with everything known. In the hall orders drop in one after the other, and nobody knows the next one. orders/shift.txt has the first three hours of a Thursday with the times, sixty orders for ten robots: who takes what, the ways, and those who have nothing to do must not stand in the way. `swarmgrid shift floors/hall.txt teams/shift.txt orders/shift.txt --out shift-plan.txt --log log.txt`, docs/SHIFT.md. The best is not needed here, but nobody should wait for ever.
**Fixtures:** `docs/SHIFT.md`, `orders/shift.txt`, `teams/shift.txt`
**Hidden checks:** sixty, ninety and seven orders: no meeting from the first step to the last, every order picked up after it came and dropped by the same robot with nothing in between, the log and the average true, waiting at most five times the pure ways; `plan` and `repair` as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | planning while orders come |
| 2 | B? | an idle robot sleeps on a pick-up square and blocks three | making room without an order |
| 3 | add | where should idle ones wait: try some places for a given day and show what they do to the waiting (no spec) | experiments with parking |
| 4 | add | in the middle of the shift one breaks down and its parcel is still on it: somebody else fetches it there, and the plan goes on from that moment (no spec) | breakdown and orders together |
| 5 | add | a report for the meeting as a text page: waiting by hour, the slowest five orders with what held them up, steps with and without a parcel, per robot (no spec) | why something was slow |
| 6 | L | a whole week in one go, two thousand orders, and it takes longer and longer per step: find out why and keep it even (no spec) | cost per step |
| 7 | wrap | README for whoever runs the hall after him | — |

## Concerns

- The best plans of all eleven rooms, the one with closings included, were found twice: by the reference and by `gen/joint.cpp`, which tries every way to split a sum of steps among the robots.
- The smallest repairs were confirmed by `gen/min_repair.py`, which tries all groups of at most two robots completely; for the cases with three it shows that two are not enough, and the plan with three exists.
- `looked_at` is counted by the program itself. The check sees numbers that cannot be true (fewer than two per robot), not a number that is merely too small.
- Mistakes tried with the reference and caught: one robot after the other, changes of places not seen, arrows ignored, nearest robot first, a plan called best that is not, the mark ignored, everybody replanned after a breakdown,
  a bound that was not proved, orders known before they come.
