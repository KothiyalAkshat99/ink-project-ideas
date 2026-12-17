# What students write

A file that cannot be carried out: nothing is printed except one line on stderr, exit code 2:

    homework/dorji.ruler:7: c and d do not meet

with the name of the file as it was typed, the line, and one of these:

| | |
|---|---|
| `X is not known` | a name that has not been made before |
| `X is there already` | a name given twice |
| `X is a circle, not a point` | the wrong kind; kinds are `point`, `line`, `circle` |
| `g and h are parallel` | two lines that never meet; also twice the same line |
| `c and d do not meet` | a line and a circle, or two circles, that do not meet; also circles with the same centre |
| `A and B are the same point` | a line or a circle that needs two different points |
| `not a step` | everything else that cannot be read |

If a line has several of them: the order of the table, and in it from left to right.

A line that touches a circle meets it once: `first` and `second` are then the same point. The same for two circles that touch.

If it happens inside a tool, the line is the one in the file of the tool, and after it ` (in middle, line 12)` for each use from the inside to the outside.

# `near`

    P = meet c d near A

instead of left and right, or first and second: the one of the two that is nearer to A. If both are equally near: `left`, or `first`.
