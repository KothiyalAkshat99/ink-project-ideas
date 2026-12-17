# Any corner

The players never go where I prepared. "What if we sail west?" And the world so far is one picture that is calculated at once.

- `--box` may be anywhere, up to a thousand million cells away from (0,0) in any direction. Only what is needed is calculated: a box of 64 x 64 far away does not take longer or more memory than one near home.
- **A cell is what it is.** Its height, river, flow, down, rain are the same whichever box it is asked in, alone or with others, first or last.
- So rivers go on over the edge of every box: `down` at the edge points out of it, and there the next cell is a river or the sea, and all rules of RIVERS.md hold in any box if the cells around it are looked up as well.
- The home island is there as before. In 1024 x 1024 cells there are at least four islands with 500 cells of land or more, and at least half is sea.

`atoll regions SEED --list FILE --out-dir DIR`: the file has lines `RX RY`; for each a file `RX_RY.txt` with the box 64*RX, 64*RY, 64, 64. In the order of the list, in one run.

## A list of islands

`atoll islands SEED --box X,Y,W,H` prints

    x,y,height,land
    141,96,2210,19034

one line for each island that lies in the box and does not touch its edge: its highest cell (if there are several, the northernmost, then the westernmost), that height, and how many cells it has. Cells belong together if they touch, also at a corner. The largest first; equally large, by y, then x.
