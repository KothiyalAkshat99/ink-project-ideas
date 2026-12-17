# The cup

`cup.txt` in a folder of its own:

    cup open-day-2026
    game siga
    seed 515
    limit-ms 1000
    seeding ../../seasons/spring-2026      places 1, 2, 3 ... are the numbers 1, 2, 3 ... in the draw
    guests ../../bots/shay                 they come after the last one of the season, left to right

`botleague cup cups/open-day-2026` plays it and prints it.

**The draw.** The size is the next power of two, N. Round one pairs number k with number N+1-k. Who has no opponent has a bye and is through. The winners stay where the better number of their pair
would have been: round two pairs k with N/2+1-k, and so on. So 1 and 2 can only meet in the final.

**A pairing.** Two games. The better number goes first in game 1, the other one in game 2. One point for a win, half for a draw. Level after two: single games, the better number first in game 3, the
other in game 4 and so on, until somebody wins one. Still nothing after game 6: the better number is through.

The seed of a game is the CRC-32 of `SEED/ROUND/GAME/FIRST/SECOND`, e.g. `515/1/2/shay/mansaf`.

**What it prints**, round by round, pairings in the order of the draw (first the one that sits where number 1 started, then where number 2 started, and so on):

    round 1
    1 mansaf - bye
    4 zaatar 1.5 - 0.5 falafel 5
    round 2
    ...
    winner mansaf

The points with one digit after the dot, all games of the pairing together. The better number is always on the left.
