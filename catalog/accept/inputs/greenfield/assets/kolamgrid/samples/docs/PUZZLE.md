# The puzzle

    title: for Arjun
    2 . 2 . 1
    .   .   .
    o . o . 2
    .   .   .
    1 . 2 x 1

A digit instead of the `o` says how many of the places around this dot are crossings. `.` is a place that is still open. `x`, `|` and `-` are given
and stay. The answer is the same picture with every place filled, so that every number is right and the whole kolam is **one line**.

## What `check` says

`kolamgrid check PUZZLE ANSWER`, both files with one picture. `solved`, or all that is wrong, in this order, exit 1:

    changed: right of 3,2                 a place that was given and is now something else (places from the top, left to right, as in the picture)
    number at 3,2: 3 crossings, not 2     dots from the top, left to right
    open: 2 places
    lines: 3                              only when no place is open

`right of 1,1` is the place between 1,1 and 1,2, `down of 1,1` the one between 1,1 and 2,1. A number with open places around it is only wrong when it has too many
crossings already, or cannot get enough any more: then it is `number at 1,1: 1 crossings, not 2` as well, with the crossings there are. If the answer has other dots than the puzzle: `other dots`, nothing else.
