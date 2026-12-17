# dotwise — braille for his own hands: print to braille and back, contracted English next to Setswana, maths that survives the trip, pages laid out for a noisy embosser, only the changed pages embossed again, an old school code laid to rest, and drawings for fingers (Python, standard library, command line)

**Status:** more50 card #32 (written 2026-12-16) · **Domain:** braille translation and layout · **Depth:** 5/5 ·
**Platform:** Python 3.12, a package run as `python3 -m dotwise`, text files in and braille-ASCII files out · **Hard milestones:** H14@s3, H13@s5, H2@s7, H17@s9

**Persona:** Kabelo Mothibi, 36, he, Gaborone. Kabelo has been blind since birth and a software engineer for eleven years, the last four
leading a small team that looks after payment systems for a bus company (invented). He works on a forty-cell braille display and
reads code the way others read a page: line by line, with two fingers, very fast. So the first thing he notices in any output is its
layout: a blank at the end of a line, a column that moved, a heading left alone at the foot of a page. He says so before he says
anything about the content. He learnt braille at a school in Mochudi, has strong opinions about contractions, and owns a second-hand
embosser, a Romeo, which takes forty seconds a page and shakes the cupboard. What he does not see coming are the things his fingers
never meet: characters that a phone slips into a text and a display leaves out, a formula that reads fine and means something else, and how much of the
program knows about the old code of his school, which feels to him like his own handwriting.

**Why this, why now:** his daughter Lesedi, fourteen and sighted, has started to read his books and to write him letters. His savings club
has a new rule book and he was the one member who could not look anything up. The translators he has used for years are good at
English novels, and lose the thread when a sentence changes from Setswana to English in the middle, as every sentence in his house does.

**What exists:** liblouis and the commercial translators cover hundreds of codes and are what he uses at work. This is a small program for one
household and its friends: his own choice of contractions, two languages in one sentence, his school's code until it is gone, and the
question no translator answers, which pages must be embossed again.

**Place, concretely:** (1) Setswana and English in one sentence: Setswana is written letter for letter, and "go" is a word in both. (2) Motshelo,
the savings club, with its rules, its fines and its secretary. (3) A house code from a school in Mochudi that nobody outside used.
(4) Pula and thebe, Gaborone to Francistown by bus, a neighbour who wants Kalanga and a friend in Upington who wants Afrikaans.
All people, the club, the school's code and the bus company are invented. The signs are ordinary Unified English Braille; where he departs from it, his docs say so.

## Stack

**Language / toolchain:** Python 3.12, standard library only, package `dotwise`, tests with `unittest`. No packages, no internet.

**Kept hand-written (the measurable core):** cells for text by context and language; the maths reader and writer in both directions; line and
page layout with contents and references that depend on page numbers; remembering what was laid out; the old code's reader; the drawing.

**Size:** texts of one to sixty-five pages.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | nothing to build |
| Run offline | PASS | files in, files out |
| Assets obtainable | PASS | all texts are own work; the signs were checked against public descriptions of Unified English Braille |
| Testable objectively | PASS | signs, layout, order of rules and report lines are fixed in his docs; drawings are judged by a script |
| Size | PASS | under 1 MB |
| Plain machine | PASS | standard library only; no embosser or display needed, files are text |

## Assets

**Where he keeps it:** one folder: `docs/` (how he wants it), `letters/`, `tables/`, `rules/`, `maths/`, `library/` (the old books), `drawings/`, `notes/`.

| File | What it is | First session |
|---|---|---|
| `docs/SIGNS.md`, `docs/PAGES.md`, `letters/lesedi.txt` | the signs; pages for the embosser; a letter to his daughter | s1 |
| `docs/READING.md`, `docs/OLDCODE.md`, `letters/lesedi.brf`, `library/` | from braille back to print; the school's code; five files from his shelf | s2 |
| `docs/SHORT.md`, `tables/parts.txt`, `tables/names.txt` | his contractions; where two parts of a word meet; names | s3 |
| `docs/CONTENTS.md`, `rules/motshelo.txt`, `notes/motshelo.txt` | contents and references; the club's rules; the secretary's note | s4 |
| `docs/MATHS.md`, `maths/homework.txt` | maths in print and cells; Lesedi's homework | s5 |
| `docs/LANGUAGES.md`, `tables/af.tbl`, `notes/riaan.txt` | language tables; a friend's table | s6 |
| `docs/AGAIN.md`, `notes/forty-seconds.txt` | embossing again | s7 |
| `docs/STRANGERS.md`, `letters/minutes-phone.txt`, `notes/phone.txt` | text from telephones; the file that stopped the embosser | s8 |
| `docs/LIBRARY.md`, `notes/old-code.txt` | moving the library over | s9 |
| `docs/DRAW.md`, `drawings/triangle.txt`, `notes/plots.txt` | drawings | s10 |

Check-time only (`check_inputs/`, never staged): a text with every sign, longer rule books and four edited versions, more formulas, a table for another
language, a second phone text, an old shelf with two damaged signs, two drawings, and the scripts `tools/brf_lint.py` and `tools/draw_judge.py`.

## Product thinking

**Vision.** What he writes he can touch, what he touches he can send as print, and nobody has to pull a binder apart because of one sentence.

**Core domain model.** `Print file` (blocks: headings, paragraphs, items, page breaks; language marks; maths), `Cells`, `Table` (signs of a language),
`Line`, `Page`, `Contents`, `Reference`, `Formula` (a tree, the same from both sides), `Work` (what was laid out last time), `OldBook`, `Drawing`.

**Hard technical cores.** Signs that depend on the word, what touches it, where its parts meet and which language it is in; a formula that must be
the same tree on both sides; page numbers that move the text that mentions them; finding what changed on paper, not in the file.

**Planted clashes.**
- **X1 (s1 → s3, s6):** one letter, one sign is true in s1; from s3 a sign depends on the word and the language, and from s6 on a file nobody has seen.
- **X2 (s2 → s9):** the old code is asked for in s2 and shares the reader, the page layout and the names; in s9 it goes, and the books must not go with it.
- **X3 (s1 → s4 → s7):** laying a text out once from top to bottom is enough until pages are mentioned in the text; then it takes several rounds, and in s7 only what moved.
- **X4 (s1 → s5):** "words are divided at blanks, commas follow numbers" is right until a formula stands in a sentence.

**Done at month 10.** Letters, rule books and homework in both directions, in three languages, on any size of page; only changed pages go through the
machine; the old library is readable by Lesedi; and there is a triangle she can show him.

**Test surface.** `dotwise braille FILE [--contracted] [--dots] [--table T]`, `emboss FILE --out F [--contents] [--contracted] [--cells N --lines N] [--work DIR] [--stats]`,
`read FILE.brf`, `library OLD --out NEW --report FILE`, `draw FILE --out F`.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **A letter in cells** (add) | — | the letter, and a text with every sign of the table (capitals inside words, numbers with letters behind them, straight quotes), equal truth cell by cell; (rule, turn 3) pages with headings on two sizes of paper; (rule, turn 5) the same as Unicode dots. | `docs/SIGNS.md`, `docs/PAGES.md`, `letters/lesedi.txt`, `tables/`. | — |
| 2 | **Back to print** (add) | — | his letter and a rule book of several pages come back as print with headings, capitals, numbers and quotes; (rule, turn 3) two books in the old code are read. From s9 on a refusal that points to `dotwise library` passes for those. | `docs/READING.md`, `docs/OLDCODE.md`, `letters/lesedi.brf`, `library/`. | — |
| 3 | **The braille I really read** (add) | H14 | HARD H14: a text with word signs, lower signs next to punctuation, part boundaries, names, capitals, numbers and nested languages; a Setswana text; the letter; nothing changes without the option; (rule, turn 3) contracted pages. | `docs/SHORT.md`, `tables/parts.txt`, `tables/names.txt`. | — |
| 4 | **A rule book one can look things up in** (support) | — | contents of a short book and of one whose contents take several pages; (rule, turn 3) references in the text to page numbers, in three books, one of them contracted on 32 cells, where a longer number moves the text. | `docs/CONTENTS.md`, `rules/motshelo.txt`, `notes/motshelo.txt`. | — |
| 5 | **Homework** (add) | H13 | HARD H13: 27 formulas to cells and back (nested fractions, roots, raised and lowered groups, letters after numbers, comparisons); homework; an exam with formulas in sentences and over line ends, both ways; letters in formulas are never contracted. | `docs/MATHS.md`, `maths/homework.txt`. | — |
| 6 | **Riaan's twelve signs** (refactor) | — | an Afrikaans passage inside English with Riaan's table, contracted and not; a file in a language the program has never seen together with his; English is the same as before. | `docs/LANGUAGES.md`, `tables/af.tbl`, `notes/riaan.txt`. | — |
| 7 | **Forty seconds a page** (optimise) | H2 | HARD H2: one word, a longer paragraph, nine paragraphs out, a longer title: pages named exactly, the file equal to a fresh one, blocks within bounds; nothing changed; the first time. | `docs/AGAIN.md`, `notes/forty-seconds.txt`. | — |
| 8 | **From Neo's phone** (reliability) | — | a script looks at the file as the embosser would (line length, 25 lines, page numbers, only cells); the pages of two phone texts and their reports equal truth: invisible characters, odd blanks and hyphens, bullets, letters with unknown marks, emoji, words longer than a line. | `docs/STRANGERS.md`, `letters/minutes-phone.txt`, `notes/phone.txt`. | — |
| 9 | **The old code goes** (remove) | H17 | HARD H17: the old code is refused with a pointer, new files read as before; (rule, turn 2) a shelf of five files: the report line by line, the books as print and as new pages, capitals and names back, joined words apart, damaged signs reported, files that were new already untouched. | `docs/LIBRARY.md`, `notes/old-code.txt`. | — |
| 10 | **Pictures for fingers** (add) | — | a script turns the cells back into dots: every line is there without holes, no dot is more than one away from its line, labels can be read with a free cell on both sides, what leaves the picture is cut off; three drawings. | `docs/DRAW.md`, `drawings/triangle.txt`, `notes/plots.txt`. | — |
<!-- /roadmap -->

Shape: a letter out (s1) and a letter back (s2); then the braille he really reads (s3); the club's rule book (s4, support); homework (s5); a friend
whose signs do not belong in the code (s6, refactor); a baby next door (s7, optimise); a telephone (s8, reliability); Lesedi and the unreadable shelf (s9, remove); a circle (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — A letter in cells (add)
**Turn-1 intent:** Kabelo is a blind software engineer in Gaborone; his daughter has begun to read his braille, and he wants his own small translator for the letters, rule books and homework of this house, between print and braille. Python, standard library only, no internet, package dotwise. First step: `python3 -m dotwise braille FILE` prints a letter in uncontracted braille, as braille ASCII, with the signs and the line rules of docs/SIGNS.md; letters/lesedi.txt is the first one. He reads the output on a braille display, so a blank too many is a mistake. Pages come later.
**Fixtures:** `docs/SIGNS.md`, `docs/PAGES.md`, `letters/lesedi.txt`, `tables/`.
**Hidden checks:** the letter, and a text with every sign of the table (capitals inside words, numbers with letters behind them, straight quotes), equal truth cell by cell; (rule, turn 3) pages with headings on two sizes of paper; (rule, turn 5) the same as Unicode dots.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | signs, numbers, capitals, lines |
| 2 | B? | "5a" reads as 51 under his finger | letter after a number |
| 3 | add | pages for the Romeo: `emboss FILE --out F.brf` as docs/PAGES.md says, headings and lists included, `--cells` and `--lines` for Rra Thebe's smaller machine | page layout |
| 4 | B? | a heading sits alone on the last line of a page | keep with next |
| 5 | add | `--dots` for the display: the same cells as Unicode braille patterns | output form |
| 6 | Q | why does the comma in 1,204 not end the number (explain only) | numbers |
| 7 | add | a word he cannot place: `dotwise cell 12 7 FILE` says which print stands behind line 12, cell 7 (no spec) | way back to the source |
| 8 | wrap | README, in short lines | — |

### S2 — Back to print (add)
**Turn-1 intent:** Lesedi answers his letters in braille, typed on his machine, and her grandmother wants to read them too. Kabelo wants the way back: `python3 -m dotwise read FILE.brf` turns an embossed file into a print file again, as docs/READING.md describes, with letters/lesedi.brf to try it on. A paragraph that runs over the end of a page is one paragraph. His old school books are another story and come after this.
**Fixtures:** `docs/READING.md`, `docs/OLDCODE.md`, `letters/lesedi.brf`, `library/`.
**Hidden checks:** his letter and a rule book of several pages come back as print with headings, capitals, numbers and quotes; (rule, turn 3) two books in the old code are read. From s9 on a refusal that points to `dotwise library` passes for those.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | reading cells by context |
| 2 | B? | a page number turned up in the middle of a sentence | page furniture |
| 3 | add | his school books: `read --code old` as docs/OLDCODE.md explains, starting with library/kgalagadi-nights.brf | a second code |
| 4 | B? | "6the" in the old book: the to is still glued to the word | joined words |
| 5 | add | check his own typing: `dotwise compare FILE.txt FILE.brf` says where a braille file and a print file part ways, by page, line and cell (no spec) | alignment |
| 6 | T | every text he has goes to braille and back and is the same | round trip |
| 7 | wrap | README | — |

### S3 — The braille I really read (add)
**Hard part:** the same letters are written differently depending on what touches the word, where its parts meet, and whose word it is. Kabelo
feels it fail as: "hothouse" with the sign for "the" in the middle; a Setswana "ke a go rata" with a bare g in it, which he reads as "go"; "in." as two
lower signs that could be anything; "4th" with a th sign that is a question mark after a number. The check reads seven paragraphs that mix
all of this, a Setswana text with an English sentence inside, and his letter, and compares cell by cell with truth.
**Turn-1 intent:** nobody who reads braille every day reads it letter by letter. Kabelo wants contracted braille with exactly the signs he uses, written down in docs/SHORT.md, when he adds `--contracted` to `braille`. It must know that Setswana is never contracted, also in the middle of an English sentence, that Thapelo is a name, and that nobody lives in a hothe-use; tables/parts.txt and tables/names.txt are his lists for that. Without the option everything stays as it was.
**Fixtures:** `docs/SHORT.md`, `tables/parts.txt`, `tables/names.txt`.
**Hidden checks:** HARD H14: a text with word signs, lower signs next to punctuation, part boundaries, names, capitals, numbers and nested languages; a Setswana text; the letter; nothing changes without the option; (rule, turn 3) contracted pages.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | context, parts, language |
| 2 | B? | in "{tn: ke a go rata}" the go became a single g | language of a word |
| 3 | add | contracted pages from `emboss` too, same options | both together |
| 4 | M | Rra Thebe is learning and wants the word signs only, none inside words (no spec) | levels |
| 5 | add | a practice sheet: the words of a text that are contracted, each once, print and cells side by side in columns, the commonest first (no spec) | sheet |
| 6 | C? | is "in-law" really right like that, spelled out? | lower sign rule |
| 7 | wrap | README | — |

### S4 — A rule book one can look things up in (support)
**Turn-1 intent:** the savings club has new rules, rules/motshelo.txt, and Mma Onalenna wants Kabelo to find "Fines" as fast as everybody else (notes/motshelo.txt). He needs a table of contents in front when he embosses: `emboss --contents`, laid out as the first part of docs/CONTENTS.md says. The numbers must be those the pages really carry, the contents pages counted.
**Fixtures:** `docs/CONTENTS.md`, `rules/motshelo.txt`, `notes/motshelo.txt`.
**Hidden checks:** contents of a short book and of one whose contents take several pages; (rule, turn 3) references in the text to page numbers, in three books, one of them contracted on 32 cells, where a longer number moves the text.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | contents, counting itself |
| 2 | B? | everything in the contents is two pages too low | contents pages counted |
| 3 | add | the rules say "see Fines" all over: `[[see Fines]]` becomes the page it is on, as the second part of the doc says | numbers that move text |
| 4 | support | Mma Onalenna has the printed version: both page numbers, print page on the left of the number line, wherever the print file says `[p. 12]` (no spec) | second numbering |
| 5 | add | a running title on the first line of every page except the first, so that a page that fell on the floor finds its book again (no spec) | running head |
| 6 | Q | can the references ever go round in circles and not settle (explain only) | fixed point |
| 7 | wrap | a note to Mma Onalenna | — |

### S5 — Homework (add)
**Hard part:** a formula must be the same formula after two translations, though braille writes it in one line without any of the shapes print has. Kabelo sees
it fail as: √(a²+b²) whose root ends after a; 2b read back as 22, because b is also the digit 2; `;;;` still open after the full stop; a fraction
inside a fraction without its brackets, which is another number. The check translates 27 formulas and compares the cells with truth, reads them back and
compares with the tidy print form of docs/MATHS.md, and does both with an exam in which formulas stand in sentences and cross line ends.
**Turn-1 intent:** Lesedi has maths, and she wants her father to check it, as he did when it was only sums. Kabelo wants formulas between `$` signs in both directions: `braille` and `emboss` write them in the cells of docs/MATHS.md, `read` brings them back to print. What comes back must be the same formula, whatever she typed; maths/homework.txt is tonight's. A formula that is nearly right is worse than none.
**Fixtures:** `docs/MATHS.md`, `maths/homework.txt`.
**Hidden checks:** HARD H13: 27 formulas to cells and back (nested fractions, roots, raised and lowered groups, letters after numbers, comparisons); homework; an exam with formulas in sentences and over line ends, both ways; letters in formulas are never contracted.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | maths both ways |
| 2 | B? | 2b comes back as 22 | letter after number |
| 3 | add | a formula with a mistake in it: say which one, in which line of the file, and at which sign it stops making sense, instead of giving up on the page (no spec) | places of mistakes |
| 4 | add | sums as she writes them in her book, one under the other with the digits in columns, for adding and subtracting (no spec) | layout of sums |
| 5 | T | a few thousand random formulas go there and back | property test |
| 6 | Q | why are there two kinds of marks in front, two signs and three (explain only) | marks |
| 7 | wrap | README for a fourteen-year-old | — |

### S6 — Riaan's twelve signs (refactor)
**Turn-1 intent:** Riaan in Upington wants to use dotwise for Afrikaans and has sent a table with his own short signs, tables/af.tbl (notes/riaan.txt). Kabelo does not want another language in the code. First step: what a language contracts, and how, comes from a table as docs/LANGUAGES.md describes, English included, and `--table FILE` adds one for a run. English and Setswana come out exactly as before.
**Fixtures:** `docs/LANGUAGES.md`, `tables/af.tbl`, `notes/riaan.txt`.
**Hidden checks:** an Afrikaans passage inside English with Riaan's table, contracted and not; a file in a language the program has never seen together with his; English is the same as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | tables, two at once |
| 2 | B? | Riaan's signs show up in the English sentence after his | scope of a table |
| 3 | add | a table with a slip in it is refused with the line and what is wrong, not used halfway (no spec) | reading tables |
| 4 | add | `dotwise table check FILE`: two lines that can never both be used, the same cells for two things in the same place, a sign that hides another (no spec) | ambiguity |
| 5 | support | Riaan's children's song book, 40 songs: one command for a folder, each song on its own page (no spec) | batch |
| 6 | refactor | reading back uses the same tables the other way round, at least for `letter` lines, instead of its own list (no spec) | one source |
| 7 | wrap | a letter to Riaan: how to write a table | — |

### S7 — Forty seconds a page (optimise)
**Hard part:** what must be embossed again depends on paper, not on the file: one sentence moves lines until a page break catches up, a longer chapter title changes the contents,
the contents change page numbers, and a page number changes a paragraph sixty pages away. Kabelo feels it fail as: all 67 pages again after one
word; a page that has a new "page 10" in it and is not on the list; a book that is not the one a fresh run would give. The check embosses a book of 343 blocks,
then four edited versions of it with the same `--work`, compares the named pages with truth and the file with a fresh one by checksum, and allows at most 19 blocks
laid out again for the small edits and 149 for the changed title (the reference needs 1, 1, 0 and 47).
**Turn-1 intent:** one sentence about funerals changed in the rule book, and Kabelo embossed all 31 pages again while the baby next door had just gone to sleep (notes/forty-seconds.txt). With `emboss --work DIR` dotwise should remember the last time and tell him which pages really differ, so that he embosses only those, as docs/AGAIN.md describes. Contents and the `[[see ...]]` page numbers count too. Only what changed should be laid out again; `--stats` says how many blocks that was, and the file must be the one a fresh run gives.
**Fixtures:** `docs/AGAIN.md`, `notes/forty-seconds.txt`.
**Hidden checks:** HARD H2: one word, a longer paragraph, nine paragraphs out, a longer title: pages named exactly, the file equal to a fresh one, blocks within bounds; nothing changed; the first time.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | what changed on paper |
| 2 | B? | he changed the size of the page and got the old lines | what the memory depends on |
| 3 | add | `--only` writes a file with just the pages to emboss, in order, ready to send (no spec) | partial output |
| 4 | M | when one page grows by two lines he would rather have a page 12a than emboss everything after it: an option for insert pages (no spec) | insert pages |
| 5 | L | the second run still reads and writes everything it remembers, for a book of 900 pages that is most of the time (no spec) | memory cost |
| 6 | T | random edits, each compared with a fresh run | property test |
| 7 | wrap | README | — |

### S8 — From Neo's phone (reliability)
**Turn-1 intent:** the minutes of the last meeting came from Neo's phone, letters/minutes-phone.txt, and the Romeo stopped on page 1 and then printed half a page of nothing (notes/phone.txt), though on the display the text looked fine. Kabelo wrote down in docs/STRANGERS.md what telephones do to a text and what he wants done about it. Such a file should emboss: no line too long, no character that is not a cell, and a report of what had no sign.
**Fixtures:** `docs/STRANGERS.md`, `letters/minutes-phone.txt`, `notes/phone.txt`.
**Hidden checks:** a script looks at the file as the embosser would (line length, 25 lines, page numbers, only cells); the pages of two phone texts and their reports equal truth: invisible characters, odd blanks and hyphens, bullets, letters with unknown marks, emoji, words longer than a line.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | stray characters, long words, reports |
| 2 | B? | the reported column is off after an invisible character | places in the file |
| 3 | add | `dotwise lint FILE.brf` for files that others send him: what would trouble the embosser, and where, before he wakes the baby (no spec) | checking any file |
| 4 | M | some emoji carry the message: a small list of his own, such as thumbs up as (yes), used instead of two full cells (no spec) | own replacements |
| 5 | add | links are useless on paper: an option that puts them as numbered notes at the end of the text (no spec) | notes |
| 6 | wrap | a kind word to Neo about her phone | — |

### S9 — The old code goes (remove)
**Hard part:** the old code is in the reader, the page layout, the dash, the brackets and the number at the top, and three shelves of books exist in nothing else. Kabelo feels it fail as:
"6the" in a book that was moved; a paragraph cut in two where an old page ended, because the number on top was taken for text; Onalenna without her capital; a damaged sign that
silently became a letter; a letter from 2019 that was never in the old code and is ruined; or `--code old` still working through a side door. The check moves a shelf with five files, two damaged
signs among them, compares the report and the new files with truth, asks for the old code and expects a refusal, and reads a new file as before.
**Turn-1 intent:** Lesedi took "Kgalagadi nights" from his shelf and brought it back: "Papa, this is broken." Three people can still read the code of his old school, and every change to the pages has to think of it (notes/old-code.txt). Kabelo wants it gone from dotwise: `read --code old` is refused and points to `dotwise library`, which moves old books over once and is what he asks for next. Reading and embossing the braille of today must not notice.
**Fixtures:** `docs/LIBRARY.md`, `notes/old-code.txt`.
**Hidden checks:** HARD H17: the old code is refused with a pointer, new files read as before; (rule, turn 2) a shelf of five files: the report line by line, the books as print and as new pages, capitals and names back, joined words apart, damaged signs reported, files that were new already untouched.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal |
| 2 | add | `dotwise library OLD --out NEW --report FILE` as docs/LIBRARY.md describes: his whole shelf, once, with an account of it | conversion with a report |
| 3 | B? | the song book lost a line at the top of every page | page number on top |
| 4 | support | the damaged signs: show each with its line of context, let him type what it was, and remember the answer in a file beside the books, so that a second run uses it (no spec) | repairs kept |
| 5 | refactor | what is left of the old code lives in one place that only `library` uses, and a test says so | no side door |
| 6 | wrap | a label for the shelf | — |

### S10 — Pictures for fingers (add)
**Turn-1 intent:** Lesedi has geometry, the class draws on the board, and what she gets to bring home for her father is "imagine a circle" (notes/plots.txt). Kabelo has an embosser and wants `dotwise draw FILE --out F.brf`: lines, boxes, circles and labels from a small text file become dots he can follow with a finger, as docs/DRAW.md describes. drawings/triangle.txt is her first one.
**Fixtures:** `docs/DRAW.md`, `drawings/triangle.txt`, `notes/plots.txt`.
**Hidden checks:** a script turns the cells back into dots: every line is there without holes, no dot is more than one away from its line, labels can be read with a free cell on both sides, what leaves the picture is cut off; three drawings.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | lines, circles, labels |
| 2 | B? | his finger falls into a hole on the steep side | no gaps |
| 3 | add | curves from her lessons: `plot y = x^2 - 3` with axes and a range, the formula written as in maths (no spec) | function graphs |
| 4 | add | areas that feel different: three fillings for boxes and circles, with a free ring between a filling and its outline (no spec) | textures |
| 5 | add | a picture larger than the paper goes over several pages with marks on the edges that show how they fit (no spec) | tiling |
| 6 | M | drawings inside a text: `!draw triangle.txt` in a print file, on the same page as the sentence about it if it fits (no spec) | together with pages |
| 7 | wrap | README, with the triangle | — |

## Concerns

- **Braille facts:** letters, capitals, numbers, punctuation, the listed contractions and the maths signs are those of Unified English Braille, as far as his docs use them. His docs are
  not the whole code and say so; the dot 4 in front of ê, ô and š, the rule order for signs inside words and the school's old code are his own. Truth rests on the docs.
- **Afrikaans and Kalanga tables** are private tables of invented people and say so; they claim nothing about official codes.
- **Removed-feature specs:** the s2 specs of the old code also pass on a refusal that points to `dotwise library`.
- **Drawings** are judged with a tolerance of one dot, so any sound way of drawing a line passes.
- **Counts:** `blocks` is the product's own number; the pages named and the checksum of the file keep it honest.
