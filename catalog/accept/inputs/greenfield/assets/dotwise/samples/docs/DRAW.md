# Pictures for fingers

`dotwise draw FILE --out F.brf` turns a small drawing into cells. A cell is two dots wide and three high, so a picture of 40 by 20 cells has 80 by 60
dots. Dot 0 0 is at the top left; x goes right, y down.

    size 40 20
    line 5 50 75 50
    box 10 10 30 20
    circle 55 25 12
    label 2 18 the road

| line | meaning |
|---|---|
| `size CELLS LINES` | how big the picture is |
| `line X1 Y1 X2 Y2` | a straight line, in dots |
| `box X Y W H` | a rectangle with its corners at X Y and X+W Y+H |
| `circle X Y R` | a circle |
| `label CELL LINE text` | uncontracted text, beginning at this cell and line (both count from 0) |

A finger follows a line only if it has no holes: dots that belong to one line follow each other without a gap, and none is more than one dot away
from where the line really runs. What falls outside the picture is cut off. A label wipes out the dots under it and one cell before and behind it, so that
it can be read. The file has as many lines as `size` says, then a form feed.
