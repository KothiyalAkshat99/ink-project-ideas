# When a bot misbehaves

It loses that game, nobody else loses anything, and the league goes on. The reason is in the game file and in results.csv, with the stones as they lay at that
moment:

| reason | what happened |
|---|---|
| `illegal` | the answer is not a legal turn, or not a turn at all, or it passed although it could move |
| `silent` | no complete line within `limit-ms`; for `ready` a bot has `start-ms` (10000 if the season does not say) |
| `died` | its program is gone before the answer came. What it had already sent as a complete line still counts. Also if it cannot be started |
| `noise` | a line longer than 200 bytes, finished or not |

Good to know:

- Thinking aloud (`#`) is fine, at most 100 such lines per answer, more is `noise`. It does not stop the clock.
- stderr is the author's business. Read it, throw it away. A bot may write as much as it likes there.
- The turn that failed is not in the game file. The last line is `result 0-1 silent 5 4`.
- If a game has not begun when it happens (nobody has been told `go`), the stones are 0 0. First player and second player are asked `ready` one after the other, first player first; if the first
  one fails there the second is not asked.
- After a game everything that bot started is gone, also the things it started itself. A bot that is not finished one second after `end` is killed.
- In the next game it gets a new chance.
