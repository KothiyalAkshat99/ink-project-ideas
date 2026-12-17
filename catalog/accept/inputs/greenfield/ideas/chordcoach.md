# chordcoach — a choir that sings from numbers: its notation read and written without loss, played, harmonised by strict rules, and marked so that one slip is one slip (C++, standard library, files in and out)

**Status:** more50 card #39 (written 2026-12-16) · **Domain:** music notation, sound, constraint search, sequence comparison · **Depth:** 5/5 ·
**Platform:** C++20, one command-line program, text songs and WAV files · **Hard milestones:** H14@s3, H19@s5, H13@s7, H18@s9

**Persona:** Tevita Moala, 56, he, Nukuʻalofa. Tevita Moala looked after telephone exchanges for thirty years and directs the choir of his church since he was twenty-five. He is kind with singers and strict with harmony: two voices that go up in fifths he hears through a closed door. He reads C++ well, writes it a little old-fashioned, and
explains what he wants with something that happened in the hall on Tuesday. His weak spot: he believes that a notation everybody in the hall can sing is a notation everybody types in the same way.

**Why this, why now:** "They do not read, they remember. After two weeks they know page 1 to 20. I need lines that I do not know either."

**What exists:** MuseScore and LilyPond set staff notation, music21 analyses it, EarMaster drills ears on staves and note names, and ABC is a text form of Western melodies; numbered notation in those tools means 1 to 7. Nothing reads the 3 to 9 of Tongan choirs in the way they write it, harmonises inside it, and marks a
dictation by the number of slips and not by the number of wrong places.

**Place, concretely:** (1) The notation is the one of the place: 3 to 9, struck numbers, four voices called fasi, kānokano, tēnoa and laulalo. (2) Faka Me, the children's Sunday, is the first Sunday in May, and the week before has no rehearsal. (3) Half of the tenors work on the wharf in three shifts and practise at home with a file on a
phone. (4) The hall is 14 metres long and the wall sheet has to be read from the back. He, his choir and his singers are invented.

## Stack

**Language / toolchain:** C++20, g++ 13, CMake, Ninja, standard library only, CTest.

**Kept hand-written (the measurable core):** the parser and the one way to write a song; fractions of a beat; sound from numbers; a search for four voices that is complete; the smallest number of slips between two lines; memory for what was already tried.

**Size:** songs of up to a hundred bars, a year of about two hundred exercises.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | g++, CMake, standard library |
| Run offline | PASS | text in, text and WAV out |
| Assets obtainable | PASS | own songs, generated tunes and answers with a seed |
| Testable objectively | PASS | notation exact by his doc; creative output held against written rules; sound measured |
| Size | PASS | well under 1 MB |
| Plain machine | PASS | no sound card, no display needed |

## Assets

**Where he keeps it:** one folder: `docs/` (how he wants it), `songs/`, `rules/`, `heard/` (what singers wrote), `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/TONES.md`, `songs/first.song`, `songs/harbour.song`, `notes/why.txt` | numbers, keys, sound; two tunes | s1 |
| `docs/SIGHT.md`, `notes/first-sight.txt` | lines by level | s2 |
| `docs/NOTATION.md`, `songs/morning.song`, `songs/round.song`, `notes/typed.txt` | the whole notation; songs typed by the young people | s3 |
| `docs/SHEET.md`, `notes/wall.txt` | the sheet on the wall | s4 |
| `docs/HARMONY.md`, `songs/tune.song`, `songs/sione.song`, `notes/fifths.txt` | fourteen rules; a tune; a song from another church | s5 |
| `docs/NO-CLICK.md`, `notes/sunday.txt` | why the click goes | s6 |
| `docs/MARKS.md`, `heard/ana.song`, `heard/semisi.song`, `notes/semisi.txt` | what one slip is; two dictations | s7 |
| `docs/RULES.md`, `rules/sione.rules`, `notes/borrowed.txt` | rules as a file | s8 |
| `docs/YEAR.md`, `notes/october.txt` | a year without repeats | s9 |
| `docs/TAPES.md`, `notes/shifts.txt` | files to practise with | s10 |

Check-time only (`check_inputs/`, never staged): songs in many ways of typing, tunes with and without a way to four voices, songs spoiled in one place, answers with one to four slips, rule files; judges that listen to WAV files and know the notation and the rules a second time.

## Product thinking

**Vision.** On Tuesday there is a new line on the wall that nobody knows, not even he, and on Thursday Semisi gets 12 of 13.

**Core domain model.** `Number` (degree, struck, octave), `Voice` (numbers with beginnings and lengths as fractions), `Song` (key, time, bars, double bars, voices, words, chords), `Line` (for first sight, by level), `Chord` and `Voicing`, `Rules`, `Slip`, `Year`, `Tape`.

**Hard technical cores.** One song behind many ways of typing it; rules that involve two voices and two moments, and knowing that there is no way; the smallest explanation of an answer; two hundred exercises that do not repeat, found without trying everything again.

**Planted clashes.**
- **X1 (s1 → s3):** one number is one beat and a bar is always full; then beats hold four numbers, tones go over the bar line and the first bar is short.
- **X2 (s1 → s6):** he wants a tick on every beat; after a Sunday he never wants to hear it again, and the scripts that ask for it go on running.
- **X3 (s5 → s8):** forty years of rules are built into three places; then another church has others.
- **X4 (s5 → s9):** for one tune any way to four voices is good; for a year the row of chords must be new each time, and trying again is what costs.

**Done at month 10.** A hall that reads, tenors who practise in a crane, and another church with its own rules file.

**Test surface.** `build/chordcoach play|tones|line|write|notes|sheet|parts|check|mark|year|tape|tapes`, files as named in his docs.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **Not a telephone number** (add) | — | lists for five tunes in five keys, with tails, dots and struck numbers; WAV files measured beat by beat (pitch, beginnings, silence, length, no clicks at the joins); eight mistakes with file and line; (rule, turn 3) a tick on every beat (gone from s6 on, then it says so). | `docs/TONES.md`, `songs/first.song`, `songs/harbour.song`, `notes/why.txt`. | — |
| 2 | **Page 1 to 20 by heart** (add) | — | forty lines each for levels 1, 2 and 3 in different keys, times and lengths, every one held against the doc, at least twenty-five of them different, the same seed the same line; (rule, turn 3) level 4 with one struck 6 between two 7. | `docs/SIGHT.md`, `docs/TONES.md`, `notes/first-sight.txt`. | — |
| 3 | **What is on paper** (reliability) | H14 | HARD H14: eight songs in many ways of typing, written, listed, and written again; six mistakes with line; four voices that can all be heard; the lists of s1; (rule, turn 3) the song made again from its list. | `docs/NOTATION.md`, `docs/TONES.md`, `songs/morning.song`, `songs/round.song`, `songs/harbour.song`, `notes/typed.txt`. | — |
| 4 | **Fourteen metres** (support) | — | six songs with wide and narrow beats, a short first bar, double bars inside a row, rows of 76 columns; `write` and `tones` as before; (rule, turn 3) the same with letters for the organ. | `docs/SHEET.md`, `docs/NOTATION.md`, `songs/morning.song`, `songs/round.song`, `notes/wall.txt`. | — |
| 5 | **An empty room** (add) | H19 | HARD H19: nine tunes with a way, three seeds each, every rule checked; nine without; his own tune; songs written as before; (rule, turn 3) seventeen songs, each spoiled in one place, with all mistakes in order. | `docs/HARMONY.md`, `docs/NOTATION.md`, `songs/tune.song`, `songs/sione.song`, `notes/fifths.txt`. | — |
| 6 | **Listen to each other** (remove) | — | three songs with `--click`, slow, quick and with four voices: no tick, the same bytes as without, the line on the error output; the tones as before. | `docs/NO-CLICK.md`, `docs/TONES.md`, `songs/first.song`, `notes/sunday.txt`. | — |
| 7 | **The wrong stair** (add) | H13 | HARD H13: Ana and Semisi; twenty-one answers with one explanation, sixteen with several, over lines with silence, divided beats and struck numbers; (rule, turn 3) each slip with its place, where only one explanation is the smallest. | `docs/MARKS.md`, `heard/ana.song`, `heard/semisi.song`, `songs/tune.song`, `notes/semisi.txt`. | — |
| 8 | **Whose rules** (refactor) | — | fifteen spoiled songs against three other rule files, and Sione's song against his; four voices by other rules, checked by the same; four mistakes in rule files with line; without a file as before; (rule, turn 3) rules/mine.rules gives what the program does without a file. | `docs/RULES.md`, `docs/HARMONY.md`, `rules/sione.rules`, `songs/sione.song`, `notes/borrowed.txt`. | — |
| 9 | **Filipe sings number 23** (optimise) | H18 | HARD H18: fifty weeks with every exercise checked against both docs, nothing twice, beginnings different in any four weeks, at most 200,000 chords; eight weeks around Faka Me; `parts` and `line` as before; (rule, turn 3) a second year that repeats nothing of the first. | `docs/YEAR.md`, `docs/SIGHT.md`, `docs/HARMONY.md`, `notes/october.txt`. | — |
| 10 | **Viliami in the crane** (add) | — | two songs, tēnoa and laulalo: strength of each voice, the first tone, the beat of silence, length; `play` with all voices equally loud; lists as before; (rule, turn 3) 70 of 100 of the speed at the same pitch, and bars 4 to 5 with a tone that began before; (rule, turn 4) a folder of songs. | `docs/TAPES.md`, `docs/NOTATION.md`, `songs/morning.song`, `notes/shifts.txt`. | — |
<!-- /roadmap -->

Shape: numbers to sound (s1); lines by level (s2); what is on paper (s3, reliability); the wall (s4, support); four voices (s5); no more click (s6, remove); fair marks (s7); whose rules (s8, refactor); a year (s9, optimise); tapes for the shifts (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — Not a telephone number (add)
**Turn-1 intent:** Tevita Moala directs a church choir in Nukuʻalofa that sings from numbers, 3 to 9, and he wants to train their ears (notes/why.txt). He builds his own program in C++, standard library, CMake; songs are text files, sound goes to WAV, no windows. docs/TONES.md says how a song is typed and what the numbers are in hertz. First step: `play` for one voice, songs/first.song, and `tones`, which lists what it has understood.
**Fixtures:** `docs/TONES.md`, `songs/first.song`, `songs/harbour.song`, `notes/why.txt`.
**Hidden checks:** lists for five tunes in five keys, with tails, dots and struck numbers; WAV files measured beat by beat (pitch, beginnings, silence, length, no clicks at the joins); eight mistakes with file and line; (rule, turn 3) a tick on every beat (gone from s6 on, then it says so).

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | numbers to hertz, samples from beats |
| 2 | B? | in a long tune the last tones come late | adding rounded lengths |
| 3 | add | `--click`, a short tick on every beat, as the doc says | mixing |
| 4 | add | three kinds of sound to choose from: a reed organ, a soft voice, a bell that fades, each a few overtones in a table (no spec) | a better sound without breaking the pitch |
| 5 | Q | why 440 and twelve equal steps, when his choir without an organ sings thirds lower (explain only) | tuning |
| 6 | wrap | README with the first song in it | — |

### S2 — Page 1 to 20 by heart (add)
**Turn-1 intent:** his singers know the book by heart after two weeks and do not read any more (notes/first-sight.txt). He wants lines that nobody has ever seen, himself included. docs/SIGHT.md has a table of levels, from steps only to leaps, with rules about beginnings, ends and the highest tone. `line` writes such a line as a song file, the same for the same seed. Levels 1 to 3 first; level 4 has a struck number and is for later.
**Fixtures:** `docs/SIGHT.md`, `docs/TONES.md`, `notes/first-sight.txt`.
**Hidden checks:** forty lines each for levels 1, 2 and 3 in different keys, times and lengths, every one held against the doc, at least twenty-five of them different, the same seed the same line; (rule, turn 3) level 4 with one struck 6 between two 7.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | generating under rules |
| 2 | C? | every line of every level keeps every rule (claim) | a checker beside the generator |
| 3 | add | level 4, the last row of the table | a rule about three neighbours |
| 4 | M | some lines are correct and boring, up and down between two tones: the program makes ten and takes the one with the best shape, he explains what he likes (no spec) | a measure of taste |
| 5 | support | `answer-sheet`: a page with the beats empty, only bar lines and the first number, to write by ear (no spec) | the same song, hidden |
| 6 | T | a thousand seeds against the table | properties |
| 7 | wrap | README: the levels | — |

### S3 — What is on paper (reliability)
**Hard part:** the same song can be typed in many ways, and the difference between a tone that goes on and a tone that is sung again must never be lost, over divided beats, bar lines and lines of the file. He sees it fail as: tenors who sing twice what they should hold; page 12, where everything is three beats off because it begins before the bar; a file that is different each time it is written. The check gives
eight songs typed in different ways, in 2/4 up to 12/8, and wants the written form, the list of tones and the way back from the list to the byte; what was written must be left alone when written again.
**Turn-1 intent:** eleven songs came back from the young people, and Ana, Filipe and Lupe each typed in their own way; some have four voices, and page 12 begins before the bar (notes/typed.txt). docs/NOTATION.md is all of it: divided beats, tones that go on, 6/8, double bars, words. The program has to read what they typed, and `write` gives the one form he wants, with nothing lost. `tones` and `play` understand the same songs. The way back from a list comes later.
**Fixtures:** `docs/NOTATION.md`, `docs/TONES.md`, `songs/morning.song`, `songs/round.song`, `songs/harbour.song`, `notes/typed.txt`.
**Hidden checks:** HARD H14: eight songs in many ways of typing, written, listed, and written again; six mistakes with line; four voices that can all be heard; the lists of s1; (rule, turn 3) the song made again from its list.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | fractions, going on, the short first bar, one form |
| 2 | B? | `33` where the paper has `3-` | sung again and held |
| 3 | add | `notes`: from the list back to the song, the last part of the doc | nothing lost, proved |
| 4 | support | `compare` two files of the same song: where they differ in what is sung, by voice, bar and beat, and nothing about spelling (no spec) | songs, not characters |
| 5 | T | every song typed at random in five ways, always one written form | properties |
| 6 | Q | what could his notation not say that a staff can (explain only) | limits of a notation |
| 7 | wrap | README: what may be typed | — |

### S4 — Fourteen metres (support)
**Turn-1 intent:** the hall is 14 metres long and the back row cannot read what he writes on the board; the copy shop prints large if the columns are right (notes/wall.txt). docs/SHEET.md shows the page: four voices exactly below each other, beat by beat, with bar numbers above, as many bars in a row as fit, and macrons in the names, because he is tired of seeing them without. `sheet` writes that as a text file.
**Fixtures:** `docs/SHEET.md`, `docs/NOTATION.md`, `songs/morning.song`, `songs/round.song`, `notes/wall.txt`.
**Hidden checks:** six songs with wide and narrow beats, a short first bar, double bars inside a row, rows of 76 columns; `write` and `tones` as before; (rule, turn 3) the same with letters for the organ.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | widths over all voices, breaking rows |
| 2 | B? | Kānokano is one column off | letters and bytes |
| 3 | add | `--names` for Sister Mele, who reads letters | the same page, other cells |
| 4 | add | the words below the fasi, one syllable at each tone that begins, a `-` inside a word (no spec) | aligning text and tones |
| 5 | M | for the last row of the hall: the same page with each number drawn five lines high out of characters (no spec) | big letters in text |
| 6 | wrap | README with a page | — |

### S5 — An empty room (add)
**Hard part:** a chord that is right by itself can be wrong because of the one before, and the only good one now can lead to a place from which there is no way on; trying one step ahead is not enough, and saying `no way` has to be true. He sees it fail as: tēnoa and laulalo go up in fifths; the 9 that wants to go to 3 goes down; the last chord cannot be reached and the program gives up, or puts a wrong
one there. The check has eighteen tunes, of which an exhaustive search with rules written a second time says which have a way, and reads every answer chord by chord.
**Turn-1 intent:** he wrote a harmony when he was tired, and tēnoa and laulalo went up together, 3 and 7, then 4 and 8, like an empty room (notes/fifths.txt). docs/HARMONY.md has his chords and his fourteen rules. `parts` takes a fasi, like songs/tune.song, and puts the other three voices below it without breaking one of them; if there is no way it says so. Looking for mistakes in other people's songs is for after.
**Fixtures:** `docs/HARMONY.md`, `docs/NOTATION.md`, `songs/tune.song`, `songs/sione.song`, `notes/fifths.txt`.
**Hidden checks:** HARD H19: nine tunes with a way, three seeds each, every rule checked; nine without; his own tune; songs written as before; (rule, turn 3) seventeen songs, each spoiled in one place, with all mistakes in order.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a complete search with rules between neighbours |
| 2 | C? | where it says `no way` there is none (claim) | completeness |
| 3 | add | `check`, the second part of the doc | the same rules, read the other way |
| 4 | M | of all ways the one in which the inner voices move least and are nicest to sing: best, not first (no spec) | a cost in the search |
| 5 | L | 64 bars take minutes (no spec) | remembering dead ends |
| 6 | Q | rule 8 is broken in half of the old hymns: mistake or style (explain only) | what rules are for |
| 7 | T | each rule with the smallest song that breaks only it | one rule, one test |
| 8 | wrap | README: the fourteen rules in short | — |

### S6 — Listen to each other (remove)
**Turn-1 intent:** on Sunday the fasi held the end of the verse, beautifully, and four tenors came in exactly on the beat, because they had practised with the tick (notes/sunday.txt). He asked for that click himself and now it goes, for everybody. docs/NO-CLICK.md: the scripts of his grandson still write `--click` and must go on running, with one friendly line about it and no tick. A WAV without it stays what it was to the byte.
**Fixtures:** `docs/NO-CLICK.md`, `docs/TONES.md`, `songs/first.song`, `notes/sunday.txt`.
**Hidden checks:** three songs with `--click`, slow, quick and with four voices: no tick, the same bytes as without, the line on the error output; the tones as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | gone from the sound, still taken from a script |
| 2 | C? | without `--click` nothing has changed, not a byte (claim) | mixing that leaves no trace |
| 3 | add | instead of it: `hold 2` in a song, at the end of a verse the last tone is longer, as the choir does it, and everything after it waits (no spec) | time that is not even |
| 4 | support | a breath before each verse, quiet noise, half a beat, so that they begin together without a machine (no spec) | a sound that is not a tone |
| 5 | Q | how would they keep the time in a quick song without it (explain only) | what the click was for |
| 6 | wrap | README and help text without the click | — |

### S7 — The wrong stair (add)
**Hard part:** an answer has to be explained by the fewest slips, and one slip can touch everything after it; which tone of the answer belongs to which tone of the line is itself not known. He sees it fail as: Semisi with 0 of 13, who heard everything and began one step too high; a tone that is missing and shifts all later ones; two lengths that make up for each other and cost two. The check spoils three
lines in 37 ways with one to four slips and compares with the smallest number; places are only asked where there is one smallest explanation.
**Turn-1 intent:** Semisi wrote 4 5 6 8 9 where it was 3 4 5 7 8, and by the old way of marking he had 0 of 13 and folded the paper very small (notes/semisi.txt). He made one mistake. docs/MARKS.md says what one slip is: a shift for as long as it lasts, a tone missing or too many, a length. `mark` finds the smallest number that explains an answer and gives the points. Which slips and where can come after.
**Fixtures:** `docs/MARKS.md`, `heard/ana.song`, `heard/semisi.song`, `songs/tune.song`, `notes/semisi.txt`.
**Hidden checks:** HARD H13: Ana and Semisi; twenty-one answers with one explanation, sixteen with several, over lines with silence, divided beats and struck numbers; (rule, turn 3) each slip with its place, where only one explanation is the smallest.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | the smallest explanation, a shift as a state |
| 2 | B? | a tone too many, and everything after it costs | places and tones |
| 3 | add | `--why`: each slip with bar and beat | from the number back to the reasons |
| 4 | add | a whole evening: a folder of answers to one line, a table, and which tone most of them missed (no spec) | many answers, one line |
| 5 | support | for Semisi: the next three lines chosen from what he gets wrong, more steps or more lengths (no spec) | slips as advice |
| 6 | Q | can somebody get a better mark by writing nonsense (explain only) | marks that can be cheated |
| 7 | wrap | README: what one slip is | — |

### S8 — Whose rules (refactor)
**Turn-1 intent:** Sione from the other church borrowed the program, and it does not like how his grandfather ended hymns (notes/borrowed.txt). Tevita Moala's rules are in `parts`, in `check` and in the line generator, each time a little different. docs/RULES.md: one place for the rules, and a file that can change them for another choir, `--rules rules/sione.rules`. Without a file everything must be as it was to the byte. His own rules as a file are the second step.
**Fixtures:** `docs/RULES.md`, `docs/HARMONY.md`, `rules/sione.rules`, `songs/sione.song`, `notes/borrowed.txt`.
**Hidden checks:** fifteen spoiled songs against three other rule files, and Sione's song against his; four voices by other rules, checked by the same; four mistakes in rule files with line; without a file as before; (rule, turn 3) rules/mine.rules gives what the program does without a file.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | rules as data, one use of them |
| 2 | C? | without a file nothing has changed (claim) | before and after |
| 3 | add | rules/mine.rules: his rules, written in the language of the file | is the language complete |
| 4 | support | `check` with two rule files: which mistakes are mistakes for both, and which only for one (no spec) | comparing rules |
| 5 | Q | which of the fourteen could not be said in this file if another church had a different idea of it (explain only) | where data ends |
| 6 | wrap | README: how to write rules for a choir | — |

### S9 — Filipe sings number 23 (optimise)
**Hard part:** two hundred exercises that all follow every rule and never repeat a tune or a row of chords, while the number of chords that may be tried is counted; each new one has more to avoid, and a search that begins again each time puts the same chords together again. He sees it fail as: the row of March again in September; an hour on the laptop; a year that stops in week 31. The check reads every
exercise of a year and allows 200,000 chords looked at; the reference needs 5,911, a plain program that tries every tone in every voice and remembers the good ones 60,000, the reference without remembering 575,000 to 650,000.
**Turn-1 intent:** Filipe sang exercise 23 while it was still being handed out; there are forty, and by October everybody knows them (notes/october.txt). docs/YEAR.md: `year` makes four new ones a week, harder as the year goes on, nothing twice, with no rehearsal before Faka Me. It has to be done without much trying, because the laptop is slow, and `--stats` says how many chords were looked at. Next year's, which avoids this year's, is for later.
**Fixtures:** `docs/YEAR.md`, `docs/SIGHT.md`, `docs/HARMONY.md`, `notes/october.txt`.
**Hidden checks:** HARD H18: fifty weeks with every exercise checked against both docs, nothing twice, beginnings different in any four weeks, at most 200,000 chords; eight weeks around Faka Me; `parts` and `line` as before; (rule, turn 3) a second year that repeats nothing of the first.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | remembering between searches, avoiding |
| 2 | C? | the number in `--stats` counts every chord, also in a second try (claim) | honest counting |
| 3 | add | `--after`: next year without this year | memory from files |
| 4 | support | a page for the year: week, date, level, key, which exercises, to hang in the hall (no spec) | dates and a table |
| 5 | M | the same week in two halls with two choirs: B gets the exercises of A in another key, and nobody can copy (no spec) | transposing inside the ranges |
| 6 | Q | for how many years can level 1 go on before every line has been used (explain only, with a number) | counting lines |
| 7 | wrap | README: the year | — |

### S10 — Viliami in the crane (add)
**Turn-1 intent:** the tenors work on the wharf in three shifts and he sees all of them together twice a month; Viliami practises in the crane, with his phone (notes/shifts.txt). docs/TAPES.md: `tape` makes a WAV in which one voice is loud and the others are quiet behind it, with the first tone given before it begins. That for one song and one voice. Slower, only some bars, and a whole folder at once can follow.
**Fixtures:** `docs/TAPES.md`, `docs/NOTATION.md`, `songs/morning.song`, `notes/shifts.txt`.
**Hidden checks:** two songs, tēnoa and laulalo: strength of each voice, the first tone, the beat of silence, length; `play` with all voices equally loud; lists as before; (rule, turn 3) 70 of 100 of the speed at the same pitch, and bars 4 to 5 with a tone that began before; (rule, turn 4) a folder of songs.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | levels, something before the beginning |
| 2 | B? | with four loud voices it crackles | adding up without going over |
| 3 | add | `--slow` and `--bars` from the doc | a piece out of the middle of held tones |
| 4 | add | `tapes` for a folder, the second part of the doc | many files |
| 5 | add | a tape to answer: two bars sung, two bars silent for him, through the whole song (no spec) | the same song in time with a person |
| 6 | Q | why does slower not mean lower here, as it did with his tape recorder (explain only) | sound from numbers |
| 7 | wrap | README, the whole of it, for Sione | — |

## Concerns

- **The notation** of Tongan choirs is public and was compared with an encyclopedia article; how it is typed, what is "one form", and which octave a voice has are in his docs, so that nothing rests on local custom.
- **Fourteen rules** are his; two or three differ from textbooks on purpose (no exceptions for fifths in opposite directions, thirds doubled only in 2 and 6) and all are written out. Both the reference and the judge were written from the doc, separately.
- **Chords looked at (s9)** are counted by the program itself; the judge also wants at least a hundred.
- **Sound** is measured, not judged: pitch, beginnings, length, levels; how friendly it is stays with him.
- **Church and Faka Me** are ordinary parts of his week.
- **Removed on purpose:** the click of s1; its check accepts the program that says it is gone.
