# The end of the game, for certain

At the end there are seven seeds left and two people who each think they win. One can know it. `bao table GAME --seeds N --out FILE` works out every position with at most N seeds in the holes, once and for all.

**The value** of a position: how many more seeds than the other one the player to move can be sure to get *from here on*, if both play perfectly and as long as they like (-3 if it is three fewer). What is in the stores already does not matter. When the game is
over everybody takes their own side. If the two can go round for ever without anybody being able to force more, nobody gets anything more for that: it is worth what was taken until then.

`bao value GAME POSITION --table FILE` prints `value 3 best a2`: the first move, in the order of `bao moves`, that keeps this value. If it is over: `value -2 over`. With more seeds than the table has: `too many seeds`. A file may hold several positions with `---` between them, then one line each.

Backwards is the way: from few seeds to many, and among those with the same number from the positions that are decided to those that lead there. `--stats` prints on the last line of stderr

    stats: moves=1234 looks=5678

`moves`: how often a move was carried out on a board. `looks`: how often the value of a position was worked out, every time counts again. For Oware with 7 seeds (50388 positions) I want fewer than 500000 moves and fewer than 1400000 looks. My first try at school went over all of them again and again
until nothing changed any more, that was more than a million and a half.

Games with `win last` have no table; say so, exit 2.
