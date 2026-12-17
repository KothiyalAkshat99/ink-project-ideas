# Mgao

The power goes. Not sometimes: on Tuesdays and Fridays. Last Friday game 31 against Juma was gone, I was ahead, and he says he does not remember that.

With `--save FILE`, the line of a move (`12 north a4`) may appear on the screen only when the move is safe on the disk. If the machine goes dead at any moment, FILE must afterwards hold every move that was shown, and at most the one that was just being written; `replay` and going on with the game must work as if nothing had happened. What lies around
half finished must not disturb anybody.

To try it: the environment variable `BAO_CUT=7` makes the program die right before the 7th thing that it changes on the disk (creating a file, one write, renaming, deleting, each counts), without a word, exit 99. If that thing is a write, half of its bytes still arrive. `BAO_CUT` counts from the start of the program.
Without the variable: nothing.
