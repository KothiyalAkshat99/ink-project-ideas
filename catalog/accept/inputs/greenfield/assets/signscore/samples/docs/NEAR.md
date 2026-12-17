# What does it look like?

A dictionary that starts with a Spanish word is for hearing people. I see a sign and want to know what it is.

`signscore near FILE NAME [--count K]` (K is 10) prints the signs of the file that look most like it, the sign itself left out: distance, tab, name, nearest first, the same distance by name (character codes). `near FILE --like OTHER NAME`
takes the sign from another file.

The distance is a whole number. From every hand we look at two postures: the first and the last. For each:

* hand: the differences of the five numbers of data/hands.txt, each × 2;
* fingers and palm: the directions as numbers (docs/NOTATION.md), the differences in x, y, z, each × 6;
* place: the differences in cm in x, y, z, rounded first to whole cm (a half away from 0).

All added up, without signs. A hand that is not there is like a resting hand (docs/FIGURE.md), and 40 is added if one sign has that hand and the other has not.
Then the time: the difference of the lengths in ms divided by 50, rounded down for each sign first. The face is not counted. I know.

## Stars

`signscore level FILE` prints for each sign, in the order of the file, name, tab, how difficult it is: 1, and one more for each that is true: both hands are written and neither is a mirror; a `C` line; more than three lines `read` would print for one hand; more than one hand name
in one hand. `--write` puts it into the file, as a line `  * 3` right under the name (an old one is replaced). Such a line means nothing to the other commands.
