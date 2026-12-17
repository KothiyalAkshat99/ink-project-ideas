# A board

Josie has one switch, a big red one. The board lights up row after row; she hits it, then cell after cell; she hits it again. Two hits, one thing said.

    board Kitchen
    dwell 900
    I want | I don't want | more | all done
    yes | no | help | {go Letters}
    Boudreaux = the dog | Maw Maw | Eli
    {undo} | {clear} | {speak}

    board Letters
    a | e | i | o | {space}
    ...

* A file has one or more boards; the first one is where everything starts. `board NAME` begins one. After it `dwell MS` (how long a light stays on; 900 if it is not there), then one line per row, cells between `|`, blanks around a cell mean nothing. Empty lines and lines that begin with `#` mean nothing.
  At most 8 rows, 8 cells in a row. `shown = says` when the two differ.
* Names in `{go NAME}` have to be boards of the file.

## Time

Times are whole ms from the start. Row 1 is lit from 0 up to but not including DWELL, then row 2, and so on, after the last row 1 again. A hit picks the row that is lit at that moment, and from that moment on the cells of the row are lit, cell 1 first, the same dwell. A hit picks the cell, and from that
moment on row 1 is lit again. If the cells have all been lit twice and nobody hit, the rows start again at row 1 at that moment.

Her hand shakes. A hit less than 250 ms after the last one that counted does not count.

## What a cell does

There is one line of text that she builds.

* One letter (or digit): goes onto the end of the line as it is.
* `.` `?` `!` `,`: the blanks at the end of the line go away, then the sign, then one blank.
* Anything longer is a word or a phrase: if the line is not empty and does not end with a blank, a blank first; then the text; then a blank.
* `{space}`: a blank, if the line is not empty and does not end with one.
* `{undo}`: takes back the last pick that changed the line. Again: the one before. After `{speak}` or `{clear}` there is nothing to take back, except that `{undo}` right after `{clear}` brings the line back.
* `{clear}`: an empty line. `{speak}`: says the line (without blanks at its ends) and empties it. An empty line says nothing.
* `{go NAME}`: the other board. After any other pick on another board we are back on the first one, with its dwell.

## run

`speakboard run FILE HITS` plays a file of hits, one time per line, ascending. It prints one line for each hit that counts, columns separated by tabs, and the line at the end:

    1100	row	2
    2050	cell	no
    4400	row	4
    6300	cell	{speak}
    6300	said	no
    end	

`cell` shows what is shown on the board. The last line is `end`, a tab and what is in the line, with blanks at its end left out.

A mistake in a board file: `FILE:LINE: what is wrong`, exit code 1, nothing else.
