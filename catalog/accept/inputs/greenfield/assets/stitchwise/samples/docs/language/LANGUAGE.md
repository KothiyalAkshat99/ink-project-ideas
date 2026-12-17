# More words

| written | means |
|---|---|
| `let onda = k1, yo, k2, kdd, k2, yo` | a name for some stitches; from then on `onda` can stand where a stitch can |
| `5 times {` ... `}` | the lines between are done five times. `{` at the end of the line, `}` alone on its line. Can stand inside each other |
| `k to last 3` | repeats until 3 are left. `[ ... ] to last 3` too |
| `onda x3`, `onda to end` | like brackets |

A name must be given before it is used, must not be a stitch or a name that is there already. Names are letters, digits and `_`. If `k2` is neither a stitch nor a name, it is k twice.

## Mistakes

One line on the error output, exit code 2, nothing on the output. Only the first mistake, reading the file from the top as the knitter does (so a mistake in the third round of `5 times` is found in the third round):

    patterns/x.punto:9:14: row 33: k2tog needs 2 stitches, 1 left of 84

File, line, column, and when it happens inside a row, the number of the row. The column is one character, from 1.

| mistake | the column is that of |
|---|---|
| a stitch or name nobody knows | its first letter |
| a missing comma | the thing before which it is missing |
| `[` never closed | that `[` |
| `x0` | the 0 |
| a name that is taken | the name after `let` |
| `}` without `{` | the `}` |
| `{` without `}` | the `{` |
| more stitches in the row than on the needle | the stitch that finds none left, where it stands in the row; inside a name, where the name stands in the row |
| `to end` or `to last` that does not come out | the thing that is repeated |
| stitches left over at the end of the row | the first letter of the row's line |
| a first word that is nothing | that word |
| no cast on before the first row | the first letter of the line |

## Motifs in their own file

`use onda from motivos.punto` takes the name `onda` out of another file, found next to the pattern. There only the `let` lines count; they may use names given before them in the same file.
A name that is not in there is a mistake at the name after `use`.
