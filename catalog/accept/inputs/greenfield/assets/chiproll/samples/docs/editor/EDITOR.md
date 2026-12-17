# The tracker

`./chiproll edit song.roll` in the terminal. And so that it can be tested: `--keys FILE` takes one key (or one `:` line) from each line of a file, draws nothing, and ends when the file ends. Empty lines and `;` lines mean nothing.

**The screen**

    灰の朝                                  A  row 01 of 04  voice B  *
    [A] A B A

     00  C-4 F                 E-3                  ...
    >01  ...                  [...                 ] G-4 8

- Line 1: the title, 40 columns wide (Japanese letters take two; cut if it is longer, and if half a letter would be left: a blank). Then the pattern, the row and how many there are (two digits), the voice, and `  *` if there is something that is not saved.
- Line 2: `order`, the place where we are in `[ ]`. Line 3 is empty.
- Then sixteen rows: those from 0, 16, 32 or 48 on, where the cursor is. `>` or a blank, the number, a blank, then for each voice `[` or a blank, the cell in 20 columns (cut if longer), `]` or a blank. An empty cell is `...`. Words as they are in the file, one blank between them: note, volume, instrument, then the rest. Nothing behind the end of a line, and lines for rows that do not exist are empty.
- Line 20 and below: yours.

`:screen NAME` writes the first 19 lines into a file beside the song.

**Keys**

    up down left right      one row or voice; they stop at the edge
    pgup pgdn               the place before or after in `order`; the row stays, or becomes the last one if the pattern is shorter
    z s x d c v g b h n j m         C C# D ... B in the octave (at the start 4)
    q 2 w 3 e r 5 t 6 y 7 u         the same one octave higher
    < >                     octave down, up (1 to 7)
    =                       ===
    .                       empties the cell
    :save  :save NAME       writes the song (beside the old one)
    :quit

A note or `=` changes only the note in a cell, its other words stay (`=` takes `@lead` and `to:` away, they need a note). After a note, `=` and `.` the cursor goes one row down (it stops at the last one). What cannot be done is not done and says why on line 20.

**The file it writes** always looks the same: `chiproll 1`, `title`, `tempo`, `beat` (if not 4), `swing` and `pan` (if given), `order`; the instruments, their lists in the order volume, arp, noise, tone; the patterns; both in the order they were in. An empty line between all these blocks. A row: three cells with ` | `, an empty one is `...`, the words as above. Remarks stay in front of the block that comes after them (or at the end).
A song that sounds the same must be what comes out. And if it is written twice, nothing changes.
