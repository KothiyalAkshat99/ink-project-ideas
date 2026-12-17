# Many of the same

    for p in 1..5 {
      sick[p] ~ flip(0.1)
      fever[p] ~ if sick[p] then flip(0.8) else flip(0.05)
    }
    for who in ana, beto, carla {
      ...
    }

Inside, `p` is a number or a word; `sick[p]`, `sick[p - 1]`, `sick[3]`, `sick[ana]` are names like any other. Two indexes: `bed[r, c]`. `for` inside `for` is fine. Conditions that only depend on
such a `p` are decided first, so `if p == 1 then flip(0.1) else if sick[p - 1] then ...` never looks for `sick[0]`.

    how_many(p in 1..5: sick[p])      a number
    any(p in 1..5: sick[p])           yes or no
    all(p in 1..5: sick[p])           yes or no

# Tables

    fever ~ table(dengue, age) {
      yes, child: flip(0.9)
      yes, adult: flip(0.7)
      no, *: flip(0.1)
    }

Columns are expressions, rows are tried from top to bottom, the first that fits counts, `*` fits everything. What stands right of `:` is a distribution.

A row I did not write counts as `flip(0.5)`. When I do not know, I do not know.
