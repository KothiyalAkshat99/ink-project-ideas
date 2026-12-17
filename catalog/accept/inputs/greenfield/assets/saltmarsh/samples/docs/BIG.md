# Marshes bigger than the screen

A map may be any size. The screen stays 80 columns and 20 lines of marsh: a window with you in column 40 and line 10 of it
(from 0), except that the window never goes past the edge of the map. A map smaller than the window sits in the top left corner.

Line 22, under the numbers, is for things that come and go. Whatever we put there later, line 21 stays as it is in SCREEN.md.

## Hunger

Every roguelike has it. `hunger` goes up by one a turn; at 400 the run is over (`over: hungry`). The key `e` eats one tuangi from the
basket: 40 less hunger (not below 0), and it is a turn; with an empty basket it is none. Line 22: `hunger 137`.
