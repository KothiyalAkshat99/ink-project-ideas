# How we write a pattern

A text file, one thing on a line, `#` starts a comment.

    pattern Gorro Illimani
    worked round
    cast on 84
    20 rows: [k2, p2] to end
    12 rows: k to end
    row: [k5, k2tog] to end
    row: k to end
    bind off

- `worked round`: we go round and round and always see the right side. `worked flat`: back and forth; rows 1, 3, 5 ... are right side (RS), rows 2, 4, 6 ... wrong side (WS). Without the line it is round.
- `cast on 84` puts 84 stitches on the needle. `bind off` takes off all that are there.
- `row:` is one row, `20 rows:` twenty times the same. Rows are counted from 1 without the cast on.
- In a row, with commas between: `k`, `k3` (three of them), `[ ... ] x4`, `[ ... ] to end`, `k to end`. Brackets can stand in brackets.
- `to end` repeats until the needle is empty. It must come out exactly.
- The stitches are in a file of their own, `stitches/taller.st`: `uses` is how many stitches it takes from the left needle, `makes` how many it leaves on the right one. `k2tog` uses 2 and makes 1.
  Its name may end in a number or contain one; a stitch that is in the file is that stitch, so `k2tog` is not `k2`, and `k2tog3` is three of them. A name that ends in a digit takes its number as `c2 x3`.

## `sw knit`

`sw knit patterns/first/gorro.punto` does it stitch by stitch and prints what the hands do:

    cast on 84
    row 1 RS 84 -> 84: k2 p2 k2 p2 ...
    row 33 RS 84 -> 72: k5 k2tog k5 k2tog ...
    bind off 72

Every row with its number, its side, the stitches before and after, and its stitches in the order in which they are worked; equal neighbours together with their number, always as far as they go
(`k10`, never `k5 k5`). A stitch whose name ends in a digit gets an x before the number: `c2x3`. (We do not have one yet.)

In every row every stitch on the needle must be used. If it does not come out, the program says in which row and how many are missing or too many, and knits nothing.

The stitch file is `--stitches FILE`, and `stitches/taller.st` when I do not say.
