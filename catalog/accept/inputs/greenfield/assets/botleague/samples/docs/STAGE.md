# The stage

For the big screen at the final: one game, turn by turn, 60 columns, 14 lines.

    botleague stage GAME [--keys FILE --dump FILE]

Without the two options it is live in the terminal. With them it reads one key name per line from the first file and writes the screen after every
key into the second, each screen followed by a line of 60 `=`. The first screen, before any key, is also written.

Keys: `right` and `left` one turn forward or back, `down` and `up` to the next or previous turn that took a stone (stay if there is none), `home` to the empty board, `end` to the last turn, `q`
to stop. Anything else does nothing, but the screen is still written.

The screen, spaces at the end of a line removed:

    mansaf  X  12
    kunafa  O  11

    5 X O X O X
    ...
      a b c d e

    turn 14 of 87: kunafa move d4 d3, takes e3 d2

Line 1 and 2: name, two spaces, letter, two spaces, stones on the board at that moment. Then the board as in docs/RECORD.md. The last line: `turn 0 of 87` before the first turn; `turn 15 of
87: mansaf passes`; `turn 3 of 87: mansaf put a4 b5`. At the last turn one more line: the result line of the game file. Fewer than 14 lines are filled up with empty ones.
