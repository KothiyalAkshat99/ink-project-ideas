# Decks from somewhere else

The computer museum upstate has sent eleven decks. They weren't typed in by my niece, they were READ, on a real reader, and they come as holes.

## NAME.holes

One line for each card, 240 characters: three for a column, hexadecimal, four rows each: 12, 11, 0, 1; then 2, 3, 4, 5; then 6, 7, 8, 9. The first of four is the 8. So `A` is `900` and a blank is `000`. Capitals or small. Another length or another character: `FILE:LINE: what`. Empty lines aren't cards here.

Everything that takes a deck takes one of these. Where a deck is written, the name decides what it becomes. Holes that aren't a character can't go into a `.deck`: `card 7 column 12: 12-5-7 is not a character`, the first one, exit code 1, nothing written. Nothing may be lost, not a hole. On print and along the top edge of a card such a column is a `?`.

With `sort --out DIR` the pockets are the same kind as the deck that went in.

## The other code

The engineers had other keypunches. The same holes, other characters:

| Holes | office | engineers |
|---|---|---|
| 12 | `&` | `+` |
| 3-8 | `#` | `=` |
| 4-8 | `@` | `'` |
| 0-4-8 | `%` | `(` |
| 12-4-8 | `<` | `)` |

`--code engineers` with any command: characters are read and written that way, also in the `.deck` files. Without it, `--code office`. The holes don't care. This isn't a conversion! A `.holes` file is the same file in both.

A character of the other code in a `.deck` is an error like any other, but do say it: `FILE:LINE:COLUMN: ( is engineers`.

## punchroom odd D.holes

Every column whose holes aren't a character, `card 7 column 12: 12-5-7`, rows from the top. At the end `3 in 2 cards`, or `nothing odd`.
