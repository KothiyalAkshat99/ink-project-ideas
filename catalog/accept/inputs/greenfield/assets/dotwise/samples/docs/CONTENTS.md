# Contents

`dotwise emboss FILE --out F --contents` puts the contents in front.

* The word contents, centred, then an empty line, then one entry for every heading, in order. Their page numbers are the numbers the pages
  really carry. The pages of the contents are counted too: if they take two pages, the text begins on page 3.
* An entry begins in cell 1, for a heading of the second kind in cell 3. Its other lines begin four cells further in. The words of the entry
  stay within the first 32 cells of the line. On its last line the page number stands at the right edge; between words and number one
  blank, dots 5 (`"`), one blank. When that leaves room for fewer than two of them, blanks only.
* The text begins on a new page after the contents.

# References

`[[see Title]]` in the text is replaced by the word page and the number of the page where the heading with this title stands: page 7. If
two headings have the same title, the first one is meant. A reference to a heading that does not exist stays as it is.

A longer number can push a line, and a line can push a page. Start with page 1 for every heading, lay everything out, put in the
numbers found, and do it again until nothing moves.
