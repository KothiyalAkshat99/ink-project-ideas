# Sweeps

    brewkin sweep clock.net --set k3=0.1..10/5 --set A=1,2,4 --until 40 --show "max B" --show "at B 0.5" --show "end C"

- `k3` is the rate constant of the third reaction of the file (a line with `<->` counts as two), a name is an amount at the beginning.
- `a..b/n`: n values from a to b, each the same factor from the last one; `a..b/n+` the same distance. Or a list with commas.
- Every combination, the first `--set` changes slowest. A line each, tabs: the values set as I wrote or as `%g`, then for each `--show`, as in the table, with six digits.
- `max X`: the greatest amount of X between 0 and the end, `time X`: when that is, `at X v`: when X reaches v for the first time (from below or from above), `-` if never, `end X`: at the end. They must be right to a thousandth, also if the peak lies between two steps of the program.
- First line: names of the columns, `k3`, `A`, `max B` and so on.
