# Eight at once

`bao think ... --workers 8`: the thinking is shared among eight goroutines. `--workers 1` is one after the other. And then:

- **The answer is the same.** Same move, same value, with 1, 2 or 8, on my laptop and on the one processor of the old office machine, every time. The rule of docs/THINK.md, the first of the equal ones, does not say "the first that was finished".
- Cut off what cannot matter. `--stats` prints `stats: moves=1234` on the last line of stderr, moves carried out on a board by all of them together; notes/slow.txt says how many are all right.

When one of them knows something, the others may use it. But a bound is not a value: "not better than 5" and "5" look the same in a variable.
