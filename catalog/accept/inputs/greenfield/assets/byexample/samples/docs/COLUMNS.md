# From several columns

    byexample learn FILE --column first --column last --column unit --into badge --out done.csv

A step then says where it takes from: `take word 1 of "last" > piece 2 by "-", BIG`, with the name of the column after the first part. It costs nothing extra. With only one `--column` nothing changes, no `of`. In the rule file `column:` stands once for each.

# A recipe

    byexample apply RULE RULE RULE FILE --out done.csv

does one rule after the other, and a later one can take from a column that an earlier one has filled. The line `filled ...` for each. A column that a rule needs and the file does not have: exit code 2 with its name, and no file. The order of the columns in the file does not matter.
