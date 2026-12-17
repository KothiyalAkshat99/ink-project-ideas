# Many games at once

`botleague run SEASON --workers 8 --shuffle 3`

- eight games at a time; `--shuffle S` starts them in a mixed-up order that depends on S
- `results.csv` and every game file are the same, byte for byte, whatever the two numbers are
- every game gets the bots as they were handed in. Some of them keep notes in their own folder while they play. Whatever a bot writes there is gone for the
  next game, and the folders in `bots/` are never changed
- `--stats` prints at the end on stderr `stats: games=56 most_at_once=8`

If it is stopped in the middle, `run` again plays only what is missing. To try it: with `BOTLEAGUE_STOP_AFTER=k` in the environment the program dies (exit code 75) as soon as the k-th
game of this run has been written.
