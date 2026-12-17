# The fastest five anywhere in it

`longrun best FOLDER` looks for the fastest 1, 5, 10 and 21.1 km (21100 m) in **any** place of any run, not from kilometre to kilometre:

     1 km  3:41.2  2026-05-02  from 4.31 km
     5 km  20:07.0  2026-07-11  from 0.00 km
    10 km  -

- Between two points the watch knows nothing: a straight line. A stretch may begin and end anywhere, also between points. (The fastest one always begins or ends exactly at a point. Think about why.)
- Running time, without pauses, as in WEEKS.md.
- Time with one decimal, halves up, worked out exactly. `1:34:07.5` from an hour on. The same time twice: the earlier run, then the earlier place. `from`: where it begins, kilometres with two decimals, cut.
- Damaged files as in DAMAGED.md.

Ten years of runs, a point every second: do not compare everything with everything. `--stats`, last line on stderr: `points looked at: 104233`. Every time a point of a run is looked at for `best` is one (reading the file does not count). Limit: 50 per point of the runs, for all four distances together.

`longrun best FOLDER --year 2025` only that year. `--each`: the best of every year, oldest first, a line with the year alone before each block; years without a run are left out.
