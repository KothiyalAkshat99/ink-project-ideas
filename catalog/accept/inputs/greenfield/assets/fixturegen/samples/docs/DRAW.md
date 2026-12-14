# The draw (who plays whom, in which round)

`fg draw --season DIR --out FILE` writes the draw of every grade and prints one line:

    draw grades=G fixtures=F byes=B

## Round robin (the circle method, exactly)

For a grade, take its teams in teams.csv order. If the count is odd, add `BYE` at the end. Call the list
`arr`, its length m (even). For round r = 1 .. m-1:

- pair i (i = 0 .. m/2-1) is `arr[i]` against `arr[m-1-i]`;
- the home team is `arr[i]` when (r + i) is odd, otherwise `arr[m-1-i]`;
- then rotate: keep `arr[0]`, move the last element to position 1: `arr = [arr[0], arr[m-1], arr[1], ..., arr[m-2]]`.

With `legs` = 2, rounds m .. 2(m-1) repeat rounds 1 .. m-1 in the same order with home and away swapped.

Round r is played on the grade's r-th playable date (docs/SEASON.md). If a grade has more rounds than
playable dates, the draw fails: exit code 2 and

    error: grade C2 needs 18 rounds, has 17 dates

(first such grade in grade order; nothing written).

## Ids and the file

A fixture's id is `GRADE-RR-K`: grade code, round with two digits, and K = 1, 2, ... numbering the real games
of that round in pair order (byes not counted). A team with a bye gets a row with id `GRADE-RR-BYE`, the team
in `home` and `BYE` in `away`.

Columns: `id,grade,round,date,home,away`. Rows in grade order, then round, then K, the bye row last in its round.
