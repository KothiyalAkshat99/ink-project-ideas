# fern, the language

A sketch is a text file, one thing on a line, `#` starts a comment. Measures are millimetres, angles are degrees. 0,0 is the upper left corner
of the sheet, x goes right, y goes down, angles turn clockwise.

## Marks

    paper 210, 148                        the sheet, width and height (210, 148 when left out)
    line 15, 20, 195, 20                  from, to
    path 0,0, 2,-1.5, 5,-2                through all these points
    close 0,0, 10,0, 5,8                  the same, and back to the first point
    ring 50, 50, 20, 6                    a regular polygon: centre, radius, number of corners. First corner to the right of the centre, then clockwise
    circle 50, 50, 20                     a round one. How many corners is your business, but the pen is never more than 0.05 mm from the true circle

Each of these is one **stroke**: the pen goes down once and up once. A list of numbers may go on in the next line after a comma.

## Moving things

    at 30, 40 { ... }                     inside, 0,0 is at 30,40
    turn 45 { ... }                       inside, everything is turned around 0,0
    size 1.5 { ... }                      inside, everything is 1.5 times as big, seen from 0,0

They can stand inside each other; the inner one happens first. `at 10, 10 { turn 45 { line 0,0, 5,0 } }` starts at 10,10. A mark in a line with the `{` is fine.

## Numbers and repeats

    let y = 20 + r * 13
    repeat 12 as c { ... }                c is 0, 1, ... 11. `as c` may be left out

`+ - * / %` and round brackets as usual. `%` is the rest, never negative for a positive divisor. `sin cos` (degrees), `sqrt abs floor`, `min max` (two numbers).
A name lives until the `}` of the block where its `let` stands.

## Shapes and choices

    shape leaf(len, bend) { ... }         a thing of my own with its own numbers
    leaf(12, 3)                           put one here
    if c > 3 { ... } else { ... }         < > <= >= == !=

A shape sees its own numbers and the `let`s that stand outside all blocks above the place where it is used. A shape can call itself.

## Mistakes

    sketches/x.fern:12: leef: no such thing

File, line, what is wrong, on the error output. Exit code 2, no file written.

## The SVG file

`fern draw FILE --out FILE.svg`. The programs at the workshop are old and simple, so:

- one `<path d="M 15.000 20.000 L 195.000 20.000"/>` for each stroke, only `M` and `L`, absolute, millimetres with three decimals;
- they stand in a group for their pen, `<g id="pen-1" ...>`; until I ask for more pens there is one;
- `width` and `height` in mm, `viewBox="0 0 210 148"`;
- no transforms, no styles the drawing depends on, strokes in the order in which they are drawn.

A point is rounded to the thousandth of a millimetre, once, at the very end.
