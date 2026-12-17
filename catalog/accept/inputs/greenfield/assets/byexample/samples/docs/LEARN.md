# learn

    byexample learn customers.csv --column raw --into clean --out done.csv

The file has a line with names of columns at the top. In the column `clean` I have filled in two or three cells, these are the examples. All other cells of that column get what the rule gives, the rest of the file stays as it is.
Where the rule does not fit a cell stays empty.

Printed:

    1 take word 2
    2 write " "
    3 take piece 1 by ","
    cost 6
    filled 37, not fitting 2: rows 14 20

Row 1 is the first one under the names. If all fit: `filled 39, not fitting 0`. The examples are not counted.

If no rule gives all examples: exit code 2 and one line which says so, and no file.
