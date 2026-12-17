# The language

One step per line. `#` begins a comment. A name is letters, digits and `'`, beginning with a letter, and is given once.

    A = point 0 0
    B = point 4 0
    c = circle A B            # centre A, through B
    d = circle B A
    C = meet c d left
    g = line A B
    ask equal A C B C
    say C

| step | what it makes |
|---|---|
| `point X Y` | a free point. X and Y are whole numbers or fractions, `-3`, `7/2` |
| `line A B` | the line through two points. It runs from A to B, and on in both directions |
| `circle A B` | centre A, through B |
| `circle A B C` | centre A, the radius is the distance from B to C |
| `meet g h` | where two lines meet |
| `meet g c first`, `... second` | where a line meets a circle: the first or second one met when walking along the line in its direction. The line is always named before the circle |
| `meet c d left`, `... right` | where two circles meet: to the left or right for someone who looks from the centre of the first to the centre of the second |

That is all a ruler and a compass can do.

# Questions

    say C                prints   C 2.000000 3.464102
    say A C              prints   A C 4.000000              the distance
    ask same P Q         are they the same point
    ask on P g           is the point on the line or circle
    ask equal A B C D    is it as far from A to B as from C to D
    ask right A B C      is there a right angle at B
    ask parallel g h     two lines; a line is parallel to itself

An answer is the line as it stands in the file, without comment and with single spaces, then `: yes` or `: no`. Six places after the point in `say`, the last one rounded; no `-0.000000`. The decimals are for drawing on the board and for nothing else.

    rulerproof run FILE

prints the answers of all `say` and `ask` lines in their order.
