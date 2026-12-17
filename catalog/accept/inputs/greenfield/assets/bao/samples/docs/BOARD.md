# On the screen and in files

`bao play` for two people at one keyboard: the board after every move, and it asks for the next one (`a3`). `--moves FILE` takes the moves from a file instead (words, `#` begins a comment) and prints one
line per move and then, after an empty line, the board once:

    1 south a3
    2 north a5

    north   6    5    4    3    2    1
      a     5    0    4    4    4    5    store 0
      a     5    5    1    5    5    5    store 0
    south   1    2    3    4    5    6
    south to move

Every hole is five wide, the number right-aligned in four and then a blank (or a `*`, later). No blanks at line ends. North sits on the other side of the table, so north's row runs backwards. When it is over the last line is `over: south 26, north 22`, or `over: 24 all`.

A move that is not possible: `3 south a4: not possible, one of a1 a2 a5`, then the empty line and the board as it is; what comes after it in the file is not played, exit 1.

## A game on paper

`--save FILE` writes the game down, so that we can go on tomorrow, or fight about it:

    record
    game Oware
    south Neema
    north Juma
    1 south a3
    2 north a5

`--south NAME` and `--north NAME`, if they were given. When the game is over a last line as on the screen. If FILE is already there, the game goes on from where it was, and new moves count on.
`bao replay FILE` shows the board after the last move, `--at 5` after the fifth (0 is the beginning).
