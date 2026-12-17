# Shorter proofs

A chessboard without two opposite corners cannot be covered by dominoes, and it takes one sentence to say why. My program needs a book for it. Two more kinds of steps.

## Colour

Before the first step there can be colourings, a letter and a number M behind it, then the drawing of the shape with a digit or small letter (0 to 9, a = 10, to z) for each cell:

    no
    colouring A 2
    .1010101
    10101010
    ...
    colour A

`colour A` says of a situation: add up the numbers of all empty cells. No choice of tiles that are left, which fills as many cells as are empty, gives this sum modulo M. For that one needs for each tile only which sums it can give at all, in some place where it fits on empty cells, each copy by itself, whether they get in each other's way or not. Dead.

M up to 1000. There can be many colourings. It is also all right to use one deep inside.

## Seen

`seen 12` says: this situation is the one of step 12, or becomes it by turning or turning over the shape (over only if no tile has `noflip`): the empty cells fall on the empty cells, and the same tiles are left. Step 12 comes earlier and is finished, so it was dead.

## How short

The number of steps (lines with cell, colour, seen) for the files in book/ is at most

    chess 10       bars 10       tees 10       gate 1500     corner 3000
    post 3000      yard 3000     nine 3000     brook 20000

They go down to some hundreds if one looks for colourings where the situation changes: two, three, four colours along the rows, the columns and both diagonals are enough. Which cell one asks about first is the other half of it.
