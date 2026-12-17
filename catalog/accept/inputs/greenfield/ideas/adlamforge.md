# adlamforge — pen strokes in, a working font out, for a script whose letters hold hands (C++20, command line, SVG and TrueType files)

**Status:** more50 card #14 (2026-12-16) · **Domain:** type design, Adlam · **Depth:** 5/5 · **Platform:** one command-line program; drawings are text files; output is SVG and TTF; no web, no window ·
**Hard milestones:** H14@s3, H10@s5, H2@s7, H15@s9

**Persona:** Mamadou Bailo Sow, 25, he, Conakry. He writes software for a mobile-money company by day and letters shop fronts at the weekend; his aunt Kadiatou teaches children to read Pular in Adlam in Labé. He learned the script at ten from a photocopy of a photocopy, and draws its letters in a notebook on every minibus. He is exact to the tenth of a millimetre about
the shape of a curve and careless about everything that has a file name: three folders called "new", a font with the same name as the last one, a primer that only opens on one computer. He says what is wrong by how it looks: "the belly is soft", "they don't hold hands".

**Why now:** the existing Adlam fonts are few and all look printed. His aunt wants a primer in letters like the ones children write, the sign cutter in Madina wants shapes his knife can follow, and font editors cost money or a computer he does not have.

**What exists and why this is something else:** FontForge, fontmake and Metafont (free) make fonts; Noto Sans Adlam (free) is a very good font. None goes from "the pen went here, this thick" in a file of five lines to joined forms, marks, styles and clean outlines for a script joined from right to left, with one command on a small laptop, and none
would leave a broken drawing out and still give a font that works.

**Place, concretely:** (1) Adlam, made in Guinea in the 1980s for Pular, is in Unicode beyond FFFF, joined, written from right to left, with marks above and below: that decides the tables of the font (s2, s3). (2) Schools without an Adlam keyboard typed with fonts that show Adlam on Latin keys; that habit comes in and has to go out (s2, s4).
(3) The vinyl cutter at Madina market drives a knife along every outline (s5). (4) Teachers see sheets on a tablet or as a picture (s6). Persons, the cutter and the school are invented.

## Stack

**Language / toolchain:** C++20 with GCC 13, CMake 3.28 and Ninja; standard library only, tests as small programs under CTest. Parser, outlines, TrueType writer and tables by hand.

## Assets

Listed one by one in `assets/adlamforge/MANIFEST.json`. In the project folder: `docs/<topic>/`, `drawings/` (font.txt, parts, letters, marks, capitals, later a pair), `styles/`. The letter forms are his notebook, not a reference for how Adlam must look. `check_inputs/` has drawings, texts, lists of points with "ink" or "no ink", and `tools/fonttool.py`,
which reads SVG paths and fonts on its own, tests every table, and shapes words with the font's GSUB and GPOS.

## Product thinking

**Vision.** The drawing is where the hand went. Outline, font, sheet, style are all consequences and are made again at any time.

**Who uses it.** Bailo, who draws; Kadiatou, who teaches and prints; Alhassane with the cutter; three friends who send letters; every program that opens a font.

**Core domain model.** `Drawing` (strokes with pen, parts, points where marks and joins sit), `Form` (isolated, initial, medial, final), `Outline` (closed contours with direction), `Glyph`, `Font` (tables), `Style`, `Pair`, `Sheet`, `Cache`.

**Hard technical cores.**
- The right form at every place of a word, in the font's own tables, read from right to left, with marks that do not break the join (H14).
- One shape out of many round strokes: union, holes, direction, within one unit (H10).
- A change in one part touching exactly the letters that use it, and a file equal to the byte (H2).
- Any drawing, torn, absurd or merely strange, and still a font every system accepts (H15).

**Planted clashes (X).**
- **X1 (s2 → s4): Latin keys.** The font shows Adlam on a, b, d for schools without a keyboard. Texts typed with it are nonsense everywhere else; a primer is lost at the printer's. It goes; the old texts are turned into real ones.
- **X2 (s1 → s5): overlapping strokes.** A filled picture hides that every stroke is its own outline. The knife does not.
- **X3 (s3 → s7): joining strokes** are made with the pen of font.txt, so a letter file that did not change can still need a new outline.
- **X4 (s7 → s9): one mistake stops everything** was right for one careful person; with four people the rest must become a font, also out of the cache.

**Done at month ten.** `forge` makes a family of fonts and printed sheets from a folder of five-line files, rebuilds what changed, and says what is missing for the next book.

**Taste.** How the letters look is his: the belly, the pen, the pairs. The checks never compare shapes with an ideal; they ask whether ink is where his own drawing puts it.

**Test surface.** `forge outline DRAWINGS NAME --out X.svg [--form F] [--style S]`, `--all --out-dir D`; `forge build DRAWINGS --out X.ttf [--cache DIR] [--style S]` with a last line `outlined: names`; `forge list | check DRAWINGS`; `forge untype`; `forge sheet DRAWINGS TEXT --size N --out X.svg [--wrap]`; `forge family`; `forge missing`. Mistakes as `PATH:LINE: words`, exit 2; from s9 exit 3 with a font.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **What the pen leaves** (add) | — | Bailo draws the letters of Adlam, the script of his language Pular, and wants to make a real font from … | the belly is too soft, like a football that lost air; in drawings/parts/bowl.pen, so that all letters get it; all letters in one go, one SVG each, into a folder; a page with all of them side by side on one baseline, small and big, to see whether they are one family | docs/drawing/DRAWING.md, drawings/font.txt, drawings/parts/, drawings/letters/ |
| 2 | **A font file** (add) | — | pictures are nice, but he wants to type. First step: `forge build drawings --out BailoPular.ttf`, a … | the school has only French keyboards: with `--keys` the font also shows alif on a, as everybody did before …; a word looks like a row of teeth, the same gap everywhere; he wants them to sit closer where a belly meets …; version number and his name in the font, `version` and `designer` in font.txt; he has three files with the … | docs/font/FONT.md, drawings/capitals/ |
| 3 | **They hold hands** (add) | H14 | Adlam is written from right to left and the letters of a word hold hands; his stand apart like strangers … | the joining line is too straight, it looks ruled; can it sag a little in the middle, and where would that …; `forge list drawings`, so that he sees which letters have no `top` yet | docs/joining/, drawings/marks/ |
| 4 | **The keyboard trick goes** (remove) | — | Kadiatou typed a primer of 24 pages with the key font; at the printer's in Conakry the font was missing … | the 24 pages must not be lost: `forge untype OLD --keys FILE --drawings D --out NEW`, the French notes stay; a way to type without any keyboard: `forge type` reads names, `alif lengthener daali`, from the standard … | docs/keys/ |
| 5 | **The knife** (add) | H10 | Alhassane cut the first sign, and it came back as confetti: his knife goes along every outline, and in ba … | where the stem meets the belly the corner is so sharp that the vinyl tears; soften it a little, but not so …; the cutter forgets after 150 points a letter, and he wants curves, not a saw; `forge cut DRAWINGS TEXT --height 300 --out sign.svg`: a word as one shape, so that the knife does not cut … | docs/outline/CUTTER.md |
| 6 | **Sheets for Kadiatou** (support) | — | Kadiatou's tablet has no Adlam font and the school's computer will not install one, so the children get a … | her stories have long lines: `--wrap`, at a blank, never inside a word; lines to write on, like in an exercise book: baseline, height of a small letter, height of a tall one, …; the marks are so small that the little ones do not see them; larger on these sheets, not in the font; several pages: sheet-1.svg, sheet-2.svg, with the number at the bottom in Adlam digits, which he has to … | docs/sheet/SHEET.md |
| 7 | **One bend at a time** (optimise) | H2 | he moves one point, builds, looks, moves it back, forty times an evening, and each time the laptop works … | the laptop ran out of battery in the middle of a build; a damaged file must only mean: again; and the first build: the machine has four cores; `forge watch DRAWINGS TEXT --out sheet.svg --times N`: looks every half second and draws the sheet anew …; in the sheet he now sees at once that the belly is too heavy below; forty small steps | docs/cache/CACHE.md |
| 8 | **One hand, several pens** (refactor) | — | for signs he wants bold, for long texts light, and he has begun to copy the whole folder of drawings and … | `forge family`: all styles into a folder with proper names; in the bold the eye of e closes; a drawing must be able to say something for one style only. How would he …; and the cache: three styles, one folder, and nothing done twice | docs/styles/STYLES.md, styles/ |
| 9 | **Torn pages** (reliability) | H15 | three friends send letters now, the tablet export puts rubbish in, and every second build stops; last week … | `forge check drawings` for his friends, before they send anything; who sent it: `by Aissatou` in a drawing, and the check says whom to ask; Aissatou's kaf is better than his. But its belly is hers, not the one of the family; bring them together … | docs/broken/BROKEN.md |
| 10 | **One movement** (add) | — | in his notebook nun and daali after each other are a single stroke, and it is the most beautiful thing in … | a book of proverbs is next: `forge missing drawings proverbs.txt`, what must he still draw?; draw one more pair for the word his aunt signs with; she must recognise her own hand; a specimen: one page with the name, all letters, the three styles and a proverb, for the wall of the school | docs/pairs/, drawings/pairs/ |
<!-- /roadmap -->

Shape: a stroke on the screen (s1), a file that installs (s2), a word that holds hands (s3, hard). Then the trick with the keyboard, kind and wrong, goes (s4, remove). The knife shows what outlines really are (s5, hard); the aunt gets sheets that need no font (s6, support). The collection grows: speed (s7, optimise, hard),
styles that separate the pen from the hand (s8, refactor), drawings by others, in pieces (s9, reliability, hard). At the end something only a lettering artist asks for (s10).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — What the pen leaves (add)
**Turn-1 intent:** Bailo draws the letters of Adlam, the script of his language Pular, and wants to make a real font from where his pen went, without a font editor: a command line program `forge` in C++20, standard library only, offline. First step: `forge outline drawings ba --out ba.svg`, which reads drawings/letters/ba.pen and its parts as docs/drawing/DRAWING.md says
and writes what a round pen of that thickness leaves, so that he can look at it big.
**Fixtures:** docs/drawing/DRAWING.md, drawings/font.txt, drawings/parts/, drawings/letters/.
**Hidden checks:** ink and no ink at 200 points for each of five letters, with parts in parts, dots, several pens, decimals; five wrong drawings at their line; (rule, turn 4) all letters at once, or none.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | strokes, curves, parts, round pen |
| 2 | B? | the ends look cut off and the corner of nun has a bite in it | round ends and corners |
| 3 | M | the belly is too soft, like a football that lost air; in drawings/parts/bowl.pen, so that all letters get it | his curve, taste |
| 4 | add | all letters in one go, one SVG each, into a folder | many files, all or nothing |
| 5 | add | a page with all of them side by side on one baseline, small and big, to see whether they are one family | an overview, no spec |
| 6 | wrap | how a letter is written down, for a friend who wants to help | — |

### S2 — A font file (add)
**Turn-1 intent:** pictures are nice, but he wants to type. First step: `forge build drawings --out BailoPular.ttf`, a TrueType font that installs with a double click on three systems that each complain about something else; what must be in it is in docs/font/FONT.md. Letters may still stand apart, joining comes next.
**Fixtures:** docs/font/FONT.md, drawings/capitals/.
**Hidden checks:** every table tested by an independent reader; shapes as drawn; places in Unicode, widths, names; the same file twice; (rule, turn 3) Latin keys.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | tables, checksums, cmap beyond FFFF |
| 2 | B? | on the old Windows of the school it says "not a valid font file", on his Linux it works | strict readers |
| 3 | add | the school has only French keyboards: with `--keys` the font also shows alif on a, as everybody did before 2016 (docs/keys/) | a detour, later regretted |
| 4 | Q | why do his letters come out from left to right in the text program? | what a font does and what it does not |
| 5 | M | a word looks like a row of teeth, the same gap everywhere; he wants them to sit closer where a belly meets a belly | widths, his eye |
| 6 | add | version number and his name in the font, `version` and `designer` in font.txt; he has three files with the same name already | names, no spec |
| 7 | wrap | a page on installing, for Kadiatou | — |

### S3 — They hold hands (add)
**Hard part:** the form of a letter depends on its neighbours, and the neighbours are to the right first. He sees it fail as: the tail that belongs to the end of a word stands at its beginning; between two letters is a hair of white; a vowel mark breaks the word in two, or floats over the letter before. The check shapes seven words and five with marks with the font's own tables, from the right,
and asks 200 points of each whether there is ink, against the drawings.
**Turn-1 intent:** Adlam is written from right to left and the letters of a word hold hands; his stand apart like strangers in a queue. First step: the joined forms and the marks above and below, as docs/joining/JOINING.md describes, from the `joint`, `top`, `bottom` and `in` lines in his drawings, so that any program that knows Adlam shows pular as one word.
**Fixtures:** docs/joining/, drawings/marks/.
**Hidden checks:** HARD H14: words joined, letters alone unjoined, marks in their place in all forms and without breaking the join, read from the font's own tables; the font still right; (rule, turn 4) the list of drawings.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | forms, features, marks |
| 2 | B? | at big sizes there is a hair of white between ba and o | edges that meet |
| 3 | M | the joining line is too straight, it looks ruled; can it sag a little in the middle, and where would that be said in a drawing? | taste, an idea of his own |
| 4 | add | `forge list drawings`, so that he sees which letters have no `top` yet | overview |
| 5 | C? | two marks on one letter, gemination and length: the doc does not say it. Above each other, the first one lower? | an open case, decided together |
| 6 | T | the word for his aunt's name as a test: forms, points, width | test on a word |
| 7 | wrap | the first word typed, as a picture in the README | — |

### S4 — The keyboard trick goes (remove)
**Turn-1 intent:** Kadiatou typed a primer of 24 pages with the key font; at the printer's in Conakry the font was missing and every page was Latin nonsense, "ba-b-a bu-l-a". The trick with the Latin keys was a mistake and he does not want to be the one who spreads it again. First step: `--keys` is gone from `forge build`, with a message that says why and names
`forge untype`, and no font has Adlam on Latin letters any more.
**Fixtures:** docs/keys/.
**Hidden checks:** `--keys` refused with the way out and no font; no Latin letter in any font; joining and tables as before; (rule, turn 3) `forge untype` turns the old primer into real Adlam.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | an option leaves, with a reason |
| 2 | Q | but how will they type then? | keyboards, in plain words, no code |
| 3 | add | the 24 pages must not be lost: `forge untype OLD --keys FILE --drawings D --out NEW`, the French notes stay | old texts become real |
| 4 | B? | in one file half was typed with the key font and half with a real keyboard already | mixed texts |
| 5 | add | a way to type without any keyboard: `forge type` reads names, `alif lengthener daali`, from the standard input and writes the characters | a small help, no spec |
| 6 | wrap | a line in the README for those who still look for the key font | — |

### S5 — The knife (add)
**Hard part:** strokes lie over each other, a shape does not. He sees it fail as: vinyl letters in confetti; the belly of one ba falls out and of the next stays in; at the sharp corner of nun a splinter; a ring drawn twice vanishes. The check asks up to 530 points of each letter how often the outlines go round them: once where the pen was, never elsewhere, always clockwise, for 1.3 units on either side of the edge.
**Turn-1 intent:** Alhassane cut the first sign, and it came back as confetti: his knife goes along every outline, and in ba the stem runs through the belly. First step: every letter is one clean shape, as the first three points of docs/outline/CUTTER.md ask: no outline across the ink, holes the other way round, never more than one unit from the pen, in the font and in
`forge outline`, which needs `--form medi` for that.
**Fixtures:** docs/outline/CUTTER.md.
**Hidden checks:** HARD H10: six letters in their forms, five words out of the font, and four drawings made to be nasty: five strokes through a point, a knot, rings over rings, a grid; the font still right; (rule, turn 4) at most 150 points.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | union, holes, direction, one unit |
| 2 | B? | one letter has a hole with the size of a grain of rice where two curves almost touch | tiny leftovers |
| 3 | M | where the stem meets the belly the corner is so sharp that the vinyl tears; soften it a little, but not so that one sees it | taste, with a limit |
| 4 | add | the cutter forgets after 150 points a letter, and he wants curves, not a saw | few points, real curves |
| 5 | add | `forge cut DRAWINGS TEXT --height 300 --out sign.svg`: a word as one shape, so that the knife does not cut between letters that hold hands | union over a whole word, no spec |
| 6 | Q | why one unit? could he ask for less, and what would it cost? | limits of whole numbers |
| 7 | wrap | ba before and after, as outlines, in the docs | — |

### S6 — Sheets for Kadiatou (support)
**Turn-1 intent:** Kadiatou's tablet has no Adlam font and the school's computer will not install one, so the children get a photo of his screen. First step: `forge sheet drawings text.txt --size 180 --out sheet.svg`, a page A4 with the text drawn, joined and from right to left, that looks the same everywhere because it is only shapes; measures in docs/sheet/SHEET.md.
Long lines can wait.
**Fixtures:** docs/sheet/SHEET.md.
**Hidden checks:** 700 points on a sheet with joined words, marks, an empty line and a letter nobody has drawn; a page that is too full is refused, one that just fits is not; the font unchanged; (rule, turn 3) wrapped lines.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | layout without a font |
| 2 | B? | an empty line is gone and the second paragraph sticks to the first | blank lines |
| 3 | add | her stories have long lines: `--wrap`, at a blank, never inside a word | breaking lines |
| 4 | add | lines to write on, like in an exercise book: baseline, height of a small letter, height of a tall one, thin, and the letters in light grey to trace | a sheet for children, no spec |
| 5 | M | the marks are so small that the little ones do not see them; larger on these sheets, not in the font | her wish, his eye |
| 6 | add | several pages: sheet-1.svg, sheet-2.svg, with the number at the bottom in Adlam digits, which he has to draw first | pages, no spec |
| 7 | wrap | the first page of the primer, real this time | — |

### S7 — One bend at a time (optimise)
**Hard part:** what must be done again is not what was saved again. He sees it fail as: he changed the belly and only ba is new, o has the old one; another pen in font.txt and the joining strokes keep their old thickness; a letter that he deleted is still in the font; to be safe everything is done again and the tea is cold. The check changes a part, a part in a part, font.txt, a comment, adds and removes letters,
compares the names after `outlined:` and the file to the byte with one made without a cache.
**Turn-1 intent:** he moves one point, builds, looks, moves it back, forty times an evening, and each time the laptop works on all letters in all forms. First step: `--cache DIR` for `forge build` as docs/cache/CACHE.md describes: only what really changed is outlined again, the last line says which letters, and the font is to the byte the one without a cache. Damaged
cache files can come after.
**Fixtures:** docs/cache/CACHE.md.
**Hidden checks:** HARD H2: the names after a change of a part, of a part in a part, of one letter, of a comment, of nothing; the same bytes after these, after a new pen, a new and a deleted letter; (rule, turn 3) a damaged cache.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | what depends on what |
| 2 | B? | he switched two files back with git and got the new belly with the old name | contents, not times |
| 3 | add | the laptop ran out of battery in the middle of a build; a damaged file must only mean: again | half files |
| 4 | L | and the first build: the machine has four cores | more at once, the same file, no spec |
| 5 | add | `forge watch DRAWINGS TEXT --out sheet.svg --times N`: looks every half second and draws the sheet anew when something changed; with N it stops after N drawings | quick looking, no spec |
| 6 | M | in the sheet he now sees at once that the belly is too heavy below; forty small steps | his curve |
| 7 | wrap | before and after in seconds, measured by him | — |

### S8 — One hand, several pens (refactor)
**Turn-1 intent:** for signs he wants bold, for long texts light, and he has begun to copy the whole folder of drawings and change every `pen`; after a week the copies no longer agree. A drawing should say where the hand goes and a style what it holds. First step: the inside sorted that way, and `--style` for build, outline and sheet as docs/styles/STYLES.md
says, with the regular exactly as it was.
**Fixtures:** docs/styles/STYLES.md, styles/.
**Hidden checks:** bold and a very thin style on words, with parts, marks and joining strokes; the regular as before; tables and names for the menu; (rule, turn 3) the whole family.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | pen apart from path |
| 2 | B? | in the text program the bold hides the regular, there is only one entry | names of a family |
| 3 | add | `forge family`: all styles into a folder with proper names | many fonts |
| 4 | M | in the bold the eye of e closes; a drawing must be able to say something for one style only. How would he write that? | exceptions, a format decided together |
| 5 | refactor | and the cache: three styles, one folder, and nothing done twice | styles and cache, no spec |
| 6 | Q | could there be a pen that is not round, like a reed? what would have to change? | thinking ahead, no code |
| 7 | wrap | the copied folders deleted | — |

### S9 — Torn pages (reliability)
**Hard part:** the drawings come from people, tablets and a phone that died while saving. He sees it fail as: one bad file and no font at all; a font that Word opens and closes itself on; a letter missing without a word; honest drawings refused because they look odd. The check builds a folder with 28 broken files beside good ones and wants a font without a fault, the good letters to the point, every broken file named at its line; and a folder
of eleven strange but honest ones, with 1500 points of trembling, a closed hole and a pen of 2.
**Turn-1 intent:** three friends send letters now, the tablet export puts rubbish in, and every second build stops; last week one did not stop, and the font closed Word on the school's only computer. First step: a broken drawing is left out and named with its line, the rest becomes a font that is right whatever comes in; what counts as broken and what is only strange is in
docs/broken/BROKEN.md.
**Fixtures:** docs/broken/BROKEN.md.
**Hidden checks:** HARD H15: the font from the broken folder passes every test, its good letters are right, exit code 3, 28 files at their lines; the strange ones are all there; an empty folder gives a font; (rule, turn 3) `forge check`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | broken, strange, right |
| 2 | B? | a part that uses itself through another one: the program is gone without a word | circles |
| 3 | add | `forge check drawings` for his friends, before they send anything | the same judgement without a font |
| 4 | T | take all good drawings, tear each at a random place, with a fixed seed, build, test the font; a thousand times | a torn-page test of his own |
| 5 | add | who sent it: `by Aissatou` in a drawing, and the check says whom to ask | people, no spec |
| 6 | M | Aissatou's kaf is better than his. But its belly is hers, not the one of the family; bring them together without losing what is good | taste between two hands |
| 7 | wrap | a page for those who send letters | — |

### S10 — One movement (add)
**Turn-1 intent:** in his notebook nun and daali after each other are a single stroke, and it is the most beautiful thing in it (drawings/pairs/nun-daali.pen). First step: a drawing for two letters, as docs/pairs/PAIRS.md describes, shown by itself wherever the two meet in a word, joined to what comes before and after, in the font and on sheets.
**Fixtures:** docs/pairs/, drawings/pairs/.
**Hidden checks:** pairs alone, at the start, in the middle and at the end of words, three in a row, with a mark on the pair; kept apart by a mark between them, a blank or the other order; tables; the sheet; (rule, turn 3) the letters still missing for a text.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | ligatures in four forms |
| 2 | B? | in a word that begins with the pair the tail of the end form sticks out | form of the pair |
| 3 | add | a book of proverbs is next: `forge missing drawings proverbs.txt`, what must he still draw? | what a text needs |
| 4 | M | draw one more pair for the word his aunt signs with; she must recognise her own hand | his drawing, taste |
| 5 | C? | a teacher says the children are confused by the pair in the primer: off for sheets with `--plain`, on everywhere else? | a wish against another |
| 6 | add | a specimen: one page with the name, all letters, the three styles and a proverb, for the wall of the school | a poster, no spec |
| 7 | wrap | version 1.0, what is in it, what is missing | — |

## Concerns

- **Web:** none. **Window:** none.
- **What the checks look at:** points. For every drawing the true ink is known exactly (distance to the pen's way), so nothing is compared with the reference's outlines; contours, curves, composites and the order of glyphs are free. Points closer to the edge than the tolerance are not asked.
- **Shaping:** `fonttool.py` does what a shaping engine does for Adlam: forms from the neighbours, the features `init medi fina isol rlig calt liga ccmp`, single and ligature substitution, mark to base. Other lookup types are reported as not known. While this card was written the reference fonts were also shown with HarfBuzz and FreeType, with the same result.
- **Bounds:** 150 points per letter against 99 in the reference (kaf in the middle); halving pieces until a curve fits needs 141, straight lines only 219. Reference outlines stay within 0.95 units; points are asked from 1.3 on.
- **Removal:** from s4 on the s2 checks of `--keys` accept the refusal that names `forge untype`.
- **Broken:** every broken file has one mistake. `--cache`, `--style` and broken drawings together are not checked.
- **Letter forms:** drawn for this card in the manner of a notebook; they do not claim to be correct Adlam.
