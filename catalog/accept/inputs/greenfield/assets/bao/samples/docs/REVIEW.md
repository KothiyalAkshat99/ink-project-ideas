# After the game

`bao review RECORD --depth N`: every move that was not the best, as docs/THINK.md counts it (a move that is worth as much as the best is fine, also if it is not the first):

    12 north a4 -3, best a1 2
    south: 24 moves, 0 not the best, 0 given away
    north: 23 moves, 1 not the best, 5 given away

-3 is what the move was worth for the one who made it, then the best one (the first) and what that was worth. `given away` is the sum of the differences.

`--worst 3`: only the three with the largest difference, the largest first, equal ones in the order of the game; the two last lines stay as they are.

`--puzzles 4`: instead of all this, the positions of the game in which **one** move is better than every other by at least 4, as position files, `---` between them, before each a comment:

    # after move 11: one move is better than all others by 5
