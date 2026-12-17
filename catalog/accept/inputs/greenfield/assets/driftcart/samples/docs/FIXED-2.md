# physics 2

after four months i know what is wrong with the feeling. gas is too strong, drifting is not worth it, walls cost nothing. these numbers of FIXED.md change, everything else stays:

| | physics 1 | physics 2 |
|---|---|---|
| gas | 131 | 118 |
| steering | 400 | 380 |
| steering while drifting | 560 | 600 |
| keep on the road | 192 | 184 |
| keep drifting | 245 | 248 |
| charge for the small and the big boost | 40, 90 | 30, 75 |
| boost from them | 25, 60 | 30, 80 |
| at a wall | -(v >> 1) | -(v >> 2) |

from now on everything drives with physics 2: drive, trial, race, net, bots. **but**: a ghost is somebody's best day. Rafa's 0:29.80 was driven with physics 1, and it stays 0:29.80, and i want to race against it.

- new ghosts and logs say it: a line `physics 2` (ghosts: after `name`; logs: after the seed, and after `wait` if there is one). without the line it is physics 1, all the old ones have none.
- `ghost`, `trial --against` and `replay` drive a ghost or a log with its own physics.
- `--physics 1` for `drive`, `trial` and `race`: like before, for an evening. what is written down then has `physics 1`.

## all together

`race TRACK --keys mine.keys --ghosts a.ghost,b.ghost`: ghosts race along. each with its own physics, they touch nobody and nobody touches them, no boxes for them. they are in the results as `Rafa (ghost)`, together with the karts by time (same time: karts first; not finished: at the end, karts first). the race ends when all karts and ghosts have finished or all keys are used up.
