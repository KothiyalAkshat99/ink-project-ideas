# From braille back to print

`dotwise read FILE.brf` prints the text of an embossed file in the form of a print file: one line per paragraph or heading, an empty
line between them, `# ` and `## ` in front of headings. Page numbers, page ends and line ends disappear; a paragraph that runs over
the end of a page is one paragraph.

It reads what docs/SIGNS.md and docs/PAGES.md write, uncontracted. Print has a few signs that braille does not tell apart; they come
back as ’ for both apostrophes, as – for both dashes and as “ ” for straight quotes. A heading of the first kind is the one with an
empty line after it. `8` is “ before the first letter or digit of a
word and ? after it. List items I do not need back yet.
