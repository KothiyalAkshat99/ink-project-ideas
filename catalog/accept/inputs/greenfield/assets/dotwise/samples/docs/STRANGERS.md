# Text from other people's telephones

| what arrives | what to do |
|---|---|
| U+200B, U+200C, U+200D, U+2060, U+FEFF, U+00AD, U+200E, U+200F, U+FE0E, U+FE0F | nothing there; drop it |
| U+00A0, U+2007, U+2009, U+202F, a tab | a blank |
| U+2010, U+2011, U+2212 (outside maths) | `-` |
| „ « | “ |
| » | ” |
| ′ ` | ’ |
| • ▪ ‣ ◦ as the first thing on a line | `* `, a list item |
| a letter with a mark that docs/SIGNS.md does not have (é, ñ, ï) | the plain letter, and it is reported |
| anything else without a sign (emoji, €, →) | `==`, two full cells, and it is reported |

Reports go to the error stream, one line per character, in the order of the file:

    minutes.txt:3:14: no sign for 😀 (U+1F600)

Line and column count from 1, a column is one character of the file as it arrived, the dropped ones included. The file is still embossed.

## Words that are too long

A word that does not fit on a line of its own (links, mostly) is divided: the line is filled up to the cell before the last, the last cell is `"`
(dot 5), and the word goes on at the beginning of the next line, where lines of this block begin. It starts on a new line if it is not the first word of
the block.
