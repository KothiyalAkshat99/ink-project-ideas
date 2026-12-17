# A puzzle, as drawn

    ; corners and bars, for the path to the shed
    tile L 2
    #.
    ##

    tile I 2
    ###

    shape
    ####
    ####
    ####

- `;` begins a comment line. `tile NAME`, where the name is one letter, then its drawing, `#` is a cell, `.` and blank are none. A drawing ends at an empty line, the next `tile` or `shape`, or the end.
- Behind the name: how many of them there are, or `any` for as many as you like. Without it, one. After that `noflip`, if it may be turned but not turned over.
- Tiles are turned by quarters and turned over. The cells of a tile need not hang together.
- The shape has to be covered completely, every cell once, nothing outside. Not all tiles need to be used.

    tilewright solve garden.tile

prints `covered`, then the drawing with letters, `.` where the shape is not, then a line for each tile that was laid: its letter and its cells, row and column from 1 counted in the drawing of the shape, in reading order: `L 1,1 2,1 2,2`. Or `cannot be covered`, exit code 1.

`garden.tile:7: ` with what is wrong and exit code 2, if something is: two tiles with one name, a drawing without a cell, no shape, a word I do not know. At most 250 cells.
