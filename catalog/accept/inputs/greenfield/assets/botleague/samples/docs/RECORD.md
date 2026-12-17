# The game file

    game siga
    first mansaf
    second kunafa
    seed 4711
    1 put a1 b2
    2 put d4 d5
    ...
    12 put e1 e2
    13 move c2 c3
    14 move d4 d3 takes e3 d2
    15 pass
    ...
    result 1-0 stones 7 1

Turns are numbered from 1, odd ones are the first player's. Squares after `takes` in the order of the alphabet. The result: `1-0`, `0-1` or `1/2-1/2`, why, and the stones of first and
second player at the end. `stones` is the only reason for now.

# The board as text

    botleague board GAME --at 14

prints the board after that turn; without `--at` after the last one. First player's stones `X`, second's `O`, empty `.`, an empty c3 `+`:

    5 X O X O X
    4 O . O X O
    3 X O + O X
    2 O X O X O
    1 X O X O X
      a b c d e
