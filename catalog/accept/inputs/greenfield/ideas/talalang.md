# talalang — a small language for tabla rhythm cycles that renders to sound: thekas, layers of any length, names and tihais, exact for an hour, changed while it plays (Rust, command line, WAV files)

**Status:** more50 card #11 (2026-12-16) · **Domain:** music, live coding · **Depth:** 5/5 · **Platform:** one command-line
program; text files in, WAV and text out; no web, no window, no sound card needed ·
**Hard milestones:** H8@s3, H10@s4, H12@s6, H2@s8

**Persona:** Ritoban Chakladar, 23, he, Kolkata (Lake Gardens). By day he is a junior developer in a small company that makes billing
software for pharmacies; from half past six he is a student of an old tabla teacher in Bhawanipore, as he has been since he was nine. He works by ear.
He will say that the ge is dead, that the seven is limping, that something breathes in the wrong place; he will not say "rounding" until much
later, and he seldom reads a file when he can play it. He listens on cheap earphones on the metro and writes to the model from there: short, warm,
a bit breathless, with a bol sequence typed in the middle of the sentence. He knows tala, laya and tihai arithmetic by heart. He is weak at exactly
what ears forgive: time as a number, programs that run long, files made by other people.

**Why now:** Shreya, a Kathak dancer he has accompanied since college, wants an evening piece for January in which her feet do three, her partner's hands
do seven and the theka holds sixteen, for one hour. The sampler and spreadsheet he used so far drift apart. He has seen live coders write music as text
and wants that for his own music: where a matra is a matra, sam is sam, and a tihai lands.

**What exists and why this is something else:** TidalCycles and its browser cousin Strudel are free, mature live-coding languages for cyclic patterns; Sonic Pi is
another. They know cycles, but no taal: no vibhags to check against, no khali version of a phrase, no parhant sheet, no tihai that must land on sam, and
they need a running synthesis server or a browser, while Ritoban wants one small program that renders files and that he understands to the bottom.

**Place, concretely:** (1) Bols, names and whole files come in Bengali script, where letters such as ড় exist in two spellings that look the same; a listener in Dhaka sends
such a file (s9), and Shreya's recitation sheet is in Bengali (s5). (2) Durga Puja: a pandal committee in Lake Gardens wants forty dhaks, next year three
hundred, from a 4 GB laptop behind the stage (s6). (3) Kathak is danced with parhant, the dancer recites the bols, so a printed sheet matters as
much as the sound. The people, the committee, the teacher and the company are invented; thekas and terms are the common ones.

## Stack

**Language / toolchain:** Rust 1.100, standard library only, one cargo workspace or crate; `cargo test` offline. WAV writing, the parser, exact fractions and
the synthesis are written by hand. There are no packages to fetch.

## Assets

Everything is listed in `assets/talalang/MANIFEST.json`. In the project folder: `docs/<topic>/` (one folder per topic, each arrives with its session),
`kits/`, `thekas/`, `pieces/<name>/`, `riyaz/`, `live/adda/`, `from-dhaka/`. `check_inputs/` holds a kit of 6 ms clicks, so that the checks can hear
where every stroke begins, the mistake files, the 300-drum piece, the edit evenings and `tools/wavtool.py`. Truth comes from `gen/talamodel.py`, an independent model with exact fractions.

## Product thinking

**Vision.** A rhythm is a text a tabla player can read aloud. What is written is exact, however long the piece runs; how it sounds is his to shape in the kit;
and a piece can grow while it is playing without anybody in the hall noticing the join.

**Who uses it.** Ritoban, every day; Shreya and Mou, who get stretches of sound and printed sheets; a pujo committee; strangers who send their files.

**Core domain model.** `Taal` (vibhags, marks), `Kit` (bols made of partials, glides, noise, or of other bols), `Pattern` (strokes with exact start and length in
matras, total length), `Layer` (name, level, pattern, the sam it began on), `Piece` (taal, tempo steps, lean, layers), `Stroke` (cycle, matra, bol, layer, level,
sample), `Evening` (a piece and the saves that reach it).

**Hard technical cores.**
- A pattern language whose first mistake is named at the line and column where the eye finds it, also in Bengali script (H8).
- Stroke times that are still right after an hour of 3, 7 and 16 at a tempo that never falls on a sample, and stretches equal to what scissors would give (H10).
- Work per block in proportion to what sounds, with three hundred layers, at minute 59, in bounded memory (H12).
- Edits during play: only layers that would play something else change, on the next sam; the rest keep their place in their own line (H2).

**Planted clashes (X).**
- **X1 (s2 → s7): a human hand by dice.** He asks for random timing in s2 and is proud of it; his teacher laughs at it in December, and it goes. Files that use it stay.
- **X2 (s1 → s4): time as a running sum.** "Next stroke = last stroke + matra" is the natural first version and is inaudible in a two-cycle file.
- **X3 (s1 → s6): the whole piece in memory.** Rendering into one big buffer and sorting one big list is right for a theka and kills the pandal laptop.
- **X4 (s2 → s8): place in a layer computed from the cycle number.** Until s8 every layer began on the first sam; a layer changed during play did not.

**Done at month ten.** `tala` renders any piece or any stretch of it, lists its strokes exactly, prints sheets in Latin and Bengali script, names the first mistake, keeps hour-long
polyrhythms in place, plays hundreds of layers in 64 MB, leans matras the way he really plays, takes edits on sam, reads files from other people's machines, and finds every tihai.

**Taste.** The checks never judge how a bol sounds, how the bayan glides or what he composes. They listen for where strokes begin, whether files agree with each
other, and whether what the docs promise holds.

**Test surface.** `tala render FILE --out F.wav [--cycles N | --from T --to T] [--only L,L] [--mute L,L] [--stats]`; `tala strokes FILE --cycles N
[--from-cycle C] [--only|--mute]` (CSV `cycle,matra,bol,layer,level,sample`); mistakes as `PATH:LINE:COL: words`, exit 2; `tala where FILE T`; `tala sheet FILE [--layer L]
--cycles N [--names TABLE]`; `stats: blocks= strokes= looked=`; `tala lean TAPS.csv`; `tala live START --script EDITS --to T [--strokes F] [--log F] [--out F] [--stats]`;
`tala tihai PIECE --phrase P`; `tala stems FILE --cycles N --out DIR`.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **The first theka sounds** (add) | — | Ritoban plays tabla and wants to write rhythm as text and hear it, his own way: a small program `tala` in … | on the earphones the ge is dead, "a table, not a bayan": the slide under the palm should be slow at first …; now the list, `tala strokes`, as in the last part of the page, because ektal sounds crowded and he wants …; he put a bar in the wrong vibhag and it played on as if nothing was wrong; the program should tell him, …; `tala taste KIT --out F.wav`: every bol of a kit one after the other, two seconds each, names printed with … | docs/theka/THEKA.md, kits/, thekas/ |
| 2 | **Kaida over theka, over tanpura** (add) | — | one line is practice, two lines are music: he has written his first kaida with the theka under it and a … | `--only` and `--mute`, to practise against the theka alone; it sounds like a machine; `human 8 seed 3` in the file should move each stroke a little by chance, the …; he sends the file home over a bad line: how loud is each layer? a command that prints, per layer, its … | docs/layers/LAYERS.md, pieces/kaida/, kits/tanpura.kit |
| 3 | **Names, brackets and a pointing finger** (add) | H8 | his kaidas have become a page of the same bols again and again, and twice this week he searched ten … | now the functions, so that he can play pieces/language/mukhra.tala: khali of a phrase, double, rev, tihai …; one line is not enough on the phone after all: below it the line itself and a mark under the place (the …; `tala check FOLDER` over all his files: one line for each, good or where it goes wrong, and a last line … | docs/language/LANGUAGE.md, pieces/language/mukhra.tala |
| 4 | **Padma, one hour** (support) | H10 | Shreya's piece is one hour, feet in three, hands in seven, theka in sixteen (pieces/padma/padma.tala, what … | the laya goes up twice, in steps, each from a sam: `tempo 84 from cycle 41`; she says "from where I sit down, 41 minutes something"; `tala where` should tell him the cycle and the matra; a count-in for stretches: four matras of the taal's claps before the stretch, at its tempo, the stretch … | docs/long/LONG.md, docs/long/shreya-2026-11.txt, pieces/padma/padma.tala |
| 5 | **A sheet for the dancer** (add) | — | Shreya recites the bols before she dances them and has been copying them from his voice messages onto the … | in Bengali script, with the table she checked: `--names docs/sheet/bangla.txt`; a picture for the rehearsal room wall: the cycle as a circle, sam at the top, each stroke a dot as big as …; on paper the 0 of khali gets lost; underline that vibhag on the wheel, leave the text sheet alone; two lines on one sheet, hers and his, vibhag by vibhag one above the other, so she sees where his tihai … | docs/sheet/SHEET.md, docs/sheet/bangla.txt |
| 6 | **Forty drums behind the stage** (optimise) | H12 | he promised the pujo committee the dhunuchi naach with forty dhaks (pieces/pandal/dhunuchi.tala, … | forty dhaks at once are mud: at most N voices together (`--voices 24`), and when one too many begins, the …; it is right but slow on that laptop, two cores: use both, and the file must be the same to the byte; `tala crowd FILE --drums 300 --seed 7`: makes a bigger pandal out of his forty by giving each new drummer … | docs/speed/SPEED.md, docs/speed/pandal.txt, pieces/pandal/dhunuchi.tala |
| 7 | **Laya is not dice** (remove) | — | he played the kaida with `human 8` to his teacher, who laughed: a hand that is late by chance is just late … | what his teacher does instead: the third matra always a little late, sam a hair early. `lean 3 +12ms` in a …; he has his own tapping measured, 24 cycles of it (riyaz/taps-2026-12-07.csv): `tala lean` should print the …; and show him how steady he is: a small text picture, one line per matra with a mark for the average and … | docs/lean/guruji.txt, docs/lean/LEAN.md, riyaz/taps-2026-12-07.csv, pieces/kaida/kaida-feel.tala |
| 8 | **Changing it while it plays** (add) | H2 | at the adda in January he wants to play with the piece open in the editor, where every save is heard from … | the log of the evening, so that afterwards he knows which save did what; now for real: `tala live FILE --play` watches the file and sends the sound as raw samples to the standard …; a whole cycle is long in vilambit; let him say in the script that one save should come in at the next … | docs/live/LIVE.md, live/adda/ |
| 9 | **A file from Dhaka** (reliability) | — | Mahbub in Dhaka sent his jugalbandi with bols in Bengali script (from-dhaka/, his mail and what Ritoban … | Tonmoy's files: one wants a billion strokes, one is only brackets. Refused at the place, before the fan …; when a name is unknown and there is one that differs by a letter, say "did you mean" with it, after the …; strangers will send more: `tala check` on a folder of two hundred files should not stop at the first bad … | from-dhaka/ |
| 10 | **Landing on sam** (add) | — | for Saraswati Puja in February he is writing a solo, and every tihai costs him a tram ride of counting on … | a list is not a sound: `--hear 3 --out F.wav` plays the third one over the theka from the sam before it …; the hall's sound man wants the lines apart: `tala stems FILE --cycles N --out DIR`, one WAV per layer, …; the big one, a chakradar: a phrase that already ends in a tihai, three times, landing on sam; list those …; too many to read: the ones that begin on a vibhag first, since those are the ones he can feel | docs/tihai/TIHAI.md, pieces/saraswati/saraswati.tala |
<!-- /roadmap -->

Shape: he gets sound on the first evening and layers in the second week (s1-s2); the language grows because his kaidas get long (s3, hard). Shreya's hour shows what the ear forgives and the
clock does not (s4, hard), and she needs paper (s5). The pandal committee brings size (s6, optimise, hard). His teacher's laugh takes a feature away (s7, remove). Then the stage (s8, hard), a file from a
stranger (s9, reliability) and, as a present to himself, the tihai finder (s10).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — The first theka sounds (add)
**Turn-1 intent:** Ritoban plays tabla and wants to write rhythm as text and hear it, his own way: a small program `tala` in Rust (standard library only, offline), because he accompanies a dancer and the sampler he uses
knows nothing of taal. First step: `tala render thekas/teental.tala --cycles 2 --out teental.wav`, so that he hears the theka with the sounds of kits/practice.kit. How he writes thekas and kits, and what the
WAV must be, is in docs/theka/THEKA.md down to "The list of strokes"; that last part can wait.
**Fixtures:** docs/theka/THEKA.md, kits/, thekas/.
**Hidden checks:** two cycles of teental are 48 kHz, 16 bit, mono and exactly as long as two cycles; with a kit of clicks every stroke of teental at 137.5, of a dadra with a squeezed matra and of a line of five matras is heard within 2 ms and nothing else; the bayan still rings after a second; (rule, turn 3) four stroke lists equal the truth; (rule, turn 5) a bar in the wrong place is refused.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reader, kit, WAV |
| 2 | M | on the earphones the ge is dead, "a table, not a bayan": the slide under the palm should be slow at first and then let go; he will say warmer or drier until it is right | taste in the kit's glide, no spec |
| 3 | add | now the list, `tala strokes`, as in the last part of the page, because ektal sounds crowded and he wants to read it | exact matras and samples |
| 4 | B? | rupak begins with the heavy stroke though it should begin on the empty hand | marks and kit aliases |
| 5 | add | he put a bar in the wrong vibhag and it played on as if nothing was wrong; the program should tell him, and where | bars are checked |
| 6 | add | `tala taste KIT --out F.wav`: every bol of a kit one after the other, two seconds each, names printed with the second they begin, so he can tune a kit on the metro | auditioning, no spec |
| 7 | Q | does dha really play two sounds or one mixed beforehand? he only wants to understand | explanation |
| 8 | wrap | a short README with the one command he will use tomorrow | — |

### S2 — Kaida over theka, over tanpura (add)
**Turn-1 intent:** one line is practice, two lines are music: he has written his first kaida with the theka under it and a tanpura behind (pieces/kaida/delhi-kaida.tala) and wants to hear all of it together. First step: layers, as docs/layers/LAYERS.md describes them
down to "--only", each going round in its own length, with their levels, `!`, `?` and `*3`, in the sound and in `tala strokes` (its form: the end of docs/theka/THEKA.md). A line of seven over sixteen must be allowed to wander.
**Fixtures:** docs/layers/LAYERS.md, pieces/kaida/, kits/tanpura.kit.
**Hidden checks:** the kaida's stroke list and one with layers of 16, 11 and 5 matras equal the truth and are heard; level 0.5 is half as loud; two layers with one name are refused; (rule, turn 3) --only and --mute; (rule, turn 4) `human 8 seed 3` stays within 8 ms, moves, repeats, and leaves the written matra alone.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | several lines at once |
| 2 | B? | the tanpura drowns the right hand, or cuts itself off when the next string is struck | levels, overlapping sounds |
| 3 | add | `--only` and `--mute`, to practise against the theka alone | choosing layers |
| 4 | add | it sounds like a machine; `human 8 seed 3` in the file should move each stroke a little by chance, the same way every time | seeded feel, later regretted |
| 5 | L | he sends the file home over a bad line: how loud is each layer? a command that prints, per layer, its loudest moment and whether the whole goes over full scale, so he can set levels without guessing | peaks per layer, no spec |
| 6 | T | a test that two layers of 16 and 7 meet again on sam only after seven cycles | going round |
| 7 | wrap | commit and say in three lines what a piece file can hold now | — |

### S3 — Names, brackets and a pointing finger (add)
**Hard part:** a language small enough to type on the metro and strict enough to point at the mistake. He sees it fail as: the message says "parse error" for the whole line; it points at the end of the file when a bracket on line 4 was
never closed; with a Bengali name before the mistake the column is off because bytes were counted; a wrong name inside a `let` is only noticed where the name is used. The check runs nineteen files with one mistake each and compares
line and column with the table in his own page, and compares exact stroke lists for nested spreads such as 3 in 5/7 of a matra.
**Turn-1 intent:** his kaidas have become a page of the same bols again and again, and twice this week he searched ten minutes for one typo. He wants names for phrases and brackets that bend time: `let`, `( )`, `[ ]`, `{ }:N` and `*N` on anything, as in
docs/language/LANGUAGE.md, with its "Mistakes" part from the start: one line, the file, line and column his eye should go to, also when the names are in Bengali. The functions at the end of the table (khali, double, rev, tihai) come after that works.
**Fixtures:** docs/language/LANGUAGE.md, pieces/language/mukhra.tala.
**Hidden checks:** HARD H8: nineteen mistake files give the exact line and column; a piece with names, nested spreads and fractions gives the exact list; old thekas unchanged; (rule, turn 3) khali, double, rev and tihai alone and nested, and their own mistakes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | grammar, exact fractions, positions |
| 2 | B? | the mistake is on line 9 and the message says line 12, where the piece ends | never-closed brackets |
| 3 | add | now the functions, so that he can play pieces/language/mukhra.tala: khali of a phrase, double, rev, tihai with its gap | functions on patterns |
| 4 | M | one line is not enough on the phone after all: below it the line itself and a mark under the place (the first line stays exactly as it is) | friendlier mistakes, no spec |
| 5 | add | `tala check FOLDER` over all his files: one line for each, good or where it goes wrong, and a last line with the count | a whole folder, no spec |
| 6 | C? | he does not believe that `{dha ti te}:2` and `[dha ti te]*2` are different; show him with the list | spread against squeeze |
| 7 | wrap | the new words in the README, with one example he can sing | — |

### S4 — Padma, one hour (support)
**Hard part:** strokes at 3 and 7 over 16 never fall on a sample, and at 73 a minute neither does a matra. He hears it fail as: after fifty minutes the seven comes in late against sam; a stretch from the last minute has another sound than the same
place in the whole; the first second of a stretch has no tanpura. The check compares the stroke list of cycle 270 and, after two changes of tempo, of cycle 480 with exact fractions, listens to the last minute with clicks, and cuts stretches out of longer renders.
**Turn-1 intent:** Shreya's piece is one hour, feet in three, hands in seven, theka in sixteen (pieces/padma/padma.tala, what she said is in docs/long/shreya-2026-11.txt), and in her rehearsal the seven was limping by minute fifty. She works on stretches. First step: `tala render --from T --to T`, and `--from-cycle`
for the stroke list, as in docs/long/LONG.md down to "Layas that change": minute 59 as exact as minute 1, and the stretch the same sound as if cut out of the hour with scissors.
**Fixtures:** docs/long/LONG.md, docs/long/shreya-2026-11.txt, pieces/padma/padma.tala.
**Hidden checks:** HARD H10: cycle 270 exact in matra and sample; the last minute of the hour heard within 2 ms; a stretch has its exact length; two stretches equal the cut from a longer render, tanpura strings ringing in; (rule, turn 3) cycle 480 after two tempo changes, listed and heard; (rule, turn 5) `tala where` at four moments.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | exact time, stretches |
| 2 | B? | the stretch from 41:00 begins dry, in the whole piece the string is still ringing there | sounds that began before |
| 3 | add | the laya goes up twice, in steps, each from a sam: `tempo 84 from cycle 41` | tempo steps |
| 4 | C? | "the computer rounds, so it must drift": how far off is the last stroke of the hour, in samples, and why not more | honest account |
| 5 | add | she says "from where I sit down, 41 minutes something"; `tala where` should tell him the cycle and the matra | time to place |
| 6 | add | a count-in for stretches: four matras of the taal's claps before the stretch, at its tempo, the stretch itself untouched after them | count-in, no spec |
| 7 | T | a test for the seventh stroke of the seven in cycle 1000, worked out by hand in the comment | exactness |
| 8 | wrap | a note for Shreya in plain words on how to ask for a stretch | — |

### S5 — A sheet for the dancer (add)
**Turn-1 intent:** Shreya recites the bols before she dances them and has been copying them from his voice messages onto the back of a programme. She needs paper: `tala sheet FILE` as docs/sheet/SHEET.md describes it, vibhag under vibhag with X, 2, 0, 3, a matra with several strokes joined by dots, cycles that are the same written once. Latin letters are fine for
this first step; the table for Bengali script on that page comes next.
**Fixtures:** docs/sheet/SHEET.md, docs/sheet/bangla.txt.
**Hidden checks:** the sheets of teental, of a theka in jhaptal over three cycles and of an eight-matra line with three strokes over two matras equal the truth; (rule, turn 3) ektal in Bengali script.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | sheet layout |
| 2 | B? | three over two looks like two and a rest on her sheet | fewest equal parts |
| 3 | add | in Bengali script, with the table she checked: `--names docs/sheet/bangla.txt` | names from a table |
| 4 | add | a picture for the rehearsal room wall: the cycle as a circle, sam at the top, each stroke a dot as big as it is loud, the vibhags as spokes, in an SVG file; he will fiddle with colours | a wheel to look at, no spec |
| 5 | M | on paper the 0 of khali gets lost; underline that vibhag on the wheel, leave the text sheet alone | change of mind on the picture |
| 6 | add | two lines on one sheet, hers and his, vibhag by vibhag one above the other, so she sees where his tihai crosses hers | two layers side by side, no spec |
| 7 | wrap | print both for Padma and commit them | — |

### S6 — Forty drums behind the stage (optimise)
**Hard part:** one engine for a theka and for three hundred layers. He sees it fail as: the old laptop goes silent and kills the program, because the whole piece is built in memory; or it survives, but twenty seconds of minute 59 take as long as the hour, because the list is walked from the beginning; or
the fan never stops, because every block asks every layer. The check renders ten minutes of 300 drums at no more than 64 MB measured from outside, compares the counted looks with a bound over eight times what sounds, does the same for twenty seconds of minute 59, and compares stretches with the whole.
**Turn-1 intent:** he promised the pujo committee the dhunuchi naach with forty dhaks (pieces/pandal/dhunuchi.tala, docs/speed/pandal.txt), and the old 4 GB laptop behind the stage killed the twenty-minute render; next year they want three hundred. First step: the sound is made block by block as docs/speed/SPEED.md says, never more than 64 MB, `--stats` with
its counts of blocks, strokes and looks, and looking in proportion to what sounds, however many layers there are and however late in the piece. What comes out stays the same sound.
**Fixtures:** docs/speed/SPEED.md, docs/speed/pandal.txt, pieces/pandal/dhunuchi.tala.
**Hidden checks:** HARD H12: ten minutes of 300 layers: right block and stroke counts, looks at most 8 × the sounding strokes + 2000, peak memory at most 64 MB; twenty seconds of minute 59 under the same rule; a stretch of it is heard right; the forty dhaks in stretches equal the whole.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | streaming, counted work |
| 2 | B? | between two blocks he hears a tick | sounds across block edges |
| 3 | add | forty dhaks at once are mud: at most N voices together (`--voices 24`), and when one too many begins, the quietest lets go over a few milliseconds, never with a click | voice limit, no spec |
| 4 | L | it is right but slow on that laptop, two cores: use both, and the file must be the same to the byte | threads, same bytes, no spec |
| 5 | Q | why does a dhak cost more than a ti? | voices and length |
| 6 | add | `tala crowd FILE --drums 300 --seed 7`: makes a bigger pandal out of his forty by giving each new drummer a slightly different line | next year's piece, no spec |
| 7 | wrap | the numbers for the committee's laptop, before and after, in the README | — |

### S7 — Laya is not dice (remove)
**Turn-1 intent:** he played the kaida with `human 8` to his teacher, who laughed: a hand that is late by chance is just late (docs/lean/guruji.txt). So `human` goes. First step: it no longer does anything. The thirty old files that have the line, such as pieces/kaida/kaida-feel.tala, still open and play exactly on the grid, with one line on the error output that says
so, and nothing of the random timing stays in the program.
**Fixtures:** docs/lean/guruji.txt, docs/lean/LEAN.md, riyaz/taps-2026-12-07.csv, pieces/kaida/kaida-feel.tala.
**Hidden checks:** an old file with `human` plays exactly on the grid, in the list and in the sound, exits 0 and says so on the error output; (rule, turn 3) `lean` lines move whole matras in every layer, early and late, never before the start; (rule, turn 5) the averages from the recorded taps, halves away from zero.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a feature leaves, files stay |
| 2 | Q | is there anything left in the code that rolls a die? | complete removal |
| 3 | add | what his teacher does instead: the third matra always a little late, sam a hair early. `lean 3 +12ms` in a file, per docs/lean/LEAN.md | fixed feel |
| 4 | B? | only the first half of the squeezed matra is late, the second half is on time | the whole matra leans |
| 5 | add | he has his own tapping measured, 24 cycles of it (riyaz/taps-2026-12-07.csv): `tala lean` should print the lines to paste | averages from a recording |
| 6 | add | and show him how steady he is: a small text picture, one line per matra with a mark for the average and how far the taps spread around it | a mirror for practice, no spec |
| 7 | wrap | tell the thirty files' owner, himself in March, what to put instead of human | — |

### S8 — Changing it while it plays (add)
**Hard part:** a save must change only what would sound different, on the next sam, while everything else goes on from where it is in its own line. He hears it fail as: the line of seven jumps back to its beginning at every save; the new phrase comes in its middle because its
place was computed from the first cycle; a typo silences the stage; a ringing string is cut. The check plays a written evening with five saves, one exactly on sam and one broken, against the exact list; compares an evening of saves that change nothing with a plain render, sample for sample; and counts
the layers that were worked out again when a name used by four of forty changes.
**Turn-1 intent:** at the adda in January he wants to play with the piece open in the editor, where every save is heard from the next sam and nobody notices the join. He works on it at home as a written evening: `tala live start.tala --script edits.txt --to T` with `--strokes` and `--out`, as docs/live/LIVE.md says down to "The log", for the small one in live/adda.
Layers that did not change go on undisturbed, a file with a mistake is ignored, and `--stats` counts the layers that were worked out again, as at the end of that page.
**Fixtures:** docs/live/LIVE.md, live/adda/.
**Hidden checks:** HARD H2: an evening of four saves (one with a mistake, one exactly on sam, re-spelled and moved layers) and the small adda evening equal the exact lists; saves that change nothing give the same sound as no save; an edited name used by 4 of 40 layers costs 4; (rule, turn 3) the log of both.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | edits on sam, untouched layers |
| 2 | B? | after the second save the seven starts from its first stroke again | a layer keeps its place |
| 3 | add | the log of the evening, so that afterwards he knows which save did what | changed, new, gone, refused |
| 4 | add | now for real: `tala live FILE --play` watches the file and sends the sound as raw samples to the standard output, for him to pipe into the sound card, changes on sam as rehearsed | the same engine live, no spec |
| 5 | M | a whole cycle is long in vilambit; let him say in the script that one save should come in at the next vibhag instead | finer entry, no spec |
| 6 | T | a test with a layer of 7 and three saves that never touch it | undisturbed layers |
| 7 | wrap | one page for himself: what can be changed on stage and what cannot | — |

### S9 — A file from Dhaka (reliability)
**Turn-1 intent:** Mahbub in Dhaka sent his jugalbandi with bols in Bengali script (from-dhaka/, his mail and what Ritoban found are in README-mahbub.txt there), and `tala` says there is no such name, though it stands two lines above: the same letter in two spellings, invisible joiners, an office computer's line ends and a mark at the start of the file. First step: his piece
and his kit open and play like the same piece typed cleanly. What his friend Tonmoy sent comes after that.
**Fixtures:** from-dhaka/.
**Hidden checks:** Mahbub's piece and one with the checks' own kit give the list of the clean file; bytes that are no text are a mistake with line and column; (rule, turn 3) a billion repeats, repeats multiplied through names, 70 and 200,000 brackets are refused at the right place within 64 MB, while exactly 100,000 strokes and 60 brackets are fine.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | spellings, joiners, line ends |
| 2 | B? | the piece opens but one bol is still unknown: the kit has the other spelling | names folded everywhere |
| 3 | add | Tonmoy's files: one wants a billion strokes, one is only brackets. Refused at the place, before the fan starts, with the limits from the note | limits |
| 4 | add | when a name is unknown and there is one that differs by a letter, say "did you mean" with it, after the line and column | a kinder message, no spec |
| 5 | L | strangers will send more: `tala check` on a folder of two hundred files should not stop at the first bad one and should say at the end which limits were hit | many files, no spec |
| 6 | C? | is ়া after ড the same for the program as in the font? he wants to see the characters of a word listed | explanation |
| 7 | wrap | an answer to Mahbub he can forward | — |

### S10 — Landing on sam (add)
**Turn-1 intent:** for Saraswati Puja in February he is writing a solo, and every tihai costs him a tram ride of counting on his fingers. `tala tihai PIECE --phrase "..."` should list every way to say a phrase three times with equal gaps so that the last stroke is sam, as docs/tihai/TIHAI.md says, for the taal and the bols and names of that piece
(pieces/saraswati/saraswati.tala). He wants to choose by feeling among the ones that are right.
**Fixtures:** docs/tihai/TIHAI.md, pieces/saraswati/saraswati.tala.
**Hidden checks:** every way for a phrase over teental and for one with a spread and a rest at its end over rupak, in order; (rule, turn 4) the separate files of the layers add up to the mix.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tihai arithmetic |
| 2 | add | a list is not a sound: `--hear 3 --out F.wav` plays the third one over the theka from the sam before it begins, and one cycle after it lands | hearing a choice, no spec |
| 3 | B? | the ones with a rest at the end of the phrase land one matra early | rests after the last stroke |
| 4 | add | the hall's sound man wants the lines apart: `tala stems FILE --cycles N --out DIR`, one WAV per layer, together exactly the mix | stems |
| 5 | add | the big one, a chakradar: a phrase that already ends in a tihai, three times, landing on sam; list those as well, marked as such | tihai of tihais, no spec |
| 6 | M | too many to read: the ones that begin on a vibhag first, since those are the ones he can feel | order by feeling, behind an option |
| 7 | wrap | the finished solo rendered and committed with its sheet | — |

## Concerns

- **Web:** none. **Window:** none. `--play` in s8 writes raw samples to standard output and is never checked.
- **Taste:** kits, noise, glide curves, wheel colours and compositions are his. The checks use their own kit of 6 ms clicks and compare positions, lengths, agreement between files, and text whose form his pages fix.
- **Definitions the truth rests on:** all in his pages: rounding of samples and levels, order of the list, the columns of mistakes, sheet cells, the averages, when a layer counts as changed, the order of tihais.
- **Removal:** files with `human` keep opening; the s2 check that something moves accepts, from s7 on, the note on the error output; the one on 8 ms holds for the grid as well.
- **Counts:** `blocks` and `strokes` are exact; `looked` is judged with a factor of eight (the reference needs two) and at least one look per stroke; memory is measured from outside.
- **Bengali:** ড় ঢ় য় ো ৌ in two spellings are named in his note, because the standard library has no normalisation.
