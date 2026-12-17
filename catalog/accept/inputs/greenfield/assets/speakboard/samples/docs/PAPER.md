# When there is nothing but a flashlight

`speakboard paper FILE --out F.txt` makes a chart for somebody who points: the person runs a finger down the rows, Josie blinks, then along the cells, she blinks.

* Every board begins a new page: 66 lines, 80 wide, form feed after every page. First line: the name, right-aligned on the same line `page 1 of 3`. Second line empty.
* Rows with numbers: `1  ` before the first line of the row, three blanks before the others. Every cell is a box 8 wide and 4 high, boxes share their borders: `+-------+-------+`, `|       |`, so a row of 8 boxes is 57 wide and a row is 3 lines of text high. Rows stand directly under each other, the border between two is as long as the longer one, with `+`
  wherever one of the two has a corner.
* In a box the text stands in the middle, 7 wide: whole words, as many as fit into a line, at most 3 lines; what does not fit into 7 is cut after 6 and gets `-` (the rest begins the next line); what does not fit into 3 lines is cut: the last line ends with `~` as its 7th character. One line stands in the 2nd, two in the 1st and 2nd. In the line
  centred, an odd blank goes to the right.
* `{go X}` is `> X`, `{undo}` `undo`, `{clear}` `clear`, `{speak}` `say it`, `{space}` `space`.
* No blanks at the end of a line.
