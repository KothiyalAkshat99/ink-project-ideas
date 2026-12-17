# The screen

    byexample edit FILE --column raw --into clean

    phones.csv  raw > clean  2 examples  cost 12
     *  1  (81) 98812-4471                      +55 81 98812 4471
     *  2  (81) 3421-9090                       +55 81 3421 9090
    >   3  (87) 99614-0032                      +55 87 99614 0032
     ?  4  ramal 214

- First line as above. Without any example: `0 examples  no rule`; if no rule gives all examples: `3 examples  no rule`. Then no cell has a result except the examples.
- Then 12 rows. `>` where I am. `*` an example, `?` the rule does not fit. The number of the row, 3 wide. Two spaces, the old cell, 30 wide, longer ones cut. Two spaces, the result. No spaces at the end of a line.
- If there are more than 12, the list moves only as far as it has to, so that the row I am on is visible.

Keys: `down`, `up`, `type TEXT` (this is what the cell should be, it becomes an example, an old one is replaced), `clear` (no example any more), `save`, `quit`. In the real terminal: arrows, Enter to type and Enter to finish, Delete, s, q.
Examples are the cells that are filled when the file is opened. `save` writes the file with all results, as `learn --out` would, over FILE or to `--out`.

`--keys FILE` takes one key per line from a file, `--dump FILE` writes every screen into a file: the first before any key, one after each key except quit, each with a line `---` after it.
