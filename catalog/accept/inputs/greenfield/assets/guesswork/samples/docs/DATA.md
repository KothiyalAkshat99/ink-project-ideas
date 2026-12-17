# Rows from a file

    data visits from "../data/visits.csv"

    k ~ roll(0..20)
    share = k / 20
    for v in visits {
      dengue[v] ~ flip(share)
      test[v] ~ if dengue[v] then flip(0.85) else flip(0.04)
      observe test[v] == v.test
    }
    ask share

- The file name is relative to the model. First line of the CSV: names of the columns. `v.test` is the cell: `yes`, `no`, a number, or a word.
- Compared with a cell, a word needs no introduction: `v.place == Bello`.
- `v` itself can be used as an index; it is the number of the row, from 1.
- The models get long, with thousands of rows. `share` has 21 values, whatever the number of rows, and its answer has six correct digits.
- `ask share` prints numbers with a dot the way one would write them: `0.05`, `0.5`, `1`.
