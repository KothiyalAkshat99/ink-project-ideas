# A card

A card is stiff paper with eighty columns and twelve places in each. From the top edge: 12, 11, 0, 1, 2 ... 9. It doesn't know what it says. The holes are the fact, the letters are our opinion of them. Please keep that straight in the code and you will be forgiven everything else.

| Character | Holes |
|---|---|
| blank | none |
| 0 to 9 | that one |
| A to I | 12 and 1 to 9 |
| J to R | 11 and 1 to 9 |
| S to Z | 0 and 2 to 9 |
| `&` `-` `/` | 12; 11; 0 and 1 |
| `{` `}` | 12 and 0; 11 and 0 |
| `.` `$` `,` `#` | 3 and 8, with 12; with 11; with 0; alone |
| `<` `*` `%` `@` | 4 and 8, with 12; with 11; with 0; alone |

Over a number field a hole in 11 (we said "an X") in the last column means minus: -350 is `35}`. 12 we never punched for plus.

## A deck

`NAME.deck`: one line for each card, its eighty characters, blanks at the end left off. An empty line is a blank card. Nothing else in the file, cards have no place for remarks. A character that is not in the table, or an 81st column: `FILE:LINE:COLUMN: what`, exit code 1, nothing written. Small letters are read as capitals.

## punchroom punch DATA --layout L --out D.deck

DATA has commas, one card a line, no heading. The layout says where each thing goes, in the order of the commas:

    1-20 name
    21-23 dept number
    30-35 amount signed

* plain: from the left, blanks behind. `number`: digits only, zeros in front. `signed`: the same, and for a minus an X over the last digit. Minus nothing is nothing: `-0` is `0`.
* An empty place in DATA leaves the columns blank, also for numbers.
* Too long for its columns, not a number, too many or too few commas: `FILE:LINE: what`. Columns used twice in the layout, or a card has no such column: the same with the layout's name.

`--number`: cards get numbers in 73 to 80, `00000010`, `00000020` and on. Then a layout can't have those columns.

## punchroom show D.deck --card 3

    card 3 of 12
       ABEL                ...
    12 OOO..
    11 ...O.
     0 .....
     1 O....

The number, what is printed along the top edge (blanks at the end left off), then twelve rows, each with all eighty columns, `O` for a hole and `.` for none. Three places before column 1.

## punchroom read PICTURE

The other way. One or more of these pictures in a file, an empty line between, and out comes the deck. The line along the top is not believed, only the holes.
