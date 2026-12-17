# The map

The world is sea, and islands in it. One cell is one kilometre. x grows to the east, y to the south, (0,0) is a cell like any other, and there are cells west and north of it.

`atoll map SEED --box X,Y,W,H --out FILE` writes the cells from (X,Y) on, W wide and H high:

    atoll map
    seed 7
    box 0 0 4 2
    [height]
    -12 3 40 -5
    -9 -2 8 -20
    [water]
    ~..~
    ~~.~

- `[height]`: whole metres, a line for each y, blanks between. **0 or less is sea, 1 or more is land.**
- `[water]`: one character a cell, `~` sea, `.` land.
- The seed is a whole number from 0 to 2^63-1. The same seed is the same world, to the byte, for ever; another seed is another world.

## The home island

We always start at the same place: in the box 0,0,256,256 lies the home island. The whole edge of that box is sea, (128,128) is land, between a twelfth and six tenths of the box is land and at least eight tenths of that land is one piece (cells that touch, also at the corners). Its mountain is at least 400 m.
How it looks is up to the program, but it should look like something the sea and a volcano made, not like spilled noise: in the mean two land cells side by side differ by less than a fiftieth of the height of the mountain.
