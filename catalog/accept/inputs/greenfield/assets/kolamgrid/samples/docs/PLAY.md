# At the table

`kolamgrid play PUZZLE` for my grandson, with the keyboard. The screen is the picture, an empty line and one line:

    at right of 1,2 | open 4 | numbers 1 right 1 wrong | 

You are always on a place; at the beginning on the first one, from the top, left to right, as in the picture. `n` next place, `p` the one before (from the last to the first
and back), `j` to the first place of the next line of the picture that has places, `k` to the first of the line before (or stays). `x` crossing, `b` bar, `.` open again. On a
place that was given the last three do nothing. `u` takes back the last change, as often as you like.

A number is right when no place around it is open and the crossings are as many as it says; it is wrong as `check` says. After the last `|`: nothing while places are
open, then `solved`, or `3 lines`, or `numbers wrong` if a number is.

`--keys FILE` takes the keys from a file (spaces and line ends do not count) and prints the last screen; without it the program draws after every key.
