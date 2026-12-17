# The font file

`forge build DRAWINGS --out BailoPular.ttf`. TrueType outlines, 1000 units per em. I install it with a double click on three systems that all want something else, so every table must be what the format says: tables, checksums, boxes, `maxp`, everything.

- What is in it: one glyph for a missing character (a box, glyph 0), the blank (advance 300), and every drawing that has a `char`. `cmap` with both a table for the old characters (format 4) and one for all (format 12): our letters are behind U+FFFF.
- Advance widths as drawn. Outlines as in `forge outline`.
- `drawings/font.txt` has the name: `family Bailo Pular`. The style is Regular, weight 400.
- The same drawings give the same file, to the byte. So no date of today in it.
- Highest and lowest point of a line: 800 and -200, or more if a letter goes farther.
