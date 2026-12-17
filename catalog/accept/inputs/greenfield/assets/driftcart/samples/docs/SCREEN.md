# the screen

in the terminal, my kart always in the middle: 61 tiles wide, 19 high (30 to each side, 9 up and down). outside of the map is wall. start letters are road `.`.
the kart is one of `>` `\` `v` `/` `<` `\` `^` `/`, the nearest of the eight directions, beginning right, then right-down, down, and so on. under it one line:

    lap 1/3 | gate 2 | 96 km/h | 0:12.35 | at 23.41,5.02

gate is the next one, `=` if it is the finish. km/h is speed x 600, rounded down. time is minutes:seconds.hundredths (tick / 60), cut off, and stops when the race is over. `at` with two decimals, rounded. no blanks at line ends.

`driftcart drive TRACK` with the arrow keys, 60 ticks a second as good as a terminal can. `--keys FILE` drives by a key file instead, without waiting, and prints the last screen, `--at T` the one after tick T.

`--film N` prints the screen after every Nth tick, with a line `----` between two of them. for the group.
