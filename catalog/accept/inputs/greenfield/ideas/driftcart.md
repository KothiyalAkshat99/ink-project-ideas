# driftcart — a kart racer for three flats, in the terminal (C++, standard library)

**Status:** more50 card #6 · **Domain:** game physics, rollback netcode, game AI · **Depth:** 5/5 ·
**Platform:** one C++ program for the terminal; karts are driven by hand or by key files, the screen can be dumped as text; the net is a file of what arrived when; no sockets, no windows ·
**Hard milestones:** H10@s3, H5@s5, H12@s7, H3@s9

**Persona:** Thiago Valadares, 20, he, São Leopoldo (Rio Grande do Sul, Brazil). Thiago studies game design in the evening and stacks crates at his uncle's drinks depot in the morning. He has played every kart game there is, takes what he likes from them and says
so ("you know from where i have this"). He shares a flat near the Rio dos Sinos with a rice cooker and a laptop from 2017; Rafa and Bia, who study with him, live in two other flats with worse wifi. He thinks in feeling: too muddy, too slippery, nice. He writes
fast, in small letters, and is already at the next idea. He is weak at one thing: he does not test, he drives a round and says it works. So the same bug comes back through a friend, at night, on another laptop, and then he is ashamed and very exact for two days.

**Why now:** the semester project may be anything, the three of them have nothing that runs on all their laptops, and in boring lectures he paints race tracks with letters.

**Why not something that exists:** there are open source kart racers with 3D worlds and gigabytes of music, and libraries for rollback that want to be built into somebody else's game. This one is small enough to be
understood whole: tracks one paints in class, a race that is the same numbers on every laptop, and a net whose bad evenings can be played again.

**Place, concretely:** (1) the tracks are Feitoria, the bus station at night, Morro do Espelho (s2, s4; the last one in the checks). (2) The boost in the boxes is guaraná (s4). (3) Three flats with the wifi of three landladies: the recorded net of one evening (s5), and the second and a half without any (s7).
(4) The game jam of the town, 41 tracks painted by whoever came by (s10).

## Stack

C++20 (GCC 13), standard library only, CMake and Ninja, tests through CTest with a small assert header. No sockets, no libraries, no network.

**Hand-written, the core:** a kart with a drift kick, first in decimals and then in whole numbers, four karts that bump, a race that can go back and be played again, a budget for going back, drivers that find their way on any track, two physics side by side, a judge for tracks.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | GCC and CMake; files in, text out |
| Assets | PASS | hand-written pages; tracks, keys, ghosts and nets from a seeded generator, about 2 MB |
| Testable | PASS | every race is a key file; from s3 on every number is defined by his page; drivers are judged by driving their keys again |
| jade | PASS | compiler only |

## Product thinking

**Vision.** Three people in three flats, one race, and nobody says "on my screen i was first".

**Who uses it.** Thiago all the time; Rafa, who is the fastest and the first to find out when something is unfair; Bia, who writes little scripts and waits behind the leader on purpose; Duda, who comes on Fridays; whoever paints a track at the jam.

**Core model.** `Track` (tiles, gates, places to start), `Kart` (whole numbers), `World` (karts, boxes, peels, dice, tick), `Keys`, `Ghost`, `RaceLog`, `Peer` (what is known, what is guessed, old worlds), `Physics` (a set of numbers with a name), `Driver`.

**Planted clashes.**
- **X1 (s1 → s3): decimals.** The natural way to write a car, and good for two months. Then a ghost is a list of keys, and on another laptop it drives into a wall.
- **X2 (s2 → s4 → s5): a kart drives alone.** Trial and ghost hold one kart; then four touch each other and the dice are part of the world; then all of it has to be put back ten ticks, also the dice.
- **X3 (s4 → s5): telling what happens while it happens.** Guessed ticks happen two or three times, some of them never did.
- **X4 (s5 → s7): repair everything at once.** Right, and after a hole of 90 ticks the game stands still.
- **X5 (s3 → s9): the numbers are in the code.** Then there are two sets, in the same race.
- **X6 (s4 → s6): catch-up is in the top speed** and in the logs of nights that count.

**Done at month 10.** A racer that feels right, is the same everywhere, works over a bad net, has somebody to race against at three in the morning, keeps old records true and takes tracks from anybody's mother.

**Prompt guards.** Tracks, keys, states and texts are as in his pages; no packages, no sockets; the net is a link file; the screen can be dumped as text and driven from a key file.

**Test surface.** `driftcart drive|trial|ghost|race|where|cup|replay|net|badnet|bot|check`, as in his pages.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | The bus home (add) | — | a track, a kart, the screen; then the drift kick and a film |
| 2 | Rafa's best lap (add) | — | time trial and ghosts; then against one, and who cheats |
| 3 | Not on my laptop (refactor) | H10 | the physics in whole numbers, the same on every build |
| 4 | Four of us on one sofa (add) | — | bumping; then boxes, catch-up, logs, a cup |
| 5 | Three flats (add) | H5 | guess, go back, play again: the same end everywhere |
| 6 | Bia waited behind him (remove) | — | catch-up goes, old nights count |
| 7 | Rafa's wifi (optimise) | H12 | at most 24 ticks in a frame, and none for nothing |
| 8 | Three in the morning (add) | — | a driver that finds its way on any track; then three of them, in the race |
| 9 | It feels right now (support) | H3 | new physics, and old ghosts as true as before |
| 10 | The jam (reliability) | — | tracks and files from other people |

Shape: two months of fun (s1, s2), the first shame (s3), then together on a sofa and over the net (s4, s5); friends and their wifi push back (s6, s7); a lonely night (s8), a better feeling (s9), strangers (s10). Not `add`: s3, s6, s7, s9, s10.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — The bus home (add)
**Turn-1 intent:** Thiago wants his own kart racer for himself and two friends, in the terminal, with tracks he paints in class as text; later ghosts, boxes and races between their flats. First move: project `driftcart` in C++20 with CMake, and `driftcart drive TRACK`, one kart on tracks/treino.track, with the arrow keys or from `--keys FILE`. The tracks are in docs/TRACK.md, the screen in docs/SCREEN.md, how the kart drives in docs/KART.md. Part 2 of that page, the drift kick, can wait until this feels like a car; filming too.
**Fixtures:** `docs/TRACK.md`, `docs/KART.md`, `docs/SCREEN.md`, `tracks/treino.track`, `tracks/quintal.track`, `tracks/vale.track`, `keys/first.keys`
**Hidden checks:** the first screen of two tracks; on two others the window is the part of the track around the kart; five places after some seconds of keys, with room for decimals; (rule, turn 3) the kick twice; (rule, turn 5) a film of five seconds.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | order of a tick, y downwards, walls per direction, window |
| 2 | M | it feels like mud in the corner; he wants to see why before anything changes: which number is it | telling a number from a feeling |
| 3 | add | part 2 of the page: the drift kick, pads, oil | a charge with two steps, a boost that is never cut short |
| 4 | B? | on the screen the kart drives up when he steers down | y |
| 5 | add | `--film N`, for the group | many screens in one run |
| 6 | M | at high speed he wants lines behind the kart, like in the big ones; not in the dump (no spec) | screen and dump apart |
| 7 | wrap | how to paint a track, in ten lines for Bia | — |

### S2 — Rafa's best lap (add)
**Turn-1 intent:** Rafa says he drives Feitoria in thirty-something and nobody has seen it. There has to be a time, and a proof that one can send around: the keys are the proof. First move: `driftcart trial TRACK --keys FILE` with the list of gates and the time, and `--ghost-out FILE --name` that keeps a finished run, as in the first half of docs/GHOST.md. Driving against a ghost, and finding out whether somebody edited one, are the next things he wants, not now.
**Fixtures:** `docs/GHOST.md`, `tracks/feitoria.track`
**Hidden checks:** the gates and times of two tracks with a tolerance; a run that does not finish; a ghost that has the keys that were pressed and nothing after the finish; (rule, turn 3) against a ghost, and one of another track; (rule, turn 4) a true ghost, an edited one, one that never arrives.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | gates in order, time from ticks, a file of keys |
| 2 | C? | the last gate and the finish have almost the same time; is that right? show it on the map | gates against the track |
| 3 | add | `--against GHOST`, how far behind at every gate | two runs side by side, signs |
| 4 | add | `driftcart ghost`: drive it again and say whether it is true | a record that can be checked |
| 5 | add | the ghost on the screen while he drives by hand, as `g` (no spec) | two worlds on one screen |
| 6 | M | only his best one per track is kept, the others go (no spec) | a small shelf |
| 7 | Q | could Rafa write keys that no person can press | what a proof proves |
| 8 | wrap | a message to the group: how to send a ghost | — |

### S3 — Not on my laptop (refactor)
**Turn-1 intent:** Rafa's ghost of 0:31.81 hits a wall on Thiago's laptop: same keys, same track, another compiler. He is ashamed and has written docs/FIXED.md, the same physics in whole numbers, with a table for the sine. First move: all driving goes by that page now, `drive`, `trial` and `ghost` too, and `race TRACK --keys FILE --trace N` and `--state` print the state in text, so that two laptops can be compared to the last unit. Ghosts from before are thrown away, Rafa and Bia have sent new ones in ghosts/. The tools in the last part of the page, `where` and `--record`, can wait.
**Fixtures:** `docs/FIXED.md`, `tables/sine.txt`, `ghosts/rafa-vale.ghost`, `ghosts/bia-feitoria.ghost`, `keys/vale.keys`
**Hard part:** (H10) the race is a chain of 2,000 ticks in which every one depends on the last; one number that is cut towards zero instead of down, one sine from the machine, one multiplication in another order, and half a minute later it is another race. Most of it is right at once, which is what makes it hard to see: the mistakes are below zero, at walls, backwards, at the edge of the table. As he would see it: the ghost is fine on three tracks and on the fourth it turns around; it works until Rafa compiles it with his flags; everything fits, only `vy` is one off from tick 900 on. Checked by the trace of nine runs on three tracks, three of them by somebody who hits every wall and drives backwards, to the last unit, and by three more builds of the same source (`-O0 -funsigned-char`, `-O3 -ffast-math -march=native`, with sanitizers) that have to print the same.
**Hidden checks:** the nine traces; the three builds; both ghosts; a trial and a screen by the new numbers; (rule, turn 3) the first difference of two traces; (rule, turn 4) a run written down as keys.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | rounding down below zero, order of steps, nothing of the old numbers left |
| 2 | C? | he does not believe that it is the same with every flag; build it twice, differently, and show him | a claim with a proof |
| 3 | add | `driftcart where A B`: the first number that is not the same in two traces | finding the tick, kart and field |
| 4 | add | `drive --record FILE`: what was driven by hand as a key file | keys of hands as data |
| 5 | M | it should still feel the same; drive old and new side by side on treino and say how far they are apart (no spec) | two models compared |
| 6 | T | one test he does run, always: the four tracks with their last states | a net of numbers |
| 7 | Q | why not just decimals with the same compiler for everybody | — |
| 8 | wrap | what Rafa has to do now | — |

### S4 — Four of us on one sofa (add)
**Turn-1 intent:** on Friday four people sat on the sofa and drove one after the other, which is not a race. First move: `race TRACK --keys a,b,c` for up to four karts that bump into each other, with names, a seed and the list of who was first, as in the first part of docs/BOXES.md, up to the boxes. What is in the boxes, guaraná, banana peels, a horn, comes when bumping is fun, and the rest of the page after that. There is a new track, the bus station at night.
**Fixtures:** `docs/BOXES.md`, `tracks/rodoviaria.track`
**Hidden checks:** two and four karts on tracks without boxes; alone a box is road; (rule, turn 3) four races with boxes and what is told; (rule, turn 4) catch-up; (rule, turn 5) the screen of the second kart; (rule, turn 6) a race driven again, and a changed one; (rule, turn 7) the cup.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | pairs in order, positions as they are then, places |
| 2 | B? | two karts side by side shake until one is in the wall | how far apart after a bump |
| 3 | add | the boxes: guaraná, peel, horn, dice with a seed, `--events` | order inside a tick, one state of the dice |
| 4 | add | `--catchup` like in the big ones: who is behind is faster | places as they were at the beginning of the tick |
| 5 | add | `--watch K --at T`, to look at one moment | a screen for anybody |
| 6 | add | `--log` and `replay`: the evening as a file | everything a race needs to happen again |
| 7 | add | the cup: many nights added up | points, ties |
| 8 | M | four colours on the screen, and the one who leads blinks (no spec) | — |
| 9 | wrap | the rules of the boxes on half a page for the sofa | — |

### S5 — Three flats (add)
**Turn-1 intent:** the semester is over, Rafa and Bia are in their own flats, and waiting for each other's keys feels like driving in mud. The big fighting games guess, go back and play again; docs/NET.md has it as he understood it, and Bia wrote down what the net did one evening, links/three-flats.link. First move: `driftcart net` for that page up to the states at the end: everybody's own world, races with bumping, boxes, peels and horns as in docs/BOXES.md, and at the end all the same as `race`. What one sees in between, and what is announced, can wait.
**Fixtures:** `docs/NET.md`, `links/three-flats.link`, `keys/flat-thiago.keys`, `keys/flat-rafa.keys`, `keys/flat-bia.keys`
**Hard part:** (H5) a guess that was wrong ten ticks ago has changed everything since: who bumped whom, who took the box, what the dice said next. All of it has to go back, not only the karts, and the past has to be played with what is known now, while late, old and double packets keep coming. As he would see it: Rafa is first on his machine and second on hers; it works on a good net and after one second without wifi the three races never meet again; a peel lies there on one screen only. Checked with six recorded nets, up to 35 of 100 packets lost, packets that overtake each other, holes of 80 to 90 frames, and one where nothing arrives at all: the state of every player equals the race with the same keys, to the last unit.
**Hidden checks:** the six nets; (rule, turn 3) what everybody sees in every 45th frame, on three of them; (rule, turn 4) the events, each once; (rule, turn 5) two bad nets on order.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | old worlds, everything of a world, the right tick to go back to |
| 2 | C? | are they really separate, or do they all look into the same keys? prove it | honest peers |
| 3 | add | `--trace N`: what each one sees while it guesses | the last known keys as a guess |
| 4 | add | `--events` over the net, only what is true and only once | told when it is certain |
| 5 | add | `driftcart badnet`: worse evenings on order | a seeded bad net |
| 6 | M | the jump when a guess was wrong is ugly; on the screen it should glide, the world underneath not (no spec) | picture and truth apart |
| 7 | Q | what if Bia's program says she was never hit | who is believed |
| 8 | wrap | how it works, for Rafa, without the word rollback | — |

### S6 — Bia waited behind him (remove)
**Turn-1 intent:** notes/group.txt, two in the morning: Bia waited behind Rafa until the last lap on purpose, because who is behind is faster, and flew past him. Being bad is a strategy. Thiago has promised that it is gone tomorrow. First move: `--catchup` goes from the race, and what happens with the old nights in logs/ is in docs/SEASON.md, the first part: `replay` still shows them, and the points of the cup stay as they were. The other two ideas on that page come after that.
**Fixtures:** `docs/SEASON.md`, `notes/group.txt`, `logs/night-1.log`, `logs/night-2.log`, `logs/night-3.log`, `logs/night-4.log`, `logs/night-5.log`
**Hidden checks:** the refusal; an old night with catch-up and one without; the cup of five nights as before; a race with boxes to the last unit; (rule, turn 3) the best three and the best two nights; (rule, turn 4) a race with a head start, and driven again.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | out of the race, not out of the past |
| 2 | C? | where in the code was it, and is it out of the net as well | every path |
| 3 | add | the cup counts only the best three nights of everybody | best, not last; what `won` counts |
| 4 | add | `--wait`: a head start, said aloud before the race, also in the log | keys that are gone, a new line in a file |
| 5 | M | Rafa wants to know how much it changed back then: the old nights without catch-up, as a joke, not for the points (no spec) | what if |
| 6 | Q | is there anything else that helps the last one; the boxes? | looking for a side effect |
| 7 | wrap | the message to the group | — |

### S7 — Rafa's wifi (optimise)
**Turn-1 intent:** Rafa's wifi was gone for a second and a half, then everything came at once, Thiago's laptop played ninety ticks in one frame and all three games stood still. He has the evening, links/wifi-gone.link, and at the top of docs/BUDGET.md what he wants: a limit for the ticks one machine plays in one frame, no tick played again for nothing, and `net --stats` that says both. First move: that, with the same end for everybody as before. The ten minutes and the lead further down can wait.
**Fixtures:** `docs/BUDGET.md`, `links/wifi-gone.link`
**Hard part:** (H12) with a limit the past is repaired over several frames, and while it is, the game goes on and new packets prove new guesses wrong, some of them in the part that is repaired already and some in the part that is not. There are two races for a while, the one on the screen and the one being put right, and they have to become one. Easy ways out are the wrong ones: going back to the last tick that is sure for everybody costs four times the ticks; beginning the repair again with every packet never ends. As he would see it: no more standing still, but after the hole Rafa is three tiles off for ever; or it is right and still plays a hundred ticks in one frame. Checked by `most` of at most 24 on three nets (without a limit it is 101), by fewer than 40,000 ticks in all (the reference needs 12,071 and 12,544; always from the last sure tick 48,211), and by the same end states as in s5.
**Hidden checks:** the most ticks in a frame on three nets; the total on two; the end of three; (rule, turn 3) ten minutes with four players in 48 MB; (rule, turn 4) the lead on two nets.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | a repair that goes on while the race does |
| 2 | C? | show frame by frame how it catches up after the hole, from frame 385 on | counts that can be followed |
| 3 | L | a race of ten minutes takes more and more memory; less than 48 MB | throwing away what nobody needs |
| 4 | add | `--lead 3`: own keys a little later, less to guess | one shift for everybody, also in the packets |
| 5 | Q | which lead feels best on these two evenings? a table with the ticks | a decision with numbers |
| 6 | M | if somebody is gone for longer than three seconds the others should see it at his kart (no spec) | telling the player |
| 7 | T | the evening as a test that is quick | — |
| 8 | wrap | what is promised now, and what not | — |

### S8 — Three in the morning (add)
**Turn-1 intent:** it is three in the morning, Rafa and Bia sleep like normal people, and Thiago wants to race. The computer drivers of the big ones cheat, they are on rails and get faster when one is good; his must not. First move: `driftcart bot TRACK --level hard --ghost-out FILE`, one driver that finds its own way on any track with the same six keys as everybody, and leaves a ghost that `ghost` finds true. How fast it has to be is in docs/DRIVERS.md. The two easier ones and driving against them come next.
**Fixtures:** `docs/DRIVERS.md`
**Hidden checks:** the ghosts of the hard driver are driven again on four known tracks, below his times, and on three unknown ones; (rule, turn 3) the three levels in order on three tracks; (rule, turn 4) two races with drivers, driven again from the log.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a way through gates, steering, not hanging in a wall |
| 2 | B? | on the bus station it drives against the same wall for ever | getting out again |
| 3 | add | medium and easy; his mother has to be able to win | slower, but always arriving |
| 4 | add | `race --bots hard,medium,easy` with the others and the boxes | drivers as part of a race that can be repeated |
| 5 | M | hard should use the drift kick, otherwise it is boring to watch (no spec) | charge and release |
| 6 | add | a driver that learns from a ghost: try small changes to Rafa's keys for a minute, keep what is faster (no spec) | search with a true judge |
| 7 | Q | what would they need to win against Rafa | — |
| 8 | wrap | three sentences for each of the three drivers, like on the back of a game box | — |

### S9 — It feels right now (support)
**Turn-1 intent:** after four months Thiago knows what is wrong with the feeling: too much gas, a drift that is not worth it, walls that cost nothing. docs/FIXED-2.md has the new numbers, physics 2, and everything drives with them from now on. But a ghost is somebody's best day, and Rafa's 0:31.81 stays 0:31.81. First move: the new physics, with the old one kept for old ghosts and old logs, so that `ghost`, `replay` and `trial --against` are as true as before, and new files say what they were driven with. Racing together with ghosts of both kinds, and an evening with the old feeling, come later.
**Fixtures:** `docs/FIXED-2.md`
**Hard part:** (H3) nobody wrote into the old files which numbers they were driven with, because there was only one kind; and the numbers are in the middle of the code that moves a kart. Now two kinds have to exist in one run, in one race even, each to the last unit. As he would see it: Rafa's ghost does not finish any more; it finishes, but at gate 2 it is not where it was; the old nights are suddenly called changed; a new ghost, sent to Bia, is driven with the old numbers. Checked by both old ghosts and an old night, exactly as they were; by a trial under physics 2 against Rafa's ghost under physics 1, gate by gate; by new runs and a race of four under the new numbers to the last unit; and by the line in new files.
**Hidden checks:** two old ghosts, a new one, a trial against an old one, an old night; three runs under the new numbers; what new files say; (rule, turn 3) two ghosts of two kinds in one race; (rule, turn 4) an evening with physics 1.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | numbers with a name, an old file without one |
| 2 | C? | he wants to see Rafa's ghost tick by tick, before and now, the same | nothing moved |
| 3 | add | `race --ghosts`: ghosts of both kinds drive along, nobody touches them | two physics in one race |
| 4 | add | `--physics 1` for an evening, because Bia misses the old feeling | a choice, written into the files |
| 5 | M | walls still do not hurt enough, but no third physics this year; can it be done on the screen (no spec) | feeling without numbers |
| 6 | Q | what would have to be done for a physics 3 | — |
| 7 | refactor | the two sets of numbers as one table in one place (no spec) | — |
| 8 | wrap | what changed, as patch notes like the big ones write them | — |

### S10 — The jam (reliability)
**Turn-1 intent:** at the game jam in São Leopoldo 41 people painted tracks for driftcart, on phones, in a word processor, with a child on the arm. Seven are in jam/. One crashes it, one sends everybody round for ever, and the best one is by Rafa's mother. First move: `driftcart check TRACK`, which says all that is wrong with a track at once, with the line, in the words of docs/CHECK.md, so that he can write back to people. The two last ones in that list, what cannot be reached and what can be missed, need thinking and come after that.
**Fixtures:** `docs/CHECK.md`, `jam/01-duda.track`, `jam/02-anonimo.track`, `jam/03-mae-do-rafa.track`, `jam/04-celular.track`, `jam/05-vazia.track`, `jam/06-sem-nada.track`, `jam/07-atalho.track`
**Hidden checks:** five tracks of the jam without those two kinds, three he never saw, his own Vale; (rule, turn 3) four tracks with gates that cannot be reached or can be missed, and his own bus station; (rule, turn 4) four broken tracks refused; (rule, turn 5) nine broken ghosts, logs and key files refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | everything that is wrong, in order, not the first |
| 2 | C? | Rafa's mother has short lines at the right; is that really fine | his own page |
| 3 | add | what cannot be reached, and what can be missed | walking on a track without its gates; one of his own has a hole |
| 4 | support | `drive`, `race`, `net` and the drivers refuse what `check` refuses | one judge for all ways in |
| 5 | support | ghosts, logs and keys from other people: nonsense, huge, half | no crash, no endless work |
| 6 | add | `check jam/`: one line per track, the fine ones first, for the poster (no spec) | many files |
| 7 | M | for the hole in the bus station: show on the map where one gets through (no spec) | a finding one can see |
| 8 | wrap | a friendly answer to the seven | — |

## Concerns

- Physics in s1 and s2 is defined in decimals and compared with a tolerance; key files were chosen that end in nearly the same place with slightly different decimals. From s3 on every number is compared exactly.
- The races that judge drivers and the truth come from the same model of a kart (`check_inputs/tools/cart.py`), which is docs/FIXED.md written in Python.
- `net` runs all players in one program by his own page; that each one only uses what has arrived is checked through what it sees in between, not by reading the code.
- No C++ reference was built; the three builds were tried with a stand-in for CMake.
