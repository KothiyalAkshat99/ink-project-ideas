# Not only squares

`grid hex` or `grid triangle` in a line before the first tile. Without it, squares.

Hexagons: in the drawings the cells of a row stand two columns apart, and the rows are shifted by one:

    grid hex
    tile P
     # #
    # #

Neighbours of a cell: two columns left and right, and one column left and right in the row above and below. Six turns, and turned over. In one drawing all cells have to fit on the same honeycomb, otherwise it is a mistake, in the line of the first cell that does not fit.

Triangles: every column is a triangle, alternately one that points up and one that points down. In the drawing of a shape or a tile the cell in row 1, column 1 points up, its right neighbour down, the one below it down. Neighbours: left and right, below if it points up, above if it points down. Six turns, and turned over. A tile that was turned lies on triangles that point the right way.

Row and column in all outputs are those of the drawing. Everything works for all three: `solve`, `count`, `prove` and `tilecheck`.
