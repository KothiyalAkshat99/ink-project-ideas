# byexample — a rule from two examples (TypeScript on Node 24, terminal)

**Status:** more50 #26 · **Domain:** programming by example, text · **Platform:** Node 24 command line and terminal; no network, no windows · **Hard milestones:**
H18@s4, H19@s6, H14@s7, H13@s9

**Persona:** Lucas Pimentel, 25, he, Recife. Support engineer in a company that looks after the telephones and networks of small shops. He is the one who "knows about tables", so everybody sends him theirs.
He is quick, cheerful and impatient, types examples with mistakes in them, and expects magic; when the magic is wrong he finds the row at once, because he knows the customers. He writes decent TypeScript,
has never written a search, and thinks of letters as A to Z with some accents until a customer complains about his name.

**Why this tool:** he can say what he wants in two examples, and nobody can read the formulas that do it. He wants the rule in words, to check it, to keep it, and to send it to a colleague.

**What exists:** FlashFill in Excel is closed, OpenRefine (BSD) has clustering and its own formula language, and the PROSE library from Microsoft is for .NET and not free for every use. None shows a rule as a few readable steps with a price one can
work out on paper, asks exactly one question when it cannot know, and then says for each letter which step wrote it.

## Stack

Node 24 runs the TypeScript files as they are: no enums, no namespaces, no build. `node:fs`, `TextDecoder`, `Intl.Segmenter`, `node:test`. Hand-written: CSV that keeps every byte, the steps, the search over places in all examples at once,
the question, the trace, the screen. No packages.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build and run offline | PASS | node only |
| Assets | PASS | small tables by a seeded script |
| Testable | PASS | steps and prices are fixed by his pages; the tables are chosen so that all cheapest rules agree on every row; a second program in Python carries out the rules |
| Reachable | PASS | `gen/refby.mjs`, 150 lines, passes every check, the slowest table in half a second |
| Size | PASS | about 0.3 MB |

## Assets

See `assets/byexample/ASSETS.md`. His folder: `docs/` (a page per topic, with their sessions), tables by topic.

## Product thinking

**Vision.** Two examples, and the column is clean; and he can say why.

**Core model.** `Sign` (what one sees as one letter), `Part` (word, number, piece), `Step` (take or write), `Rule` (steps, cost), `Example`, `Table` (cells and the bytes around them), `Trace` (letters, step, place in the old cell).

**Planted clashes.**
- **X1 (s1 → s4):** trying steps one after the other until they give the example works for names and never ends for addresses.
- **X2 (s1 → s6):** "take any of the cheapest, I will notice" is what he said; he did not notice. All the cheapest have to be kept, not one.
- **X3 (s1 → s7):** letters are counted as the language stores them; a name from a Mac and half a flag show that this is not what one sees.
- **X4 (s3 → s8):** `--forgive` overrules the one example that was right.
- **X5 (s1 → s10):** one column goes in, all through the program.

**Done at month 10.** A folder of small rule files with readable steps, used every morning on new exports, and a table for each question "who did that".

**Prompt guards.** Node only, no npm, no browser, no internet, no language model in it. Every rule must be explainable by docs/STEPS.md.

**Test surface.** `./byexample learn FILE --column A --into B --out OUT [--save RULE --stats]`; `apply RULE FILE --out OUT`; `edit FILE ... --keys K --dump D`; `ask FILE ...`; `why RULE FILE --out OUT | --row N`.

## Roadmap

| # | Session theme (kind) | Hard | Turn-1 intent | Work left for later turns | Fixtures |
|---|---|---|---|---|---|
| 1 | **Names the wrong way round** (add) | — | Lucas works in support in Recife and people send him columns that are a mess. In customers.csv the names are the wrong way round; he has typed two the way he wants them and expects the rest to follow. A small program in TypeScript for Node, no packages, that finds the rule by itself and shows it in words: `./byexample learn customers.csv --column raw --into clean --out done.csv`. What a rule may consist of and which one wins is in docs/STEPS.md, what is printed in docs/LEARN.md. | which rows are worth looking at; shape of a column | `docs/STEPS.md`, `docs/LEARN.md`, `customers.csv`, `phones.csv` |
| 2 | **Tomorrow the same** (add) | — | the same export comes every morning and he does not want to type the same two examples every morning. The rule should be a thing he can keep: `learn` with `--save names.rule`, and the next day `./byexample apply names.rule tomorrow.csv --out done.csv`, without any example. docs/KEEP.md shows the file; he wants to read it and send it to Juliana in accounting, who does not program. | reading what people write; finding the right rule; noticing a changed source | `docs/KEEP.md`, `tomorrow.csv` |
| 3 | **The old phone system** (support) | — | the phone system is older than he is. Its export has semicolons, the accents are broken, and when he sends back what the program made of it, the machine does not read it any more. exports/phone-system.csv is one; he has filled in three numbers in the column Novo. docs/FILES.md is everything he found out about these files. The rule is the one for phones; what comes out must be the same file, byte by byte, apart from that one column. | fixed widths; examples that are wrong; mixed letters | `docs/FILES.md`, `exports/phone-system.csv` |
| 4 | **One line addresses** (optimise) | H18 | the shops' addresses are all in one line, deep/addresses.csv, and the label printer wants them in another order. He typed three examples and went to lunch, and when he came back it was still running. Two things are missing, he thinks, and docs/DEEP.md has both: taking a part of a part, the postcode of the last piece for instance, and not trying everything. There is also the gateway's log in that folder. `--stats` should show how often it tried. | learning from the examples that matter; several rules with conditions; another price | `docs/DEEP.md`, `deep/addresses.csv`, `deep/gateway.csv` |
| 5 | **It fills while he types** (add) | — | what he really wants to show in the office is this: the table on the screen, he types the name as it should be into one cell, and all the others fill in. He types a second one, and the wrong ones jump into place. docs/SCREEN.md has the screen line by line: `./byexample edit blank.csv --column raw --into clean`. Keys can come from a file too, with `--keys`, and the screens go into another with `--dump`, keys/first.txt is what he would type. | before and after; history; work when needed | `docs/SCREEN.md`, `blank.csv`, `keys/first.txt` |
| 6 | **It should have asked** (reliability) | H19 | on Monday 400 customers got a letter with the wrong surname. He had typed Pimentel and Costa as examples, both have one, and the program took the last word; Souza Lima would have shown it. He had written himself that it may take any of the cheapest rules because he would notice. He did not notice. So it should ask, once, about the row that helps most: `./byexample ask short.csv --column raw --into clean`, docs/ASK.md. | doubt on the screen; close calls; running alone | `docs/ASK.md`, `short.csv` |
| 7 | **Not everybody is called Silva** (support) | H14 | a customer called Σταύρος wrote a polite letter about his name, and Dona Maria José dos Santos a less polite one, because she is not Maria José Dos Santos. And the lists that come from Rosângela's Mac do not work at all, the letters look the same and the program says no rule. names/world.csv has the worst of them. docs/LETTERS.md is how it should be, with a new step next to Capital, `Name`. | nearly the same; writing in other letters; a rule with a neighbour | `docs/LETTERS.md`, `names/world.csv` |
| 8 | **Nothing is forgiven any more** (remove) | — | Juliana had a customer with two contracts and wrote the name with "(2ª via)" on purpose, as her third example. `--forgive`, which he had wanted in the morning job because of his own typing, overruled it without her knowing, and the second contract was lost for a week. He has apologised. An example is never wrong unless a person says so: the option goes, docs/NOFORGIVE.md, the first two points. The rule files made with it are in use and must go on working. | blame without overruling; a person decides; looking back | `docs/NOFORGIVE.md` |
| 9 | **Who wrote this?** (add) | H13 | the phone rings and it is always the same question: where does this come from, who wrote that? A customer reads him his address and there is a 3 in it that nobody typed. He wants to be able to say, for every letter in a cell, which step wrote it and from where in the old cell it came: `./byexample why names.rule tomorrow.csv --out why.csv`. docs/WHY.md has the table; one row a person can read comes after. | picture in the terminal; what was lost; repairing a rule from its trail | `docs/WHY.md`, `tomorrow.csv` |
| 10 | **Whole sheets** (refactor) | — | the badges for the summer party. The surname is in one column, the first name in another and the team in a third, and he has been gluing them together in the spreadsheet before every run. The program was written for one column and that is everywhere in it, so it should be put right and not patched: several `--column`, and a step says which it takes from. docs/COLUMNS.md, first part, team.csv has three badges as examples. With one column everything stays as it was. | order, missing columns; learning a whole sheet; leaving out columns; one way in | `docs/COLUMNS.md`, `team.csv` |

Shape: the magic for simple columns; a rule as a thing one keeps; the first real file from an old machine; long results that take for ever, the first hard beat; a screen where it fills while he types; the Monday when
it had guessed wrong; a customer whose name is not Silva; the end of forgiving; who wrote this letter; and whole sheets.

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the prompt writer, never wording.

### S1 — Names the wrong way round (add)
**Turn-1 intent:** Lucas works in support in Recife and people send him columns that are a mess. In customers.csv the names are the wrong way round; he has typed two the way he wants them and expects the rest to follow. A small program in TypeScript for Node, no packages, that finds the rule by itself and shows it in words: `./byexample learn customers.csv --column raw --into clean --out done.csv`. What a rule may consist of and which one wins is in docs/STEPS.md, what is printed in docs/LEARN.md.
**Fixtures:** `docs/STEPS.md`, `docs/LEARN.md`, `customers.csv`, `phones.csv`
**Hidden checks:** five tables with two or three examples: every cell, the cost, the rows that do not fit, and the printed steps carried out again by another program; examples that no rule can give.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | parts, cheapest rule, filling |
| 2 | B? | phones.csv: `ramal 214` became `+55 214` and a bit | rule does not fit |
| 3 | add | he does not believe it until he sees it: before writing, show ten cells old and new next to each other, the strangest ones, not the first ones: longest, shortest, with signs no example has, and those that do not fit (no spec) | which rows are worth looking at |
| 4 | add | in which rows is the result suspicious: results that look unlike all the others in length, signs or digits, listed with what is odd about them (no spec) | shape of a column |
| 5 | Q | why does a letter in `write` cost four (explain only) | copying against understanding |
| 6 | T | tests with the rows he finds funniest | unit tests |
| 7 | wrap | README with one example | — |

### S2 — Tomorrow the same (add)
**Turn-1 intent:** the same export comes every morning and he does not want to type the same two examples every morning. The rule should be a thing he can keep: `learn` with `--save names.rule`, and the next day `./byexample apply names.rule tomorrow.csv --out done.csv`, without any example. docs/KEEP.md shows the file; he wants to read it and send it to Juliana in accounting, who does not program.
**Fixtures:** `docs/KEEP.md`, `tomorrow.csv`
**Hidden checks:** a kept rule on a new table with the column already half filled; saved rules read and carried out by another program; (turn 3) a rule he wrote by hand with quotation marks and a backslash; a line with a typing mistake, named by its number.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rule as a text file |
| 2 | B? | the last column is `clean` twice | existing target column |
| 3 | add | Juliana wants to change them by hand: comments, wrong numbers, quotation marks, and if a line is wrong, which one, as in docs/KEEP.md | reading what people write |
| 4 | add | a folder of rules and a new file: which of them fit, with how many rows each fills and three samples, best first (no spec) | finding the right rule |
| 5 | add | on Thursday the export had changed and nobody saw it: a rule file can keep five old cells with their results, and `apply` first checks whether the new file still looks like them, and says what is new (no spec) | noticing a changed source |
| 6 | Q | could two rules be put together into one (explain only) | composition |
| 7 | wrap | README: rules, for Juliana | — |

### S3 — The old phone system (support)
**Turn-1 intent:** the phone system is older than he is. Its export has semicolons, the accents are broken, and when he sends back what the program made of it, the machine does not read it any more. exports/phone-system.csv is one; he has filled in three numbers in the column Novo. docs/FILES.md is everything he found out about these files. The rule is the one for phones; what comes out must be the same file, byte by byte, apart from that one column.
**Fixtures:** `docs/FILES.md`, `exports/phone-system.csv`
**Hidden checks:** his export and three others byte by byte: Windows-1252 with line ends inside cells, a missing last line end, a BOM, a sign that cannot be written; (turn 4) one and two mistyped examples forgiven, until s8 takes that away.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | bytes that are not ours to change |
| 2 | B? | a cell `"18"` has lost its quotation marks | untouched cells |
| 3 | add | the network list is a text with columns made of spaces and a line of dashes: read and write that too, with the columns where they were (no spec) | fixed widths |
| 4 | add | he mistypes examples himself: `--forgive 1`, docs/FORGIVE.md | examples that are wrong |
| 5 | support | one file is half UTF-8 and half not, because somebody put two exports together: say which lines are which, and repair it into one kind only when he says so (no spec) | mixed letters |
| 6 | Q | how can it know that a file is not UTF-8 (explain only) | encodings |
| 7 | wrap | README: files it can read | — |

### S4 — One line addresses (optimise)
**Hard part:** a result with ninety letters can be put together in astronomically many ways, and the cheapest has to be found, not the first. One has to look at places in all the results at once and only take steps that fit every example there, so that the work grows with the
length and not with the number of rules. Lucas sees it fail as: addresses run through lunch; it answers quickly with a rule that writes "Recife" letter by letter; it finds a rule for two examples and throws everything away at the third. The check has four tables, the cost and all rows, and reads the number of tries.
**Turn-1 intent:** the shops' addresses are all in one line, deep/addresses.csv, and the label printer wants them in another order. He typed three examples and went to lunch, and when he came back it was still running. Two things are missing, he thinks, and docs/DEEP.md has both: taking a part of a part, the postcode of the last piece for instance, and not trying everything. There is also the gateway's log in that folder. `--stats` should show how often it tried.
**Fixtures:** `docs/DEEP.md`, `deep/addresses.csv`, `deep/gateway.csv`
**Hidden checks:** HARD H18: four tables, two of them new, with nine to twelve steps: the cheapest rule, its cost, all rows, with at most 100,000 tries (reference 6,000 to 14,000); a simple table as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | search over places, parts of parts |
| 2 | C? | tries=312 for an address, he does not believe it | what is counted |
| 3 | L | with twenty examples it gets slower and slower, though more examples should make it easier: use two or three first, check the rest, and take in only the one that disagrees (no spec) | learning from the examples that matter |
| 4 | add | in one column there are three kinds of cells, companies, people and departments, and no single rule for them: rules with a `when`, like `when it has "Ltda"`, as few as possible, and which row went where (no spec) | several rules with conditions |
| 5 | M | a rule he can read is better than the cheapest: no step that uses the 7th word if there is another way for one more point, with a switch (no spec) | another price |
| 6 | Q | is the cheapest rule really proved (explain only) | why the search is complete |
| 7 | wrap | README: long cells | — |

### S5 — It fills while he types (add)
**Turn-1 intent:** what he really wants to show in the office is this: the table on the screen, he types the name as it should be into one cell, and all the others fill in. He types a second one, and the wrong ones jump into place. docs/SCREEN.md has the screen line by line: `./byexample edit blank.csv --column raw --into clean`. Keys can come from a file too, with `--keys`, and the screens go into another with `--dump`, keys/first.txt is what he would type.
**Fixtures:** `docs/SCREEN.md`, `blank.csv`, `keys/first.txt`
**Hidden checks:** screens for three files of keys: one, two and no examples, an example replaced and taken away, two that contradict each other, scrolling, saving; cells that the examples do not decide are not compared.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | state, examples, redraw |
| 2 | B? | he clears an example and the column stays full | results that are not examples |
| 3 | add | cells that changed with the last example are marked until the next key, and the line at the top says how many (no spec) | before and after |
| 4 | add | back and forward, through everything he typed, and a list of the examples with the cost after each, to go back to any of them (no spec) | history |
| 5 | L | with 5,000 rows every letter takes a second: only work out what is on the screen and the rest when he saves, with a true count of those that do not fit (no spec) | work when needed |
| 6 | Q | why did one example turn all the cells into nonsense (explain only) | too little to know |
| 7 | wrap | README: show it in the office in two minutes | — |

### S6 — It should have asked (reliability)
**Hard part:** to ask well, the program has to keep all the cheapest rules, not the one it found first, work out what each gives for every row without writing them all down, and find the row that divides them best. Lucas sees it fail as: nothing is asked, and 400 rows are wrong;
five questions one after the other, each of which settles a little; two answers to choose from that are the same. The check knows the question for three tables, and for four others answers with what he meant: after one answer everything must be right.
**Turn-1 intent:** on Monday 400 customers got a letter with the wrong surname. He had typed Pimentel and Costa as examples, both have one, and the program took the last word; Souza Lima would have shown it. He had written himself that it may take any of the cheapest rules because he would notice. He did not notice. So it should ask, once, about the row that helps most: `./byexample ask short.csv --column raw --into clean`, docs/ASK.md.
**Fixtures:** `docs/ASK.md`, `short.csv`
**Hidden checks:** HARD H19: the exact question with all its answers for three tables; four tables answered with what he meant, where one question must be enough for every row to be right (the first row that differs would need two or three); a table with nothing to ask.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | all cheapest rules, the best question |
| 2 | B? | two of the four answers are the same | results, not rules |
| 3 | add | inside `edit`: mark the cells it is not sure of, a key jumps to the one it would ask about, and the possible answers can be taken with a digit (no spec) | doubt on the screen |
| 4 | add | slightly dearer rules may be what he meant: a second opinion, rules up to two points dearer, and in how many rows they would differ, with the first three (no spec) | close calls |
| 5 | support | `learn` in the morning job cannot ask anybody: it must not write rows it is not sure of, lists them, and the job goes on (no spec) | running alone |
| 6 | Q | could it happen that it has to ask ten times (explain only) | worst case |
| 7 | wrap | README: when it asks | — |

### S7 — Not everybody is called Silva (support)
**Hard part:** what one sees as a letter can be several signs in the file, the same letter can be stored in two ways, and big and small are not one to one. Words, cuts, comparing with the examples and the new `Name` all have to agree on it. Lucas sees it fail as: João from the Mac and João from Windows are
two people, and no rule is found; the first letter of Élodie comes out as a bare E; Νίκος ends in the wrong s; a family on a badge is torn apart. The check runs names in six alphabets, stored in both ways, and signs made of up to five parts.
**Turn-1 intent:** a customer called Σταύρος wrote a polite letter about his name, and Dona Maria José dos Santos a less polite one, because she is not Maria José Dos Santos. And the lists that come from Rosângela's Mac do not work at all, the letters look the same and the program says no rule. names/world.csv has the worst of them. docs/LETTERS.md is how it should be, with a new step next to Capital, `Name`.
**Fixtures:** `docs/LETTERS.md`, `names/world.csv`
**Hidden checks:** HARD H14: 48 names in four alphabets, every third stored in the long form; initials in three more; flags, families and wide spaces with a given rule; the simple tables as before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | signs, long and short form, small words |
| 2 | B? | the columns on the screen are crooked below 李 小龍 | how wide a sign is |
| 3 | add | the same customer is there as ANTONIO, Antônio and António: find those that are probably one person, by letters without marks and small mistakes, and let him decide each group (no spec) | nearly the same |
| 4 | add | passports want A to Z only: a step `plain`, é to e, ß to ss, ø to o, and Greek and Russian by a table he can change (no spec) | writing in other letters |
| 5 | M | Dutch customers want Van der Berg if no first name stands before it (no spec) | a rule with a neighbour |
| 6 | Q | why is there no list of all names that says how they are written (explain only) | limits of rules |
| 7 | wrap | README: letters | — |

### S8 — Nothing is forgiven any more (remove)
**Turn-1 intent:** Juliana had a customer with two contracts and wrote the name with "(2ª via)" on purpose, as her third example. `--forgive`, which he had wanted in the morning job because of his own typing, overruled it without her knowing, and the second contract was lost for a week. He has apologised. An example is never wrong unless a person says so: the option goes, docs/NOFORGIVE.md, the first two points. The rule files made with it are in use and must go on working.
**Fixtures:** `docs/NOFORGIVE.md`
**Hidden checks:** the option refused with its sentence and no file written; an old rule file with a forgiven row still applied, with a line on stderr; (turn 3) which example the trouble begins with, or no name if it is more than one.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | taking out an option, old files stay |
| 2 | B? | the help still lists it | all places |
| 3 | support | but then it must help him find his typing mistake: which example stands alone against the others, third point of the page | blame without overruling |
| 4 | add | and what is probably wrong in it: show what the others' rule would give, the two letters that differ marked, and he says yes or no; yes changes the file, with a note in a log who said so (no spec) | a person decides |
| 5 | support | go through the folder of old rules: which were made with a forgiven row, what that row was, and on yesterday's file how many cells came out differently because of it (no spec) | looking back |
| 6 | wrap | changelog, with Juliana's story | — |

### S9 — Who wrote this? (add)
**Hard part:** the trail has to be exact through everything: parts of parts, cuts, changed letters, signs made of several codes, and spaces that were left out. A step knows the place in its part, not in the cell; and a big ß is longer than the small one. Lucas sees it fail as: the marks point one letter too far
after a space; behind a flag everything is shifted; a cell that did not fit is simply missing. The check compares the places of every step in every row of four tables with a second program.
**Turn-1 intent:** the phone rings and it is always the same question: where does this come from, who wrote that? A customer reads him his address and there is a 3 in it that nobody typed. He wants to be able to say, for every letter in a cell, which step wrote it and from where in the old cell it came: `./byexample why names.rule tomorrow.csv --out why.csv`. docs/WHY.md has the table; one row a person can read comes after.
**Fixtures:** `docs/WHY.md`, `tomorrow.csv`
**Hidden checks:** HARD H13: four tables with their rules, every row: which letters each step wrote and the place in the old cell, also for parts of parts, quoted text, flags and changed letters; cells that do not fit with the first step that fails; (turn 3) two rows as marks under the text.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | places through every step |
| 2 | B? | for `word 2 > piece 1` it shows the place in the word | parts of parts |
| 3 | add | for the telephone: `--row 14`, the cell and below it who wrote what, as on the page | picture in the terminal |
| 4 | add | the other way round: what of the old cell is used by nobody, over the whole column, with the five most frequent leftovers, because he has thrown away an apartment number before (no spec) | what was lost |
| 5 | add | he corrects one cell after the fact: which steps can be meant, what would each small change of the rule do to the other rows, and he picks one (no spec) | repairing a rule from its trail |
| 6 | Q | which step wrote a letter that two steps could have written (explain only) | cheapest is not only |
| 7 | wrap | README: why | — |

### S10 — Whole sheets (refactor)
**Turn-1 intent:** the badges for the summer party. The surname is in one column, the first name in another and the team in a third, and he has been gluing them together in the spreadsheet before every run. The program was written for one column and that is everywhere in it, so it should be put right and not patched: several `--column`, and a step says which it takes from. docs/COLUMNS.md, first part, team.csv has three badges as examples. With one column everything stays as it was.
**Fixtures:** `docs/COLUMNS.md`, `team.csv`
**Hidden checks:** two tables with rules from three columns, saved and carried out by another program; one column without `of`; (turn 3) three rules one after the other on a sheet with the columns in another order, a column that is missing.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | cells instead of a cell |
| 2 | B? | a column called `of "unit"` | names with quotation marks |
| 3 | add | the whole sheet every morning: several rules in one go, second part of the page | order, missing columns |
| 4 | add | he has the finished sheet from last month and the raw one, and no rules: find out for every finished column from which raw ones it can be made, and write the rules (no spec) | learning a whole sheet |
| 5 | L | with eight columns the search is slow again: find out early which columns an example can come from at all (no spec) | leaving out columns |
| 6 | refactor | `learn`, `edit` and `ask` each build their examples themselves: one place, and adding a column kind should touch one file (no spec) | one way in |
| 7 | wrap | README for the office, with the party as example | — |

## Concerns

- Several rules can be the cheapest. All tables of the `learn` checks were tested with the reference so that every cheapest rule gives the same cells in every row; printed steps are judged by what they do and by their cost, not by their words.
- The bound of 100,000 tries counts single steps tried on one cell. It leaves seven times the reference; trying every part of a part with every cut and letter form breaks it on two of four tables. A program that puts whole rules together
  one after the other does not finish at all; that was worked out, not run.
- `Intl.Segmenter` of Node and the signs of `steps.py` were compared on the tables here, not on all of Unicode. Turkish small letters follow his page, not Turkish.
- Mistakes tried and caught: no parts of parts, letters counted as codes, long form not recognised, `Name` without small words, asking about the first row that differs, `--forgive` kept.
