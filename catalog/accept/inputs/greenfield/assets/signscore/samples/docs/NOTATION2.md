# Notation 2: the strong hand

I wrote D and I, because I am right-handed. Tomás is left-handed, and for his signs everything is the wrong way round, though it is *the same sign*. So:

A file of the new kind begins with a line `notacion 2`. Every other file is the old kind and stays readable for ever, by every command.

* `F` is the strong hand (*fuerte*), `S` the other (*la segunda*). `C` as before. `S  =F`, `=F+200`, `F  =S`.
* Sideways there is no right and left, there is **out** and **in**, for each hand its own: `o` (afuera) and `e` (entre las dos). `d` and `i` are mistakes in new files, except in `mirada`, where they stay.
* The first number of a distance is cm outwards, for each hand. `@mano(x,y,z)` too: outwards for the hand that is written there.
* So a hand and its mirror are written the same.

`read` prints a new file as before, with D for the strong hand and I for the second, and directions with `d` and `i`. With `--zurda` (`read`, `figure`, `motion`) the strong hand is the left one: the whole person mirrored, `mirada` too, rows still D before I.
`--zurda` works for old files too: there D is the strong hand.

## upgrade

`signscore upgrade FILE --out NEW` writes the new kind and prints `42 signs`. Comments, empty lines, order, blanks and everything that does not have to change stay as they are. `read` prints the same for FILE and NEW. A file that is new already is copied and `already 2` printed. A file with mistakes is not upgraded: the mistakes, exit code 1, nothing written.
Where a place is left out, it stays out.
