# Nobody knows how it stands

`sofar` is gone (exit 1, one sentence).

And nothing else says it either. `election.txt` may have a line `boxes: 1 2 3`: the boxes of this election. A box is closed when its file (each of both, with two) has as last line `closed 17:05 Palesa, Thabo`: a time and two different names. While a box of this line is missing or open, `count`, `notice`, `follow`, `pile` refuse: exit 1, the message names the open boxes and no number of votes. `match` works on closed boxes only and says nothing about the others but `box 3 is open`.

Folders without a `boxes:` line are from before this. They are counted as always.

`tallyroom boxes FOLDER`:

    1: closed 17:05 Palesa, Thabo
    2: open
    3: not here

With two files that say different things: `1: closed 17:05 Palesa, Thabo / 17:06 Palesa, Anna`, a first. One closed, one not: open. A line `closed` with one name or the same twice does not close: `open (two names are needed)`.
