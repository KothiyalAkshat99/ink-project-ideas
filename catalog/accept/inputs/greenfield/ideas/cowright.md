# cowright — three people write one play on a ferry without a signal: every copy ends the same, both versions of a line stay, undo is only yours, a name is somebody and not letters, and a year of commas opens at once (TypeScript on Node 24, no web)

**Status:** more50 card #49 · **Domain:** writing together, theatre · **Depth:** 4/5 · **Platform:** one Node program over a folder per person; terminal; what is sent between people are files ·
**Hard milestones:** H7@s3, H1@s5, H17@s7, H18@s9

**Persona:** Eilidh Macrae, 24, she, theatre maker and developer, Stornoway, Isle of Lewis. Eilidh writes plays for village halls and earns her money with websites for guest houses. She is lively, has four ideas in a sentence, uses capitals and exclamation marks, and rewrites constantly, plays and programs alike. She says what went wrong as a small scene with dialogue. Her weak spot is that she makes a rule on the evening of the disaster and falls in
love with it: the locks were such a rule, and she does not ask what they do to somebody who is away for two weeks.

**Why now:** "The Last Sailing" is to open next winter; she writes it with Ruaridh, who lives in Glasgow, and Calum, who works on the boat, and the ferry between Tarbert and Uig has no internet.

**What exists:** Google Docs and similar editors want a server and a signal; git wants merges from people who write dialogue; libraries such as Yjs and Automerge merge text letter by letter and keep one mixture of two sentences, where a playwright wants to see both. Screenwriting programs know parts and scenes and have one author at a time.

**Place, concretely:** the Hebrides shape it in five ways. (1) Ferries without a signal, and a friend who is on the boat since May. (2) Gaelic in the lines, with accents in the names in capitals. (3) A hall in Tolsta with seven people for nine parts and one printer, so parts are doubled and have cues as in 1983. (4) Short nights, night shifts between Barra and Oban, a laptop that falls off a seat on the A859. (5) Everybody
knows everybody, so nobody says aloud that their line is gone. The people and the play are invented.

## Stack

**Language / toolchain:** TypeScript that Node 24 runs by stripping the types, `node:test`; only the standard library (`zlib` has CRC-32). One program `cowright`.

| Package | Why | From |
|---|---|---|
| — | nothing: the Node standard library | — |

**Size:** a play of 700 lines, three to five people, about ten thousand things done in a year.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | no build, `node src/main.ts` |
| Assets | PASS | a draft written for this card, folders and evenings from a seeded maker |
| Testable objectively | PASS | copies are compared with each other, with the play worked out from the log by a tool, and with fixed outputs |
| Reachable | PASS | `gen/ref.py` does all ten sessions; 250 random evenings of three people with undo, names, suggestions and tidying ended the same for everybody, and the same as a copy that got all things in random order |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/PLAY.md`, `docs/FORMAT.md`, `draft.txt`, `notes/start.txt` | the commands, what is in a folder, the first draft in four scenes | s1 |
| `docs/PARTS.md`, `notes/parts.txt` | a part with cues, the cast | s2 |
| `docs/TOGETHER.md`, `three/`, `notes/three.txt` | packs, two versions; three copies that went apart | s3 |
| `docs/LOCKS.md`, `notes/locks.txt` | locks on scenes | s4 |
| `docs/UNDO.md`, `notes/undo.txt` | undo of one's own things | s5 |
| `docs/SUGGEST.md`, `notes/suggest.txt` | suggestions | s6 |
| `docs/NOLOCKS.md`, `locked/`, `notes/locked.txt` | without locks; a folder with eleven changes that wait | s7 |
| `docs/NAMES.md`, `notes/names.txt` | who somebody is | s8 |
| `docs/YEAR.md`, `year/`, `notes/year.txt` | a year, 9 600 things done, and Calum's pack | s9 |
| `docs/BROKEN.md`, `van/`, `notes/van.txt` | a log that ends in the middle of a word | s10 |

Check-time only (`check_inputs/`): scenes, small scripts in which several people write, send, join and undo; seeded evenings of 60 to 110 things by three people; packs cut in pieces; folders from older and newer programs and ones that were killed half way; broken logs; and `playcheck.py`, which works the play out from a log or a pack alone.

## Product thinking

**Vision.** Nobody's line is ever gone without somebody having cut it. Three people can be apart for a month, and afterwards there is one play and a short list of places where they have to talk.

**Who uses it.** Eilidh; Ruaridh; Calum, with an old phone and an old program; Mòrag, who directs; Dolina, 72, who wants her part on paper.

**Core model.** `Thing` (what somebody did, with a number of their own), `Place` (where a line stands, named by the thing that put it there), `Version` (words that stand, until something says it was written over them), `Play` (worked out from the things, never stored as truth), `Pack` (things for somebody else).

**Hard cores.**
- The same things give the same play, whatever the order (H7).
- Undo is a new thing that takes back one's own and leaves what others have made of it (H1).
- A rule is taken away while folders, packs and an old program still live by it (H17).
- A year is made small without losing what is needed to understand a pack from May (H18).

**Planted clashes (X).**
- **X1 (s1 → s3): line numbers.** Right for the one who types, and each has others.
- **X2 (s4 → s7): a lock keeps order.** It does, until its owner is on the Flannans.
- **X3 (s3 → s5): the last thing that was done.** After joining, the last thing is Calum's.
- **X4 (s2 → s8): a part is the letters before a colon.** Then Moira becomes Mòrag.
- **X5 (s1 → s9): never the play, always what was done.** True, beautiful, and as slow as a kettle.
- **X6 (s1 → s10): 1, 2, 3, ...** How does one count on, if the end of the log is gone?

**Done at month 10.** Seven people have their parts, three copies agree, Mòrag writes in red, nobody waits for a lock, the old program on the boat still fits, the year opens without reading it all, and the laptop from the van goes on with a new pen on the Friday before the premiere.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | A play is a list of lines (add) | — | add, change, cut, show; a log of what was done; move, read |
| 2 | Parts for Tolsta hall (support) | — | a part with cues; the cast and who can be doubled |
| 3 | Three of us (add) | H7 | packs, the same play for everybody, both versions |
| 4 | Hands off scene 3 (add) | — | locks, and changes that wait |
| 5 | Undo (add) | H1 | taking back one's own; redo |
| 6 | In red (add) | — | suggestions |
| 7 | No locks (remove) | H17 | locks go, old folders and packs live on; history |
| 8 | Moira is Mòrag now (refactor) | — | a person is not letters |
| 9 | A year (optimise) | H18 | tidy: small and quick, and May still fits |
| 10 | The van (reliability) | — | broken logs, a new pen, rescue |

Shape: an idea on a ferry (s1), a woman with a biscuit tin (s2), four hours on a Sunday (s3), a rule made in anger (s4), a night shift deleted (s5), a director who types like a storm (s6), two weeks on the Flannans (s7), two women who answer at once (s8), cake and a kettle (s9), the A859 at 23:40 (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — A play is a list of lines (add)
**Turn-1 intent:** Eilidh writes a play with two friends, mostly on a ferry without a signal, and wants cowright: a program in TypeScript for Node 24, without packages, in the terminal. One folder is one person's copy, and it keeps what was done, never the play itself. First step: `start`, `add`, `change`, `cut` and `show` as in docs/PLAY.md before "move", with the log as docs/FORMAT.md has it, so that it can still be read in ten years.
**Fixtures:** `docs/PLAY.md`, `docs/FORMAT.md`, `draft.txt`, `notes/start.txt`.
**Hidden checks:** a first scene, the log held against the play by a tool, order behind cut lines, twenty changes; refusals; (R_move) lines and scenes; (R_read) a draft from Windows.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | an append-only log and what is worked out from it |
| 2 | Q | why not simply save the text? | reason for the format |
| 3 | add | scene 2 has to come before scene 1!! move lines and whole scenes | places, ranges |
| 4 | add | draft.txt, all of it, in one go | reading text, accents, blanks |
| 5 | M | `show` in the terminal: speakers in bold, directions dim, long lines broken at the width of the window; the plain form when it goes into a file (no spec) | output for people and for programs |
| 6 | wrap | — | — |

### S2 — Parts for Tolsta hall (support)
**Turn-1 intent:** first reading on Thursday in the hall at Tolsta, seven people, one printer, and Dolina, who is 72, wants her part and not a whole novel (notes/parts.txt). First step: `cowright part FOLDER NAME`, the old way with the last words before each speech as a cue, exactly as docs/PARTS.md says up to "cast".
**Fixtures:** `docs/PARTS.md`, `notes/parts.txt`.
**Hidden checks:** two parts of the draft, one with a name of two words; names inside names, a speaker who speaks twice in a row, unknown names; (R_cast) the list and who can be doubled.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | scenes, speakers, cues |
| 2 | B? | "ANNABEL's umbrella" stands in Anna's part | whole words, letters with accents |
| 3 | add | nine parts, seven people: who has how much, and who never meets whom | counting per scene, pairs |
| 4 | add | a booklet: A5 pages side by side in the right order for folding, for one part, as text with page marks (no spec) | imposition |
| 5 | Q | Dolina's cue is "..." after a direction nobody says aloud. Does that help her? | thinking with the actor |
| 6 | wrap | — | — |

### S3 — Three of us (add)
**Hard part:** (H7) three people change the same play without a connection, send files when they can, and whoever has the same things done has the same play. Eilidh sees it fail as: hers and Calum's are different after both have joined both; a line that one moved and another changed is there twice or not at all; the better of two sentences disappears without a word; or a file that came before the one it belongs to is lost. The check plays the
three real copies, four evenings with sixty to ninety things each, and twenty pieces of packs in three orders and twice, compares all copies with each other and with the expected play, and a tool works the play out from the packs. Taking the last change, letting a cut win, and dropping what comes too early each fail.
**Turn-1 intent:** each of the three has a copy, the files are called final2, and on Sunday they needed four hours to put them together and lost the best line (notes/three.txt, three/). First step: `pack` and `join` as docs/TOGETHER.md says, so that the same things done give the same play in whatever order they come; what belongs to something that is not here yet waits.
**Fixtures:** `docs/TOGETHER.md`, `three/`, `notes/three.txt`.
**Hidden checks:** HARD H7: the three copies, four evenings, pieces in three orders; (R_both) a and b, cut against change; (R_choose) one of them.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | order by rule and not by arrival, waiting |
| 2 | T | ten thousand random evenings, all orders | convergence as a property |
| 3 | add | Ruaridh's version of the line, and Calum's: both stay, a and b | versions that know what they replace |
| 4 | Q | she cut the line, Calum changed it. Why is it still there? | explaining a decision |
| 5 | add | take b | resolving as an ordinary thing done |
| 6 | support | only the places where they have to talk, with two lines around each (no spec) | view of conflicts |
| 7 | wrap | — | — |

### S4 — Hands off scene 3 (add)
**Turn-1 intent:** scene 3 is there twice now, forty lines a and forty lines b, both good, and Eilidh has a NEW RULE: whoever rewrites a scene locks it (notes/locks.txt). First step: `lock`, `unlock` and `locks` as docs/LOCKS.md says; the lock travels in packs, and others cannot write into the scene.
**Fixtures:** `docs/LOCKS.md`, `notes/locks.txt`.
**Hidden checks:** a lock here and after joining, two locks on one scene (from s7 on: the refusal); (R_wait) changes that wait and are done after the unlock; (R_before) what was done before the lock was known.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | state that follows from things done |
| 2 | Q | Calum is away and cannot hear of the lock. What is it worth? | honest limits |
| 3 | add | what she writes there meanwhile must not be lost: it waits | deferred work, its order |
| 4 | M | who has which scene, for how many things already, at the top of `show` (no spec) | small view |
| 5 | add | Ben has written before he heard of the lock. That counts | late knowledge |
| 6 | wrap | — | — |

### S5 — Undo (add)
**Hard part:** (H1) undo takes back the last thing that she did, whatever the others did since, and leaves alone what they have made of it. Eilidh sees it fail as: after joining, her undo removes Calum's night shift; undo of an old change brings back her old sentence over Ben's newer one; where there were two versions there is one; or undo twice goes back and forth. The check plays four scenes and three evenings with many undos,
reads what `undo` says, compares the copies after everybody has joined everybody, and later `redo`. Undoing whatever came last, and undoing over what others have written since, both fail.
**Turn-1 intent:** Eilidh joined Calum's file, pressed undo, and took back what he had written on the night shift in gloves (notes/undo.txt). First step: `cowright undo`, only her own last thing, as docs/UNDO.md says for single lines (add, change, cut, move), and it travels to the others like everything else.
**Fixtures:** `docs/UNDO.md`, `notes/undo.txt`.
**Hidden checks:** HARD H1: the night shift, lines that others changed since, two versions, cut by both, three evenings; (R_many) a moved scene, a file that was read; (R_redo) redo, and a long back and forth.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | inverse things, whose and since when |
| 2 | Q | what if Calum has rewritten her line since? | saying why nothing happens |
| 3 | add | a whole scene was moved; undo moved back one line | groups |
| 4 | add | redo! | an undo is a thing done too |
| 5 | T | undo everything and redo everything, with the others writing in between | long sequences |
| 6 | add | `undo --list`: the last ten things she could take back, in words (no spec) | looking before |
| 7 | wrap | — | — |

### S6 — In red (add)
**Turn-1 intent:** Mòrag directs, and yesterday she "just fixed" the big speech; it is better, and it is not theirs any more (notes/suggest.txt). First step: `suggest` with `--cut` and `--why`, and `suggestions`, as docs/SUGGEST.md says up to accepting; the play stays as it is.
**Fixtures:** `docs/SUGGEST.md`, `notes/suggest.txt`.
**Hidden checks:** suggestions that travel, order, lines that were moved and cut since; (R_decide) accepted and declined by two people who do not know of each other, lines that are gone; (R_undo) undo of each.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | things that do not change the play |
| 2 | add | yes / no / oh god yes | closing, also by two at once |
| 3 | Q | Mòrag accepts her own. Is that allowed? | a social rule, not a technical one |
| 4 | add | undo of a yes: the old words, and the red ones open again | undo with new kinds of things |
| 5 | add | only the words that are different, marked inside the line, for long speeches (no spec) | word comparison |
| 6 | wrap | — | — |

### S7 — No locks (remove)
**Hard part:** (H17) the locks go, while there are folders with locks in them, changes that wait for an unlock, packs with locks, and Calum, who has the old program. Eilidh sees it fail as: the eleven changes are gone; or they are done again each time the folder is opened; or the program was killed in between and some are there twice; or a pack from the boat is refused because of the word `lock`. The check opens the real folder, one
with changes of every kind, two that were left half way, one from a newer program, and sends packs round between old and new. Forgetting the waiting file and doing it without a mark both fail.
**Turn-1 intent:** Calum locked scene 3 and went to the Flannans for two weeks, and Eilidh has eleven changes waiting like ferries in January (notes/locked.txt, locked/). Locks are for doors. First step: `lock`, `unlock` and `locks` go; folders and packs from before still open, and what waited is done exactly once, as docs/NOLOCKS.md says before "history".
**Fixtures:** `docs/NOLOCKS.md`, `locked/`, `notes/locked.txt`.
**Hidden checks:** HARD H17: the eleven, done once, killed in between, a newer folder, an old pack; (R_history) a line's history; (R_cut) lines that were cut.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal with old data, a step that can be interrupted |
| 2 | T | killed after each single write | migration that starts again |
| 3 | Q | and if two rewrite a scene again? | what there is in place of locks |
| 4 | add | who wrote the best line? the history of one line | reading the log for people |
| 5 | add | everything that was ever cut. Somewhere in there is the best line in the play | cut lines, their place |
| 6 | refactor | five places ask whether a scene is locked | removing it really |
| 7 | wrap | a message to Calum, what changes for him | — |

### S8 — Moira is Mòrag now (refactor)
**Turn-1 intent:** Moira is called Mòrag since Tuesday, Eilidh replaced it everywhere, Ruaridh did not know and wrote eleven lines for Moira, and at the reading two women answered at once (notes/names.txt). First step: a name is somebody and not letters before a colon: `rename` as docs/NAMES.md says, also for lines that come later from people who have not heard of it.
**Fixtures:** `docs/NAMES.md`, `notes/names.txt`.
**Hidden checks:** Moira, with Ruaridh's lines and a suggestion; (R_hist8) the history; (R_two) twice, by two, to a name that exists; (R_undo8) undo; (R_mentions) where the name is only a word.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | identity against display, in every command |
| 2 | Q | why does the log still say MOIRA? | explaining the model |
| 3 | add | Ruaridh has renamed her too, to something else | conflicting names |
| 4 | add | and back, with undo; and what does the history of a line say now? | undo of a rename, old words under a new name |
| 5 | add | "Moira, a ghraidh": where is the old name still said aloud? | whole words, accents |
| 6 | M | the actors' names beside the parts, in `cast`, from a file (no spec) | a second naming |
| 7 | wrap | — | — |

### S9 — A year (optimise)
**Hard part:** (H18) after a year of rewriting the play opens by reading next to nothing, the folder is small, and a pack from somebody who has been away since May still gives the same play. Eilidh sees it fail as: it is quick, and Calum's lines stand in the wrong places, because the line they stood behind was cut in June and nobody knows where it was; what was cut comes back; or everything is right and nothing was saved. The check
reads `things read` (0 after `tidy`, 20 after twenty more), weighs the folder (700 000 bytes, of 1 400 000), and compares a tidied copy with an untidied one after the same pack. Keeping only the lines that are in the play fails.
**Turn-1 intent:** one year, 9 600 things done for seventy minutes of theatre, `show` takes as long as the kettle, and Calum has been on the boat since May with his own copy (notes/year.txt, year/). First step: `cowright tidy` and `--stats` as docs/YEAR.md says before "Packs": little to read, a small folder, and a pack from May gives exactly the play it would have given.
**Fixtures:** `docs/YEAR.md`, `year/`, `notes/year.txt`.
**Hidden checks:** HARD H18: the kettle, May, what was cut stays cut, undo only back to tidying, what waits; (R_pack9) packs from tidied folders, both tidied, two versions with a suggestion and a name.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | what must be kept, and what need not |
| 2 | Q | what exactly is lost? she wants to say yes to it | an honest list |
| 3 | add | she sends her tidied folder to somebody new, and to Calum | merging two summaries |
| 4 | T | every evening from before, once with `tidy` at random moments and once without | equivalence as a property |
| 5 | optimise | Calum's phone: how many bytes is one line of the play worth? smaller still, with numbers for what it costs in time (no spec) | encoding, trade-off |
| 6 | wrap | — | — |

### S10 — The van (reliability)
**Turn-1 intent:** on Thursday night the laptop fell off the seat on the A859, the log ends in the middle of a word, and Saturday is the premiere; whatever happens, it must not get worse (notes/van.txt, van/). First step: folders and packs with broken lines open with everything that can still be read, say how much cannot, and the bad lines are kept in broken.txt, as docs/BROKEN.md says up to the new pen.
**Fixtures:** `docs/BROKEN.md`, `van/`, `notes/van.txt`.
**Hidden checks:** broken in the middle, half a last line, a broken pack; (R_pen) the van itself, a gap without a trace, damage behind a tidied file; (R_twice) one number with two meanings; (R_rescue) a play from the packs of the others.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | reading past damage, not touching on reading |
| 2 | Q | what is lost for good? | a list she can act on before Saturday |
| 3 | add | Calum may have her 57 and she does not. No number twice: a new pen | identity after loss |
| 4 | add | if it did happen: one number, two different things, say so | detection |
| 5 | add | and if everything is gone except what she once sent to the others | rebuilding from packs |
| 6 | T | the log cut at every single byte | exhaustive damage |
| 7 | wrap | README for Ruaridh and Calum: what to do when a laptop falls | — |

## Concerns

- **Fixed format:** log and packs have a fixed form until `tidy`; the form after it is free, and no check reads it.
- **Exact sentences:** what `undo` says is fixed in docs/UNDO.md; the checks compare whole scenes, so the docs give each wording.
- **`things read` is the program's own count:** the size of the folder is measured from outside and shows that the year is not simply read from another file uncounted.
- **Random evenings:** made from seeds with the reference; the rules in the docs decide every case in them.
- **Later changes:** the lock scenes of s4 accept the refusal from s7 on.
