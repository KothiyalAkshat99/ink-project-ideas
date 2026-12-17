# chiproll — a tracker for three voices on an old chip, and not one frame wrong (Python, terminal)

**Status:** more50 card #20 (2026-12-16) · **Domain:** music, retro computing, terminal tool · **Depth:** 5/5 · **Platform:** one command in Python, standard library only; songs as text, a tracker screen in the terminal, sound as register logs and WAV files, pictures as PNG; no window ·
**Hard milestones:** H10@s3, H1@s5, H18@s7, H3@s9

**Persona:** Shimizu Haruto, 19, he, Kagoshima. First year of engineering, member of the university's circle for old computers, where his uncle's MSX stands now. He writes music on the ferry and in lectures. His messages are short, full of exclamation marks, and often there are three thoughts in one.
He hears very well and reads carelessly. He knows what a frame is, and swing, and why a chip has only one noise. Weak spot: he is in love with each new thing for a week, asks for it before he has tried it on the real machine, and then finds out there; and he says "it is broken" first and what he did afterwards.

**Why now:** in April he found his uncle's MSX in a cupboard. The circle makes a game for it that has to be ready for the Ohara festival at the beginning of November, and somebody has to write the music.

**What exists and why this is something else:** free trackers such as Arkos Tracker, Furnace and Vortex Tracker write music for this chip, with a window and a world of features, and Arkos has good packers too. Here the song is a small text file, the tool runs in a terminal, and what counts is what those leave to the ear: a log one can compare frame by frame on two machines, and the promise that an old song never changes.

**Place, concretely:** (1) The MSX is the home computer of his uncle's youth there, with 60 frames in a second; his friend Mateusz in Łódź has one with 50, and that is session 3. (2) Titles are Japanese, two columns a letter, in a screen that has to stay straight (s4). (3) The game and the paper roll are for the Ohara festival in Kagoshima, the colours are the lava, the bay and the trams (s7, s8, s10). Haruto, Mateusz, Kota, the uncle and the circle are invented.

## Stack

**Language / toolchain:** Python 3.12, standard library only, tests with unittest. The product is started as `./chiproll` in the project folder.

## Assets

Listed one by one in `assets/chiproll/MANIFEST.json`. In the project folder: `docs/<topic>/`, each with its session, `songs/` (ash.roll in s1, the others in s2), `uncle/` (s6). `gen/roll.py` is an independent reference, `gen/second.py` calculates the registers a second time; both are only for trying the checks.

## Product thinking

**Vision.** The smallest tracker one can be sure of. What it writes is what the chip plays, here and in Poland, this year and next.

**Who uses it.** Haruto, at night. Mateusz, who plays his songs at 50 frames. Kota, who has 10 KB left on a cartridge and a finished player. Visitors who walk along a paper roll and do not know that it came out of a terminal.

**Core domain model.** `Song` (title, tempo, beat, swing, order, the version of its rules), `Pattern` (rows of three `Cell`s), `Instrument` (lists for volume, arp, noise, tone), `Voice` (what sounds now and since when), `Frame` (eleven registers), `Log`, `Step` of the tracker (song and cursor before and after), `Piece` of a packed song.

**Hard technical cores.**
- Exact time: rows, steps and samples each have their own cut, and none may be made from a rounded one (H10).
- One history for everything in a song, with the place where it happened, that stays small over thousands of steps (H1).
- A packer for a player that cannot be changed: pieces of whole commands, in pieces, in pieces (H18).
- Two ways to calculate in one program, and a hard promise for the older (H3).

**Planted clashes (X).**
- **X1 (s1 → s3): a row is a whole number of frames.** In s1 a tempo of 140 is a mistake, and everything may count in frames. Then time gets exact, at two rates.
- **X2 (s2 → s8): left and right.** He asked for it, it sounds wonderful in headphones, and the real machine has one speaker.
- **X3 (s4 → s5): the tracker changes the song in place.** Undo wants every state again, and the cursor with it.
- **X4 (s1, s2 → s9): one table, one way to cut.** It is in the instruments, the vibrato, the WAV, the packer; now there are two.

**Done at month ten.** `chiproll` edits, plays into files, imports, packs and prints songs; sixty old ones sound as on the day they were written.

**Taste.** The music is his. So are how the tracker feels from line 20 down, how a refusal is worded, and what the paper roll looks like between the notes. The checks read registers, files, the fixed part of the screen and the middle of each field; no check has an opinion about a song.

**Test surface.** `./chiproll log|wav|time SONG [--rate 50|60] [-o F]`, `wav --voice V`, `edit SONG [--keys F]`, `import BAS -o SONG`, `midi SONG -o F`, `pack SONG --rate R -o F [--limit N]`, `unpack F`, `upgrade OLD -o NEW`, `roll SONG -o PNG`, `set LIST`. Exits: 2 wrong input with FILE:LINE:, 3 does not fit.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **Three voices** (add) | — | Haruto is in his first year of engineering in Kagoshima, his uncle's MSX from the eighties stands in the … | it sounds like a doorbell! Instruments: lists for volume and arp, docs/song/instruments.txt; the circle's room is closed on Sundays: a WAV file for headphones, docs/song/wav.txt; a second song, his idea: eight bars that sound like rain on a tin roof, with only three voices; a proposal … | docs/song/, songs/ash.roll |
| 2 | **What happens after the beginning** (add) | — | he has listened to game music from 1987 for a week, very slowly, and now he knows: the sound of a chip is … | drums! noise and tone lists for instruments, docs/effects/noise.txt; the chip has one noise for three voices; a snare that does not sound like paper; three proposals as instruments, he will choose by ear; in headphones everything sits in the middle of his head: left, middle and right for the voices, …; a list of all his instruments as little bars in the terminal, so that he sees a volume list | docs/effects/, songs/ |
| 3 | **Fifty in Łódź** (reliability) | H10 | two things in one week! Mateusz in Łódź played a song of his, and there the machine has 50 frames in a … | for the video: when does each part begin? `./chiproll time`, docs/timing/time.txt; are there still places that count in frames and mean steps or seconds? He wants three words for three things | docs/timing/, songs/ |
| 4 | **The grid** (add) | — | he has typed five songs in a text editor now and counts rows with his finger on the screen. He wants to … | commands with a colon for everything that is not a note: volume, rows, patterns, order, instruments, …; line 20 and below are free: he wants to see the three volumes as bars for the row of the cursor, and a … | docs/editor/, songs/ |
| 5 | **Two in the morning** (add) | H1 | he pressed `:drop B` at two in the morning, and B was the best thing he ever wrote. First step: `undo` and … | `:history` writes the steps down, `:back 12` goes there, docs/undo/history.txt; his battery was empty, and the evening with it: what was not saved shall lie in a file beside the song and … | docs/undo/ |
| 6 | **The biscuit tin** (support) | — | his uncle typed music into the MSX in 1986, kept the printouts in a biscuit tin, and has now typed four of … | his cousin has a music program that takes MIDI files, docs/mml/midi.txt; the birthday: summer.bas with instruments and drums, but so that the uncle still knows it | docs/mml/, uncle/ |
| 7 | **Ten kilobytes** (optimise) | H18 | Kota writes the circle's game, on a cartridge of 32 KB, and for all music together there are ten of them. … | Kota sent a file that he made by hand: `./chiproll unpack`, docs/pack/unpack.txt; night.roll could lose 200 bytes if it changed a little; which rows, and would one hear it? Proposals, he … | docs/pack/, songs/ |
| 8 | **One speaker** (remove) | — | rehearsal for the festival, his great stereo song out of the one speaker of the MSX, and the melody was … | what he really used it for was to listen to one voice: `wav --voice B`, docs/mono/voice.txt; is there still something that thinks in two channels?; a look through his songs: where do two voices play the same note for longer than a beat? A list, he … | docs/mono/ |
| 9 | **chiproll 2** (refactor) | H3 | he knows more now than in April: his high notes are audibly too high, because he cut the periods where one … | some old ones he wants to go on with: `./chiproll upgrade`, the same sound, docs/format2/upgrade.txt; which of his songs gain from the new rules? He would like to hear ash.roll both ways, as two files, and … | docs/format2/ |
| 10 | **Eight metres** (add) | — | the circle gets a wall in the arcade for the Ohara festival, eight metres long, and he wants the song on … | it looks like a spreadsheet! Paper, bar lines, how a note begins; two versions to choose from; the evening: all songs one after the other with pauses, as one log, `./chiproll set`, docs/roll/set.txt; a sheet for the wall: title, who, what this is, for people who have never seen an MSX | docs/roll/ |
<!-- /roadmap -->

Shape: notes, then what a note does after it has begun (s1-s2). A friend's machine and a video show that time was only nearly right (s3, reliability, hard). Now he can sit down and write: the grid (s4), and a way back when he is tired (s5, hard). The uncle's printouts come in (s6, support), and the game wants everything very small (s7, optimise, hard).
Then the rehearsal, and left and right go again (s8, remove). With half a year of knowledge he wants to calculate better, and must not touch what is out in the world (s9, refactor, hard). At the end the music hangs on a wall (s10).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — Three voices (add)
**Turn-1 intent:** Haruto is in his first year of engineering in Kagoshima, his uncle's MSX from the eighties stands in the circle's room, and he wants to write music for its sound chip: three voices, nothing more. He would like his own tracker for that, in Python with only the standard library, started as `./chiproll`, songs as text files. First step: read a song as in docs/song/SONG.md and print the register log of docs/song/LOG.md, so that a senior can play it on the real machine. songs/ash.roll is his first one.
**Fixtures:** docs/song/, songs/ash.roll.
**Hidden checks:** ash.roll frame by frame; a song with odd blanks, DOS line ends, volumes that go on over patterns; twelve wrong lines, all named; 65 rows; (rule, turn 3) lists that go round, volumes multiplied and cut; (rule, turn 4) pitch, silence and loudness measured in a WAV file.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | notes, order, registers |
| 2 | B? | on the MSX every second note clicks; is the log wrong, or does the chip do that? | looking for a fault that may be none |
| 3 | add | it sounds like a doorbell! Instruments: lists for volume and arp, docs/song/instruments.txt | what a note does, step by step |
| 4 | add | the circle's room is closed on Sundays: a WAV file for headphones, docs/song/wav.txt | squares in samples |
| 5 | M | a second song, his idea: eight bars that sound like rain on a tin roof, with only three voices; a proposal he can change | writing for the chip, no spec |
| 6 | wrap | how it is used, for two people in the circle | — |

### S2 — What happens after the beginning (add)
**Turn-1 intent:** he has listened to game music from 1987 for a week, very slowly, and now he knows: the sound of a chip is what you do to a note after it has begun! Slides, glides to another note, vibrato, chords made of one voice. First step: the effects of docs/effects/EFFECTS.md as further words in a cell, also together with the instruments of docs/song/instruments.txt, and the log has to be exact to the step.
**Fixtures:** docs/effects/, songs/.
**Hidden checks:** slides, glides and vibrato frame by frame, with instruments, over rests, into the edges of what the chip can; fourteen wrong cells; (rule, turn 3) drums, two at once, a whole song; noise that is none of a pitch; (rule, turn 5) left and right until s8, the log as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | effects that count steps |
| 2 | Q | why does the same `vib:46` sound like a siren in octave 7 and like nothing in octave 2? | periods are not pitches |
| 3 | add | drums! noise and tone lists for instruments, docs/effects/noise.txt; the chip has one noise for three voices | who is heard when all want it |
| 4 | M | a snare that does not sound like paper; three proposals as instruments, he will choose by ear | sound design with numbers, no spec |
| 5 | add | in headphones everything sits in the middle of his head: left, middle and right for the voices, docs/effects/pan.txt | two channels |
| 6 | L | a list of all his instruments as little bars in the terminal, so that he sees a volume list | a small drawing, no spec |
| 7 | wrap | the effects on half a page, with one example each | — |

### S3 — Fifty in Łódź (reliability)
**Hard part:** time that is never rounded twice. He sees it fail as: after eight minutes the drum comes three frames behind the picture; at 50 the melody has the right speed but the arps are a fifth slower; a tempo change in the middle of a pattern moves everything behind it by one frame. The check plays a song of twenty minutes and 53 seconds with a tempo of 133.37, changes of tempo and all effects at 50 and 60 and compares every register in every frame; the expected frames come from exact fractions.
**Turn-1 intent:** two things in one week! Mateusz in Łódź played a song of his, and there the machine has 50 frames in a second: everything slow, arps like a washing machine. And at tempo 140, which he had put in by hand, music and video are seconds apart after eight minutes. First step: exact time, any tempo, swing, tempo changes, `--rate 50`, as in docs/timing/TIMING.md, with his instruments and drums, also for `wav` (docs/song/wav.txt).
**Fixtures:** docs/timing/, songs/.
**Hidden checks:** HARD H10: twenty minutes at both rates, every register, and the last frame; lists and effects at 50; swing in patterns with an odd number of rows; his songs at both rates; wrong tempos; the length of the WAV at 50; (rule, turn 4) when each part begins.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | exact rows, exact steps |
| 2 | B? | a drum with seven steps has only six at 50; Mateusz says that a hit is missing | a step that nobody hears is right |
| 3 | T | a test with a very long song that does not need a file of 70,000 lines | testing the end without the whole |
| 4 | add | for the video: when does each part begin? `./chiproll time`, docs/timing/time.txt | a time for people, cut |
| 5 | refactor | are there still places that count in frames and mean steps or seconds? He wants three words for three things | units in the code |
| 6 | wrap | two sentences for Mateusz, in English | — |

### S4 — The grid (add)
**Turn-1 intent:** he has typed five songs in a text editor now and counts rows with his finger on the screen. He wants to sit in front of a real tracker, in the terminal: the grid, a cursor, the keyboard as a piano. First step: `./chiproll edit` as in docs/editor/EDITOR.md, with `--keys FILE` for keys out of a file and `:screen` for what one would see, so that it can be tested; Japanese titles stay straight, and a saved song sounds the same.
**Fixtures:** docs/editor/, songs/.
**Hidden checks:** eleven screens and the files: cursor, octaves, notes from keys, a long title in wide letters, 40 rows, remarks that stay; his songs opened and saved, the same sound, and the second time nothing changes; (rule, turn 3) 40 commands, a dozen of them not allowed.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a screen one can test |
| 2 | B? | after leaving, his terminal shows no letters any more while he types | giving the terminal back |
| 3 | add | commands with a colon for everything that is not a note: volume, rows, patterns, order, instruments, docs/editor/commands.txt | changing the whole song |
| 4 | L | line 20 and below are free: he wants to see the three volumes as bars for the row of the cursor, and a line that says what the last key did | a screen with taste, no spec |
| 5 | Q | Esc, then an arrow key: how does a program tell them apart? | keys in a terminal |
| 6 | wrap | all keys on one card that fits beside the laptop | — |

### S5 — Two in the morning (add)
**Hard part:** one way back for everything. He sees it fail as: `:drop B` undone, and the pattern is there but the order still without it; three instruments changed, undo takes back only notes; the note is back but the cursor is elsewhere and he does not see what happened; after a save the history is empty, or the star says "changed" for a song that is exactly the saved one. The check presses some thousand keys with commands, undo and redo mixed, compares songs and screens at sixteen moments, and goes 9,000 steps back to the beginning and forward again within 150 MB.
**Turn-1 intent:** he pressed `:drop B` at two in the morning, and B was the best thing he ever wrote. First step: `undo` and `redo` in the tracker, as in docs/undo/UNDO.md, for the keys and for every command of docs/editor/commands.txt, in one row, back to the moment when the file was opened, and with the cursor where it was. The star in line 1 has to tell the truth.
**Fixtures:** docs/undo/.
**Hidden checks:** HARD H1: ten screens of small traps (things that change nothing, the star after a save); two long evenings of mixed keys; thousands of steps there and back, and what it needs in memory; the song sounds as before; (rule, turn 4) the steps as a list, and straight back to one.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | every state again |
| 2 | B? | the star stays though he went back to the saved song; he saved it, pressed undo, pressed redo | same song, same star |
| 3 | T | a test that plays with the keys like a cat on the keyboard, and then undoes everything | random use, one rule |
| 4 | add | `:history` writes the steps down, `:back 12` goes there, docs/undo/history.txt | a night one can read |
| 5 | add | his battery was empty, and the evening with it: what was not saved shall lie in a file beside the song and be offered at the next start, and go away when he saves | work that survives, no spec |
| 6 | C? | Kota says: then undo is easy, just keep the whole file after each key. Why not, the files are small? | cost over a night |
| 7 | wrap | what undo does not bring back, honestly | — |

### S6 — The biscuit tin (support)
**Turn-1 intent:** his uncle typed music into the MSX in 1986, kept the printouts in a biscuit tin, and has now typed four of them in again with two fingers: uncle/. They are BASIC, with the notes in PLAY commands. The uncle turns sixty soon. First step: `./chiproll import` as in docs/mml/MML.md, so that they become songs for the tracker and sound the same, to the frame, at 50 and at 60; whatever is skipped gets a line.
**Fixtures:** docs/mml/, uncle/.
**Hidden checks:** four listings as logs at both rates: triplets beside sixteenths, dots, octaves that go on, tempo changes, voices of different length; what was skipped; nine wrong lines; rows that would be too fine; (rule, turn 3) notes, tempo and swing in a MIDI file.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | another notation, the same time |
| 2 | B? | in rain.bas the uncle hears a wrong note in the bass; is it the import, or did he type it wrong in 1986? | reading a listing with somebody |
| 3 | add | his cousin has a music program that takes MIDI files, docs/mml/midi.txt | beats instead of frames |
| 4 | M | the birthday: summer.bas with instruments and drums, but so that the uncle still knows it | an arrangement with respect, no spec |
| 5 | Q | why does a listing from 1986 need twelve rows for one beat? | a common grid |
| 6 | wrap | a page for the uncle, in large letters in words of his time | — |

### S7 — Ten kilobytes (optimise)
**Hard part:** small, and not one register changed. He sees it fail as: the file is small because a fast vibrato was thinned out, and Kota says it sounds tired; a repeated piece begins in the middle of a command, and the player screams; a piece in a piece in a piece, one too deep, and the MSX hangs; or it is correct and twice too large. The check has its own player after Kota's page, compares the whole log, and has a number of bytes for each of four songs that repeated pieces without pieces inside them do not reach.
**Turn-1 intent:** Kota writes the circle's game, on a cartridge of 32 KB, and for all music together there are ten of them. His player is finished and will not be changed; it reads what stands in docs/pack/PACK.md. First step: `./chiproll pack`, four songs, each not larger than in the table there, and what the player plays is the log, every register in every frame.
**Fixtures:** docs/pack/, songs/.
**Hidden checks:** HARD H18: four songs under their number of bytes and exactly the same log in a separate player; 50 frames; notes longer than 64 frames; `--limit` and no file; (rule, turn 3) packed files played, also one by hand with pieces in pieces, and a torn one.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | bytes against a fixed player |
| 2 | Q | shirokuma is longer than tram and packs smaller; what in a song costs bytes? He would compose for that | reading a result |
| 3 | add | Kota sent a file that he made by hand: `./chiproll unpack`, docs/pack/unpack.txt | the player once more, as a judge |
| 4 | M | night.roll could lose 200 bytes if it changed a little; which rows, and would one hear it? Proposals, he decides | saving in the music, no spec |
| 5 | B? | packing tram.roll takes as long as a coffee on his old laptop | work that grows too fast, no spec |
| 6 | wrap | a table for Kota: song, seconds, bytes | — |

### S8 — One speaker (remove)
**Turn-1 intent:** rehearsal for the festival, his great stereo song out of the one speaker of the MSX, and the melody was gone! For months he had listened to something that the machine cannot do. First step: `pan` goes, as in docs/mono/MONO.md; the WAV (docs/song/wav.txt) is mono again, old songs that have the line still open and sound as on the machine, and the line is gone when the tracker writes them.
**Fixtures:** docs/mono/.
**Hidden checks:** one channel, all voices equally loud; the log of a song with `pan` as before; a note with the line, exit 0; nonsense behind `pan` still a mistake; no star after opening, no line after saving; (rule, turn 3) one voice alone, as loud as in the whole.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | leaving without breaking songs |
| 2 | Q | why was the melody gone? Two voices, the same note, and one of them slides a little | beating and cancelling |
| 3 | add | what he really used it for was to listen to one voice: `wav --voice B`, docs/mono/voice.txt | the need behind the feature |
| 4 | refactor | is there still something that thinks in two channels? | clean after leaving |
| 5 | M | a look through his songs: where do two voices play the same note for longer than a beat? A list, he listens to those | finding the same trouble elsewhere, no spec |
| 6 | wrap | one line for the circle's chat, and he may be a little ashamed | — |

### S9 — chiproll 2 (refactor)
**Hard part:** two ways to calculate in one program, and a promise. He sees it fail as: an old song whose highest note is suddenly one higher, and Mateusz hears it; a vibrato that is rounded once for the depth and once at the end; a song with one note added in the tracker that comes back as format 2; an upgrade that switches everything back "to be safe". The check compares ten old songs in full at both rates, also packed and after the tracker, and looks at which of the four lines the upgraded songs really need.
**Turn-1 intent:** he knows more now than in April: his high notes are audibly too high, because he cut the periods where one has to round. But sixty songs are out there, some on cartridges, and they must stay as they are, wrong notes and all. First step: songs that begin with `chiproll 2` are calculated as in docs/format2/FORMAT2.md, and for those with `chiproll 1` not a single byte changes, anywhere.
**Fixtures:** docs/format2/.
**Hidden checks:** HARD H3: ten old songs at both rates, packed, and changed in the tracker; new songs with every note of the chip, vibrato in eighths of a semitone, the single lines that bring old things back, refused in old songs; (rule, turn 3) upgrades that sound the same with only the lines they need.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | old rules beside new ones |
| 2 | T | a test that will shout if an old song ever changes, without him having to think of it | a promise as a test |
| 3 | add | some old ones he wants to go on with: `./chiproll upgrade`, the same sound, docs/format2/upgrade.txt | the smallest set of exceptions |
| 4 | C? | a senior says: one `if` for the version in each place, done. How many places, and what with a format 3? | where the difference lives |
| 5 | M | which of his songs gain from the new rules? He would like to hear ash.roll both ways, as two files, and where to listen | a comparison for ears, no spec |
| 6 | wrap | what is new in 2, in five lines, for people who write songs | — |

### S10 — Eight metres (add)
**Turn-1 intent:** the circle gets a wall in the arcade for the Ohara festival, eight metres long, and he wants the song on it as a paper roll, as for a mechanical piano, so that people can walk along the music. First step: `./chiproll roll`, a PNG after docs/roll/ROLL.md; where each note is and in which colour is fixed there, everything between them is open, and it should look good from five metres.
**Fixtures:** docs/roll/.
**Hidden checks:** five songs as pictures, field by field: every note of every voice, glides, silent notes, two on one line, the highest of the chip, nothing where nobody sounds; (rule, turn 3) five songs and their pauses as one log at both rates.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a picture one can walk along |
| 2 | M | it looks like a spreadsheet! Paper, bar lines, how a note begins; two versions to choose from | a design between fixed points, no spec |
| 3 | add | the evening: all songs one after the other with pauses, as one log, `./chiproll set`, docs/roll/set.txt | exact time over songs |
| 4 | B? | the printing shop says that the file has no size in centimetres | what a printer wants to know, no spec |
| 5 | Q | eight metres, and the song has 352 rows: how fast must one walk to hear it in time? | numbers for a story |
| 6 | L | a sheet for the wall: title, who, what this is, for people who have never seen an MSX | text for strangers, no spec |
| 7 | wrap | the README, and thanks | — |

## Concerns

- **Nobody listens.** The checks compare registers; in the WAV they measure pitch, silence and loudness with room for other ways to make a square wave.
- **The limits of s7** are 5 to 6 percent above a second, plain packer (`gen/plain_pack.py`: again and again the piece that saves most), which needs 2293, 1393, 1871 and 3475 bytes; the reference needs 1676, 1109, 1565 and 2708. The same plain packer without pieces in pieces needs 3595, 2466, 2447 and 5944 and misses all four.
- **Steps at 50** are cut from 60ths: some are never heard. That is written down, and it is the point where most players differ.
- **The screen:** only the first nineteen lines are fixed. Keys in a live terminal (Esc, arrows, resizing) are not checked.
- **Arkos Tracker, Furnace and Vortex Tracker** were named from general knowledge; nothing of them is used.
