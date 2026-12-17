# jamlink — keeps far-apart musicians in time over bad lines: what arrived, a delay that follows the line, two quartz clocks for three hours, storms and rubbish, each block sent twice, and the breath before the entry (C, no libraries, recorded packets)

**Status:** more50 card #50 · **Domain:** music over a network · **Depth:** 4/5 · **Platform:** one C program over recorded packets and wav files; terminal; no sockets, no sound card ·
**Hard milestones:** H12@s3, H10@s5, H15@s7, H16@s9

**Persona:** Bastien Rocheleau, 63, he, Trois-Rivières, Québec. Bastien kept radio transmitters on the air for 38 years and retired two winters ago. He plays spoons and feet, which in his music is an instrument. He is methodical, numbers his paragraphs, keeps a notebook and a binder, and believes a thing when there is a curve of it. He writes specifications first and is proud of them. His weak spot is the meter: he
looks where he should listen, and a trick that was right at the transmitter (what is silent need not be sent) was wrong in the kitchen.

**Why now:** since the autumn he plays on Saturdays at 20 h with Odile at Lac-Saint-Jean and Rémi in Moncton, they are not in time, and everybody blames everybody's line.

**What exists:** Jamulus, SonoBus and JackTrip carry music live and need servers, sound cards and settings that people do not understand; WebRTC has an adaptive buffer tuned for speech; Wireshark draws jitter without a note of music. None of them explains an evening afterwards from what really arrived, or can be read in one weekend by a man with a notebook.

**Place, concretely:** Québec and Acadia shape it in five ways. (1) A farm at Lac-Saint-Jean on copper from 1974, a neighbour in Moncton who comes home at 20 h 40, a friend in Gaspé over satellite. (2) Traditional music: reels in which the feet are the clock and the entry is a breath. (3) Names and instruments with accents. (4) Rémi does not touch a program that works, so last year's must still join. (5) Storms
on a Thursday. The people and their evenings are invented.

## Stack

**Language / toolchain:** C17 with GCC 13, CMake and Ninja, only the C library and libm. One program `jam`. Networks are recordings: each packet with the time at which it arrived.

| Package | Why | From |
|---|---|---|
| — | nothing: the C library | — |

**Size:** 200 packets a second and person, evenings of three hours, up to a dozen people.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | gcc, cmake, ninja |
| Assets | PASS | tunes and lines from a seeded maker |
| Testable objectively | PASS | sound is compared to the last bit; the live delay is measured by a tool that accepts any method; the clocks are known only to the tool |
| Reachable | PASS | `gen/ref.py` does all ten sessions; live it looks at most 112 times per packet and tick (400 allowed) and misses at most 3.5 of 100 (10 allowed); the clocks stay within 0.5 ms from minute 10 on (2 allowed) |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/PACKETS.md`, `samedi.rec`, `odile.wav`, `notes/start.txt` | the packet, the recording, play and send | s1 |
| `docs/GRAPHS.md`, `remi.rec`, `notes/graphs.txt` | curves; a line that gets bad and good again | s2 |
| `docs/LIVE.md`, `notes/live.txt` | what live playing must keep | s3 |
| `docs/EVENING.md`, `samedi/`, `notes/evening.txt` | three people at once; the gate | s4 |
| `docs/CLOCKS.md`, `longue.times`, `notes/clocks.txt` | two sound cards; twenty minutes of arrivals | s5 |
| `docs/SEATS.md`, `samedi/ways.txt`, `notes/seats.txt` | who hears whom when | s6 |
| `docs/ROUGH.md`, `orage.rec`, `notes/rough.txt` | rubbish, holes, a new start | s7 |
| `docs/BREATH.md`, `novembre.rec`, `notes/breath.txt` | without the gate; an evening with it | s8 |
| `docs/TWICE.md`, `twice.rec`, `hello_remi.bin`, `notes/twice.txt` | the second copy; the hello of an old program | s9 |
| `docs/PAGE.md`, `notes/page.txt` | one reader, one page | s10 |

Check-time only (`check_inputs/`): five more lines for `live`, recordings with every kind of rubbish, new starts, pieces that nobody knows yet, and four tools: `livecheck.py` (measures what live playing did), `clockcheck.py` (makes three hours with two cards and knows the truth), `bendcheck.py`, and `oldjam.py`, which is Rémi's program from last year.

## Product thinking

**Vision.** In time means: near when the line is good, farther when it must be, and never a surprise. And afterwards one can see why.

**Who uses it.** Bastien at his table; Odile and Rémi, who want to play and not to read; a fourth one over satellite; Odile's daughter, who listens to the recording.

**Core model.** `Packet` (what came, perhaps), `Place` (a number continued beyond 16 bits), `Line` (the lateness of one person's packets), `Block` (5 ms of sound at a place, or a hole), `Clock` (ours, and that of each of the others), `Evening` (people, levels, ways).

**Hard cores.**
- A delay that follows a line whose future nobody knows, within bounds and with little work (H12).
- Two clocks that disagree by a few millionths, for three hours (H10).
- Anything at all can arrive (H15).
- New packets that an old program plays as if nothing were (H16).

**Planted clashes (X).**
- **X1 (s1 → s3): play knows the end.** The lowest number, the whole recording; live there is only now.
- **X2 (s3 → s5): a delay that follows the line.** A slow clock looks like a line that gets worse for ever.
- **X3 (s4 → s8): what is silent need not be sent.** It was the breath.
- **X4 (s1 → s7): a place is the number, continued.** One wrong number, and the file has eleven hours.
- **X5 (s1 → s9): what is behind the checksum is for later programs.** He wrote that himself in the first chapter; now it pays.
- **X6 (s2 → s10): four routines that read a packet.** Each learned of the rubbish at another time, or never.

**Done at month 10.** They begin together, with Odile's breath; the delay comes back when the neighbour goes to bed; after three hours nobody is behind; Rémi's old program plays along; and the binder has a sheet for each evening.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | What arrived (add) | — | reading packets, play, send, several people |
| 2 | Curves (support) | — | lateness as a curve, and second by second |
| 3 | Live (optimise) | H12 | a delay that follows the line, with counted work |
| 4 | All three, and a gate (add) | — | a mix with levels; quiet is not sent |
| 5 | Two clocks (reliability) | H10 | a rate that keeps three hours together; bending a wav |
| 6 | Who sits where (add) | — | equal distance for everybody; who makes it slow |
| 7 | Rough weather (reliability) | H15 | rubbish, holes that do not click, a new start |
| 8 | The breath (remove) | — | the gate goes; where it has cut |
| 9 | Twice (add) | H16 | each block twice, for those who understand it |
| 10 | One page for the binder (refactor) | — | one reader; a page per evening; better or worse |

Shape: three people who blame each other's lines (s1), an opinion without a curve (s2), a neighbour at 20 h 40 (s3), a trick he is pleased with (s4), a frequency counter from 1983 (s5), an oscillator of three people (s6), a storm (s7), a breath (s8), a friend who does not touch what works (s9), a binder (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — What arrived (add)
**Turn-1 intent:** Bastien plays traditional music on Saturdays with Odile and Rémi, each at home, and they are not in time; he has recorded the packets that arrive. He wants `jam`, in C17 without libraries, built with CMake, specified in docs/. First step: `jam play samedi.rec evening.wav` as docs/PACKETS.md chapters 1.1 to 1.3 says, each block at its place, so that they can hear what was sent.
**Fixtures:** `docs/PACKETS.md`, `samedi.rec`, `odile.wav`, `notes/start.txt`.
**Hidden checks:** Odile to the last bit, numbers that pass 65535, a recording that begins late, one packet, none, no recording; (R_send) loud and short sounds, other wav files; (R_who) two people.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | binary formats, mu-law, wrapped numbers |
| 2 | Q | why bytes in this order, and why mu-law? | reading a specification critically |
| 3 | add | the other direction: `send`, from a wav to a recording | encoding, refusing other files |
| 4 | add | Rémi is in the same recording | several people, refusing to guess |
| 5 | T | each of the 256 codes there and back, and each single damaged bit of a packet | exhaustive small tests |
| 6 | wrap | — | — |

### S2 — Curves (support)
**Turn-1 intent:** Odile says the line is "sometimes bad", and sometimes is not a unit (notes/graphs.txt, remi.rec). First step: `jam graph`, the lateness of all packets as a curve in text with three numbers below it, exactly as docs/GRAPHS.md says up to 2.2.
**Fixtures:** `docs/GRAPHS.md`, `remi.rec`, `notes/graphs.txt`.
**Hidden checks:** Rémi's line, one with packets beyond 100 ms, a perfect one, one with a hole of two seconds; (R_lane) each second, also without packets.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | lateness without a common clock, classes |
| 2 | Q | the fastest packet has 0. How late is it really? | what cannot be known |
| 3 | add | when was it bad? one row for each second | time axis, empty seconds |
| 4 | add | an SVG of the lane for the notebook, with a scale and the 99 of 100 as a line (no spec) | drawing with exact axes |
| 5 | C? | two digits more or less, and a bar is one longer than he counted | rounding up, explained |
| 6 | wrap | — | — |

### S3 — Live (optimise)
**Hard part:** (H12) playing live: at each tick one block has to leave, nobody knows what will come, the delay follows the line, and the work for a tick has a limit. Bastien sees it fail as: the delay grows when the neighbour comes home and never comes back; or it is always 65 ms, "to be safe", and nobody can play a reel; or each third block is missing when it gets bad; or it gets slower the longer the evening is. The
check measures six lines from the log: no block before it arrived, none later than 80 ms, at most 10 of 100 lost, and the mean at most 25 ms above the best fixed delays; and it reads `most looks` (at most 400). A fixed long delay, a fixed short one, and sorting the last 2,000 packets each fail.
**Turn-1 intent:** with a delay of 80 ms nothing is missing and nobody can play a reel, with 10 ms every fifth block is gone, and Rémi's line is good until his neighbour comes home at 20 h 40 (notes/live.txt). First step: `jam live` with `--log`, which at each tick knows only what has arrived and keeps the four rules of docs/LIVE.md; how is free.
**Fixtures:** `docs/LIVE.md`, `notes/live.txt`.
**Hidden checks:** HARD H12: Rémi's line and five others, measured by a tool; (R_looks) the largest amount of work in a tick, for two.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | adaptive buffer without knowledge of the future |
| 2 | Q | how fast does it go away, how fast does it come back, and why not the same? | design choice |
| 3 | add | `--stats`: it must run on a small computer for three hours | counted work, bounded memory |
| 4 | C? | remi.rec at second 8: show him what it did, tick by tick | reading the own log |
| 5 | add | the delay over time into the lane, beside the lateness (no spec) | combining two curves |
| 6 | T | a line that changes at each possible moment | adversarial lines |
| 7 | wrap | — | — |

### S4 — All three, and a gate (add)
**Turn-1 intent:** Odile's daughter would like to hear all three at once (notes/evening.txt, samedi/). First step: `jam mix FOLDER out.wav --delay 40`, everybody with the same fixed delay on our clock, with the levels of evening.txt, as docs/EVENING.md says up to 4.2.
**Fixtures:** `docs/EVENING.md`, `samedi/`, `notes/evening.txt`.
**Hidden checks:** the three together, with a delay that is too short, files that are not right; (R_level) feet at 250 percent; (R_gate) what the gate sends (from s8 on: the refusal), and how quiet packets are played and drawn.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | one time axis, exact samples, limits |
| 2 | Q | why does it click where Odile is missing? | a fact that comes back in s7 |
| 3 | add | Odile's line is thin, and he knows a trick: a noise gate | a second kind of packet |
| 4 | M | his feet are too soft, 250 percent, and nothing may turn over | levels, saturation |
| 5 | add | each person a little to the left or right, as they would sit: a stereo wav (no spec) | panning, WAV with two channels |
| 6 | wrap | — | — |

### S5 — Two clocks (reliability)
**Hard part:** (H10) two quartz clocks say 24000 and mean 24002 and 23999, and after three hours the music has not moved by more than 2 ms, while the packets wander by 40. Bastien sees it fail as: Rémi is a second behind at half past ten; the rate follows every late packet and the violin sounds like an old gramophone; it is right for ten minutes, then the card gets warm; or it only works because the program
has read the whole file before. The check makes three hours with cards that only the tool knows, adds up the printed rates exactly, and gives the program two files that are the same for five minutes. Following the mean of the last packets and measuring once at the beginning both fail.
**Turn-1 intent:** after two hours and a half Rémi is a full second behind and swears that he is not; Bastien has measured both sound cards with his frequency counter, and nobody is guilty, it is quartz (notes/clocks.txt, longue.times). First step: `jam clock`, per second the rate at which to play, as docs/CLOCKS.md says before 5.1, knowing only what has arrived.
**Fixtures:** `docs/CLOCKS.md`, `longue.times`, `notes/clocks.txt`.
**Hidden checks:** HARD H10: three hours with four pairs of cards, fifteen minutes with one, no knowledge of the future; (R_bend) wavs played faster and slower, each sample.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | drift under noise, control without jumps |
| 2 | Q | how does it know after one minute what it cannot know? | uncertainty, in words |
| 3 | add | play a wav at such a rate, exact also after three hours | positions as fractions |
| 4 | support | the rate as a curve over the evening, with what the packets say behind it (no spec) | a curve for the notebook |
| 5 | T | cards from -500 to 500, warm, cold, with holes in the evening | sweeps |
| 6 | wrap | — | — |

### S6 — Who sits where (add)
**Turn-1 intent:** Odile hears Rémi early and Bastien late, plays between them, and both follow her: an oscillator (notes/seats.txt). First step: `jam seats FOLDER`, what each listener must add to each way so that all the others are equally far, and the fastest tempo for it, as docs/SEATS.md says up to 6.2.
**Fixtures:** `docs/SEATS.md`, `samedi/ways.txt`, `notes/seats.txt`.
**Hidden checks:** the three, five with a satellite, two, all the same; a way that is missing, one that is no number; (R_without) without one of them; (R_worst) who makes it slow.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ways that are not the same in both directions |
| 2 | Q | 31 ms, is that much? compare it with a room | a feeling for numbers |
| 3 | add | and without Ghislaine in Gaspé? | leaving somebody out |
| 4 | add | who makes it slow? he will not say it aloud, but he wants to know | ranking |
| 5 | add | a count-in: at what time on each one's own clock the leader's four beats are heard (no spec) | one event on several clocks |
| 6 | wrap | — | — |

### S7 — Rough weather (reliability)
**Hard part:** (H15) losses, packets twice, rubbish from strangers, wrong numbers with a right checksum, a recording that ends in the middle, and a friend whose computer starts again at any number. Bastien sees it fail as: a file of eleven hours; a loud noise where one bit was wrong; live, the delay jumps because a stranger's packet looked early; or Rémi comes back and is taken for rubbish until midnight.
The check plays a storm and five thousand wrong numbers within 128 MB, each reason counted, live playing in the storm, holes that fade, and new starts, one of them with only nineteen packets. Without the checksum, and without new starts, it fails.
**Turn-1 intent:** there was a storm on Thursday, 3 % lost, packets twice, 200 packets from somewhere that are not music, and the program wrote a file of 11 hours (notes/rough.txt, orage.rec). First step: what is thrown away and how it is said, for `play`, `live` and `mix`, as chapter 7.1 of docs/ROUGH.md has it, with little memory whatever the numbers say.
**Fixtures:** `docs/ROUGH.md`, `orage.rec`, `notes/rough.txt`.
**Hidden checks:** HARD H15: the storm, rubbish of each kind, five thousand wrong numbers, a recording that is cut, live in the storm, a mix; (R_looks7) its work per tick; (R_hole) what is heard in a hole; (R_new) Rémi starts again, once and twice.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | order of tests, state against strangers |
| 2 | Q | can somebody disturb them on purpose? | what a checksum is not |
| 3 | add | a hole must not click: the block before, softer and softer | concealment, exact halves |
| 4 | T | random bytes, a million packets, a memory checker; and rubbish must not make a tick more work than 3.1 allows | fuzzing in C, bounded work |
| 5 | add | Rémi's computer restarted in the middle of a reel | telling a new start from rubbish |
| 6 | M | in the lane a mark where rubbish came, and from when to when (no spec) | making attacks visible |
| 7 | wrap | — | — |

### S8 — The breath (remove)
**Turn-1 intent:** Odile came in person, they played in one room, she breathed in and all began, exactly; then Bastien listened to the recordings since November, and the breath is not there, because his gate has taken it (notes/breath.txt, novembre.rec). First step: `send --gate` goes, every block is sent as it is; evenings with quiet packets can be played as before, as docs/BREATH.md says before 8.1.
**Fixtures:** `docs/BREATH.md`, `novembre.rec`, `notes/breath.txt`.
**Hidden checks:** the refusal, everything is sent, an evening from November; (R_breaths) where the gate has cut, runs with holes, at the end, none; (R_level8) a meter that shows a breath.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, old recordings |
| 2 | Q | can the breaths of November be brought back? | an honest no |
| 3 | add | at least he wants to know where they were | runs, holes in them |
| 4 | add | a meter on which one can see her breathe | a scale in dB |
| 5 | refactor | kind 2 stays only where old evenings are read | removing the rest |
| 6 | L | a few lines to Odile and Rémi. He was wrong, and it was him and not the line | tone |
| 7 | wrap | — | — |

### S9 — Twice (add)
**Hard part:** (H16) each packet carries the block before it once more, and Rémi's program from last year plays along as if nothing were; and whoever has a thin line or an old hello gets exactly the old packets. Bastien sees it fail as: Rémi hears nothing, because the version or the length is another one; Odile's line breaks down under twice as much; a hello from next year is refused; or a piece that nobody
knows yet hides the one behind it. The check runs last year's program on what was sent, for seven kinds of hello, compares the sound it hears, and plays recordings with unknown, damaged and cut pieces. A new version number, and sending twice to everybody, both fail.
**Turn-1 intent:** one packet in thirty is lost, never two together, and if each had the one before in its luggage they would hear nothing of it; but Rémi does not touch his program from last year, and Odile's line does not carry twice as much (notes/twice.txt, twice.rec, hello_remi.bin). First step: `play` uses the second copy and `send --to HELLO` adds it for those who understand it, as docs/TWICE.md says.
**Fixtures:** `docs/TWICE.md`, `twice.rec`, `hello_remi.bin`, `notes/twice.txt`.
**Hidden checks:** HARD H16: what the old program hears for seven hellos, how many bytes it costs, lost blocks that were saved, unknown and damaged pieces; (R_hello) the own hello; (R_live9) live and in the mix.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | extension of a format that is in use |
| 2 | Q | and if two are lost together? | what it is worth, with numbers from his recordings |
| 3 | add | our own hello | abilities as bits |
| 4 | add | live it must help as well, and in the mix | a block that arrives twice, at two times |
| 5 | T | every program with every other: old, new, next year's | a matrix |
| 6 | add | `send --to` with the copy only where the line of the last evening was bad (no spec) | deciding from measurements |
| 7 | wrap | — | — |

### S10 — One page for the binder (refactor)
**Turn-1 intent:** four routines read a packet, and they do not agree about what is rubbish; in his notebook it says that there would be one (notes/page.txt). First step: one reader for all commands, so that `graph`, `lane`, `who` and `breaths` also know rubbish, new starts and second copies, as docs/PAGE.md says before 10.1, and everything else stays to the last bit.
**Fixtures:** `docs/PAGE.md`, `notes/page.txt`.
**Hidden checks:** a rough recording in all commands, an evening mixed; (R_page) three pages; (R_compare) two evenings, one with itself, no common name.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | one path, old outputs as witnesses |
| 2 | C? | which numbers have changed, and why were the old ones wrong? | before and after |
| 3 | add | a sheet for each evening | a summary from existing parts |
| 4 | add | is it better since the new router? | comparing two evenings |
| 5 | Q | Odile had a better line and they played worse. What does the page not say? | limits of a meter |
| 6 | optimise | a whole winter: forty evenings on one sheet, without reading any recording twice (no spec) | keeping results |
| 7 | wrap | README in the order of his notebook, with the curve of an evening | — |

## Concerns

- **No sound card, no network:** everything is a file; real sockets would not give the same evening twice.
- **Free method for live:** the tool measures four rules, with room (the reference loses up to 3.5 of 100 where 10 are allowed, and is up to 12 ms above B where 25 are allowed; a plain percentile of the last packets, or mean and deviation, also passes).
- **`most looks` is the program's own count:** the docs say what counts; the bound is three times what the reference needs.
- **Three hours are made at check time** (about 2 MB each, some seconds); nothing of that size is committed.
- **Later changes:** sound from s1 and s4 is accepted with silent holes or, from s7 on, with fading ones; the gate in s4 also as refused.
