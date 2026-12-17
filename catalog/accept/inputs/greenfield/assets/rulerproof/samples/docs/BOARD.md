# The board

    rulerproof play FILE

The screen has 21 lines of 61 signs, then the answers of all `say` and `ask` lines, then the line of the chosen point.

- The middle of the screen, line 11 and sign 31, is the place 0 0. One step to the right is 1/2, one line up is 1. Everything goes to the nearest place, in the middle between two to the right and up.
- Every point of the file, not those in tools, is shown with the first letter of its name. If several are at the same place, the one that stands first in the file. Empty places are `.`, and points outside are not seen. Lost points are not shown.
- The chosen free point is the first one at the beginning. Last line: `A 0 0`, its name and place.

Keys: `next` (the next free point in the order of the file, after the last the first), `left`, `right` (by 1/2), `up`, `down` (by 1), `fine left`, ... (a tenth of that), `home` (back to where it stands in the file), `quit`. In the terminal: Tab, arrows, shift and arrows, h, q.

`--keys FILE` takes one key per line, `--dump FILE` writes the screen before the first key and after each key except quit, each with a line `---` after it.
