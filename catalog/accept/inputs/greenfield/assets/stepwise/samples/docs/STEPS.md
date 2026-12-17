# What is it doing?

`step steps FILE` runs a program and prints every step, columns separated by tabs: the number of the step, the line, what happened.

    1	2	price = 12.5
    2	3	total = 0
    3	4	round 1 of 3
    4	5	total = 12.5
    ...
    9	4	done
    10	7	says: You pay 37.5 cedis

A step is one instruction:

| instruction | what happened |
|---|---|
| `set` | `total = 12.5`, `basket[2] = 9` |
| `say` | `says: ` and the line |
| `ask` | `hears: 5, n = 5` |
| `if`, `otherwise if`, `while` | `yes` or `no`, each time the condition is looked at |
| `repeat` | `round 2 of 3` each time a round begins, `done` when there are no more |
| `for each` | `x = 4` each time, `done` when there are no more |
| `add` | `basket has 4` (things, after it) |

`otherwise` and `end` are no steps. Values as in lists, so texts have quotes: `name = "Esi"`. If what happened is longer than 60 characters, the first 57 and `...`.

A mistake while it runs: the steps until then, then the mistake. `--input` as with `run`.
