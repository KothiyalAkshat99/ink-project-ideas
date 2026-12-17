# The sorter

It's the machine people came in to watch. It looks at ONE column. Cards go through with the 9 edge first, one brush feels along the column, and the first hole it meets decides the pocket: 9, then 8, and so down to 1 and 0. A card without one of these goes to R, the reject pocket. The holes 12 and 11 it doesn't feel, that switch is off. So `A` is a 1, and `#` is an 8.

With the zone switch on it feels only 0, 11 and 12, in that order, and all others go to R.

Cards never pass each other. In a pocket they lie in the order in which they came.

## punchroom sort D.deck --column 21 --out DIR

Each pocket that has cards is a file: `9.deck`, `0.deck`, `R.deck`, with `--zone`: `12.deck`, `11.deck`, `0.deck`, `R.deck`.

## punchroom sort D.deck --field 21-23 --out S.deck

What the operator did: one pass for each column, beginning with the LAST one. After each pass she picks the pockets up, R first, then 0, 1 to 9.

`--letters`: two passes for each column, first the digits as above, then the zones: R first, then 12, 11, 0. So names come out with blank first, A before Z, the digits 1 to 9 before A, and a zero between R and S. That's no bug. That's how the city directory looked.

It tells what it did:

    column 23: R 1, 0 4, 3 7
    column 23 zone: R 10, 12 2
    2 passes, 24 cards, 4 minutes

Pockets in the order she picks them up, only those with cards. 650 cards a minute, each pass rounded up to whole minutes, and one minute more for picking up. So a pass of 12 cards is 2 minutes.

## punchroom merge A.deck B.deck --field 21-23 --out M.deck

The collator. Both decks are in order in this field already, and it takes the lower card each time, the one from A if they're equal. It reads digits like the sorter, all columns of the field, the left one counts most, and what would go to R is lower than 0. If one isn't in order it stops: `A.deck: card 17 is out of order`, exit code 1, nothing written. The first such card, A before B.
