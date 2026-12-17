# Certificates

I spent thirty years with compilers. I do not believe a program because it says so.

    tilewright prove garden.tile --out garden.cert      prints `covered` or `cannot be covered`
    tilecheck garden.tile garden.cert                   prints `right: covered`, `right: cannot be covered`, or `wrong: line 14` (exit code 1)

`tilecheck` is another program, one file `tilecheck.c` in the top folder, at most 600 lines, which can be compiled alone with `cc tilecheck.c` and takes nothing from the rest. It must never believe a wrong certificate, whoever wrote it.

A covering:

    yes
    L 1,1 2,1 2,2
    ...

that is the lines of `solve`. No covering:

    no
    cell 1,4
    cell 2,1
    ...

Each line after `no` is a *step* and deals with one situation: some cells are covered already, some tiles are used. The first step deals with the empty shape. `cell R,C` says: look at this empty cell, some tile must cover it. Then come the steps for each way to do that, one situation after the other, each with everything that belongs to it, before the next. If there is no way, nothing follows: this situation is dead.

The ways are all placements that cover the cell, only empty cells, with a tile of which there is one left, in this order: tiles as in the file, and for one tile the lists of cells in reading order, compared cell by cell. The same cells count once, however the tile was turned.

After the last step there is nothing more.
