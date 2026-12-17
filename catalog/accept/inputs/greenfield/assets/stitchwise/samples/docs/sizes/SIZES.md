# Sizes

One pattern, seven heads. The measures are in a table the co-op keeps in a spreadsheet (semicolons, decimal commas):

    size;head;height;flap
    S;52,0;18,5;7,0

`sw knit FILE --sizes tallas.csv --size M` knits the pattern for that size. In the pattern the names of the columns are numbers (centimetres), and every place that takes a number takes a calculation
in which they occur: `cast on fit(head - 4, 12)`, `fitrows(height, 4) rows: ...`, `stitches / 8 times {`.

- `gauge 22 stitches 30 rows` is what we get on 10 cm. This is also what holds when the line is missing. It may be 21.5.
- `fit(cm, m)`: the number of stitches for that width that is a multiple of m and nearest to the exact one. `fit(cm, m, p)`: a multiple of m, and p more. Exactly in the middle: the larger one. At
  least one multiple.
- `fitrows(cm, m)`, `fitrows(cm, m, p)`: the same with rows.
- `stitches` is how many are on the needle at that moment.
- `+ - * / ( )`. Where stitches, rows or times are counted the result must be a whole number, otherwise it is a mistake at that place.
- Calculate exactly. 49.5 cm are 108.9 stitches and not 108.89999.

## Taking away evenly

`dec 8 evenly` in a row: in what is left of the row, 8 times `k2tog`, with plain knit stitches between them, as evenly as it can be. With s stitches left, P = s - 2 x 8 are plain. After the i-th decrease (and before anything
for i = 0) as many plain stitches have been worked as the whole part of i x P / 8; so before the first decrease the whole part of P / 8, before the second the whole part of 2P / 8 less that, and so on to the end, where
all P are used. The number can be a calculation in brackets, `dec (stitches / 12) evenly`, or a plain number.
