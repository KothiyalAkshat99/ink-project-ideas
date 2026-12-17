# Pages for the embosser

`dotwise emboss FILE --out FILE.brf` writes pages. My Romeo takes 40 cells by 25 lines; `--cells` and `--lines` change that.

* Every page has exactly 25 lines, each ended by a line feed, then a form feed (U+000C). The last page too.
* The last line of a page carries only the page number, at the right edge: `#a`, `#b` ... The other 24 are for text. Empty lines fill
  the page up.
* `# Title` in the print file is a heading of the first kind: centred, at most 34 cells in a line (if it cannot be centred exactly, one
  blank less on the left), an empty line before and after.
* `## Title` is a heading of the second kind: every line begins in cell 5, an empty line before, none after.
* `* item` is a list item: begins in cell 1, its other lines in cell 3.
* A line `---` starts a new page (not a second one if the page is still empty).
* A page never begins with an empty line, and two empty lines never follow each other inside the text.
* A heading never stands at the foot of a page away from its text: headings that follow each other, their empty lines, and the first
  line of what comes after them go to the next page together if they do not all fit.
