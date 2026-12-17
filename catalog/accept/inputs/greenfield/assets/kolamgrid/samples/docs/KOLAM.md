# How I write a kolam

The dots are the pulli. The line goes round every dot. Between two neighbouring dots, left and right or one above the other, there is a *place*, and there are
two things it can do there:

- `x` the line **crosses** itself, it goes from one dot over to the other;
- `|` or `-` a **bar**: as if a small wall stood between the two dots, the line turns back on both sides.

    o x o | o
    x   -   x
    o x o x o

Dots stand in columns 1, 5, 9, ... of the line, places between them in columns 3, 7, ... In the rows in between, the places are under the dots.
Where there is no dot beside a dot, at the rim, the line turns back as at a bar. A crossing has nothing to do with how the strokes are drawn; whoever goes straight on
at every crossing and turns at every bar comes back to the beginning, and that is one line.

A **good kolam is one line**. The example above has one. With only crossings, 3 rows of 4 dots are one line, and 4 rows of 6 are two.

Above the picture there may be lines like `title: Margazhi 12`. Several kolams in one file have a line `---` between them.

Rows and columns count from 1, the row first: `2,3` is the third dot of the second row.
