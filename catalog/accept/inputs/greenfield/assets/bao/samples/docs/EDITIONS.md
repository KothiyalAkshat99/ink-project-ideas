# When a rule was wrong

It happens. Mzee Juma was right twice (do not tell him), and for Kalah there was a leaflet in the box: corrected/oware.game, corrected/bao.game, corrected/kalah.game.

- New words: the line `edition 2` in a game file; without it the file is edition 1. And the action `take back not all`: like `take back`, but if that would leave the other side without a single seed, nothing is taken at all (the move itself is fine, and `must feed` is looked at after that).
- **A game is played to the end by the rules it was begun with.** A record says so in a line `edition 2` under `game`. The old records have no such line: they are edition 1. That holds for `replay`, `review`, and for going on with `play --save`, whatever GAME says.
- Which file it is, is decided by the name and the edition inside the files of the folder, not by what the file is called. If it is not there: `Oware edition 1 is not in games`, exit 2. New games use the GAME that was given.
- A table (docs/TABLE.md) belongs to one edition. `value` with the table of another one: refuse, exit 2, and say which.
- `bao convert RECORD` looks whether the same moves would have been possible in the newest edition in the folder and would have given the same board after each of them, and the same end. `the same in edition 2`, and with `--out FILE` a record in that edition; or
  `move 14 south a3: different in edition 2`, the first such move, exit 1, and no file.
