# sozdik — takes Kyrgyz words apart and puts them together again: endings and vowel harmony from a rule file, spelling, "what did they mean?", three scripts, a full word list for a phone keyboard, and a word-chain opponent for a niece (Rust, std only, command line)

**Status:** more50 card #31 (written 2026-12-16) · **Domain:** language technology for a small language · **Depth:** 5/5 ·
**Platform:** Rust (std only), one command-line program over UTF-8 text files · **Hard milestones:** H8@s3, H18@s5, H14@s7, H2@s9

**Persona:** Aizada Toktomusheva, 30, she, Bishkek. Aizada is a computational linguist: five years of annotating other
people's corpora at a language technology company (invented), and a thesis on why tools made for English fail on languages
that build words like trains. By day she writes Python that calls other people's models. Evenings belong to her own language.
She thinks in grammar rules: she will tell you that a suffix "takes its colour" from the last vowel, and she gives the rule
before the example. She taught herself Rust last winter because she wanted one small program she can hand to a school on a
USB stick. What she is weak at follows from what she is good at: she believes that if the rules are right the program is
right. Files that are not as clean as a grammar book, the cost of writing every form down, and what happens to yesterday's
results when one rule changes are things she meets only when somebody complains.

**Why this, why now:** her aunt Nuraiym teaches in At-Bashy and asks for wall tables; a weekly paper in Naryn asks for a
spelling check; a friend makes a phone keyboard and needs every form of every word; her niece Begimai, eight and a half,
wants somebody to beat at word chain. Each of them has asked for "a small thing", and it is the same thing each time: a
program that knows how a Kyrgyz word is put together.

**What exists:** there are open spell-checking dictionaries and finite-state toolkits for Turkic languages (Hunspell files,
Apertium, HFST), large and general, and made for people who compile grammars for a living. This is one small program whose
rule file an aunt can read, which answers in roots and endings, speaks three scripts and plays.

**Place, concretely:** (1) The language itself: four-way vowel harmony gives an ending up to twelve shapes, and half the
country types on Russian keyboards without ө, ү and ң. (2) Three scripts in three generations: Arabic letters (still used by
Kyrgyz people in Xinjiang), the Latin schoolbooks of the 1930s, Cyrillic. (3) Schools and village newspapers with old
printers, and libraries that scan wall newspapers. (4) The long marshrutka rides to Balykchy on which word chain is played.
All people, the weekly and the library are invented; the grammar is the ordinary grammar of Kyrgyz nouns, as her own docs state it.

## Stack

**Language / toolchain:** Rust 1.100 with cargo, std only, one package, program `sozdik`, tests with `cargo test`.
No crates, no internet, no build script.

**Kept hand-written (the measurable core):** joining endings by harmony and by the letter before; the rule-file reader with
places for mistakes; taking a word apart without listing all words; the suggestion search; the three scripts; the cache
behind the full list.

**Size:** two dictionaries (390 and 2,614 roots); 84 forms per noun, so 219,576 forms for the bigger one.

## Feasibility

| Criterion | Result | Note |
|---|---|---|
| Build offline | PASS | cargo with no dependencies |
| Run offline | PASS | text files in, text out |
| Assets obtainable | PASS | root lists, rules and texts are own work; Kyrgyz noun endings and the letter tables were compared with public descriptions |
| Testable objectively | PASS | every rule, order and output line is fixed in her docs; a reference model in `gen/sozref.py` produced the truth |
| Size | PASS | under 1 MB committed |
| Plain machine | PASS | no packages, nothing to install |

## Assets

**Where she keeps it:** one folder: `docs/` (how she wants things), `roots/`, `rules/`, `texts/`, `words/`, `pages/`,
`notes/` (what people told her).

| File | What it is | First session |
|---|---|---|
| `docs/ENDINGS.md`, `roots/nouns.txt` | the endings of nouns in two parts, the answer format; 390 roots with meanings | s1 |
| `docs/TEXTS.md`, `texts/kaada.txt`, `words/naryn-weekly.txt` | checking a text; a class text with slips; the weekly's own word list | s2 |
| `docs/RULES.md`, `rules/nouns.rules` | the rule-file language; the noun endings written in it | s3 |
| `docs/TABLES.md`, `notes/nuraiym.txt` | the wall tables; her aunt's message | s4 |
| `docs/SUGGEST.md`, `notes/chat-words.txt`, `roots/office.txt` | suggestions and what they may cost; words as typed in a school chat; the dictionary office's list | s5 |
| `docs/WORDS.md`, `notes/loose-end.txt`, `texts/front-page.txt` | converting old word lists; why the loose reading goes; the front page that did it | s6 |
| `docs/SCRIPTS.md`, `texts/mugalim-1932.txt` | the three scripts; a few lines in schoolbook Latin | s7 |
| `docs/PAGES.md`, `pages/kochkor-07.txt`, `notes/nurbek.txt` | what a scanned page holds; one such page | s8 |
| `docs/BUILD.md`, `notes/keyboard.txt` | the full list for the keyboard | s9 |
| `docs/CHAIN.md`, `games/bus.txt`, `notes/begimai.txt` | the word chain | s10 |

Check-time only (`check_inputs/`, never staged): longer texts and word lists, three rule files nobody has seen and two with
mistakes, a page in Arabic letters, a second scanned page, changed rules and roots for s9, games for s10, and two small
tools: `tools/bigroots.py` writes a dictionary of 60,000 made-up roots, `tools/chain_judge.py` replays a game by the rules.

## Product thinking

**Vision.** One small program that knows how a word is built, so that a teacher, an editor, a keyboard and a child can each ask
it their own question.

**Core domain model.** `Root` (with mark), `Form` letters (A, Y, L ...), `Slot`, `Ending`, `Reading` (root and tags), `RuleFile`,
`Script`, `Word` in a text with its place, `Cache` of made forms.

**Hard technical cores.** Reading a rule file and saying exactly where it is wrong; searching near words among millions of forms
without writing them down; one word in three scripts where the letters do not map one to one; knowing which forms one
changed line touches.

**Planted clashes.**
- **X1 (s1 → s3):** s1 puts the twelve shapes of an ending into the program; s3 takes the rules out into a file, with forms,
  slots and order that can be anything, verbs included.
- **X2 (s2 → s6):** the loose reading is asked for in s2 and goes in s6; word lists that used it must still mean something.
- **X3 (s1/s2 → s7, s8):** "a word is a run of Cyrillic letters" is right for five sessions; then words come in three scripts,
  and a page mixes look-alike letters, loose accents and soft hyphens into good words.
- **X4 (s5 → s9):** a dictionary prepared once at start is fine for questions; the keyboard's list wants to know what depends on what.

**Done at month 10.** Takes words apart and makes them in three scripts, checks clean and scanned texts, suggests, prints wall
tables, keeps the keyboard's list fresh for the price of what changed, and loses to nobody out of pity.

**Test surface.** `sozdik analyse WORD...`, `make ROOT +TAG...`, `check FILE [--words LIST]`, `table ROOT`, `suggest WORD... [--stats]`,
`words OLD --out NEW`, `write WORD... --to SCRIPT`, `build --roots R --rules F --out LIST --cache DIR [--stats] [--changes]`,
`rhyme ROOT`, `chain --seed N [--keys FILE]`; `--roots FILE` and `--rules FILE` everywhere from s3.

## Roadmap

<!-- roadmap -->
| # | Session theme (kind) | Hard | Hidden checks / traps | Fixtures | Deps |
|---|---|---|---|---|---|
| 1 | **Taking nouns apart** (add) | — | 43 words with number and case, wrong ones among them, read as in truth; her own examples; an unknown root; (rule, turn 3) 54 words with owner endings, softening and ю, two readings where there are two; банк never softens; (rule, turn 5) making жүрөктөрүбүздөн and боюна, and refusing a root that is not there. | `docs/ENDINGS.md`, `roots/nouns.txt`. | — |
| 2 | **Checking a text** (add) | — | the class text and a longer one give exactly the wrong words at their places (hyphenated pairs, capitals, columns in characters); (rule, turn 3) a text without ө ү ң passes with `--loose` and not without it; (rule, turn 5) names and loans from a word list take endings. From s6 on a refusal that points to `suggest` passes for `--loose`. | `docs/TEXTS.md`, `texts/kaada.txt`, `words/naryn-weekly.txt`. | — |
| 3 | **The rules leave the program** (add) | H8 | HARD H8: the s1 words with her rule file; 49 verb forms with a verb file that has other slots; a noun file with two more endings; two files with nine and eleven mistakes, places exact, exit 2; (rule, turn 3) nouns and verbs together. | `docs/RULES.md`, `rules/nouns.rules`. | — |
| 4 | **Tables for the classroom** (support) | — | the whole tables of жүрөк, ат (two meanings), бой (ю at the seam) and банк (never softens); a root that is not in the dictionary is refused by name. | `docs/TABLES.md`, `notes/nuraiym.txt`. | — |
| 5 | **What did they mean?** (optimise) | H18 | HARD H18: five words against 60,000 roots within the counted bound and the memory bound; nine misspelt words give the same suggestions in the same order as truth; (rule, turn 3) keyboard letters cost nothing, so озгочо brings өзгөчө first. | `docs/SUGGEST.md`, `notes/chat-words.txt`, `roots/office.txt`. | — |
| 6 | **Loose reading goes** (remove) | — | `--loose` is refused and points to suggest; the front page with the weekly's list shows every wrong word; (rule, turn 3) an old list is converted, every `~` line accounted for on screen and in the new list, ambiguous ones with all their roots, hopeless ones kept as comments. | `docs/WORDS.md`, `notes/loose-end.txt`, `texts/front-page.txt`. | — |
| 7 | **Three scripts** (add) | H14 | HARD H14: 28 Arabic and 26 Latin words with endings, double readings included, and a line that mixes the three; (rule, turn 3) a page in Arabic letters; (rule, turn 5) nine words written in both other scripts, and back with both readings kept. | `docs/SCRIPTS.md`, `texts/mugalim-1932.txt`. | — |
| 8 | **Pages from the scanner** (reliability) | — | his page and another from the same scanner give exactly the truly wrong words at their places in the file (look-alike Latin letters, loose accents, stress marks, soft hyphens, words cut at the line end, CR LF, a mark at the start); a clean text gives the list it gave before. | `docs/PAGES.md`, `pages/kochkor-07.txt`, `notes/nurbek.txt`. | — |
| 9 | **One comma, one list** (optimise) | H2 | HARD H2: a small list equals truth; the office list and four lists built on top of an older one equal a clean build; made stays within the bounds after one ending, after tidying and after a change of roots; (rule, turn 3) what went and what came. | `docs/BUILD.md`, `notes/keyboard.txt`. | — |
| 10 | **Word chain with Begimai** (add) | — | whole games are replayed by a judge: every answer is in the dictionary, unused and begins with the right letter; her words are refused when they must be; the third no ends the game; a small dictionary where no word begins with ң and one side runs out; the same seed gives the same game; (rule, turn 4) rhymes. | `docs/CHAIN.md`, `games/bus.txt`, `notes/begimai.txt`. | — |
<!-- /roadmap -->

Shape: take apart (s1), read a text (s2), let the rules leave the program (s3); the aunt's walls (s4, support); typed words that
are nearly right (s5, optimise); a kindness that did harm goes (s6, remove); great-grandmother's letters (s7); a library's
scanner (s8, reliability); twenty rule changes an evening (s9, optimise); and a game on the bus (s10).

## Session plans

> Menu, not a script: kinds, order, turn count and which turns test are drawn per project. Intents are facts for the
> prompt writer, never wording.

### S1 — Taking nouns apart (add)
**Turn-1 intent:** Aizada is a computational linguist in Bishkek, and every tool she is handed for Kyrgyz treats a word like an English word. She wants one small Rust program (std only, no internet) called sozdik that knows how a Kyrgyz word is built, for her aunt's school, a village paper and herself. First step: `sozdik analyse WORD...` takes a noun with its plural and case endings apart, as the opening and part 1 of docs/ENDINGS.md describe, with the roots in roots/nouns.txt. тоолордо should come out as a mountain, many, in. The endings that say whose it is come after that.
**Fixtures:** `docs/ENDINGS.md`, `roots/nouns.txt`.
**Hidden checks:** 43 words with number and case, wrong ones among them, read as in truth; her own examples; an unknown root; (rule, turn 3) 54 words with owner endings, softening and ю, two readings where there are two; банк never softens; (rule, turn 5) making жүрөктөрүбүздөн and боюна, and refusing a root that is not there.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | harmony, letter before, reading order |
| 2 | B? | токойлордон gets no reading, she suspects й counts as a vowel somewhere | letter classes |
| 3 | add | now whose it is: part 2 of the doc, with п and к going soft, ю at the seam, and the cases that change after my, your, his | owner endings, two readings |
| 4 | Q | how does it decide that атын is ат + his + whom and not something else (explain only) | explanation |
| 5 | add | the other direction: `sozdik make ROOT +TAG ...` prints the word, because she wants to hear it | generation |
| 6 | add | a word list as a file instead of the command line, one word per line, with the number of words that have no reading, one reading, several (no spec) | batch |
| 7 | T | every example word in her doc as a test | examples |
| 8 | wrap | README with three examples | — |

### S2 — Checking a text (add)
**Turn-1 intent:** her aunt sent a page the class typed, texts/kaada.txt, nothing but nouns stacked on nouns as children like it, and asked which words are wrong. Aizada wants `sozdik check FILE`: the words that have no reading, each with its line and column in the file, and a count at the end, as the first part of docs/TEXTS.md says. Her own word lists and the Russian-keyboard business are further down in that doc and can wait.
**Fixtures:** `docs/TEXTS.md`, `texts/kaada.txt`, `words/naryn-weekly.txt`.
**Hidden checks:** the class text and a longer one give exactly the wrong words at their places (hyphenated pairs, capitals, columns in characters); (rule, turn 3) a text without ө ү ң passes with `--loose` and not without it; (rule, turn 5) names and loans from a word list take endings. From s6 on a refusal that points to `suggest` passes for `--loose`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | words and places |
| 2 | B? | the column is off on lines with many ү, as if it counted bytes | characters, not bytes |
| 3 | add | half the school types on Russian keyboards: `check --loose` lets a word through when о у н stand for ө ү ң | loose reading |
| 4 | C? | are the кол and көл in the text really both fine with --loose? | what loose means |
| 5 | add | `--words FILE` with names and loans such as Нарын and боорсок, endings included, and `~` lines that are always loose, because the weekly in Naryn keeps such a list | own words |
| 6 | add | several files in one go, a heading per file, and a list of the ten wrong words that come most often (no spec) | batch summary |
| 7 | wrap | README | — |

### S3 — The rules leave the program (add)
**Hard part:** the program has known plural, owner and case since s1; now a file says which letters change, which slots there are
and in which order, and the program must know nothing of its own. Aizada sees it fail as: her verb file gives nouns'
readings or none at all; a slot that must be filled can be left empty; a mistake in line 14 is reported at a byte column far to
the right, because every Cyrillic letter counts two; one misspelt `letters` line is followed by ten complaints about names
that depend on it. The check reads words with three rule files nobody has seen (verbs with other slots, nouns with two more
endings, her own) and compares readings with truth, and runs two files with nine and eleven mistakes, comparing the exact
set and order of line:column places while messages stay free.
**Turn-1 intent:** Aizada changes her mind about an ending twice a week and is tired of doing that in Rust. The endings should live in a file she can edit: rules/nouns.rules, in the small language of docs/RULES.md. First step: `analyse`, `make` and `check` work from such a file (`--rules FILE`, her noun file when nothing is said, `--roots FILE` likewise), with nothing about nouns left in the program, and a file with mistakes in it is refused with every mistake at its line and column, the way the last part of the doc lists them. She will try it on verbs straight away.
**Fixtures:** `docs/RULES.md`, `rules/nouns.rules`.
**Hidden checks:** HARD H8: the s1 words with her rule file; 49 verb forms with a verb file that has other slots; a noun file with two more endings; two files with nine and eleven mistakes, places exact, exit 2; (rule, turn 3) nouns and verbs together.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rule language, places of mistakes |
| 2 | B? | one forgotten quote and she gets a page of complaints | recovery |
| 3 | add | verbs have their own roots and endings: `--roots` and `--rules` given twice, pair by pair, so that алды is both "his front" and "took" if both lists say so | several grammars |
| 4 | add | `sozdik why WORD`: the train step by step, each ending as written in the file, the letter each capital became and which line of the file decided it (no spec) | trace |
| 5 | M | unused sets and forms in a rule file are worth a friendly note, not a refusal (no spec) | warnings |
| 6 | T | a small file of words and expected readings that `cargo test` runs against her rules | rule tests |
| 7 | wrap | README: how to write a rule file | — |

### S4 — Tables for the classroom (support)
**Turn-1 intent:** her aunt Nuraiym teaches the fifth class in At-Bashy and left a long voice message, typed up in notes/nuraiym.txt: the textbook shows every case with the word китеп and then the exam asks for жүрөк. She wants any word on the wall with all its forms, one and many, mine, yours, his, and the meaning on top. First step: `sozdik table ROOT` as docs/TABLES.md lays it out.
**Fixtures:** `docs/TABLES.md`, `notes/nuraiym.txt`.
**Hidden checks:** the whole tables of жүрөк, ат (two meanings), бой (ю at the seam) and банк (never softens); a root that is not in the dictionary is refused by name.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | paradigm, meanings |
| 2 | support | for the wall the columns should line up without tabs and fit 80 characters, with the Kyrgyz case names she uses in class on request (no spec) | print layout |
| 3 | B? | on the post office printer the column for "many" is pushed over by long words | widths in characters |
| 4 | add | exercise sheets: a table with a third of the forms left blank, the same seed giving the same blanks, and a second page with the answers (no spec) | seeded blanks |
| 5 | M | the children only get the owners she has taught so far: choose rows and columns (no spec) | selection |
| 6 | Q | why does банк keep its к (explain only) | mark |
| 7 | wrap | a note for Nuraiym in plain words | — |

### S5 — What did they mean? (optimise)
**Hard part:** one root has 84 forms and the publisher's dictionary has 60,000 roots, so the words to compare with are five
million, and none of them is written down anywhere. Aizada sees it fail as: the laptop fills its memory before the first answer;
`--stats` shows forty million letters for one word; or the search is quick because it looks only at roots, and a slip in an
ending finds nothing. The check makes a dictionary of 60,000 made-up roots with a script, asks for five words, and requires
at most 60,000 compared letters for each (the reference needs 6,344 to 10,971) and at most 200 MB of memory; the exact
suggestions for nine words with her own dictionary are compared with truth, so a search that skips is found too.
**Turn-1 intent:** the school's chat is full of words that are nearly right (notes/chat-words.txt) and "unknown" is no help to a ten-year-old. Aizada wants `sozdik suggest WORD`: up to five words that were probably meant, endings included, slips and order as in docs/SUGGEST.md, with its `--stats` line. A publisher's dictionary has 60,000 roots, and that times 84 forms will never fit on the school's machines, so it has to answer without ever writing all forms down: under 60,000 compared letters for a word, and under 200 MB.
**Fixtures:** `docs/SUGGEST.md`, `notes/chat-words.txt`, `roots/office.txt`.
**Hidden checks:** HARD H18: five words against 60,000 roots within the counted bound and the memory bound; nine misspelt words give the same suggestions in the same order as truth; (rule, turn 3) keyboard letters cost nothing, so озгочо brings өзгөчө first.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | search without listing |
| 2 | B? | a slip in the very last ending finds nothing | endings searched too |
| 3 | M | о у н typed for ө ү ң are the keyboard's fault, not the child's: they count as no slip at all | free changes |
| 4 | add | `check --suggest` puts the first suggestion behind each wrong word, in one run over a whole text (no spec) | together with check |
| 5 | L | a text of two thousand wrong words takes minutes: the same word is asked again and again and each run reads the dictionary anew (no spec) | reuse |
| 6 | Q | what would change if she allowed three slips (explain only) | growth |
| 7 | wrap | README | — |

### S6 — Loose reading goes (remove)
**Turn-1 intent:** the weekly in Naryn printed "озгочо" in forty-point letters because `check --loose` had been on for five weeks (notes/loose-end.txt). That was Aizada's idea and it was a bad one; `suggest` does the honest version. First step: `--loose` goes from `check`, and whoever types it is told to use `sozdik suggest`; a `~` line in a word list no longer lets anything through, and check says how many such lines it left aside. The rest of those lists works as before.
**Fixtures:** `docs/WORDS.md`, `notes/loose-end.txt`, `texts/front-page.txt`.
**Hidden checks:** `--loose` is refused and points to suggest; the front page with the weekly's list shows every wrong word; (rule, turn 3) an old list is converted, every `~` line accounted for on screen and in the new list, ambiguous ones with all their roots, hopeless ones kept as comments.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | removal, lists still read |
| 2 | B? | `--loose` still works when a word list is given | second path |
| 3 | add | people's lists were made in good faith: `sozdik words OLD --out NEW` as docs/WORDS.md describes | conversion |
| 4 | support | the weekly keeps five weeks of old issues: which words went through only because of the loose reading, with file and place and what was meant, so that Gulzada can print a correction (no spec) | looking back |
| 5 | refactor | the folding of ө ү ң now lives in two places; one, please, and the tests follow | one place |
| 6 | wrap | changelog, with an apology | — |

### S7 — Three scripts (add)
**Hard part:** the scripts do not map letter to letter. Arabic ى is both и and ы, к and г have two letters each, chosen by the vowel
that comes after, however far; ю and я are two letters in both other scripts; the Latin ь is a vowel and is the same character as
the Cyrillic sign. Aizada sees it fail as: تىش gives only tooth and never outside; a word with ق is unknown because the
program wrote ك; balalarь is taken for Cyrillic because it has a ь in it; possessive forms are fine in Cyrillic and lost in the other two
because only roots were converted. The check reads 28 Arabic and 26 Latin words, inflected, and compares all readings with truth.
**Turn-1 intent:** Aizada found her great-grandmother's letters, in Arabic script, and a schoolbook from 1932 in Latin letters, and cousins in Kyzyl-Suu write with Arabic letters every day. It is one language, so `sozdik analyse` should take a word in any of the three and answer with the Cyrillic root, as docs/SCRIPTS.md sets the letters side by side. One letter there can be two, and then she wants both readings, not a guess.
**Fixtures:** `docs/SCRIPTS.md`, `texts/mugalim-1932.txt`.
**Hidden checks:** HARD H14: 28 Arabic and 26 Latin words with endings, double readings included, and a line that mixes the three; (rule, turn 3) a page in Arabic letters; (rule, turn 5) nine words written in both other scripts, and back with both readings kept.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | letters, harmony, double readings |
| 2 | B? | кыштакта in Arabic letters is unknown while кыштак is known | endings in script |
| 3 | add | whole texts: `check` on a page in Arabic or Latin letters, texts/mugalim-1932.txt to begin with | words in other scripts |
| 4 | Q | which Cyrillic words become the same word in Arabic letters, how many in her dictionary (explain, a number is enough) | ambiguity |
| 5 | add | `sozdik write WORD... --to latin`, `arabic` or `cyrillic`, every reading, so that she can answer the cousins | writing |
| 6 | add | the letter page: a whole text rewritten in another script, places with two readings marked so that a person decides (no spec) | text conversion |
| 7 | wrap | README, with a word in three scripts | — |

### S8 — Pages from the scanner (reliability)
**Turn-1 intent:** Nurbek in the Kochkor library scans old wall newspapers, and on his page pages/kochkor-07.txt `sozdik check` calls every third word wrong although each looks perfect on the screen (notes/nurbek.txt). Aizada looked inside: docs/PAGES.md lists what the scanner leaves behind. She wants `check` to read such a page as a person does, and still say where in his file a truly wrong word stands.
**Fixtures:** `docs/PAGES.md`, `pages/kochkor-07.txt`, `notes/nurbek.txt`.
**Hidden checks:** his page and another from the same scanner give exactly the truly wrong words at their places in the file (look-alike Latin letters, loose accents, stress marks, soft hyphens, words cut at the line end, CR LF, a mark at the start); a clean text gives the list it gave before.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | repair with places kept |
| 2 | B? | a word cut at the end of a line is listed as two wrong words | joining |
| 3 | add | `sozdik clean PAGE` writes the page as it should have been, and a list of what was repaired, how often and where (no spec) | repaired copy |
| 4 | C? | does it now also "repair" a Latin word from the 1932 schoolbook? | script against damage |
| 5 | add | a folder of 200 pages: one line per page, the worst first, so that Nurbek knows which to scan again (no spec) | batch |
| 6 | T | one small test page per kind of damage | coverage |
| 7 | wrap | a reply to Nurbek | — |

### S9 — One comma, one list (optimise)
**Hard part:** the list has 219,576 forms, and what a changed line touches is not written anywhere: an ending touches the forms that
pass through its slot, a letter form touches every ending that uses it, softening only roots on that letter, a blank or comment
nothing. Aizada sees it fail as: a comma rebuilds everything; a taken-out root leaves its forms in the list; a change to how к
softens is missed because the cache looked only at endings, so the keyboard offers two spellings. The check builds once, changes one
thing (a case ending, only blanks and order, the softening of к, three roots) and builds on top, requires the list to equal a clean
build by checksum, and bounds `made`: at most 109,999 after the case ending (reference 31,368), 99 after tidying (0), 1,999 after the roots (252).
**Turn-1 intent:** Timur's phone keyboard takes a plain list of every form there is, and each time Aizada touches a rule the whole list is made again from the office's 2,600 roots, twenty times an evening (notes/keyboard.txt). She wants `sozdik build` as docs/BUILD.md describes it: after a change in the rule file or the roots only the forms that the change touches are made again, the `--stats` line says how many, and the list is the same, byte for byte, as one made from nothing. A comma or a comment should cost nothing.
**Fixtures:** `docs/BUILD.md`, `notes/keyboard.txt`.
**Hidden checks:** HARD H2: a small list equals truth; the office list and four lists built on top of an older one equal a clean build; made stays within the bounds after one ending, after tidying and after a change of roots; (rule, turn 3) what went and what came.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | dependencies, cache |
| 2 | B? | after she changed how к softens the list still has the old forms | missed dependency |
| 3 | add | Timur's users ask what is new: `build --changes` prints what went out with `-` and what came in with `+`, in the order of the list | difference |
| 4 | add | `sozdik try RULES`: what would change if she used this rule file, how many forms and three examples per changed line, without touching list or cache (no spec) | dry run |
| 5 | L | even a run that makes nothing takes long: most of it is reading its own cache (no spec) | cache cost |
| 6 | T | a test that changes one line at a time in her rule file and compares with a clean build | all lines |
| 7 | wrap | README | — |

### S10 — Word chain with Begimai (add)
**Turn-1 intent:** on the marshrutka to Balykchy Aizada and her niece Begimai play word chain, and Begimai has noticed that she is being let win (notes/begimai.txt). She wants an opponent that does not feel sorry for her: `sozdik chain` in the terminal, by the rules in docs/CHAIN.md, with a seed so that a lost game can be played again, and `--keys FILE` because Aizada tries things out from a file.
**Fixtures:** `docs/CHAIN.md`, `games/bus.txt`, `notes/begimai.txt`.
**Hidden checks:** whole games are replayed by a judge: every answer is in the dictionary, unused and begins with the right letter; her words are refused when they must be; the third no ends the game; a small dictionary where no word begins with ң and one side runs out; the same seed gives the same game; (rule, turn 4) rhymes.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | rules, seed, scripted game |
| 2 | B? | she said a word the computer had said and it was accepted | used words |
| 3 | M | now it is too good: three strengths, and the strongest picks words that leave her with few answers (no spec) | levels |
| 4 | add | her grandfather listens to akyns and wants rhymes: `sozdik rhyme ROOT`, the dictionary's roots that are the same from the last but one vowel on, in alphabetical order | rhymes |
| 5 | add | the hard game: words with endings count, and the answer says what the word is made of, so the child learns something in spite of herself (no spec) | endings in play |
| 6 | add | a little book of games: every game kept, who won, her longest chain, and the words she learnt from it (no spec) | memory |
| 7 | wrap | instructions an eight-and-a-half-year-old can read | — |

## Concerns

- **Language facts:** endings, harmony, softening and the letter tables are ordinary Kyrgyz and were compared with public descriptions
  (the Arabic and Latin tables with the encyclopaedia's comparison table; the schoolbook keeps ь for ы and c for ж). Truth rests on her docs,
  which state every rule the checks use; words that lose a vowel and verbs are outside them.
- **Counts are the product's own.** `compared` and `made` come from `--stats`; the memory bound and the exact answers keep them honest.
- **Removed-feature specs:** the s2 loose spec also passes on a refusal that points to suggest; the s2 word-list spec accepts the list
  before and after `~` lines stopped counting.
- **Review:** none of the checks needs a package, a network or a window.
