# `--forgive`

    byexample learn FILE --column raw --into clean --out done.csv --forgive 1

I mistype examples. With `--forgive 1` one example may be wrong, with 2 two. The rule that needs the fewest to be forgiven; with the same number, the cheapest rule; then the earlier rows are forgiven. For each one a line before the cost:

    forgave row 3: you wrote "Ana Suoza", the rule gives "Ana Souza"

In the file I get, the cell has what the rule gives. A saved rule has the line `forgave: 3` after `into:`.
