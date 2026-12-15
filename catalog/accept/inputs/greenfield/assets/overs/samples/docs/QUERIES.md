# The questions I want to ask the books (Tariq, February 2026)

At the league meeting people ask "who got the most runs against Ichhra?" or "who bowls the death overs
best?" and I end up adding numbers on paper. I want one small query language over a folder of books.
This is what I'd like to type; the program may be stricter, but not looser.

    batting|bowling [where COND {and COND}] [by FIELD {, FIELD}] show COLUMN {, COLUMN} [sort COLUMN [asc|desc]] [top N]

A query may run over several lines (I keep the long ones in .q files).

Conditions: `FIELD = VALUE`, `!=`, `<`, `<=`, `>`, `>=`, `FIELD between A and B` (both ends included),
`FIELD in (A, B, ...)`. Text values in single quotes, dates as 2025-03-02, numbers bare.

Fields about the match: `season` (the year), `date`, `ground`, `competition`, `team`, `opponent`, `match`.
For batting `team` is the batting side; for bowling it is the bowling side.
Fields about the ball: `over` (1 to 30, as we call them), `innings` (1 or 2), `bowler` (batting queries),
`batter` (bowling queries).

`by` groups the rows (default: by player). Allowed: player, team, ground, season, competition, opponent, over.

Batting columns: player, team, inns, runs, balls, outs, fours, sixes, avg, sr.
Bowling columns: player, team, balls, overs, runs, wkts, wides, noballs, econ, avg, sr.
Group fields may be shown too.

What the numbers mean (same as my scorecards):
- balls faced: legal balls and no-balls, not wides; runs: off the bat only.
- outs: times the player was out on a ball that passes the conditions (run out as non-striker included;
  `retired` is not out).
- inns: innings he batted in, in the matches that pass the match conditions (ball conditions don't change it).
- bowling runs: off the bat + wides + no-balls; wkts exclude run outs; wides = wide runs; noballs = how many.
- avg = runs / outs (batting), runs / wkts (bowling); sr = runs x 100 / balls (batting), balls / wkts (bowling);
  econ = runs x 6 / balls. Two decimals, halves rounded up; `-` when there is nothing to divide by.
- With ball conditions, a player who faced (or bowled) nothing that passes them is left out.
- `sort` without asc/desc is ascending; ties go in group order (names A-Z). Without `sort`, group order.

Errors must say the line and column where the query goes wrong, e.g. `line 2, column 16: unterminated string`.
Examples I tried on paper:

    batting where season = 2025 show player, team, runs, balls, outs, avg, sr sort runs desc top 10
    bowling where over between 26 and 30 show player, balls, runs, wkts, econ sort wkts desc top 5
    batting where team = 'Mozang Gymkhana' and bowler in ('Ali Qureshi', 'Imran Cheema') show player, runs, balls, outs
