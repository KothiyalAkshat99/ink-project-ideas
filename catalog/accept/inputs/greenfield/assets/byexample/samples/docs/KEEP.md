# Keeping a rule

`learn ... --save rules/names.rule` writes the rule into a text file:

    column: raw
    into: clean
    1 take word 2
    2 write " "
    3 take piece 1 by ",", first 3, BIG

The steps look as in docs/STEPS.md: the part, then the cut, then the letters, with a comma in between. In a text `\"` is a quotation mark and `\\` a backslash. I can change it by hand, the numbers do not matter then. Lines that begin with `#` are mine.

    byexample apply rules/names.rule tomorrow.csv --out done.csv

fills the column `clean` in every row, also where something is already in it. If there is no such column it becomes the last one. It prints the line `filled ..., not fitting ...` as learn does; a cell where the rule does not fit is left empty.

A rule file with a line that cannot be read: exit code 2, with the number of the line.
