# The screen

80 columns. Twenty lines of marsh, then one line of numbers:

    turn 37 | tide 4 rising | depth 1 | cold 3 | basket 5 | home 12
    turn 210 | tide 7 rising | depth 3 | cold 22 | basket 9 | home 0 | over: swept

A square shows the first of these that is there: `@` you, then whatever lives there, then water (`~` depth 1 or 2, `≈` deeper),
then the ground. A bed with nothing left looks like mud.

Maps are 80 x 20 for now.

`saltmarsh play MAP [--maps DIR] [--seed N] --keys FILE [--screen FILE]`: MAP is the name of a map in the folder `maps/`
(`aramoana` for maps/aramoana.map), or in DIR. The keys come from the file, spaces and line ends do not count, `#` starts a comment.
`--screen` writes the last screen to a file, without it the screen is printed. Blanks at line ends are left out. Without
`--keys` you play.
