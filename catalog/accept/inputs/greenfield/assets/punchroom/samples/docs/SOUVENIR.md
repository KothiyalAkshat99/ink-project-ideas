# For the children

Saturdays the museum lets me have a table. Every child gets a card with their name, and they hold it against the lamp.

`punchroom souvenir "Zoë" --out zoe.svg`: one card, to print on stiff paper, in the right size.

* 7.375 by 3.25 inches. In the file: `width="7.375in" height="3.25in" viewBox="0 0 7375 3250"`, so everything is in thousandths of an inch.
* The card is a `<path>` or `<polygon>` with the upper left corner cut: 250 along the top and 433 down the side.
* Each hole is a `<rect>` with `class="hole"`, 55 wide and 125 high. The middle of column 1 is 251 from the left, then 87 for each column. The middle of row 12 is 250 from the top, then 250 for each row.
* The name from column 1. Along the top, above its column, each character as `<text class="top">`, x at the middle of the column.
* In the places without a hole the digits 0 to 9 are printed in their rows, small and grey, `<text class="digit">`. Not behind a hole.

## Every child

The keypunch has capital letters from 1928. The children have names from everywhere, and nobody at my table is told that the card can't do her.

* Accents go, the letter stays: `Zoë` is `ZOE`, `Nguyễn` is `NGUYEN`. Also `ø` O, `ł` L, `đ` D, `ı` I, `ß` SS, `æ` AE, `œ` OE, `þ` TH, `ð` D.
* `'` and the curly ones: left out, nothing in their place. A long dash is `-`.
* What is left over and isn't a character (her name in Arabic, in Chinese): the command says `ask how she writes it on a form`, exit code 1, no file. Then I ask, and it's a good conversation.
* Longer than eighty: cut.
