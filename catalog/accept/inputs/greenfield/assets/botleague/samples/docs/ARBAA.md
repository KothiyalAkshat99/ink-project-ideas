# Arbaa, four in a row

For the first-years. Seven columns, 1 to 7, six rows. Turn by turn a disc falls to the lowest free place of a column. Four of your own in a row, across, up
or diagonal: you have won at once. Board full: draw.

- the bot hears `game arbaa first 4711` and answers `ready`; turns are `drop 4`. No passing.
- `end win 4 0` / `end loss 0 4`; after a draw `end draw 0 0`
- in the game file `1 drop 4`, at the end `result 1-0 four 4 0` or `result 1/2-1/2 full 0 0`. The faults are the ones of siga, with `0 0` for the stones
- `botleague board` shows X for the first player, O for the second, `.` for empty, row 6 on top, and the numbers 1 to 7 underneath:

      6 . . . . . . .
      ...
      1 . . X O . . .
        1 2 3 4 5 6 7

- a season or cup says `game arbaa`. In `bot.txt` a line `games siga arbaa` says what a bot can play; without that line it plays siga only. A bot in a season
  whose game it cannot play: refuse to start, and name the bot
