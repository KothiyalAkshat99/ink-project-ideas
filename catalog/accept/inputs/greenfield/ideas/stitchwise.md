# stitchwise — a knitting pattern compiler: the chart, the written rows and every size from one text, counted stitch by stitch (F# on .NET 8, command line)

**Status:** more50 card #13 (2026-12-16) · **Domain:** knitting, craft co-ops · **Depth:** 5/5 · **Platform:** one command-line program; patterns, size tables and leaflets are text files; charts are printed in characters; no web, no window ·
**Hard milestones:** H8@s3, H10@s5, H13@s7, H3@s9

**Persona:** Nayra Condori, 28, she, La Paz. Her mother knits for the co-op, her grandmother did, and she is the one who went to the university and came back with a laptop. She keeps the order system of the knitwear co-op running in F#, which she likes because
"it complains before the wool is cut", and she knits herself, quickly and badly by the standards of the house. She tests by knitting: if the thing in her hands is wrong, the program is wrong, and she comes back with a row number. She knows stitches, sizes and what a customer in Utrecht sends back; she is impatient with
anything between an idea and the needles, writes formats down in a hurry, and forgets that what she changes today is what somebody in El Alto is knitting from since last week.

**Why now:** forty hats for one order came out with a crooked crown, because the pattern was a photographed page with a typing error. The co-op has sixty patterns in four notebooks, a Word file and the heads of three women.

**What exists and why this is something else:** there are free chart editors, and Knitout and machine-knitting research compilers (free software) that drive knitting machines; commercial programs grade garments. None of them reads a text a hand-knitter can write, counts every stitch of every size, and gives the same piece as a chart for one person and as a
sheet of sentences in two languages for another, with the proof that they are the same.

**Place, concretely:** (1) Half of the knitters live up in El Alto; when the road is blocked nobody can ask, so the sheet that goes with the wool has to be complete and right (s7). (2) The sheets are in Spanish for the knitters and in English for the buyer; words for stitches are those said in the workshop (s7, s9). (3) Copies cost 50 centavos a page at Doña Elvira's shop (s8).
(4) Chullos with earflaps and llamas from the aguayo decide what the language must be able to say (s5, s10). The co-op, its people and its orders are invented.

## Stack

**Language / toolchain:** F# on the .NET 8 SDK, `dotnet build`, no NuGet packages; tests in a small console project inside the repository. Parser, exact fractions, chart and leaflet writers by hand.

## Assets

Listed one by one in `assets/stitchwise/MANIFEST.json`. In the project folder: `stitches/taller.st`, `docs/<topic>/` and `patterns/<topic>/`, each topic with its session. `check_inputs/` has the checks' own patterns, size tables and leaflets, and `tools/knittool.py`, which reads leaflets in both languages on its own.

## Product thinking

**Vision.** A pattern is a program and the needle is its only memory. Whatever is written for people, a chart, a sentence, a size, is another view of the same list of stitches, and can be turned back into it.

**Who uses it.** Nayra, who writes; Doña Justa, who reads squares and no rows; the knitters in El Alto, who have only the sheet; the order office with its old Windows computer; a shop in Utrecht.

**Core domain model.** `StitchBook` (stitch: uses, makes, symbol, words, its twin from the back; editions), `Pattern` (head, names, rows), `Motif`, `Size`, `Worked row` (number, side, before, after, stitches), `Chart`, `Leaflet`, `Piece` (how far somebody has come).

**Hard technical cores.**
- A small language whose mistakes are named at the character and the row in which the knitter would meet them (H8).
- Sizes from decimal centimetres that come out in whole stitches and whole repeats, exact at the middle, decreases evenly spread (H10).
- Sheets in two languages that can be read back into the same stitches, also when somebody else wrote them (H13).
- A stitch that means something new while all old patterns and borrowed motifs keep their meaning (H3).

**Planted clashes (X).**
- **X1 (s2 → s4): the chart.** "One character for each thing the hands do" is right for hats in the round. In a flat scarf the chart must show how it looks from the front, while the list still says what the hands do.
- **X2 (s2 → s6): pad.** She asks for short rows to be filled in silence, for a course. It hides a typing error in order 118 and goes.
- **X3 (s3 → s9): what a word means.** Names are looked up in one stitch file; when the file changes, a name in an old pattern, and one inside a borrowed motif, must still find the old stitch.
- **X4 (s7 → s8): one line per row.** Leaflet, reading back and proof are built on it; then lines that stand for eighty rows arrive.

**Done at month ten.** `sw` knits a pattern in any size without a needle, prints charts and leaflets that agree, proves a sheet that came back from the copy shop, keeps old patterns alive, knits pictures and holds somebody's place on the bus.

**Taste.** Which hats, bands and llamas she makes is hers, and which grouping makes a sheet pleasant to read is open. The checks look at stitches: the list, the symbols, the counts.

**Test surface.** `sw knit FILE [--size S --sizes TABLE]`, `sw chart FILE [--rows A-B]`, `sw write FILE --lang es|en`, `sw read LEAFLET`, `sw prove FILE LEAFLET`, `sw total`, `sw sizes FILE --sizes TABLE`, `sw changes FILE`, `sw floats FILE [--max N]`, `sw next [FILE] --piece P [--undo]`; `--stitches FILE` everywhere, `stitches/taller.st` without it; mistakes as `PATH:LINE:COL: row N: words`, exit 2, nothing on the output.

## Roadmap

<!-- roadmap -->
| # | Session (kind) | Hard | First move | Later work | Fixtures |
|---|---|---|---|---|---|
| 1 | **The hands, stitch by stitch** (add) | — | Nayra works for a knitwear co-op where forty hats came out crooked because of one wrong number in a … | the co-op pays by the stitch: `sw total FILE`, rows, widest, stitches; her own hat now, for her nephew: 84 stitches is too much for a child of three and the ribs are boring; …; in the middle of the row she loses her place: `sw row FILE N` prints one row with counts below every tenth … | docs/first/PATTERN.md, docs/first/total.txt, patterns/first/, stitches/taller.st |
| 2 | **Squares for Doña Justa** (support) | — | the best knitter of the house, doña Justa, reads no rows and no abbreviations, she has knitted from … | Saturday course, beginners: their rows never come out and the program stops all the time. `pad k` in the …; she cannot see a dot: `--wide` with two characters a stitch and a line after every tenth, for printing large; other signs for the decreases; in her notebooks they are little roofs. She will send a photo, until then … | docs/chart/CHART.md |
| 3 | **Names, loops and good mistakes** (add) | H8 | she writes the same six stitches eleven times per row and the mistake is always in the ninth. She wants … | everybody draws the same motifs anew: `use onda from motivos.punto`; the Kantuta band, but quieter: fewer holes, more plain, and it must still close around the head; when something is wrong show the line and a sign below the place, as the F# compiler does; the first line …; `sw check patterns/`: all of them in one go, one line each, so that she sees on Monday what is broken | docs/language/LANGUAGE.md, patterns/motifs/ |
| 4 | **The scarf that came out as ribs** (reliability) | — | doña Justa knitted the scarf for Cochabamba from the chart, forty centimetres, and it came out as ribs … | while at it: moss stitch, but larger, two by two; she wants it to look like gravel and not like a chessboard; `sw chart --upside` for those who knit from the collar down and like to see it so | docs/back/, patterns/scarf/, docs/office/nota.txt, patterns/office/ |
| 5 | **One hat, seven heads** (add) | H10 | every hat exists in seven sizes in seven files, and whenever she changes the band she changes one and … | `sw sizes FILE --sizes TABLE`: cast on, rows, widest, stitches left, one line a size, to see at once which …; the earflaps: `flap` in the table, knitted flat on their own; they should look like ears and not like tongues; gauge is never what the sheet says: somebody knits 20 instead of 21.5. Let her give her own on the command … | docs/sizes/SIZES.md, patterns/sizes/ |
| 6 | **Order 118** (remove) | — | forty hats with a crooked crown, the co-op pays the wool, and it was her: `x11` instead of `x12`, and the … | three customers have pieces knitted with pad, so she must know what was really knitted: below the refusal …; now correct sorata.punto so that the crown is round, and keep what went wrong as a comment, with the order … | docs/pad/PAD.md, patterns/hats/ |
| 7 | **The road is blocked** (support) | H13 | half of the knitters live in El Alto, and when the road is blocked the sheet that came with the wool is … | the copy shop retypes sheets when the paper was wet: `sw prove FILE LEAFLET`, same, or the first place …; a head for the sheet, name, size, needles, wool, and a greeting; warm, short, not like from a bank. The …; sizes on one sheet, as in magazines: 72 (96, 108, 108, 120, 120, 132); is that possible when the rows … | docs/leaflet/LEAFLET.md |
| 8 | **Fifty centavos a page** (optimise) | — | the blanket for Utrecht is 31 pages in English, the same four rows forty-seven times, and doña Elvira at … | and prove for the short ones, the copy shop has not become more careful; page breaks: never inside a repeat, 48 lines a page, the number of the page and "sigue" at the bottom; and what does a piece cost in paper? `sw pages patterns/`: pages before and after, in Bolivianos | docs/short/SHORT.md, docs/short/manta.punto |
| 9 | **Doña Nieves' increase** (refactor) | H3 | since the course everybody works `inc` out of a stitch, and the stitch file still says it comes from … | and the stitches are looked up in five places, knitting, chart, two languages, reading; one place, please, …; before somebody lifts an old pattern: `sw changes FILE`, which of its stitches would mean something else; the sleeve with the cable: crossing every third row is tight like a rope; every eighth, and only one, in …; `sw lift FILE --to 2 --out NEW`: the pattern rewritten for the new edition, knitted the same where that is … | docs/editions/, patterns/editions/ |
| 10 | **Llamas** (add) | — | for the fair in May they want llamas around the head, from the border of an aguayo her grandmother wove. … | behind the llamas the green thread hangs loose over 23 stitches, a child's finger gets caught: `sw …; small things in the empty places, so that no thread hangs longer than five, but the llamas must still breathe; on the minibus she has one hand: `sw next`, one row of the sheet at a time, remembers the place, one step …; how much of each wool: metres per colour from the stitches and 10 % more for the threads behind | docs/colours/, patterns/aguayo/ |
<!-- /roadmap -->

Shape: first the hands (s1), then the first other reader (s2, support). The language grows up (s3, hard), and a real scarf shows that what hands do and what eyes see are two things (s4, reliability). Seven heads (s5, hard), and in the same month an order that went wrong because the program was too polite (s6, remove).
From s7 on the product is about people who are not in the room: sheets that say everything (support, hard), on fewer pages (s8, optimise), and patterns that keep their meaning while the workshop changes its habits (s9, refactor, hard). The last one is for the fair: llamas (s10).

## Session plans

> A menu, not a script: intents are facts for the prompt writer, never wording.

### S1 — The hands, stitch by stitch (add)
**Turn-1 intent:** Nayra works for a knitwear co-op where forty hats came out crooked because of one wrong number in a pattern, and wants a program that knits a pattern without wool and complains before anybody casts on: `sw`, in F# on .NET 8, offline, no packages. First step: `sw knit patterns/first/gorro.punto` as docs/first/PATTERN.md says, stitches from `stitches/taller.st`,
and if a row does not come out, which row and by how many.
**Fixtures:** docs/first/PATTERN.md, docs/first/total.txt, patterns/first/, stitches/taller.st.
**Hidden checks:** the plain hat and the hat with lace stitch by stitch, a flat piece with its sides, another stitch file with names like c2; a row too short, too long or not divisible is named by its number and nothing is knitted; (rule, turn 3) rows, widest and stitches for the pay.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | stitches with uses and makes, repeats |
| 2 | B? | in the lace row of chullo.punto it says the row does not come out, but she knitted it yesterday | a yarn over uses none |
| 3 | add | the co-op pays by the stitch: `sw total FILE`, rows, widest, stitches | counting work |
| 4 | M | her own hat now, for her nephew: 84 stitches is too much for a child of three and the ribs are boring; what about moss stitch, and where does the crown have to begin then | a pattern of hers, taste |
| 5 | add | in the middle of the row she loses her place: `sw row FILE N` prints one row with counts below every tenth stitch | a small view for the hands, no spec |
| 6 | wrap | the two hats as tests | — |

### S2 — Squares for Doña Justa (support)
**Turn-1 intent:** the best knitter of the house, doña Justa, reads no rows and no abbreviations, she has knitted from squares for fifty years and says what the computer writes is for lawyers. First step: `sw chart FILE` the way docs/chart/CHART.md describes it, from right to left like on paper, with `--rows` for a part, so that she can knit the chullo with the lace band on
Monday without asking anybody.
**Fixtures:** docs/chart/CHART.md.
**Hidden checks:** the lace hat, the crown with its shrinking rows through `--rows`, a piece that grows and shrinks, to the character, with the list of symbols; the list of the hands as before; (rule, turn 3) `pad`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | chart, direction, numbers |
| 2 | B? | the holes lean the other way than in the old drawing | right to left |
| 3 | add | Saturday course, beginners: their rows never come out and the program stops all the time. `pad k` in the head: what is missing at the end of a row is knitted plain | lenient rows, later regretted |
| 4 | add | she cannot see a dot: `--wide` with two characters a stitch and a line after every tenth, for printing large | a chart for old eyes, no spec |
| 5 | Q | why does the chart have holes in the middle when a row has fewer stitches? Justa asks whether something is missing | what a chart can show |
| 6 | M | other signs for the decreases; in her notebooks they are little roofs. She will send a photo, until then something that looks like a roof | symbols from the file, taste |
| 7 | wrap | one page: how to print a chart | — |

### S3 — Names, loops and good mistakes (add)
**Hard part:** a pattern language whose author is holding needles. She sees it fail as: the message points to the line where a name was made and not to the row where it does not fit; the third round of a loop fails and the message says line 8 but not row 14; a comma is missing and the message complains about the next line; `k20`, which she gave a meaning, is knitted as twenty k. The check runs seventeen wrong
patterns and compares line, character and row with the table in docs/language/LANGUAGE.md, and four right ones stitch by stitch.
**Turn-1 intent:** she writes the same six stitches eleven times per row and the mistake is always in the ninth. She wants names for pieces of a row, loops over rows and `to last 3`, and when something is wrong, the line, the character and the row of the knitting, so that she finds it with the needles in her hand. docs/language/LANGUAGE.md says how it is written and where each
mistake must point; the last part, motifs in their own file, is for later.
**Fixtures:** docs/language/LANGUAGE.md, patterns/motifs/.
**Hidden checks:** HARD H8: seventeen mistakes at their line, character and row with nothing knitted; names in names, loops in loops, names that look like a stitch with a number; old patterns as before; (rule, turn 4) `use`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | names, loops, places of mistakes |
| 2 | B? | onda is right, the row is wrong, but the message shows her the line of onda | the place where it does not fit |
| 3 | C? | she would like to write k2tog without the x when there are ten; is k2tog10 ten of them or a stitch nobody knows? | a rule said clearly |
| 4 | add | everybody draws the same motifs anew: `use onda from motivos.punto` | names from another file |
| 5 | M | the Kantuta band, but quieter: fewer holes, more plain, and it must still close around the head | a piece of hers, taste |
| 6 | L | when something is wrong show the line and a sign below the place, as the F# compiler does; the first line stays as it is | friendly message, no spec |
| 7 | add | `sw check patterns/`: all of them in one go, one line each, so that she sees on Monday what is broken | many files, no spec |
| 8 | wrap | a page for the two others who write patterns | — |

### S4 — The scarf that came out as ribs (reliability)
**Turn-1 intent:** doña Justa knitted the scarf for Cochabamba from the chart, forty centimetres, and it came out as ribs instead of moss stitch (docs/back/don-a-justa.txt, patterns/scarf/bufanda.punto). She was polite about it. First step: in flat pieces the chart must show how every row looks from the front, by the pairs in the stitch file, while `sw knit` goes on saying what
the hands do.
**Fixtures:** docs/back/, patterns/scarf/, docs/office/nota.txt, patterns/office/.
**Hidden checks:** the chart of the scarf and of a piece with leaning decreases from both sides, to the character; the lists of the hands unchanged; hats in the round unchanged; (rule, turn 3) four files from the Windows computer, with the right character in a mistake.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (reliability) | turn-1 ask | front and back |
| 2 | Q | then how do I tell from the chart what my hands do in row 14? | two views of one thing |
| 3 | B? | the order office typed four patterns on the old computer and none works, though they look perfect on the screen | byte order mark, CR LF, tabs |
| 4 | T | a test that turns every chart back into what the hands do and compares, for all patterns there are | reading a chart back |
| 5 | M | while at it: moss stitch, but larger, two by two; she wants it to look like gravel and not like a chessboard | her scarf, taste |
| 6 | add | `sw chart --upside` for those who knit from the collar down and like to see it so | turned by half, no spec |
| 7 | wrap | the note for Justa, in three sentences | — |

### S5 — One hat, seven heads (add)
**Hard part:** centimetres have commas and stitches do not. She sees it fail as: XL has the same stitches as L because 108.9 was cut to 108; a repeat that does not close, in one size only; the decreases all at the start of the row, so the crown has a corner. The check knits thirteen sizes of two patterns stitch by stitch against exact fractions, among them widths that lie exactly between two repeats and ones where calculating with rounded numbers gives one less.
**Turn-1 intent:** every hat exists in seven sizes in seven files, and whenever she changes the band she changes one and forgets two. One pattern and the table of measures from the co-op's spreadsheet should do: `sw knit FILE --sizes tallas.csv --size M`, with widths in centimetres that become the nearest number of stitches in which the repeat still fits, and `dec 8 evenly` for the
crown, exactly as docs/sizes/SIZES.md says.
**Fixtures:** docs/sizes/SIZES.md, patterns/sizes/.
**Hidden checks:** HARD H10: seven hats and six vests stitch by stitch; decreases spread evenly; 2.4 rows are a mistake at their place; unknown size; more decreases than stitches; (rule, turn 4) one line per size.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | measures, nearest repeat, even decreases |
| 2 | B? | the baby hat has more stitches at the crown than the pattern for dolls | at least one repeat, small sizes |
| 3 | C? | 49.5 cm lies exactly between two repeats: why does it take the larger one, and would it always? | rounding said clearly |
| 4 | add | `sw sizes FILE --sizes TABLE`: cast on, rows, widest, stitches left, one line a size, to see at once which is odd | an overview |
| 5 | M | the earflaps: `flap` in the table, knitted flat on their own; they should look like ears and not like tongues | a second piece from the same sizes, taste |
| 6 | L | gauge is never what the sheet says: somebody knits 20 instead of 21.5. Let her give her own on the command line and tell her which size to knit then | suggestion of a size, no spec |
| 7 | wrap | the seven old files deleted, the table in the repository | — |

### S6 — Order 118 (remove)
**Turn-1 intent:** forty hats with a crooked crown, the co-op pays the wool, and it was her: `x11` instead of `x12`, and the `pad` she had asked for herself filled the six missing stitches without a word (docs/pad/PAD.md, patterns/hats/). Politeness was for the course, and the course is over. First step: `pad` leaves the language; a pattern that has the line is refused at its
place, nothing is knitted, and a short row is a mistake again everywhere.
**Fixtures:** docs/pad/PAD.md, patterns/hats/.
**Hidden checks:** refused at the line, also when pad never did anything; the corrected hat is knitted; short rows are mistakes; (rule, turn 3) below the refusal every row that had been filled, with line, number and stitch, inside loops and for a size.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (remove) | turn-1 ask | a kindness leaves |
| 2 | B? | one of the course patterns has `pad` after the cast on and slips through | every place it can stand |
| 3 | add | three customers have pieces knitted with pad, so she must know what was really knitted: below the refusal one line for each row that was filled | old patterns still explain themselves |
| 4 | M | now correct sorata.punto so that the crown is round, and keep what went wrong as a comment, with the order number | the real fix |
| 5 | Q | are there other places where it guesses instead of asking? | looking through the program |
| 6 | T | a test for every sentence in which it refuses | coverage |
| 7 | wrap | a line for the assembly on what happened and why it cannot happen again | — |

### S7 — The road is blocked (support)
**Hard part:** chart, Spanish and English must be the same hat, and it must be possible to prove it. She sees it fail as: a purl in the rows from the back called by its front name; brackets that close one stitch too late, so row 12 has one purl more; `2 juntos` read as two of something. The check gives the sheets to a reader of its own and wants the same list stitch by stitch, for four patterns and a size, and lets the program
read sheets written by others, with no brackets or with brackets in brackets.
**Turn-1 intent:** half of the knitters live in El Alto, and when the road is blocked the sheet that came with the wool is all they have; the shop in Utrecht wants the same in English. First step: `sw write FILE --lang es` and `--lang en` in the form of docs/leaflet/LEAFLET.md, and `sw read` that turns such a sheet back into the list of the hands, because she does not
trust two texts that nobody compares.
**Fixtures:** docs/leaflet/LEAFLET.md.
**Hidden checks:** HARD H13: sheets for a hat, lace, the flat scarf, leaning decreases and the largest size read back by an independent reader to the same stitches; sheets by other hands read by the product; (rule, turn 3) `sw prove` names the first place where pattern and sheet differ.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (support) | turn-1 ask | two languages, writing and reading |
| 2 | B? | doña Nieves says row 9 of the scarf has no sense in Spanish: derecho means knit and it means right side | words in two roles |
| 3 | add | the copy shop retypes sheets when the paper was wet: `sw prove FILE LEAFLET`, same, or the first place where they differ | proof and place |
| 4 | M | a head for the sheet, name, size, needles, wool, and a greeting; warm, short, not like from a bank. The reader skips it | her words, above the rows |
| 5 | add | sizes on one sheet, as in magazines: 72 (96, 108, 108, 120, 120, 132); is that possible when the rows differ? Try, and say where it breaks | several sizes in one text, no spec |
| 6 | Q | could a third language be added by somebody who cannot program? Aymara, her mother asks | words live in a file |
| 7 | wrap | both sheets of the chullo printed into the repository | — |

### S8 — Fifty centavos a page (optimise)
**Turn-1 intent:** the blanket for Utrecht is 31 pages in English, the same four rows forty-seven times, and doña Elvira at the copy shop takes 50 centavos a page, times sixty knitters. First step: shorter leaflets with the two joined lines of docs/short/SHORT.md and brackets in brackets, at most as many characters as in her table, still exactly the same blanket, and `sw read` must
understand them.
**Fixtures:** docs/short/SHORT.md, docs/short/manta.punto.
**Hidden checks:** characters of six sheets, two of them of patterns she does not know, against her table; four sheets read back to the same stitches; a sheet by hand with joined rows; (rule, turn 3) `sw prove` on short sheets.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (optimise) | turn-1 ask | repeats of rows and within rows |
| 2 | B? | in the scarf it says rows 3 to 6 are the same, but every second one is from the back | sides |
| 3 | add | and prove for the short ones, the copy shop has not become more careful | same proof, joined rows |
| 4 | C? | it is short now, but Nieves gets lost in brackets inside brackets inside brackets; where is the limit? | short against readable |
| 5 | add | page breaks: never inside a repeat, 48 lines a page, the number of the page and "sigue" at the bottom | printing, no spec |
| 6 | L | and what does a piece cost in paper? `sw pages patterns/`: pages before and after, in Bolivianos | a small sum, no spec |
| 7 | wrap | the table with the new numbers | — |

### S9 — Doña Nieves' increase (refactor)
**Hard part:** one word means two stitches, depending on who wrote it and when. She sees it fail as: the pullover from the notebook no longer comes out, because its increases now take a stitch; a motif borrowed from an old file gets the new increase inside a new sleeve; an old pattern with its own name `c6` is a mistake since there is a cable of that name. The check knits old patterns against the lists made before the change,
new ones that borrow old motifs, old ones that borrow new ones, and a third edition on top.
**Turn-1 intent:** since the course everybody works `inc` out of a stitch, and the stitch file still says it comes from between two. If she changes the file, sixty old patterns change with it, some already in the hands of knitters. She wants stitches to have editions, as docs/editions/EDITIONS.md describes: a pattern that says nothing keeps the first one for ever,
motifs borrowed with `use` (docs/language/LANGUAGE.md, last part) keep theirs, and everything old comes out stitch for stitch as before.
**Fixtures:** docs/editions/, patterns/editions/.
**Hidden checks:** HARD H3: the old pullover, an old pattern with a name that is a stitch now, a sleeve in edition 2 with motifs from edition 1 and the other way round, a third edition, three patterns from the first year unchanged, a stitch that is gone; (rule, turn 3) `sw changes`.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (refactor) | turn-1 ask | meanings with editions |
| 2 | refactor | and the stitches are looked up in five places, knitting, chart, two languages, reading; one place, please, before there is a third edition | one lookup |
| 3 | add | before somebody lifts an old pattern: `sw changes FILE`, which of its stitches would mean something else | difference of editions |
| 4 | M | the sleeve with the cable: crossing every third row is tight like a rope; every eighth, and only one, in the middle | her sleeve, taste |
| 5 | Q | what does the sheet for the sleeve say, when two kinds of inc are in it? | words when meanings mix |
| 6 | add | `sw lift FILE --to 2 --out NEW`: the pattern rewritten for the new edition, knitted the same where that is possible, and said where it is not | rewriting with limits, no spec |
| 7 | wrap | all patterns knitted before and after, the list of differences empty | — |

### S10 — Llamas (add)
**Turn-1 intent:** for the fair in May they want llamas around the head, from the border of an aguayo her grandmother wove. The picture is there as letters, one for every stitch (patterns/aguayo/llamas.txt). First step: the line `colours llamas.txt` in a pattern, in the round and flat, in `sw knit` and in the chart as docs/colours/COLOURS.md says. The llamas have to walk the way they are
drawn. The loose threads on that page come next.
**Fixtures:** docs/colours/, patterns/aguayo/.
**Hidden checks:** the hat with llamas and a flat bird stitch by stitch with colours; both charts to the character; a picture that does not fit the needle; (rule, turn 3) loose threads, round and flat; (rule, turn 5) one row at a time, with a step back and the place remembered.

| T | Type | Intent | What it tests |
|---|---|---|---|
| 1 | start (add) | turn-1 ask | pictures from right to left and back |
| 2 | B? | the llamas walk backwards, and in the flat piece every second row of them | directions |
| 3 | add | behind the llamas the green thread hangs loose over 23 stitches, a child's finger gets caught: `sw floats`, longer than five | gaps, closed in the round |
| 4 | M | small things in the empty places, so that no thread hangs longer than five, but the llamas must still breathe | her picture, taste |
| 5 | add | on the minibus she has one hand: `sw next`, one row of the sheet at a time, remembers the place, one step back for a dropped stitch | a piece in progress |
| 6 | add | how much of each wool: metres per colour from the stitches and 10 % more for the threads behind | yarn, no spec |
| 7 | L | the aguayo border in the sheet for El Alto: how does one say colours in a sentence so that a person can knit it? | colours in the leaflet, no spec |
| 8 | wrap | the hat for the fair, chart and sheet, in the repository | — |

## Concerns

- **Web:** none. **Window:** none; charts are characters.
- **Definitions the truth rests on:** her pages: how the list is written, what "comes out" means, where a mistake points, nearest multiple with the exact middle up, the formula for even decreases, the grammar of the leaflet, editions, gaps in a row.
- **First mistake only:** the checks of mistakes hold one mistake per file, so the order of finding them does not matter except in loops, where the page says so.
- **Leaflets:** any grouping is accepted; the checks' reader expands them. Lengths in s8: the reference needs 1074, 1186, 684, 754, 548 and 363 characters where 3300, 3700, 2000, 3000, 3000 and 2000 are allowed, and one line per row needs 77207, 96237, 2775, 5143, 4993 and 7235. From s8 on one row per line is still a right leaflet, so the s7 checks hold.
- **Removal:** from s6 on the s2 check of `pad` accepts the refusal `pad is gone`.
- **Charts:** the s2 checks use only pieces in the round, so the change in s4 does not touch them.
- **Stitch file:** s9 asks her to append the block in docs/editions/edition2.txt to `stitches/taller.st`; the checks pass their own copy with `--stitches`.
