# How I write a scorebook (Tariq, Mozang Gymkhana, December 2025)

One line per thing that happens. This is what I type at the boundary, and the saved book is the same
lines, so a book can be read by a person and replayed by the program.

## The book file (version 1)

```
overs-book 1
match RCCL-2025-A-R04-M2
date 2025-02-09
ground Shadman Oval
competition RCCL Division A
teams Mozang Gymkhana v Ichhra Sports
toss Mozang Gymkhana bat
overs 30
scorer Tariq Hameed
---
innings Mozang Gymkhana
bat Bilal Riaz, Hamza Qureshi
bowl Usman Tariq
1
.
4
wd
...
```

- The header ends at `---`. `overs` is overs per side (30 in Division A and B, 25 in C).
- `innings TEAM` starts an innings. `bat STRIKER, NON-STRIKER` names the openers, striker first.
- `bowl NAME` before the first ball of every over.
- `in NAME` brings in the next batter after a wicket. Nothing else may be typed until the new batter is in.
- `swap` changes the strike by hand (rare: when I know the batters crossed and the notation can't say so).
- `retired NAME` when a batter walks off and doesn't come back that innings. He is not out.
- `end` closes an innings early (match conceded). Normally an innings closes itself: overs done, 10 wickets, or
  the target passed.
- Anything after ` #` is my comment.

## Deliveries

| I type | Means |
|---|---|
| `.` or `0` | dot ball |
| `1` `2` `3` `5` | runs off the bat, run |
| `4` `6` | boundary four, six |
| `4r` | four all run (no boundary) |
| `b1`..`b4`, `lb1`..`lb4` | byes, leg byes (`b4`/`lb4` reach the boundary) |
| `wd` | wide, one run |
| `wd+2` | wide and two run (3 wides); `wd+4` wide to the boundary (5 wides) |
| `nb` | no-ball, one run; the next ball is a free hit |
| `nb+1`, `nb+4`, `nb+6`, `nb+4r` | no-ball hit by the batter: the runs are his |
| `nb+b1`, `nb+lb2` | byes / leg byes off a no-ball |

A scoring shot may carry a zone after `@` (see "Zones" below), e.g. `4@cover`, `1@midwicket`.

## Wickets

A wicket goes after the runs on the same line; with no runs the line starts with `W`.

| I type | Scorecard says |
|---|---|
| `W b` | b Bowler |
| `W lbw` | lbw b Bowler |
| `W c Faisal Ali` | c Faisal Ali b Bowler |
| `W cb` | c & b Bowler |
| `W st Adeel Shah` | st Adeel Shah b Bowler |
| `W hw` | hit wicket b Bowler |
| `W ro striker Faisal Ali`, `1 W ro non-striker` | run out (Faisal Ali) / run out; runs before it count |

Rules I want the program to hold me to, because I make these mistakes at the ground:
- After a caught, the new batter faces the next ball (Laws, 2022). After any other wicket the new batter goes to
  the end of the batter who is out.
- Odd runs actually run (1, 3, 5, `b1`, `wd+1`, ...) change the strike. Boundaries don't. End of over changes it.
- On a free hit (the ball after a no-ball, and still after a wide or another no-ball) only a run out is possible.
  Off a no-ball only a run out; off a wide only stumped, run out or hit wicket.
- A bowler can't bowl two overs running, and no more than a fifth of the overs (6 in a 30-over game).
- A wrong entry is refused with a message and I carry on, like at the ground.

## Scorecard files

`batting.csv`: innings,batter,how_out,runs,balls,fours,sixes (batting order; wides are not balls faced, no-balls are)
`bowling.csv`: innings,bowler,overs,maidens,runs,wickets,wides,noballs (order they came on; runs = off the bat +
wides + no-balls; byes and leg byes are not the bowler's; `wides` = wide runs, `noballs` = how many; a maiden is a
full over with nothing against the bowler; run outs are not the bowler's wicket)
`summary.csv`: innings,team,runs,wickets,overs,byes,legbyes,wides,noballs,penalties (overs like 29.4)
`result.txt`: one line, e.g. `Ichhra Sports won by 4 wickets` or `Mozang Gymkhana won by 12 runs`

## Zones

Our club marks where each scoring shot went, as on the old paper wagon wheel: `fine-leg`, `square-leg`,
`midwicket`, `long-on`, `long-off`, `cover`, `point`, `third-man`.
