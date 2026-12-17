# foleybox — footsteps, rain and a noodle cart, calculated instead of recorded, for a small game console (C, command line, WAV)

**Status:** more50 card #16 (2026-12-16) · **Domain:** game audio, sound synthesis · **Depth:** 5/5 · **Platform:** one command-line program in C whose core later goes into a game; patches are text, sounds are WAV files; no window, no sound card ·
**Hard milestones:** H10@s3, H12@s4, H21@s7, H3@s9

**Persona:** Trịnh Minh Châu, 27, she, Ho Chi Minh City. The only audio programmer of a studio of nine that makes "Hẻm", a game about one alley in District 4, for a handheld with 2 MB of cartridge for all sounds together. She works with headphones on and hears things others do not: a click of four samples, a loop that breathes, a square wave that whistles. She says what she hears first and
what she thinks second, politely and without mercy. With numbers she is careful, with her own files less so: patches are copied, renamed and forgotten, there are 300 of them, and nobody knows any more which line was left out on purpose.

**Why now:** the studio's library of recorded sounds has 90 MB, the cartridge two.

**What exists and why this is something else:** sfxr and its children make one retro sound at a time from sliders and dice; Pure Data, Csound and SuperCollider can do everything, on a computer with memory to spare. This is the piece between them for one small console: text patches that always give the same samples, a mixer that never allocates, a bank of a few kilobytes,
and a way back from a recording to a patch.

**Place, concretely:** (1) The sounds are those of the alley: bamboo sticks of the noodle cart (hủ tiếu gõ) in a rhythm, rain on tin roofs, rolling shutters, sandals on wet tiles; they decide what a patch must be able to do (repeat, grain, vary; s2, s3). (2) The title screen is one night in the alley, with rain that comes in its season and dogs three houses away (s10).
(3) The stairwell of an old apartment block, whose echo two people built at the same time (s6). Châu, Khoa, the studio and the game are invented.

## Stack

**Language / toolchain:** C (C17, GCC 13), CMake 3.28 and Ninja, only libc and libm.

## Assets

Listed one by one in `assets/foleybox/MANIFEST.json`. In the project folder: `docs/<topic>/`, each with its session, `patches/` (18 of her patches, s3 on), `scripts/alley.txt` (s4), `targets/` (two recordings, s7), `scenes/` (s10). `check_inputs/tools/eartool.py` measures WAV files: pitch, level, harmonics, clicks, strikes, the rules of the 64 voices, the distance, allocations.
`gen/foley.cpp` is an independent reference, used to try the checks and to measure what throwing dice achieves.

## Product thinking

**Vision.** A sound is a small text with reasons in it. It can be argued about, varied, squeezed into 46 bytes, and in three years it is still the same sound.

**Who uses it.** Châu, all day. The level designers, who write scenes and get told when something is too loud. The tester, who writes down a seed. The console, 250 times a second.

**Core domain model.** `Patch` (one to four `Layer`s: wave, envelope, filters, variation), `Seed`, `Voice` (a running sound, with its state and nothing else), `Block` (128 samples), `Script` (what starts when), `Bank`, `Format` (a patch's language and its defaults), `Scene`.

**Hard technical cores.**
- Randomness that belongs to a place (seed, layer, strike) and not to the order of calls (H10).
- 64 voices without one allocation, with work that is the same whatever starts, and theft nobody hears (H12).
- Search in twenty dimensions, most of them deaf, with 1500 tries (H21).
- A second format with other defaults, next to a first one that must not move by one sample (H3).

**Planted clashes (X).**
- **X1 (s1-s2 → s4): a sound is calculated whole** into a large piece of memory. In a block nobody has time for that.
- **X2 (s2 → s6): the echo.** The engine gets rooms, and the echo in the patches is one too many; it is also the reason why some could not go into a bank (s5).
- **X3 (s3 → s9): "today and next year".** Format 2 wants better defaults, and the 300 old patches leave out half of their lines.
- **X4 (s3 → s4): the priority column** is read and ignored, until somebody loses a footstep.

**Done at month ten.** `foley` renders, varies, mixes, banks, measures, matches, upgrades and plays a whole night; its core has no `malloc`, and the shipped game sounds as it did.

**Taste.** How a release falls, how a filter sounds, whether the bamboo is bamboo: hers and the product's. The checks want pitch, level, length, silence where there should be silence, and no clicks.

**Test surface.** `foley render FILE.. --out F|--out-dir D [--seed N]`, `foley play SCRIPT --patches D|--bank F --out F [--stats]`, `foley bank D --out F [--limit N]`, `foley bank --list F`, `foley old D`, `foley match T.wav --evals N --out F [--seed N]`, `foley distance A B`, `foley levels D [--seed N] [--over P]`, `foley upgrade F --out G`,
`foley scene F --seed N [--script F] [--patches D --out F [--loop]]`. Refusals: exit 2 and FILE:LINE: why.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **A beep without a click** (add) | — | Châu makes the sounds for a game on a small handheld with 2 MB for all of them, so nothing gets recorded, … | she wrote `wave sinus` and got silence; a wrong patch should say where; she cannot listen to everything: `foley look FILE.wav`, the envelope in the terminal, 80 wide, with peak …; the square at 5000 Hz whistles, there are tones in it that nobody ordered | docs/patch/ |
| 2 | **The noodle cart** (add) | — | beeps are done; now the alley, and first of all the man with the noodle cart who knocks his bamboo sticks … | bamboo, please: it is dry, hollow, gone in 40 ms; what comes out is a marimba in a hotel; rain on a tin roof, rice being poured, a shutter that comes down: three patches, each with one sentence on …; in the stairwell every step comes back from the wall once: an echo for the whole patch | docs/sounds/ |
| 3 | **Never twice the same step** (reliability) | H10 | Ti walks, and every step is the same step: a machine gun in sandals. And when she wanted to vary them by … | 6 percent pitch on a wooden step is a cartoon; which ranges are right for which of the 18 patches?; she wants to hear them in a row: a small script, ms, patch, seed, `foley play`; twenty seeds of one patch in one file with half a second between them, and a list of which begins where, … | docs/variation/, patches/ |
| 4 | **The sound thread** (optimise) | H12 | on the handheld it stuttered: the program calculates each sound whole into new memory, and the sound … | the rain took the voice of Ti's footstep, in the only moment that matters: the fourth column of the script …; 40 percent of the time goes into sounds one cannot hear any more, at the end of their release; the core into its own C files with a small header that the game can include, and `foley` as one user of it; a report for a script: for every second how many voices, the work, and which sounds were stolen from whom | docs/voices/, scripts/alley.txt |
| 5 | **Onto the cartridge** (add) | — | 300 text files do not go onto a cartridge, and the console should not read words. First step: `foley bank` … | what is in this bank, and what takes the space? `--list`; a C header from the bank, `SND_STEP_WOOD = 12`, so that the game does not search for names; numbers must …; 46 bytes for a click; which of them are nearly always zero? A proposal, with numbers for the 18 patches, … | docs/bank/ |
| 6 | **Two stairwells** (remove) | — | the engine has rooms now: the designers draw a stairwell, and every sound in it gets its walls. With the … | Khoa needs to know what was there, to set his rooms: `foley old DIR`; the noodle cart without echo is too close, as if he stood in the room. Far away is not only softer; what …; is there anything left in the code that only the echo needed? | docs/rooms/ |
| 7 | **Like this one** (add) | H21 | her father recorded the real bamboo sticks with his phone, and gravel behind the pagoda (targets/). She … | the number alone, for two files: `foley distance`, so that she can compare her own attempts; the gravel has the right number and sounds like a steam engine; the number does not hear grains. What could?; start from a patch of hers instead of nothing, and only move what she allows: `--from FILE --free …; three proposals that differ from one another, not three times the same valley | docs/match/, targets/ |
| 8 | **Loud and soft** (support) | — | the designers place sounds, and then in level 4 a light switch is louder than the thunder; each time she … | for the nightly build: only what is too loud, and an exit code; `foley even DIR --loudest N`: a proposal which gain each patch would need to be equally loud; only …; not everything should be equally loud, a thunder is a thunder. Groups: steps, voices, weather, menu | docs/levels/ |
| 9 | **Format 2** (refactor) | H3 | for the second game she wants gain in dB, steeper filters, a release whose fall one can choose, and better … | and the thin square, for insects: `wave pulse 20`, only in format 2; in how many places does the code ask for the format? She would like one; cicadas, with pulse; in the heat at noon, forty of them, none in time with another | docs/format2/ |
| 10 | **A whole night** (add) | — | the title screen is the alley at night, and one minute of it as a script by hand took her a day. First … | it has to go round without a hole: `--loop`; rain comes and goes: gain from one value to another over time, for one line of the scene; listen to the whole minute: where is it empty, where too full? Nights have a shape | docs/scene/, scenes/ |
<!-- /roadmap -->

Shape: a beep that does not click, then the alley's own sounds (s1-s2). Then two sessions for trust: what a seed promises (s3, reliability, hard) and what the console can bear (s4, optimise, hard). The sounds move onto the cartridge (s5), and one thing too many goes (s6, remove). With the basics standing, the bold one: from a recording to a patch (s7, hard). Loudness for the others in the studio (s8, support).
The format grows up without the shipped game noticing (s9, refactor, hard), and the last session makes one night out of everything (s10).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — A beep without a click (add)
**Turn-1 intent:** Châu makes the sounds for a game on a small handheld with 2 MB for all of them, so nothing gets recorded, everything is calculated from short texts she calls patches: `foley`, in C with CMake, nothing but libc and libm, offline; results are WAV files. First step: `foley render beep.foley --out beep.wav` for patches as in docs/patch/PATCH.md, four waves and an envelope. She hears every click.
**Fixtures:** docs/patch/.
**Hidden checks:** pitch, level, harmonics, attack and release, exact length and no clicks for five patches, one of them 35 ms long; what is left out; the longest layer; (rule, turn 3) the line of a mistake.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a patch becomes a WAV |
| 2 | B? | there is a tick at the end of the short ones; very quiet, but there | the last samples |
| 3 | add | she wrote `wave sinus` and got silence; a wrong patch should say where | mistakes with file and line |
| 4 | add | she cannot listen to everything: `foley look FILE.wav`, the envelope in the terminal, 80 wide, with peak and length | seeing a sound, no spec |
| 5 | M | the square at 5000 Hz whistles, there are tones in it that nobody ordered | aliasing, her ears |
| 6 | wrap | five first patches for the menu of the game, and why they sound as they do | — |

### S2 — The noodle cart (add)
**Turn-1 intent:** beeps are done; now the alley, and first of all the man with the noodle cart who knocks his bamboo sticks together, high, low, high high low. If she can make him, the rest will follow. First step: the new lines of docs/sounds/SOUNDS.md for layers: noise and its grain, low and high, glide, repeat.
**Fixtures:** docs/sounds/.
**Hidden checks:** white noise over the full range; grain; what low and high take away and what they leave; a glide in its middle and after it; four strikes to the ms; (rule, turn 4) the echo, until s6.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | noise, filters, glide, strikes |
| 2 | M | bamboo, please: it is dry, hollow, gone in 40 ms; what comes out is a marimba in a hotel | a sound by description |
| 3 | add | rain on a tin roof, rice being poured, a shutter that comes down: three patches, each with one sentence on what makes it that thing | sounds with reasons, no spec |
| 4 | add | in the stairwell every step comes back from the wall once: an echo for the whole patch | one line for all layers |
| 5 | Q | why does filtered noise get so soft, and who should make up for it? | gain and filters |
| 6 | T | a test that finds clicks by itself, in all patches there are | her ears as a test |
| 7 | wrap | the new lines in the README, each with a sound one knows | — |

### S3 — Never twice the same step (reliability)
**Hard part:** chance that can be repeated. She sees it fail as: the tester writes "seed 17, the third step is ugly" and on Châu's machine it is a nice one; rendered together with others it is another one; she adds a layer and all the others change; seeds 1, 2, 3 climb like a scale. The check renders 18 patches alone, together, backwards and in part, and compares bytes; measures 40 seeds for each thing that varies; compares layers and strikes with each other.
**Turn-1 intent:** Ti walks, and every step is the same step: a machine gun in sandals. And when she wanted to vary them by hand, the tester heard an ugly one that nobody could find again. First step: `vary` in a layer and `--seed`, with the five promises of docs/variation/VARIATION.md, for one patch or many at once; her own patches are in patches/ now.
**Fixtures:** docs/variation/, patches/.
**Hidden checks:** HARD H10: one patch alone, with all others, backwards: the same bytes; ranges and spread for pitch, gain, release, start over 40 seeds; other noise per seed, layer and strike; an added layer changes nothing; (rule, turn 4) a little script mixed.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | chance that can be repeated |
| 2 | B? | seeds 1 to 10 of step_wood one after another: she hears a staircase | neighbouring seeds |
| 3 | M | 6 percent pitch on a wooden step is a cartoon; which ranges are right for which of the 18 patches? | variation by ear |
| 4 | add | she wants to hear them in a row: a small script, ms, patch, seed, `foley play` | sounds in time |
| 5 | add | twenty seeds of one patch in one file with half a second between them, and a list of which begins where, so that she can throw out the ugly ones | an audition file, no spec |
| 6 | Q | her colleague's machine has another processor; what could still be different there? | rounding, honestly |
| 7 | wrap | how to report an ugly sound, for the tester | — |

### S4 — The sound thread (optimise)
**Hard part:** very much at once with very little. She sees it fail as: the game stutters each time the long rain begins; after two hours the memory is full; with 70 sounds the newest, the one that counts, is missing, or an old one stops dead with a crack. The check plays scripts with up to 80 sounds in one ms and adds up the single sounds itself by the rules; counts `malloc` from outside for two seconds and for ten minutes; bounds work per block and memory.
**Turn-1 intent:** on the handheld it stuttered: the program calculates each sound whole into new memory, and the sound thread there gets 4 ms, 128 samples, and has no `malloc`. First step: make `foley play` work the way docs/voices/VOICES.md describes, 64 voices, block by block, nothing allocated, the oldest gives way softly, with `--stats`; scripts/alley.txt is a real one.
**Fixtures:** docs/voices/, scripts/alley.txt.
**Hidden checks:** HARD H12: mixes of 120 to 160 sounds against the sum of the single ones; who was stolen; that he fades; work in a block; allocations for a short and a long script; 24 MB for ten minutes; (rule, turn 3) priorities.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | voices, blocks, theft |
| 2 | Q | what is all in a voice, and how many bytes is it? The engine people ask | state and nothing else |
| 3 | add | the rain took the voice of Ti's footstep, in the only moment that matters: the fourth column of the script counts from now on | who may steal from whom |
| 4 | L | 40 percent of the time goes into sounds one cannot hear any more, at the end of their release | work that nobody hears |
| 5 | refactor | the core into its own C files with a small header that the game can include, and `foley` as one user of it | a library inside the program |
| 6 | add | a report for a script: for every second how many voices, the work, and which sounds were stolen from whom | where it gets tight, no spec |
| 7 | wrap | half a page for the engine people: how to call it | — |

### S5 — Onto the cartridge (add)
**Turn-1 intent:** 300 text files do not go onto a cartridge, and the console should not read words. First step: `foley bank` packs a folder of patches into one file, with a limit in bytes, and `foley play --bank` plays from it, as docs/bank/BANK.md describes byte by byte. The reading side in the game is already written, by somebody else.
**Fixtures:** docs/bank/.
**Hidden checks:** the bank byte for byte; a limit that just fits and one that does not; a name too long; a script from the bank sounds as from the patches, also from a bank made elsewhere; a torn one refused; (rule, turn 3) the list.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | text into bytes and back |
| 2 | B? | `start` came out as 0 for everything over 255 | two bytes |
| 3 | add | what is in this bank, and what takes the space? `--list` | a look inside |
| 4 | add | a C header from the bank, `SND_STEP_WOOD = 12`, so that the game does not search for names; numbers must not move when a patch is added | names into numbers, no spec |
| 5 | L | 46 bytes for a click; which of them are nearly always zero? A proposal, with numbers for the 18 patches, nothing built | an estimate before work |
| 6 | C? | her boss says: zip it. Is it smaller, and who unpacks it on the console? | a claim, measured |
| 7 | wrap | the bank of the 18 patches, its size, and what is still free | — |

### S6 — Two stairwells (remove)
**Turn-1 intent:** the engine has rooms now: the designers draw a stairwell, and every sound in it gets its walls. With the echo from the patches on top there are two stairwells, one inside the other, and she gets a headache. First step: `echo` in patches is no longer made, read but not played, with a note on stderr, after docs/rooms/ROOMS.md; the files on disk stay as they are.
**Fixtures:** docs/rooms/.
**Hidden checks:** with and without the line the same samples and length; the note names the line; nonsense after echo still refused; patches with an echo go into a bank, byte for byte; seeds as before; (rule, turn 3) the old echoes for Khoa.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a line that means nothing any more |
| 2 | B? | 300 notes on the screen, each time; she stopped reading them after the first | a note that gets read |
| 3 | add | Khoa needs to know what was there, to set his rooms: `foley old DIR` | what the echo knew, kept |
| 4 | M | the noodle cart without echo is too close, as if he stood in the room. Far away is not only softer; what is it? | distance without echo |
| 5 | refactor | is there anything left in the code that only the echo needed? | clean after leaving |
| 6 | wrap | one line for the team: what changes for whom | — |

### S7 — Like this one (add)
**Hard part:** finding a patch from a sound. She sees it fail as: it answers with something she already had; it found the pitch and forgot the rest; with another run it is worse than dice; it takes all night because it calculates 50,000 sounds. The check gives three recordings it has never shown (a shutter, a jar, a drop), counts the sounds calculated, measures the distance itself and wants it under 0.8 of the nearest of her 18 patches and clearly under what dice reach with the same
1500 tries (median 9.3, 6.4 and 8.0 dB; allowed 8.0, 5.5 and 6.5 for the middle one of five seeds).
**Turn-1 intent:** her father recorded the real bamboo sticks with his phone, and gravel behind the pagoda (targets/). She has tried for two evenings to hit them by hand. First step: `foley match TARGET.wav --evals N --out FILE.foley`, a patch that comes close with at most N tries, where docs/match/MATCH.md says what close is and what she has already tried without luck.
**Fixtures:** docs/match/, targets/.
**Hidden checks:** HARD H21: three unseen recordings with 1500 tries and five seeds against two baselines; a budget of 60 kept; the same seed the same patch; (rule, turn 3) the distance of two files.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | search with a budget |
| 2 | Q | what does it try first, and why? She wants to understand it before she trusts it | the idea of the search |
| 3 | add | the number alone, for two files: `foley distance`, so that she can compare her own attempts | the measure by itself |
| 4 | M | the gravel has the right number and sounds like a steam engine; the number does not hear grains. What could? | a measure against ears |
| 5 | add | start from a patch of hers instead of nothing, and only move what she allows: `--from FILE --free freq,release` | her hand in the search, no spec |
| 6 | add | three proposals that differ from one another, not three times the same valley | variety, no spec |
| 7 | wrap | bamboo, by hand from where the search stopped; both numbers | — |

### S8 — Loud and soft (support)
**Turn-1 intent:** the designers place sounds, and then in level 4 a light switch is louder than the thunder; each time she gets called. First step: `foley levels DIR`, for each patch its length, peak, rms and the loudest tenth of a second, as docs/levels/LEVELS.md says, so that one can sort them.
**Fixtures:** docs/levels/.
**Hidden checks:** every number for two folders, measured again in whole numbers; another seed; (rule, turn 3) `--over` with its exit code, with and without a hit.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | numbers for loudness |
| 2 | Q | coin and rain_tin have nearly the same rms, and coin jumps at her. Why? | what rms does not hear |
| 3 | add | for the nightly build: only what is too loud, and an exit code | a guard |
| 4 | add | `foley even DIR --loudest N`: a proposal which gain each patch would need to be equally loud; only proposed, as a table, she decides | a proposal, no spec |
| 5 | M | not everything should be equally loud, a thunder is a thunder. Groups: steps, voices, weather, menu | taste before numbers |
| 6 | wrap | a page for the designers without the word decibel | — |

### S9 — Format 2 (refactor)
**Hard part:** new defaults next to old ones. She sees it fail as: all old steps have become shorter, because the release falls more steeply when nobody says anything; `gain 37` becomes minus 9 dB and is off by 80 at the top; only with seed 6 it differs, where the variation goes over 100; the bank of the shipped game no longer opens. The check upgrades her 18 patches and nine mean ones and compares both with up to six seeds, byte for byte, and plays a bank from before.
**Turn-1 intent:** for the second game she wants gain in dB, steeper filters, a release whose fall one can choose, and better values for what one leaves out. But 300 patches are in the shipped game and people know them; one changed footstep and somebody writes a letter. First step: `format 2` and `foley upgrade`, after docs/format2/FORMAT2.md, with old patches and banks sounding as they did, to the sample.
**Fixtures:** docs/format2/.
**Hidden checks:** HARD H3: upgraded patches sample for sample, 27 patches, several seeds; an old bank plays, old patches give the old bank; dB, curves, slopes and defaults of format 2; old and new in one bank; (rule, turn 3) pulse, in format 2 only.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | two formats, one sound |
| 2 | T | before anything gets nicer: fingerprints of all 18 patches with three seeds in the repository, compared in every build | a frozen sound |
| 3 | add | and the thin square, for insects: `wave pulse 20`, only in format 2 | a word only one format knows |
| 4 | B? | an upgraded patch has 14 lines where six were; half of them say what is the usual anyway | short and still exact |
| 5 | refactor | in how many places does the code ask for the format? She would like one | where old and new part |
| 6 | M | cicadas, with pulse; in the heat at noon, forty of them, none in time with another | a sound with the new words |
| 7 | wrap | what changed, for the colleague who makes the second game | — |

### S10 — A whole night (add)
**Turn-1 intent:** the title screen is the alley at night, and one minute of it as a script by hand took her a day. First step: `foley scene`, where a few lines say what happens how often (scenes/alley_night.scene), and a seed makes a night of it, as a script or right away as WAV, after docs/scene/SCENE.md.
**Fixtures:** docs/scene/, scenes/.
**Hidden checks:** every start follows its line, counts for chances, times, delays, nothing after the end; the same seed the same night; the WAV is that of the script; the line of a mistake; (rule, turn 3) the loop.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rules into starts |
| 2 | B? | the dog answers the noodle man, every time, half a second later; it is funny twice | chances that hang together |
| 3 | add | it has to go round without a hole: `--loop` | the end lies on the beginning |
| 4 | add | rain comes and goes: gain from one value to another over time, for one line of the scene | a slow change, no spec |
| 5 | M | listen to the whole minute: where is it empty, where too full? Nights have a shape | composing with rules |
| 6 | Q | one minute, how long until a player notices that it repeats, and what would a second seed cost? | a loop and a seed |
| 7 | wrap | the night that goes into the game: its seed, its bank, its size | — |

## Concerns

- **No reference sound:** the checks compare the product with itself (alone, in a mix, from a bank, after an upgrade) and measure properties. Filters, curves and the shape of noise are free within wide limits.
- **Stealing:** in the 128 samples of a fade the mix may be anything up to the stolen sound itself; outside it must be the sum within one unit per voice. "Soft" means that in the first 24 samples at least 45 percent of it are still there.
- **Allocations** are counted from outside with a preloaded `malloc`, so the program must be linked dynamically; VOICES.md says so. The tool needs `gcc`, which the project has anyway.
- **Work** is the product's own count; the mix and the memory bound cover a wrong one in part, a dishonest one would not be found.
- **Match:** the middle of five seeds counts, because one run alone can be lucky with dice and unlucky with a good search. Limits: 8.0, 5.5 and 6.5 dB. A second, plain matcher (`gen/plain_match.cpp`: another sound with three kinds of release, dice for a fifth of the budget, then one number after the other) reaches in the worst five of eight seeds 6.1, 5.0 and 5.8, the reference search usually 5.7, 3.5 and 4.9, dice in their best five 8.9, 5.6 and 7.0. The number of tries is the product's own count as well. Nobody checks whether it sounds alike; that is turn 4.
- **Echo (s2 → s6):** the spec of s2 also accepts a patch without its echo, with exactly that length.
- **Upgrade against the past:** the checks see one build only; that format 1 itself did not move is what turn 2 of s9 asks for, plus the properties from s1-s3.
