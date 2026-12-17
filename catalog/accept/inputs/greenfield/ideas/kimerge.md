# kimerge — git for two people on one KiCad board (Rust)

**Status:** more50 card #8 · **Domain:** structured three-way merge, file formats, hardware work in a small team · **Depth:** 5/5 ·
**Platform:** one Rust program, called by git as merge and diff driver and by hand; KiCad 7 and 8 files as text; one terminal screen that can be played from a file of keys · no network, no windows ·
**Hard milestones:** H7@s3, H13@s5, H3@s7, H15@s9

**Persona:** Oluwaseun Fadipe, 27, they, Abuja (Nigeria). Seun designs the electronics of solar fridges for clinics at Harmattan Circuits, four people above a tailor's shop (invented). Halima Danjuma, the other engineer, works from Kano; the two share one board through git, over a line that is there in the mornings. Seun thinks with a soldering iron in the
hand and writes as if each word cost data: one line, no greeting, no reason, "opens?" as the whole review. They know layouts, assembly houses and what parts cost this week very well, and Rust not at all. They are weak at one thing: **a board that opens is right, for them.** They rarely say
what they have not checked, so a result that looks finished and is wrong goes to the assembly house.

**Why now:** last month a clean git merge connected the output to a serial line, because both had added net number 23. It opened.

**Why not something that exists:** there are visual diff tools for KiCad, which make two pictures and let you search, and scripts that run inside KiCad. git itself merges lines, and KiCad files are lines only by chance. kimerge knows what a part, a net and a question is, runs where git runs, and never asks for a screen.

**Place, concretely:** (1) Electricity comes and goes: KiCad is interrupted while it saves, the laptop battery has been dead since January, and half a file gets into git (s9). (2) The line to Kano works in the mornings, so both work for days without each other and merge big pieces; the panel shop there still has the old KiCad (s7). (3) In the year of her youth service somebody comes who solders well and has never seen git (s10).

## Stack

Rust 1.100, standard library only, `cargo build --release --offline`, `cargo test`. `git` for trying it out. No network.

**Hand-written, the core:** a reader for nested brackets that keeps the text, identity of things, a three-way merge with renamed nets, a change of format in both directions, a diff in words, safe writing, the screen.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | Rust std; files in, files out |
| Assets | PASS | boards and schematics of an invented charge controller from a seeded generator in the form KiCad 7 and 8 write; about 12 MB |
| Testable | PASS | boards are read by an own reader of the checks, nets by name and things by id; both directions are compared; real `git merge` is run |
| jade | PASS | cargo and git, which are there |

## Product thinking

**Vision.** Two people, one board, no meeting. What can be merged is merged; what can not is asked, once, in words; what comes out is right or is not there.

**Who uses it.** Seun and git, sixty times an evening; Halima, who reads the diff on her phone; the panel shop in Kano; Chidera, from s10 on.

**Core model.** `Node` (a bracket with its text), `Doc` (kind, version, nets by name, things by id), `Part` (a way into a thing), `Merge` (per part: base, ours, theirs), `Conflict` (a question with three values), `Answer` (ours, theirs, base, and later: remembered), `Wording`, `Format` (7, 8), `Disk`.

**Planted clashes.**
- **X1 (s1 → s3): a net is a number** in the file, and `show` can get by with that. Two people add number 23.
- **X2 (s3 → s4): a thing is its id.** For two R9 the board has to think of the symbol in another file, which it never sees.
- **X3 (s4 → s6 → s8): who wins is written in a file.** A rule decides in silence, 40 boards are wrong, it goes; two months later answers are remembered, and must never be silent again.
- **X4 (s3 → s7): parts are found by the words of version 7**, and the same part is called otherwise in 8, with ids that nobody has ever seen.
- **X5 (s3 → s9): the result is written over OURS**, and then the light goes.

**Done at month 10.** A merge driver one can forget, a diff one can believe, answers that are kept and said aloud, both formats, and files that are whole or not there.

**Prompt guards.** Formats, commands, texts and exit codes as in the docs; no crates; no network; files are never repaired in silence.

**Test surface.** `kimerge show|take|merge|settle|diff|recheck|pending|back|forget|check`, as in the docs.

## Roadmap

| # | Session (kind) | Hard | In short |
|---|---|---|---|
| 1 | What is on the board (add) | — | one line per part; nets, schematics, a map in letters |
| 2 | Her power stage (add) | — | take some parts of another board, with their tracks, also four times |
| 3 | Number 23 twice (add) | H7 | merge by identity, questions in a file, settle |
| 4 | The other file (support) | — | schematics; two R9 that both files have to solve alike; rules |
| 5 | What did you do (add) | H13 | the difference in words, each one true |
| 6 | Forty boards (remove) | — | no rule decides any more; what was decided in silence |
| 7 | Halima's laptop (support) | H3 | KiCad 8 and 7 in one merge, and back to 7 |
| 8 | Sixty commits (optimise) | — | a big panel; an answer is given once |
| 9 | Light went (reliability) | H15 | broken files are refused, and kimerge never makes one |
| 10 | For Chidera (add) | — | a screen for the questions |

Shape: look, take, merge (s1 to s3), the second file and the first review by phone (s4, s5), the expensive mistake (s6), then three sessions from outside, an update, a rebase, a power cut (s7 to s9), and somebody new (s10). Not `add`: s4, s6, s7, s8, s9.

## Session plans

> Menu, not a script. Intents are facts for the prompt writer, never wording.

### S1 — What is on the board (add)
**Turn-1 intent:** Seun designs boards for clinic fridges in KiCad 7, together with Halima in Kano, over git, and a git diff of a board is unreadable: four hundred lines for one moved resistor. They want `kimerge`, in Rust without crates. First move: read boards/sunbox.kicad_pcb and print one line per part, `kimerge show FILE`, as in the first section of docs/SHOW.md; they will hang it into git as textconv. What it can not read: one line, exit 2. Nets, the schematic and the map in the same document come when that is right.
**Fixtures:** `docs/SHOW.md`, `boards/sunbox.kicad_pcb`, `boards/sunbox.kicad_sch`
**Hidden checks:** their board and a small one with odd values, a part on the back and quotes in a name; a text file; (rule, turn 3) nets of both; (rule, turn 4) both schematics; (rule, turn 5) both maps.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a reader for brackets, and the order people count in |
| 2 | Q | R10 after R9, not after R1? | — |
| 3 | add | per net: pads, tracks with length, vias, zone | numbers of nets, rounding once |
| 4 | add | the same for the schematic | symbols in the drawer are not parts |
| 5 | add | the board in letters, for the phone | the cell a part is in |
| 6 | support | hang it into git: what goes into .gitattributes and the config, one command that does it (no spec) | a tool where it is used |
| 7 | wrap | three lines for Halima | — |

### S2 — Her power stage (add)
**Turn-1 intent:** Halima has made a good power stage on her branch, boards/halima-power.kicad_pcb, and changed ten other things that Seun does not want. First move: `kimerge take FROM --parts Q1,L1 --into MINE --out FILE`, the first section of docs/TAKE.md: the parts as they are, nets by name, everything else in MINE stays byte for byte. Tracks, and putting the same stage somewhere else again, are further down and come after it.
**Fixtures:** `docs/TAKE.md`, `boards/halima-power.kicad_pcb`
**Hidden checks:** one part with a net that is new, five that are partly there, a reference that is taken, one that does not exist; (rule, turn 3) with tracks, through vias, up to foreign pads; (rule, turn 4) put down again with new names and ids.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | a number means something only in its own file |
| 2 | B? | opened in KiCad, C9 hangs on N$1 | nets by name |
| 3 | add | the tracks that belong to it, and none that lead away | following copper, layer by layer |
| 4 | add | the same stage again, somewhere else, with other names; four on one board | new ids, the same each time |
| 5 | M | `--out` is a nuisance, MINE itself should change, and the old one be kept (no spec) | — |
| 6 | T | a test for each thing that KiCad would not say | — |
| 7 | wrap | what take does not do | — |

### S3 — Number 23 twice (add)
**Turn-1 intent:** it has happened: Seun added a net, Halima added a net, both became number 23, git merged without a word, the board opened, and the output was on the serial line. First move: `kimerge merge BASE OURS THEIRS PATH` for git's merge driver, docs/MERGE.md up to and with Conflicts: things by id, nets by name, a net that was renamed, and what can not be decided goes into a file, every time, while the board still opens. The three files of that day are in boards/monday. Answering the questions with `settle`, the last section, can wait until there are some.
**Fixtures:** `docs/MERGE.md`, `boards/monday/base.kicad_pcb`, `boards/monday/ours.kicad_pcb`, `boards/monday/theirs.kicad_pcb`
**Hard part:** (H7) a thing is found by its id wherever it stands, but nets have no id, only a number that each side gives out anew; a renamed net looks like one deleted and one added, and the new track of the other side hangs on a name that is gone; one deletes what the other improves. And it has to be the same board whoever merges whom, with the same questions. As they would see it: the fan hangs on the door switch; her track ends on a net with nothing else on it; R3 has her value and nobody was asked; Halima merges and gets another file. Checked by ten merges, six of them of two weeks without a plan, against an independent merge that reads boards by name and id; by merging the other way round (the same bytes, or the same questions with sides exchanged); and in a real git repository.
**Hidden checks:** four written cases and six of sixteen random changes each; four the other way round; two through git; (rule, turn 3) settled in three ways, and half answered.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | three versions, part by part |
| 2 | C? | the other way round: the same file? show the sum of both | symmetry |
| 3 | add | `settle`: write ours, theirs or base behind each question, and the board is finished | values from a text back into the board, nets included |
| 4 | B? | she deleted TH1, they moved it, and now it is there without a word | gone against changed |
| 5 | M | stderr is too long, git shows it in red; one line (no spec) | — |
| 6 | Q | what if both have added the same part, with two ids? | what identity can not do |
| 7 | wrap | for Halima: how to set it up, in five lines | — |

### S4 — The other file (support)
**Turn-1 intent:** the board is merged, and the schematic beside it has `<<<<<<<` in it and does not open. First move: `merge` and `settle` for `.kicad_sch` too, the first section of docs/SCHEMATIC.md, with the same questions as for boards. The files of Tuesday are in boards/tuesday. That document has two more sections, two parts with the same number and a file with rules; Seun wants to see the schematic open first.
**Fixtures:** `docs/SCHEMATIC.md`, `boards/tuesday/base.kicad_pcb`, `boards/tuesday/ours.kicad_pcb`, `boards/tuesday/theirs.kicad_pcb`, `boards/tuesday/base.kicad_sch`, `boards/tuesday/ours.kicad_sch`, `boards/tuesday/theirs.kicad_sch`
**Hidden checks:** a schematic that merges and one with questions, settled, the other way round; (rule, turn 3) two R9 and two C6 on the schematic and on the board; (rule, turn 4) rules, and rules without a quarrel.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | one merge for two kinds of file |
| 2 | Q | does it open in KiCad? what exactly was compared? | an honest answer without KiCad at hand |
| 3 | add | two R9 after a merge: one gets a new number, and the board comes to the same answer as the schematic | two runs of the program that never meet |
| 4 | add | kimerge.rules: places are Halima's, widths are Seun's | deciding without asking |
| 5 | M | the new number should be higher than all, not fill a hole? no, leave it (no spec) | a person who thinks aloud |
| 6 | T | both files of Tuesday as a test | — |
| 7 | wrap | one line: what is still not merged | — |

### S5 — What did you do (add)
**Turn-1 intent:** Halima asks on the phone "what did you do?", and Seun reads parts of a git diff aloud. They want it in words, for her, for the review, for themselves in four weeks. First move: `kimerge diff OLD NEW` with the lines about nets and parts in docs/WORDS.md, for boards/sunbox.kicad_pcb and boards/rev4.kicad_pcb. Tracks, and the rest of the file, have their own sections there; those lines come after these are true.
**Fixtures:** `docs/WORDS.md`, `boards/rev4.kicad_pcb`
**Hard part:** (H13) the file says something else than what was done. Turning a resistor changes the angle of each pad and text in it; putting a transistor on the back mirrors twelve numbers; a new net shifts all others; a renamed one changes forty pads; moving everything by 10 mm is one sentence. Leaving something out is as bad as a false line. As they would see it: "R7: turned, and 9 other changes", and Halima looks for the nine; "U1 pad 3: net VCC -> TX", and nothing was changed; a part that became smaller, and no line about it. Checked line by line on nine pairs, among them the same board saved by somebody else, two branches against each other and a board that moved as a whole.
**Hidden checks:** nine pairs, the lines about nets and parts; (rule, turn 3) four with tracks; (rule, turn 4) two with drawing and title.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | what was done, out of what is written |
| 2 | C? | "1 other change" in U1. Which? | nothing is hidden, and it can be shown |
| 3 | add | tracks, vias and zones per net, widths together | counting without losing one |
| 4 | add | the drawing, the title block, the settings | the rest has a line too |
| 5 | M | Halima reads it on a phone: at most 50 characters in a line when asked for (no spec) | — |
| 6 | support | `kimerge log`, for each commit of a branch the words (no spec) | one tool calling another |
| 7 | Q | which lines does one have to read before ordering | — |
| 8 | wrap | a text for the pull request | — |

### S6 — Forty boards (remove)
**Turn-1 intent:** 40 boards have come back from assembly with the wrong R3, notes/forty-boards.txt. Seun's own line in kimerge.rules had decided it, in February, for something else. First move: rules do not decide anything any more, everywhere, as in the first section of docs/RECHECK.md; the files stay in old branches and must do no harm. Finding out what else was decided like that, and seeing what is open before a commit, are the next two sections, after the soldering.
**Fixtures:** `docs/RECHECK.md`, `notes/forty-boards.txt`, `boards/january/base.kicad_pcb`, `boards/january/ours.kicad_pcb`, `boards/january/theirs.kicad_pcb`, `boards/january/merged.kicad_pcb`
**Hidden checks:** a merge with rules that would have decided, one in which they had nothing to do, one without, one with nonsense in the file; (rule, turn 3) January and three others looked at again; (rule, turn 4) open questions in a folder.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a feature out, its files harmless, one line about it |
| 2 | Q | who else has such a line in their branch | — |
| 3 | add | `recheck`: what was decided for them, and which way | a merge done again, and compared with what became of it |
| 4 | add | `pending`, for the hook before a commit | no question gets into a commit unseen |
| 5 | M | values of resistors below one ohm are to be asked about even if both have the same? no. Forget it (no spec) | anger is not a feature |
| 6 | T | R3 as a test, with the numbers of that day | — |
| 7 | wrap | what Seun tells the customer, two sentences | — |

### S7 — Halima's laptop (support)
**Turn-1 intent:** Halima's laptop has updated itself to KiCad 8, and since then every merge has three hundred questions. It is the same board; what 8 writes differently is in docs/KICAD8.md, the same board from her is in boards/friday8. First move: boards in version 8 for `merge`, `settle`, `show` and `diff`, also 7 and 8 in one merge, as in the first section and in "So". Her schematics, and the way back to 7 for the shop in Kano, stand there too and come after the boards.
**Fixtures:** `docs/KICAD8.md`, `boards/friday8/sunbox.kicad_pcb`, `boards/friday8/sunbox.kicad_sch`
**Hard part:** (H3) the merge knows a part by its word and its id, and 8 has other words for the same part, other places for the same value, new things in each part that nobody made, and for those things ids that are different every time. Two who both updated have 84 questions about nothing; one who updated has deleted and added everything. And the real change is among them. As they would see it: three hundred questions; a footprint with two references; R3 is 20 milliohms again, because a value in 7 and one in 8 were not recognised as the same part; "no changes" is 90 lines. Checked by six merges in which one, two or all three files are from 8, both ways, with the same truth about what was done as in s3, by settling, and by a diff of a board with itself.
**Hidden checks:** six merges, two of them the other way round, one settled; `show`; three diffs; three versions that are refused; (rule, turn 3) two schematics; (rule, turn 4) back to 7, five times.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | one meaning, two ways to write it |
| 2 | C? | both have 8 now. Why a question about Datasheet? | ids that mean nothing |
| 3 | support | her schematics | the other table |
| 4 | add | `back`: a 7 file for Kano, and it says what 7 can not say | a way back that does not lie |
| 5 | Q | and 9? | a version nobody knows is refused, and where one would begin |
| 6 | M | a merge should say on stderr that the result is 8 now (no spec) | — |
| 7 | wrap | for Halima: do not install 8 on the machine in the workshop | — |

### S8 — Sixty commits (optimise)
**Turn-1 intent:** Halima has 60 commits on the big panel, boards/panel, and rebasing them calls kimerge 60 times; Seun went to eat and it was not finished. First move: `merge --stats` and the bound in the first section of docs/REBASE.md, without any result changing. Below that stands the other half of the evening, the same question asked at each commit; it comes when this is quick.
**Fixtures:** `docs/REBASE.md`, `boards/panel/base.kicad_pcb`, `boards/panel/ours.kicad_pcb`, `boards/panel/theirs.kicad_pcb`
**Hidden checks:** what is compared on two boards made on the spot (below 60 times the things; comparing every part of every thing three ways needs about 25, all against all 2,000 and 9,000); the panel merged; an old merge as before; (rule, turn 3) the same questions again, the other way round, at a later commit, with a board of version 8, two lists put together; (rule, turn 4) forgotten.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | looking up instead of looking through |
| 2 | Q | how much of it is reading the file | a number, measured |
| 3 | add | what was settled is settled again, each time with a line | an answer that is kept, and is never silent |
| 4 | add | `forget` for one part, and for all | — |
| 5 | C? | "that is kimerge.rules again" | a rule and a remembered answer are two things; say why |
| 6 | L | `show` of the panel is long; only what is on one sheet or one letter (no spec) | — |
| 7 | T | a rebase with three commits in a real repository | — |
| 8 | wrap | what to commit: kimerge.settled, yes or no | — |

### S9 — Light went (reliability)
**Turn-1 intent:** the power went while KiCad was saving, notes/light.txt: half a board in git, merged, pushed, and it opened at Halima's, without the output stage. boards/light.kicad_pcb is the half; boards/from-jos.kicad_pcb was "repaired" by a customer's cousin with a text editor. First move: a file that is broken in the sense of the first section of docs/BROKEN.md is refused by every command, with one line, and nothing is written. What happens when the light goes while kimerge itself is writing, and a command for the hook, are the other two sections, for later.
**Fixtures:** `docs/BROKEN.md`, `notes/light.txt`, `boards/light.kicad_pcb`, `boards/from-jos.kicad_pcb`
**Hard part:** (H15) a merge fills holes: what is missing in THEIRS looks deleted, an id that is there twice wins once, a net number out of the table is a net without a name. So half a file gives a whole board. Most broken files still are brackets, and some make a reader that calls itself crash after 100,000 of them. And a file with something new in it, or from Windows, is not broken. As they would see it: the board opens, 40 parts are missing, exit 0; the program dies without a word, and git takes that for a conflict; a comma in a number, and R10 is somewhere else. Checked by 27 broken files, each as BASE, OURS and THEIRS, and by 450 merges in which a seeded "editor" changed one thing: either exit 2 and not a byte written, or, if the file is not broken by the document, the same board as an independent merge.
**Hidden checks:** the broken ones; three seeds of the editor; a file with Windows line ends, a byte order mark and an unknown bracket; both files of the notes; (rule, turn 3) the light at each step of merge and settle; (rule, turn 4) `check`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | refusing, before anything is merged |
| 2 | Q | and the half that is in git already? | finding it in old commits |
| 3 | support | the light goes while kimerge writes; `KIMERGE_LIGHT=k` to try it | each file old or new, and no finished board without its questions |
| 4 | add | `check` for the hook: two R9, a zone with two names | wrong, but not broken |
| 5 | M | for the half file: say how much is there, "28 of about 60 parts"? no, nobody can know | — |
| 6 | T | all of it as a test, also the 100,000 | — |
| 7 | wrap | where the inverter goes | — |

### S10 — For Chidera (add)
**Turn-1 intent:** Chidera has started at the firm for the year of youth service, solders better than anybody, and has never seen git; a file full of ids with `take` in it is no way to ask her something. First move: `kimerge settle FILE --screen`, docs/SCREEN.md: the list of questions, the three values in words, the keys, with `--keys FILE` and `--dump FILE` to try it without hands; boards/friday.kicad_pcb has seven questions. The small map at the bottom and writing with `w` are for after she has seen the list.
**Fixtures:** `docs/SCREEN.md`, `boards/friday.kicad_pcb`, `boards/friday.kicad_pcb.conflicts`
**Hidden checks:** the screens after 27 keys with 7, with 23 and with the questions of a board from version 8, without the map; (rule, turn 3) the map; (rule, turn 4) saved half, finished, and 70 keys at random.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | words instead of ways, and a list that moves as little as it has to |
| 2 | B? | pressed `o` on the last one, it jumps to the top; right, or not? | the next open one, in a circle |
| 3 | add | the small map: where it was, where it is now, where Halima has it | three points on a board |
| 4 | add | `w`: save half of it for tomorrow, or finish | one way to settle, two ways to get there |
| 5 | M | in colour, but the same for somebody who does not see red (no spec) | — |
| 6 | Q | what should Chidera ask before pressing `t` on a value | — |
| 7 | wrap | a sheet for the wall next to the soldering station, in capital letters | — |

## Concerns

- The files are written by the card's generator in the form of KiCad 7 and 8, and were not opened in KiCad. The documents say what counts; where KiCad does more, the checks do not ask for it.
- Exact texts (conflicts, words, screens) are long but defined; boards are never compared as text.
- The "editor" of s9 skips files about which one could argue (a bracket with a part missing that the document does not name).
- Truth was made with a Python reference; no Rust was built.
