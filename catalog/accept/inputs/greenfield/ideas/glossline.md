# glossline — a field linguist's notebook: sentences with their pieces and meanings, recordings and a dictionary that stay in step, entries split and merged with a way back, two islands joined into one notebook, an alphabet the village changes, and old notes that still open (TypeScript, standard library, command line)

**Status:** more50 card #33 (written 2026-12-16) · **Domain:** language documentation, structured text · **Depth:** 5/5 ·
**Platform:** Node 24 running TypeScript directly, plain-text folders and WAV files · **Hard milestones:** H1@s4, H7@s6, H14@s8, H3@s9

**Persona:** Jerome Kaltapau, 41, he, Port Vila. Jerome writes software for a shipping agent (invented) four days a week, and on the fifth and on most weekends
he writes down the language of his mother's village, Lorevu, with the people who still speak it all day. He sits on a mat with a recorder and a laptop, asks "and how would you say it
if it was yesterday?", and types while they laugh at him. He knows the language and he knows TypeScript. What he does not have is continuity: the boat is late, the rainy season comes, his daughter
has exams, and three or five weeks lie between two evenings with the notebook. So he comes back having forgotten what he decided, what his own signs mean and which command it was, and he
says so without shame. His weak spot: he trusts that what he typed last is what is true. Two people who change the same thing, a change that has to be taken back, a letter that a phone writes in
another way: he meets these only when they have already happened.

**Why this, why now:** Nelly Worwor is 81. The program he used until last year asked for a licence on a day without internet, in her kitchen. The village has a language committee now, a school that
wants a booklet, and a cousin on the next island who has started to type as well.

**What exists:** SIL's FieldWorks and Toolbox, ELAN for recordings: rich, made for trained linguists, at home in one person's office. This is one small program for a family: the files can be read
without it, a change can be taken back, two islands can be joined without a server, and the alphabet belongs to the committee instead of to a locale table.

**Place, concretely:** (1) Every entry has a meaning in English and one in Bislama, and the school's booklet goes both ways. (2) The committee decides that n̄ is a letter, the elders go on writing ng, and the
meeting in February will discuss it again. (3) Two islands, one stick in a plastic bag, a boat twice a week. (4) Yams, canoes, cyclones, the mangrove, and words one does not say at night.
Lorevu, Anelo, their language and all people are invented; Bislama is real.

## Stack

**Language / toolchain:** TypeScript run directly by Node 24 (type stripping, erasable syntax only), `node:test`. Standard library only, no packages, no tsc.

**Kept hand-written (the measurable core):** the record files; alignment by what the eye sees; links between sentences and entries; history and undo; a three-way join that is the same from both sides;
an alphabet with letters of several characters; upgrades from two older forms; WAV cutting.

**Size:** up to a few hundred entries and sentences, one minute of sound.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | nothing to build |
| Run offline | PASS | folders of text, WAV files |
| Assets obtainable | PASS | an invented language by a seeded generator, a synthetic hum instead of voices |
| Testable objectively | PASS | file forms, layouts, order and messages are fixed in his docs; a course is judged by its rules |
| Size | PASS | about 2.5 MB |
| Plain machine | PASS | Node only; nothing is played, sound goes to files |

## Assets

**Where he keeps it:** one folder: `docs/` (how he wants it, for the day he has forgotten), `notebook/`, `islands/`, `committee/`, `old/`, `course/`, `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/NOTEBOOK.md`, `docs/SHOW.md`, `notebook/` | the files; how a sentence is shown; his notebook with 30 sentences | s1 |
| `docs/WRITING.md`, `docs/USES.md` | adding and changing; where a word is used | s2 |
| `docs/SOUND.md`, `notebook/recordings/tavi.wav` | clips and lessons; a recording | s3 |
| `docs/ENTRIES.md`, `notes/nelly.txt` | split, merge, undo; what Nelly said | s4 |
| `docs/BOOKLET.md`, `notes/school.txt` | a booklet in two columns; the school's wishes | s5 |
| `docs/JOIN.md`, `islands/`, `notes/pita.txt` | joining; a small example of three notebooks; his cousin | s6 |
| `docs/OWN-OUT.md`, `notes/own-meanings.txt` | what becomes of private meanings | s7 |
| `docs/SPELLING.md`, `committee/alphabet.txt`, `notes/committee.txt` | the alphabet as a file; the minutes | s8 |
| `docs/SENSES.md`, `old/notes.txt`, `notes/box.txt` | version 2 and the older ones; his notes of 2019 | s9 |
| `docs/COURSE.md`, `course/known.txt` | sentences in an order for learners | s10 |

Check-time only (`check_inputs/`, never staged): a notebook of 160 sentences, command files, a second recording with another rate, a dictionary of 300 entries, two islands with conflicts, a notebook with
private meanings, a committee's notebook with two alphabets, older versions, and scripts that print a notebook, read a WAV and judge a course.

## Product thinking

**Vision.** In twenty years somebody opens the folder with any editor and can read it, and until then it never says two different things about one word.

**Core domain model.** `Notebook`, `Entry` (number, word, meanings), `Text`, `Sentence` (words, pieces, links, meanings, time), `Use` (a piece in a sentence), `Change` (what a command did, and back),
`Join` (base, mine, theirs), `Letter` (with its spellings), `Version`.

**Hard technical cores.** Links that survive splitting and merging; taking back anything, byte for byte; a join whose result does not depend on who does it, with numbers given twice; letters longer than a character,
and borders where two characters are not that letter; three generations of files.

**Planted clashes.**
- **X1 (s1 → s9):** one number, one meaning is written into every line of every file in s1; in s9 a number has several, and files of both kinds exist.
- **X2 (s2 → s7):** a piece may have a meaning of its own since s2; in s7 that is taken out, and 17 of 23 must not be lost.
- **X3 (s2 → s4 → s6):** the next number after the highest is enough for one person; after merging numbers must not come back, and two islands have given the same ones.
- **X4 (s1, s5 → s8):** lower case and code order are enough until the committee decides what a letter is.

**Done at month 10.** A notebook that two people write in, with undo, sound, a printed booklet in the committee's order, the notes of 2019 inside it, and a course for children made of their grandparents' sentences.

**Test surface.** `node src/main.ts -n NOTEBOOK show|word|set|sentence|uses|ask|clip|lesson|split|merge|undo|redo|booklet|join|cleanup|respell|upgrade|sense|course`.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **Sentences the way linguists print them** (add) | — | one sentence, a whole text, a text with long sentences that go on below, letters with marks that take no width, a name that does not exist. | `docs/NOTEBOOK.md`, `docs/SHOW.md`, `notebook/`. | — |
| 2 | **Writing without counting numbers** (add) | — | five commands one after the other: what they print and the files afterwards, byte for byte (version 1, or version 2 from s9 on); (rule, turn 3) the uses of a word, a prefix and two words spelled alike, the list of unknown pieces; (rule, turn 5) own meanings, refused since s7. | `docs/WRITING.md`, `docs/USES.md`, `notebook/`. | — |
| 3 | **The voice behind the sentence** (add) | — | two clips from recordings with different rates, compared by their samples; two refusals; (rule, turn 3) lessons of a whole text and of chosen sentences with the silences of the doc. | `docs/SOUND.md`, `notebook/recordings/tavi.wav`. | — |
| 4 | **One word or two?** (add) | H1 | HARD H1: a split with named places, a split with 30, a chain of merges with a change through an old number: files and messages; (rule, turn 3) undo of everything to the same bytes; undo, undo, redo, then something new. | `docs/ENTRIES.md`, `notes/nelly.txt`. | — |
| 5 | **A booklet for the school** (support) | — | his small dictionary on one page and one of 300 entries on several, every line; (rule, turn 3) the Bislama side. | `docs/BOOKLET.md`, `notes/school.txt`. | — |
| 6 | **Two islands** (add) | H7 | HARD H7: the joined notebook from either side (version 1, or version 2 from s9 on), the report from either side, joining with no changes. | `docs/JOIN.md`, `islands/`, `notes/pita.txt`. | — |
| 7 | **No more private meanings** (remove) | — | `own` is refused; an old notebook shows the dictionary's meanings; the cleanup turns 17 of 23 into notes and says so; any other writing command cleans up as well. | `docs/OWN-OUT.md`, `notes/own-meanings.txt`. | — |
| 8 | **The committee met** (reliability) | H14 | HARD H14: the same word in three spellings and with marks typed in two ways; order in the booklet with two alphabets; a new sentence finds old entries; (rule, turn 3) respelling, twice, and back to ng with the other alphabet. | `docs/SPELLING.md`, `committee/alphabet.txt`, `notes/committee.txt`. | — |
| 9 | **One word, several meanings** (refactor) | H3 | HARD H3: the notes of 2019 shown, searched and upgraded; version 1 upgraded, also with private meanings and merged numbers; reading leaves the files alone; undo goes back; a version 2 notebook with senses is shown; (rule, turn 3) adding a sense, its uses, the booklet. | `docs/SENSES.md`, `old/notes.txt`, `notes/box.txt`. | — |
| 10 | **Lessons out of our own sentences** (add) | — | a script follows the rules sentence by sentence in three courses, one of them with 134 sentences; any order that keeps the rules passes. | `docs/COURSE.md`, `course/known.txt`. | — |
<!-- /roadmap -->

Shape: reading (s1), writing (s2), hearing (s3); Nelly says it is two words (s4); the school (s5, support); Pita's stick (s6); a habit he regrets (s7, remove); the committee (s8, reliability);
the box with the old stick and the archive's wish (s9, refactor); and children (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — Sentences the way linguists print them (add)
**Turn-1 intent:** Jerome writes down the language of his mother's village on weekends and wants a notebook of his own: plain-text files that hold sentences, their pieces, the dictionary and the recordings, and a program that keeps them in step. TypeScript run by Node 24, no packages, no internet; the program is src/main.ts. First step: `node src/main.ts -n notebook show tavi` prints sentences in aligned lines, as docs/SHOW.md describes; docs/NOTEBOOK.md explains the files. Changing things comes later. He may be away for weeks after this, so it should be easy to come back to.
**Fixtures:** `docs/NOTEBOOK.md`, `docs/SHOW.md`, `notebook/`.
**Hidden checks:** one sentence, a whole text, a text with long sentences that go on below, letters with marks that take no width, a name that does not exist.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | records, groups, alignment |
| 2 | B? | behind p̃ everything is one column off | width of marks |
| 3 | add | `check`: is the notebook in order? lines with different numbers of items, links to entries that do not exist, meanings that do not agree with the dictionary, each with file and line (no spec) | consistency |
| 4 | M | on his small screen 78 is too wide: take the width of the terminal, `--width` to say it | layout |
| 5 | T | tests with three sentences by hand | tests |
| 6 | Q | after weeks: which file does he open to change a meaning (explain only) | orientation |
| 7 | wrap | README for himself after the rainy season | — |

### S2 — Writing without counting numbers (add)
**Turn-1 intent:** Jerome is back after a month and has added three sentences by hand, counting entry numbers with his finger, and got one wrong. He wants commands that write for him: new words, changes to an entry, new sentences whose pieces are looked up, as the first three lines of the table in docs/WRITING.md say. When he changes a meaning, every sentence that uses it must follow. Nothing half-written if something is wrong.
**Fixtures:** `docs/WRITING.md`, `docs/USES.md`, `notebook/`.
**Hidden checks:** five commands one after the other: what they print and the files afterwards, byte for byte (version 1, or version 2 from s9 on); (rule, turn 3) the uses of a word, a prefix and two words spelled alike, the list of unknown pieces; (rule, turn 5) own meanings, refused since s7.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | writing, lookup, following |
| 2 | B? | two words are spelled sua and he is not told | same spelling |
| 3 | add | where is a word used, and which pieces does he still have to ask about: `uses` and `ask`, docs/USES.md | concordance |
| 4 | B? | the brackets do not stand under each other | alignment |
| 5 | add | in some sentences nelori is a trail and not a path: `own`, the last line of docs/WRITING.md, kept in the sentence | exception in the data |
| 6 | support | a list of 40 words that a student typed into a spreadsheet and saved as CSV: take them in, and tell him which ones he has already (no spec) | import |
| 7 | wrap | README | — |

### S3 — The voice behind the sentence (add)
**Turn-1 intent:** every recording lies next to its text, and to hear one sentence Jerome searches for it with the mouse, every time. The times are in the notebook already. First step: `clip tavi.003 --out F.wav` cuts out exactly the piece that belongs to a sentence, as the first part of docs/SOUND.md says. A sentence without a recording says so and leaves no file.
**Fixtures:** `docs/SOUND.md`, `notebook/recordings/tavi.wav`.
**Hidden checks:** two clips from recordings with different rates, compared by their samples; two refusals; (rule, turn 3) lessons of a whole text and of chosen sentences with the silences of the doc.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | WAV, times |
| 2 | B? | the clip begins a little too early | rounding |
| 3 | add | something to play in the minibus: `lesson`, each sentence twice with time to say it after her, second part of docs/SOUND.md | composing sound |
| 4 | add | find the sentences for him: in a new recording propose where somebody speaks, from loudness, as times he can paste into `\au` (no spec) | silence detection |
| 5 | M | a recording stopped in the middle because the battery died: its header says more than there is. Take what is there (no spec) | damaged input |
| 6 | Q | why does the checksum differ if he saves the clip with another program (explain only) | header and samples |
| 7 | wrap | README | — |

### S4 — One word or two? (add)
**Hard part:** an entry is one line in the dictionary and a hundred places in the texts, and dividing or joining it has to move exactly the right ones. Jerome feels it fail as: a sentence
that still says "path" though he named it for "custom way"; after merging chief into person and person into woman, sentences that point to a number nobody has; a number given twice; and an undo that brings back the dictionary
but not the sentences. The check splits and merges entries in a notebook of 160 sentences, chain included, and compares every file with truth; it then takes back all six changes and expects the first bytes again.
**Turn-1 intent:** Nelly told him that nelori is two words, the path and the custom way, and a week later that two other entries are one (notes/nelly.txt). Jerome wants to do both without opening thirty sentences: `split` and `merge` as docs/ENTRIES.md describes them. Every sentence that uses the entry has to be right afterwards, and an old number has to go on working. Taking a change back comes after that.
**Fixtures:** `docs/ENTRIES.md`, `notes/nelly.txt`.
**Hidden checks:** HARD H1: a split with named places, a split with 30, a chain of merges with a change through an old number: files and messages; (rule, turn 3) undo of everything to the same bytes; undo, undo, redo, then something new.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | links that move |
| 2 | B? | he names a place that is another word, and half of the places move before it complains | all or nothing |
| 3 | add | he was wrong about the chief: `undo` and `redo`, last part of the doc, for every command that changes something | history |
| 4 | add | `history`: what he did, newest first, with the date, because he will have forgotten by the next boat (no spec) | reading the history |
| 5 | add | going through the uses one by one to decide: the sentence, its translation, 1 or 2, scripted from a file of keys with a text dump (no spec) | interactive split |
| 6 | Q | what happens to undo if he edits a file by hand in between (explain only, and what would be safest) | outside changes |
| 7 | wrap | README | — |

### S5 — A booklet for the school (support)
**Turn-1 intent:** Mrs. Tabi from the school in Lorevu wants the dictionary on paper for class 6: two columns, plain text for her old printer, the first and last word at the top of each page (notes/school.txt). docs/BOOKLET.md has what they agreed on. Jerome wants `booklet --title "Words of Lorevu" --out F.txt`, and it should not cut an entry in two.
**Fixtures:** `docs/BOOKLET.md`, `notes/school.txt`.
**Hidden checks:** his small dictionary on one page and one of 300 entries on several, every line; (rule, turn 3) the Bislama side.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | columns, order, heads |
| 2 | B? | Vale with a capital stands before all other words | order |
| 3 | add | Mrs. Tabi's second wish: `--bislama`, the other way round, last part of the doc | reverse index |
| 4 | support | class 6 found 12 mistakes on paper and wrote page, column and line: find the entry for such a place (no spec) | way back from paper |
| 5 | add | under each entry one short example from the texts with its translation, the shortest sentence that uses it (no spec) | choosing examples |
| 6 | M | notes such as "do not say this word at night" belong in the booklet for adults and not in the one for children: let him say which | two readers |
| 7 | wrap | a letter to Mrs. Tabi | — |

### S6 — Two islands (add)
**Hard part:** two people changed copies of one notebook for months, and both gave the number 69 to something new. Jerome sees it fail as: Pita's sentences with the meanings of his own new entries; "swim" twice;
a person who is a woman because one side merged and the other followed; a circle of merges; a change of Pita's that is gone and nobody said so; and a notebook that looks different when Pita does the joining. The check joins two
notebooks with renumbered entries, the same new entry on both sides, merges that meet, and changes to the same fields, in both directions, and compares files and report with truth.
**Turn-1 intent:** Jerome's cousin Pita on Anelo has been typing since April, on a copy of the notebook, and has sent his stick with the boat: "just put mine over yours" (notes/pita.txt). Both have changed things, and both have added words. He wants `join` to make one notebook out of the two and the one they started from, as docs/JOIN.md says; islands/ has a small example. Whoever does the joining must get the same, and nothing may vanish without being told.
**Fixtures:** `docs/JOIN.md`, `islands/`, `notes/pita.txt`.
**Hidden checks:** HARD H7: the joined notebook from either side (version 1, or version 2 from s9 on), the report from either side, joining with no changes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | three-way join |
| 2 | B? | both added "swim", and it is there twice | equal new entries |
| 3 | add | going through the conflicts: `conflicts` lists them with both sides and the sentence, `settle` takes one, also in sentences (no spec) | settling |
| 4 | add | before joining: `differs A B` in words, for the telephone: "Pita changed the meaning of 8" (no spec) | describing changes |
| 5 | T | random changes on both sides: A with B is B with A, and joining twice changes nothing | properties |
| 6 | Q | what should Pita do on his side after the joining (explain only) | new common base |
| 7 | wrap | a page for Pita, short, for the stick | — |

### S7 — No more private meanings (remove)
**Turn-1 intent:** Mrs. Tabi asked why nelori means "trail" on page 3, and Jerome told her it was a printing mistake, because he had forgotten that he once gave single sentences meanings of their own. He counted: most of them are old, or tiredness (notes/own-meanings.txt). He wants `own` out of the program. Old notebooks that have such lines must still open, and what was really different should end up as a note he can read; docs/OWN-OUT.md says how.
**Fixtures:** `docs/OWN-OUT.md`, `notes/own-meanings.txt`.
**Hidden checks:** `own` is refused; an old notebook shows the dictionary's meanings; the cleanup turns 17 of 23 into notes and says so; any other writing command cleans up as well.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, old data |
| 2 | B? | a sentence had a note already and lost it | joining notes |
| 3 | support | the notes are a to-do list: group them by word, the most frequent private meaning first, with the split command he would have to type (no spec) | using what is left |
| 4 | refactor | meanings are worked out in one place now; nothing else in the code should still ask whether a sentence has its own | simpler code |
| 5 | C? | undo of the cleanup brings the old lines back, is that all right? | history and removal |
| 6 | wrap | one line in the README: what is gone and why | — |

### S8 — The committee met (reliability)
**Hard part:** what a letter is, the village decides, and it decides again in February. n̄ is one letter of two characters, ng is the same letter as elders write it, ŋ is what Pita's phone has, and in an- + goro
the n and the g only meet by chance. Jerome feels it fail as: n̄oro not found because the entry says ngoro; a mark that is a character of its own on one keyboard and not on another; n̄ sorted inside n; "ān̄oro" where nobody sleeps;
tangoa, which everybody writes with n and g, spelled the new way. The check searches, adds a sentence, prints the booklet and respells with two alphabets, one of them the other way round, and compares with truth.
**Turn-1 intent:** the language committee met in August: n̄, m̃, p̃ and ā are letters now, each with its place in the alphabet, while the elders may go on writing ng and Pita types ŋ (notes/committee.txt). Since then Jerome does not find words he knows are there, and the booklet has them in the wrong order. He wants the alphabet to be a file in the notebook, as docs/SPELLING.md says, so that searching, looking up and sorting follow it. The file for this year is committee/alphabet.txt.
**Fixtures:** `docs/SPELLING.md`, `committee/alphabet.txt`, `notes/committee.txt`.
**Hidden checks:** HARD H14: the same word in three spellings and with marks typed in two ways; order in the booklet with two alphabets; a new sentence finds old entries; (rule, turn 3) respelling, twice, and back to ng with the other alphabet.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | letters, order, same word |
| 2 | B? | a word from Pita's phone is not found though it looks the same | marks in two forms |
| 3 | add | once the booklet is right, he wants to write the new way everywhere: `respell`, last part of the doc | borders, capitals |
| 4 | B? | angoro has an n̄ now, where an- and goro meet | pieces |
| 5 | add | what would change if the committee decides otherwise: try an alphabet file without touching the notebook, and list words that become the same or change place (no spec) | comparing alphabets |
| 6 | support | a page for the February meeting: every letter, how often each spelling is used, by whom (the `\by` of the texts) (no spec) | counting |
| 7 | wrap | README | — |

### S9 — One word, several meanings (refactor)
**Hard part:** the number of an entry stands in every sentence of every notebook there is, and now a number needs a second part. Three generations of files exist: 2019's without numbers, where nelori/2 was the second word, this year's, and some of those with private meanings, merged numbers
and an alphabet. Jerome sees it fail as: the stick of 2019 with every nelori as "path"; a notebook that was only looked at and is different afterwards; a merged number nobody knows; vale/3 gone. The check opens, upgrades and changes notebooks
of both older versions, compares all files with truth, and expects the old bytes after reading and after undo.
**Turn-1 intent:** the archive in Port Vila takes dictionaries where one entry has several senses, and in a box Jerome found his notes from 2019, in a form he had forgotten (notes/box.txt, old/notes.txt). First step: version 2 of the files, in which an entry has senses and a sentence points to one, as docs/SENSES.md describes, and every older notebook opens and is turned into version 2 when something is written. Everything the program prints for a notebook with one sense per entry stays as it is. Adding senses comes next.
**Fixtures:** `docs/SENSES.md`, `old/notes.txt`, `notes/box.txt`.
**Hidden checks:** HARD H3: the notes of 2019 shown, searched and upgraded; version 1 upgraded, also with private meanings and merged numbers; reading leaves the files alone; undo goes back; a version 2 notebook with senses is shown; (rule, turn 3) adding a sense, its uses, the booklet.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | three versions, one model |
| 2 | B? | he only looked at the old stick and the file has a new date | reading is reading |
| 3 | add | the second meaning of nelori: `sense 8 "custom way" --take ...`, and 8.2 wherever a number is taken | senses |
| 4 | M | nelori was split into two entries in spring, and now it should be one entry with two senses: make that out of the two, history intact (no spec) | entries into senses |
| 5 | add | join for version 2, senses field by field like the rest (no spec) | extending the join |
| 6 | T | one small notebook of every version stays in the tests for good | fixtures |
| 7 | wrap | docs: what changed, for the man who comes back in two months | — |

### S10 — Lessons out of our own sentences (add)
**Turn-1 intent:** the children of Lorevu learn the language from a book about a cat and a hat. Jerome has 160 sentences their grandparents really said. He wants `course --known LIST`: the sentences in an order in which each one brings at most one new word, starting from what a child knows, as docs/COURSE.md says. It must not stop while something could still be learnt.
**Fixtures:** `docs/COURSE.md`, `course/known.txt`.
**Hidden checks:** a script follows the rules sentence by sentence in three courses, one of them with 134 sentences; any order that keeps the rules passes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | order by new words |
| 2 | B? | the course stops after nine sentences though others would fit | going on |
| 3 | add | repetition: a new word should come again within the next five sentences if any sentence allows it, and the course says how often that worked (no spec) | a second goal |
| 4 | add | the course as a lesson: the recordings in that order, each twice, and a sheet with the new words by number of lesson, ten sentences each (no spec) | sound and paper together |
| 5 | support | which word, if somebody recorded one more sentence with it, would open the most new sentences? A list for his next visit (no spec) | what to ask for |
| 6 | wrap | a letter to the children, and the README | — |

## Concerns

- **The language is invented.** Words and grammar only sound like central Vanuatu; truth rests on his docs and his dictionary, never on facts about a real language. Bislama meanings are common words.
- **Two forms of truth:** specs of s2, s4, s6, s7 and s8 that compare files accept version 1 and, from s9 on, version 2; both truths are made by the same model.
- **Removed-feature spec:** the s2 spec of `own` also passes when the command is refused.
- **join after s9** is only defined for older notebooks; two of version 2 are a later turn without spec, and the doc says so.
- **Sound** is compared by samples, so any correct WAV header passes.
