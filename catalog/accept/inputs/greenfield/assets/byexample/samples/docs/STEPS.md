# What a rule is made of

A rule is a list of steps. Each step writes something, one after the other, and that is the new cell.

    1 take word 2
    2 write " "
    3 take piece 1 by ",", Capital

**take** a part of the cell:

| part | what it is | costs |
|---|---|---|
| `all` | the whole cell without the spaces at both ends | 1 |
| `word 2`, `word 1 from the end` | words are what stands between spaces | 2 |
| `number 1`, `number 1 from the end` | digits that stand together | 2 |
| `piece 3 by "-"`, `piece 1 by "-" from the end` | the cell cut at every `-`, spaces around the pieces do not count, empty pieces do not exist | 3 |

Numbers go from 1 to 9. The sign of a piece is any one sign that is not a letter, a digit or a space. A cell without that sign has no pieces by it.

After the part there can be:

- `first 3` or `last 3`: so many signs of it, 1 to 9. If the part has fewer, the step does not work for this cell. Costs 2 more.
- `small`, `BIG` or `Capital`: small letters, capital letters, or the first sign big and the rest small. First cut, then change. Costs 1 more.

**write** `"text"`: the same for every cell. Costs 1 for every sign and space, 4 for every letter or digit.

If one step does not work for a cell, because it has no word 3, the rule does not fit this cell.

# Which rule

The cheapest one that gives all examples exactly. That is all the magic. If there are several cheapest ones that behave differently for other rows, take any, I will notice.

