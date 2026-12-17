# kinweave — a family history that keeps every paper that contradicts another, and says what it believes and why: people joined from mentions, beliefs with the papers for and against, three calendars, a printed book, two cousins' views in one folder, names the family owns, two men taken apart months later, a quiz for the reunion (Rust, no web)

**Status:** more50 card #41 · **Domain:** family history, evidence kept apart from conclusions · **Depth:** 5/5 · **Platform:** a Rust
program (std only) over a folder of text files; terminal, text files for paper; no network, no browser ·
**Hard milestones:** H13@s3, H9@s4, H7@s6, H1@s9

**Persona:** Mireille Ramsamy, 59, she, Port Louis, Mauritius. Mireille has looked after the databases of an insurer in Port Louis
(invented) for thirty-one years: backups, broken imports, people who want a row "just corrected". In January her father died and his
tin box of papers came to her, and with it the four exercise books in which the family has been arguing since 1974. She works on it in the evenings at the
kitchen table, slowly, with tea, and she types what the paper says, mistakes included. She knows joins, keys and audit trails better than
most people alive; she has never written Rust and says so; and she is weak exactly where it is her own family: she joins two people because she would like it
to be true, and she finds out in November. She is patient with the program, not with anybody who "cleans up" a name. A clerk made five surnames
out of her great-great-grandfather's one, and she can get very quiet about that.

**Why now:** aunt Savitri turns ninety in November and wants to see the line that goes up to the ship; she is the last one who can say who was who.

**What exists:** Gramps (GPL) and the many GEDCOM programs are good and she has tried two. They keep one value per fact with citations beside it, and merging two people
or two trees rewrites the result; here papers are never touched, people are only a chain of decisions about mentions, every belief is computed from the papers and can be asked
for its reasons, and any decision, also one from March, can be taken out without losing what came after it.

**Place, concretely:** Mauritius shapes it in five ways. (1) Indentured labourers were written down at the Port Louis depot by clerks who did not speak Tamil, Telugu or Bhojpuri:
Ramasamy, Ramsamy, Ramasawmy, Ramsammy are one name. (2) Isle de France used the Republican calendar until 1805 ("12 nivôse an VI"). (3) The Plaine Verte side of the family dates by
the Hijri months, seen moon included. (4) The family is spread: Dominique's branch went to La Réunion before 1899 and has its own papers and its own opinion. (5) The book is read
in French by an aunt who reads English only at the bank, and people are numbered the French way (1.2.1). All people, papers and offices' records are invented.

## Stack

**Language / toolchain:** Rust 1.100 with cargo, std only, `cargo test`. One binary `kinweave`. Plain text in, plain text out; `decisions.txt` is the only file it
ever writes into a family folder.

| Package | Why | From |
|---|---|---|
| — | nothing: std only | — |

**Size:** families of 30 to 130 papers; every command answers at once.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | cargo, no crates; files in, files out |
| Assets | PASS | hand-written family papers plus seeded village families from `gen/make.py`; calendars from their public rules |
| Testable objectively | PASS | Mireille's docs fix the weights, the words, the order of every line; the printed book and the quiz are judged by two small tools, not by equality |
| Reachable | PASS | `gen/ref.py` (Python, 600 lines) does all ten sessions and passes every spec as of its session and as of session 10 |

## Assets

| File | What it is | First session |
|---|---|---|
| `docs/RECORDS.md`, `docs/DECISIONS.md`, `family/`, `notes/why-now.txt` | how she types papers; her decisions; her first 13 papers | s1 |
| `docs/TREE.md`, `family-march/`, `notes/tree.txt` | the tree and the words for kin; the folder in March with 29 decisions and the club's cards | s2 |
| `docs/BELIEF.md`, `docs/DOUBTS.md`, `notes/two-birthdays.txt` | weights, for and against; doubts, the tree by belief, weighing by hand | s3 |
| `docs/DATES.md`, `docs/DATES-BELIEF.md`, `oldest/`, `notes/plaine-verte.txt` | dates as spans in three calendars; belief over spans; the oldest papers | s4 |
| `docs/BOOK.md`, `docs/BOOK-FR.md`, `notes/savitri-ninety.txt` | the printed book | s5 |
| `docs/MERGE.md`, `docs/QUARRELS.md`, `dominique/`, `notes/dominique.txt` | two families in one folder; what is set aside; the cousin's folder | s6 |
| `docs/REMARKS.md`, `notes/flacq-dinner.txt` | words instead of numbers; what if this paper did not exist | s7 |
| `docs/NAMES.md`, `docs/NAMES-2.md`, `names.txt`, `notes/five-surnames.txt` | the family's list of names | s8 |
| `docs/APART.md`, `notes/dominique-was-right.txt` | taking two people apart; taking back | s9 |
| `docs/QUIZ.md`, `notes/grand-baie.txt` | the quiz | s10 |

Check-time only (`check_inputs/`): a village of 52 people in 123 papers with index cards copied from lost originals (`village`), another whose dates are in three calendars (`calendars`), two cousins who each hold part of a third
(`leela`, `anil`), impossible dates (`cannot`), a season of 195 decisions on top of an early wrong join (`season`), date and pair lists, quiz keys, and the two reading tools.

## Product thinking

**Vision.** Papers do not change, decisions are only added, and everything else is worked out again each time: who is one person, what is believed, how the tree runs, whose view is being read. So nothing ever has to be
thrown away for the program to have an answer.

**Who uses it.** Mireille; aunt Savitri through the printed book; cousin Dominique with her own copy; from s10 a tent full of people.

**Core model.** `Record` (a paper), `Mention` (a person on a paper), `Decision` (same, differ, note, trust, remark, call, undo; who and which number), `Person` (mentions that hang together in a view), `Belief` (fact, weight for and against), `Span` (first and last
possible day), `View` (whose decisions come first).

**Hard cores.**
- Two copies of a lost paper are one witness, and every paper that says something has to show up on one side or the other (H13).
- The days that the most weight can agree on, from dates that are spans in three calendars, without pretending an order where there is none (H9).
- Two lists of decisions that contradict each other, also round three corners, read so that each owner sees her own family and the order of merging does not matter (H7).
- An early wrong join taken out under six months of later joins and notes (H1).

**Planted clashes (X).**
- **X1 (s1 → s9): a person is their first mention.** The natural s1 program joins by rewriting IDs, or files a note under the person. In s9 the two men must come apart and every note must know which mention she typed.
- **X2 (s3 → s4): the same words are the same answer.** s3 compares dates as words, on purpose; s4's calendars make "Ramadan 1284" and "30 December 1867" one answer and make agreement something that does not pass from one paper to the next.
- **X3 (s3 → s7): numbers by hand.** She asks for `trust`, uses it on her aunt's story, and is ashamed of it at dinner in Flacq.
- **X4 (s1 → s6): one folder, one truth.** Applying decisions in file order is right until a second person's decisions are in the file.

**Done at month 10.** Every paper is still as she typed it; any fact can be asked why; the tree goes by belief; the book is printed in two languages with the living left in peace; Dominique's folder is in, unsettled things still unsettled;
the two Veerapens are two men and each has his own watch or violin; the tent has had its quiz.

## Roadmap

| # | Theme (kind) | Hard | What the session adds |
|---|---|---|---|
| 1 | The tin box (add) | — | people on papers; joining, a person's page, notes, finding a name |
| 2 | The line up to the ship (add) | — | ancestors; descendants; the words for kin |
| 3 | Two birthdays and two deaths (add) | H13 | believed, for and against; doubts; the tree by belief; weighing by hand |
| 4 | Ramadan, nivôse and "about" (add) | H9 | spans and honest order; belief over spans; what cannot be |
| 5 | A book for Savitri's ninetieth (support) | — | pages in large type; index; the living; French |
| 6 | Dominique's folder (add) | H7 | merge and views; quarrels; holding apart |
| 7 | No numbers on people (remove) | — | `trust` goes; remarks; what if this paper did not exist |
| 8 | The names belong on the table (refactor) | — | spellings out of the code; what somebody is called; the journey of a name |
| 9 | Two Veerapens (reliability) | H1 | apart; what to look at again; taking back |
| 10 | The quiz in the tent (add) | — | a fair paper; marking; teams |

Shape: evenings with papers (s1-s2), a contradiction that does not go away (s3), a neighbour's folder in another calendar (s4), a birthday with a date that cannot move (s5), a cousin who disagrees (s6), a dinner that goes wrong (s7), the same
name missed once too often (s8), a page from the Flacq office that proves the cousin right (s9), and a party (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — The tin box (add)
**Turn-1 intent:** Mireille inherited her father's tin box of family papers, and they contradict each other; she wants kinweave, a Rust command line program (std only, no internet) for a family history in which every paper keeps what it says and the program one day tells her what it believes and why. First step: read the papers she has typed into family/records and list everybody who is named on them with `kinweave people FAMILY`. The format of her papers and of that list is in docs/RECORDS.md.
**Fixtures:** `docs/RECORDS.md`, `docs/DECISIONS.md`, `family/`, `notes/why-now.txt`.
**Hidden checks:** the list for her folder; a broken line named with file and line number; (R_same) a folder with 191 joins, three joins typed by hand, a husband and wife who cannot be joined round two corners and nothing written then; (R_person) two long pages; (R_note), (R_find) names across spellings.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading papers, order |
| 2 | B? | one Veerapen is listed four times; she knows why, she has not told it yet, but is the order the order of the papers? | order of mentions |
| 3 | add | telling it: `kinweave same` for two mentions that are one person, with her reason, kept in decisions.txt as docs/DECISIONS.md says, and refused when a paper names the two as two people | joining, transitive, refusals |
| 4 | add | one page for a person: every statement of every paper with the paper behind it, also the ones that disagree, and the other spellings (docs/RECORDS.md, "person") | nothing dropped |
| 5 | B? | joined the wife to the husband by mistake, over a third paper, and it was accepted | clash round a corner |
| 6 | add | a place for what is on no paper: `note` about somebody, shown at the end of the page; the violin has to be in there | notes by mention |
| 7 | add | finding a name the way she says it, not the way the clerk heard it: equal without capitals, accents, the letter h and doubled letters | spelling rule |
| 8 | Q | why are people not simply stored as people | design |
| 9 | wrap | README with the first evening's commands | — |

### S2 — The line up to the ship (add)
**Turn-1 intent:** Mireille has spent two weeks joining papers (family-march is her folder now, with her decisions in decisions.txt) and Savitri wants to see the line that goes up to the ship. First step: `kinweave up FAMILY MENTION` draws a person's ancestors as the first part of docs/TREE.md says, going by the joined people, with a second line when the papers name two fathers. The way down and the words for who is what to whom come after that.
**Fixtures:** `docs/TREE.md`, `family-march/`, `notes/tree.txt`.
**Hidden checks:** Mireille's ancestors up to Veerappan, a person with two fathers (from s3 on also the believed-father form), a village line; (R_down) two trees of descendants; (R_kin) eleven pairs: aunt, great-niece, great-great-grandfather, brother, wife, no link, cousins.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parents through joined mentions |
| 2 | B? | Ramsamy stands there as two fathers though it is one man with two spellings | by person, not by name |
| 3 | add | the other direction: everybody who comes from the man from the ship, `down` | children over all papers |
| 4 | M | in four generations she loses her place: a `--depth N` for both, and a last line that says how many more there are below or above the cut (no spec) | cutting a tree |
| 5 | add | what is Kaveri to Savitri? `kin` with the words she would use at table, and through whom | common ancestor, removes |
| 6 | C? | it says second cousin once removed; on the napkin she had counted third | counting explained |
| 7 | T | a small family with a marriage between cousins, so the same ancestor is reached twice | above, no endless tree |
| 8 | wrap | a note for Savitri's son how to print a tree | — |

### S3 — Two birthdays and two deaths (add)
**Hard part:** (H13) the reasons must be complete and honest, not decoration. Mireille sees it fail as: the two club cards, one copied from the other and both from the marriage act, outvote the birth act; two cards copied from an act nobody has count as two; a paper that
says something about the birth is on neither side; the two sums do not add up to the lines below them. The check asks `why` for ten facts in two folders, among them copies of copies, copies of a lost original, two spellings of one father and a tie, and compares the weights, sides and words with the rules of docs/BELIEF.md.
**Turn-1 intent:** great-grandfather Veerapen was born in 1866, or in 1864, and he died twice (notes/two-birthdays.txt). Mireille does not want the program to choose for her in silence. First step: `kinweave why FAMILY MENTION FACT`, what is believed about one fact of one person and every paper for it and against it with its weight, by the rules of docs/BELIEF.md, where a copy is not a second witness.
**Fixtures:** `docs/BELIEF.md`, `docs/DOUBTS.md`, `notes/two-birthdays.txt`.
**Hidden checks:** HARD H13: eleven `why` answers (agreed, likely, contested, undecided, nothing known; copies with and without their original); (R_doubts) the whole list for a village; (R_tree_belief) the tree by the believed father; (R_trust) a weight by hand. Where s4 or s7 change the answer, the later form passes too.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | weights, copies, sums |
| 2 | B? | the club says 1861 and weighs something though it is a copy of a copy | chain to the original |
| 3 | add | where else is the family in doubt: `doubts`, everything contested or undecided in one list (docs/DOUBTS.md) | whole folder |
| 4 | C? | "likely": says who? she adds the weights up on paper | threshold |
| 5 | add | the tree should go by what is believed now, with a question mark where it is contested | belief drives the tree |
| 6 | B? | he died in two places and the tree page has quietly taken the first | undecided |
| 7 | add | aunt Savitri was a child when she heard that story; Mireille wants to give a single paper her own weight from 1 to 9 (`trust`) | override, still explained |
| 8 | Q | what would have to turn up to settle the two deaths | reasoning |
| 9 | wrap | commit, and a word on weights in the README | — |

### S4 — Ramadan, nivôse and "about" (add)
**Hard part:** (H9) a date is a span of days, in three calendars, and two spans often have no order. Mireille sees it fail as: 5 Ramadan 1284 comes out a day off or without the day for the moon; an VII ends a day early; "about 1864" and "before March 1866" are sorted as if they were days; a leap year of
the Hijri cycle is missed and `30 dhu al-hijja` is refused. The check runs `when` over 93 dates of all forms and `order` over 107 pairs, many of them one day apart across calendars, where `cannot say` is often the only right answer.
**Turn-1 intent:** Nooreen brought a folder from Plaine Verte with dates by the moon, and the papers from the rue de la Corderie have "12 nivôse an VI" (oldest/, notes/plaine-verte.txt). First step: the program understands a date the way docs/DATES.md says, as the first and the last day it can mean, shown by `kinweave when "TEXT"`; and `kinweave order "DATE" "DATE"` says which of two was earlier, or `cannot say` (the first lines of docs/DATES-BELIEF.md). Beliefs stay as they are until she has seen that this works.
**Fixtures:** `docs/DATES.md`, `docs/DATES-BELIEF.md`, `oldest/`, `notes/plaine-verte.txt`.
**Hidden checks:** HARD H9: 93 dates and 107 pairs, days and texts that do not exist refused; (R_spans) beliefs about seven births where the agreeing stretch is neither the first nor the narrowest date, and the doubts list of a folder in three calendars; (R_oddities) a family with four kinds of impossible dates and two that only look so.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | three calendars, spans, order |
| 2 | B? | an VII is a day short against her printed table | leap years of the Republic |
| 3 | add | now the beliefs: Ramadan 1284 and 30 December 1867 are one answer, weigh by the days most of the papers can agree on (docs/DATES-BELIEF.md) | stretch of greatest weight |
| 4 | B? | "about 1864" was counted for 1862 and for 1866, and then those two ended up on the same side | agreement is not transitive |
| 5 | add | `oddities`: a child born after the mother was buried is worth a phone call; only what no reading allows | certainly impossible |
| 6 | C? | is a birth ten months after the father's funeral on the list? it must not be | the 300 days |
| 7 | T | a test with the conversions she looked up in two printed tables | regression |
| 8 | wrap | — | — |

### S5 — A book for Savitri's ninetieth (support)
**Turn-1 intent:** aunt Savitri turns ninety on 21 November and Mireille wants to put a book into her hands, not a screen, in letters large enough for her eyes (notes/savitri-ninety.txt). First step: `kinweave book FAMILY MENTION OUT.txt` writes everybody who descends from one person as pages for the printer, as docs/BOOK.md says: numbered the French way, dates as the folder believes them (spans of days, docs/DATES-BELIEF.md), 56 characters, 40 lines, no entry torn in two.
**Fixtures:** `docs/BOOK.md`, `docs/BOOK-FR.md`, `notes/savitri-ninety.txt`.
**Hidden checks:** a tool reads the pages: lines, width, page numbers, entries that are cut, lonely generation headings, on two books; the entries of a whole branch compared as running text, so line breaks are the program's business; (R_index) every page number in the index true; (R_living) her own family and a folder read as of 1990; (R_french) a book in French.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | pages, numbering, beliefs |
| 2 | B? | page 3 begins with "with Marie Louise" and Savitri does not know who | entry kept whole |
| 3 | add | she will look people up: an index of names with their pages at the end | page numbers after layout |
| 4 | M | papa's brother does not want his birthday in forty houses: whoever may still be living appears with the name only | who may be living |
| 5 | B? | Marday, dead since 1931, lost her dates as well | a death paper decides |
| 6 | support | she reads English at the bank and French at home: the book in French, words from docs/BOOK-FR.md | gender, months, spans |
| 7 | Q | could the same file be printed two pages to a sheet and folded | paper |
| 8 | wrap | the command that made the final book goes into notes/ | — |

### S6 — Dominique's folder (add)
**Hard part:** (H7) two lists of decisions that contradict each other, and neither may lose. Mireille sees it fail as: after the merge her own join from March is gone, or Dominique's "two people" is ignored because the two were already joined over a third paper; the family looks different depending on who merged whom; a
paper they both typed counts twice. The check merges two folders of a village that share 17 papers, with three held-apart pairs and six wrong joins among them, in both directions, and compares the people in each view, the decisions kept and the weight of a paper in two readings.
**Turn-1 intent:** cousin Dominique in Saint-Denis has done the same work from the Réunion side with the same kind of files (dominique/), and she does not agree that the Veerapen who died in 1889 is ours. Mireille wants both in one folder without anybody being overruled. First step: `kinweave merge OURS THEIRS OUT` and `--view NAME` on every command, as docs/MERGE.md says: all papers, all decisions, and each of the two can read the family as she sees it.
**Fixtures:** `docs/MERGE.md`, `docs/QUARRELS.md`, `dominique/`, `notes/dominique.txt`.
**Hidden checks:** HARD H7: people in leela's and in anil's view, merged either way round, and without `--view`; every decision still there; two readings of one act weigh once; Dominique's man of 1889 alone in her view; (R_quarrels) what is set aside in two views, with the reason; (R_differ) held apart round a corner.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | views, two readings, symmetry |
| 2 | B? | in her own view one of her joins is missing since the merge | own decisions first |
| 3 | add | she wants to see where they disagree, without opening the subject on the phone: `quarrels` (docs/QUARRELS.md) | set aside, reason |
| 4 | C? | Dominique says the result was different when she merged the other way | order of merging |
| 5 | add | she too wants to be able to write that two are two people: `differ` | own constraint |
| 6 | add | before the call on Sunday: a list of facts that the two views believe differently, side by side (no spec) | beliefs per view |
| 7 | T | merge the two small folders both ways in a test | symmetry |
| 8 | wrap | a letter to Dominique in notes/: how to read the new folder | — |

### S7 — No numbers on people (remove)
**Turn-1 intent:** at dinner in Flacq her cousin read `trust BOX-03 1` over her shoulder and said: so you give my mother one out of nine (notes/flacq-dinner.txt). Mireille wants weighing by hand gone: no `trust` command any more, every paper weighed the same way by docs/BELIEF.md, and the `trust` lines that are already in a decisions.txt stay there, because she did write them, but count for nothing. `kinweave decisions` prints such a line with `  (no longer counts)` behind it.
**Fixtures:** `docs/REMARKS.md`, `notes/flacq-dinner.txt`.
**Hidden checks:** a folder with three old trust lines: beliefs as if they were not there, the lines still listed and marked; the command refused; (R_remark) two remarks under a paper, same weights; (R_without) five papers taken away, among them an original whose copy then speaks for it.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | clean removal, old lines |
| 2 | B? | `why` still says "weight set by hand" for the marriage act | leftovers |
| 3 | add | what she knows about a paper she wants to say in words: `remark`, shown under the paper in `why` (docs/REMARKS.md) | words, no weight |
| 4 | Q | does a remark of Dominique's show in Mireille's view too | views |
| 5 | add | and the question behind the quarrel, how much hangs on Savitri's story: `without FAMILY RECORD` shows what would be believed had the paper never been found | recomputing, copies step in |
| 6 | M | a merge with Dominique's old copy brings `trust` lines back in; they must arrive as dead as her own (no spec) | old data from outside |
| 7 | wrap | README: how papers are weighed, one page, for the family to read | — |

### S8 — The names belong on the table (refactor)
**Turn-1 intent:** finding a name works by a rule buried in the program: it knows Ramsammy is Ramsamy, it does not know Ramasamy or Virapin, and nobody in the family can see or change that (notes/five-surnames.txt). Mireille wants that knowledge out of the code and in a file they can all write in: the spellings of one name on one line of `names.txt` in the family folder, used by `find` as docs/NAMES.md says. Her first list is names.txt; a folder without one works as before.
**Fixtures:** `docs/NAMES.md`, `docs/NAMES-2.md`, `names.txt`, `notes/five-surnames.txt`.
**Hidden checks:** two folders with a list and one without; (R_call) a settled name on the page and in the tree, the last one counts, the old spellings stay; (R_journey) one name through a hundred years of papers, undated ones last.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | rule to data, one place for comparing names |
| 2 | B? | a comment in Tamil script behind a line became part of a name | file format |
| 3 | add | the name shown is whichever the clerks wrote most; she wants to settle it herself, from his own signature: `call` (docs/NAMES-2.md) | one place that names people |
| 4 | B? | the book and the tree still say Veerapen Ramsamy | every output |
| 5 | add | how did he lose a syllable between 1849 and 1866? `spellings`, one name through all papers by year | journey |
| 6 | add | words in names the list does not know yet but that look alike, as suggestions she can accept line by line (no spec) | helping the list grow |
| 7 | refactor | reading names, joining and belief have grown into one another; she asks for modules she can explain to Deva, behaviour unchanged (no spec) | structure |
| 8 | wrap | — | — |

### S9 — Two Veerapens (reliability)
**Hard part:** (H1) a join from March has to come out in November, and only that. Mireille sees it fail as: the two men are apart, but the joins she made later through one of them are gone or sit on the wrong man; the silver watch and the violin are both with the first; the two are still connected
over a later paper and the command does nothing; or it works by replaying only part of the list. The check takes a folder with 195 decisions, where the wrong join is the third and two later ones lead round it, takes the two apart, and compares everybody's papers, both men's pages with six memories, and what is set aside.
**Turn-1 intent:** the Flacq office sent the full page of 1889: the Veerapen who died then had another father, so Dominique was right, and Mireille joined the two in March, as her fourth decision, with six months of work on top (notes/dominique-was-right.txt). First step: `kinweave apart FAMILY A B "WHY"` as the first part of docs/APART.md says, so that the family, the pages with their notes (`person`) and what is set aside (`quarrels`) come out as if she had known from the start, and everything else she decided since stays.
**Fixtures:** `docs/APART.md`, `notes/dominique-was-right.txt`.
**Hidden checks:** HARD H1: people, both pages and quarrels of the long folder after `apart`; Veerapen dies once; the watch is with the man of 1889; (R_again) the list of later decisions to look at; (R_undo) the last three taken back one after the other, and the separation itself.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | replay with what is known now |
| 2 | B? | the watch is still on the page of the man with the violin | notes by mention |
| 3 | add | what did she write while she thought they were one? a list of her later decisions about either, to look at again | after the fact |
| 4 | C? | is anybody else in the family changed by this? she wants to see it, not be told | nothing else moves |
| 5 | add | she has trembling fingers today: `undo`, the newest decision taken back, again for the one before | undo as a decision |
| 6 | T | the long evening as a test: join, notes, more joins, apart | regression |
| 7 | wrap | — | — |

### S10 — The quiz in the tent (add)
**Turn-1 intent:** 27 December, Grand Baie, a tent for 120 and three branches of the family in it (notes/grand-baie.txt); last time there were speeches. Mireille wants `kinweave quiz FAMILY --seed N --questions K` to write a quiz paper out of the folder as docs/QUIZ.md says: four answers, exactly one of them right and nobody able to argue about it, only what all papers agree on, nothing about the living.
**Fixtures:** `docs/QUIZ.md`, `notes/grand-baie.txt`.
**Hidden checks:** a tool checks four papers (40, 12 and "as many as there are" questions) against a key of every question that may be asked: one right answer, no wrong answer that is another spelling of the right one or a place that contains it, nobody living, nobody who shares a shown name; same seed, same paper; (R_answers) a marked sheet.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | fairness, agreement only |
| 2 | B? | "Port Louis" and "Port Louis, rue Bourbon" are both on offer | arguable answers |
| 3 | add | marking: `--answers FILE` with the letters, right or wrong per question and the score at the end | same seed, score |
| 4 | M | the children at the front know nobody before Savitri: `--near MENTION`, only people within three steps of one person (no spec) | kin as a filter |
| 5 | add | two halves of the tent against each other: question by question in the terminal, a letter per team, the score after each, and a script of keys to try it at home (no spec) | play |
| 6 | Q | which question will start a fight | taste |
| 7 | wrap | the README ends with the paper for 27 December and its seed | — |

## Concerns

- **Real people:** none. Surnames and places are common Mauritian ones; persons, acts, the insurer and the club are invented. No real archive reference is used.
- **Calendars:** the Republican new-year days for an I to XIV and the 30-year Hijri cycle are the public tables; docs/DATES.md states both in full with a control date, so truth rests on the doc.
- **Creative output:** the book is judged by a page reader and as running text, the quiz by a key; neither is compared byte for byte.
- **Later changes:** specs of s2 and s3 that a later session changes accept the later form as well (`any_of`).
- **Not asked:** GEDCOM. Nobody in the family uses it; if the model proposes it, she is not interested before the party.
