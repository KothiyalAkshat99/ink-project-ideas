# The table

    tilewright play twelve.tile --keys game.txt --dump screens.txt

or without both on the terminal. For squares. One key or word per line:

- `take F`: holds a tile of which one is left, as it is drawn in the file, with the upper left corner of its drawing (without empty rows and columns) in the upper left corner of the shape's drawing. What was held is put away.
- `left right up down`: one cell. `turn`: a quarter clockwise, `flip`: left becomes right; the upper left corner stays. If the tile would stick out of the rectangle of the shape's drawing, it is pushed back in after `turn`, `flip` and `take`, and does not move with the arrows.
- `put`: lays it, if it lies on empty cells only. Otherwise nothing happens.
- `drop`: holds nothing. `back`: takes away the tile that was laid last. `quit`.
- `hint`: puts away what is held and lays a tile on the first empty cell in reading order: of the ways in the order of docs/CERT.md the first with which it can still be finished. If there is none, nothing is laid.

The screen: the rectangle, `_` an empty cell, blank outside, letters for tiles that lie, `*` for the one that is held, wherever it is; blanks at the end of a line are cut off. Then `holding F` or `holding nothing`, then `left: F I L2 D*`, all tiles of which there are some left, in the order of the file, with the number if more than one, `*` for any. Then `finished`, `can be finished` or `cannot be finished`; what is held does not count.

The dump has the screen at the beginning and after each key except quit, each followed by `---`. A key I do not know: `game.txt:3: ` and exit code 2.
