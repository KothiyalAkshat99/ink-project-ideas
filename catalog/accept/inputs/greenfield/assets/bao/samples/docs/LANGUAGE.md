# Games in a file

Everybody plays it differently and everybody is right. So the rules do not belong into the program. A game is a text file, `games/oware.game`, one statement on a line, `#` starts a comment.

    game Oware                     its name
    board 1 x 6                    rows for each player, holes in a row
    seeds 4                        in every hole; or single ones: seeds a1=2 a5=6, the others are empty
    store yes                      sowing also drops a seed into the player's own store, after the last hole on the own side (`no` if it is not said)
    skip start                     with many seeds, the hole they came from is skipped; without this line it gets one too
    end empty side                 it is over as soon as one of the two has no seeds in their holes (after any move)
    win most                       more seeds wins, everybody takes their own side at the end

It is always over when the player to move has no move, and when the same position comes for the third time.

**Sowing** in a game with one row goes round the whole board: own holes a1 to the last, (own store,) their a1 to the last, own a1 again. That is `right`. `left` is the same way backwards. The other player's store is never sown into.

## Moves

    move any: from own; right; must feed; then harvest

After the colon, with `;` between them: from which holes (conditions, see below; there must be at least one seed); which way, `right`, `left` or `either`; `must feed` if one
has to leave the other side at least one seed; and `then RULE`, what happens at the last seed.

There may be several `move` lines. They are tried from the top, and **the first kind that has any possible move is the only one that counts**: what comes later is not allowed as long as something above it is possible.

With `either` a move is written with its direction, `a3>` right and `a3<` left.

## Rules: where the last seed falls

    rule harvest
      theirs has 2 or 3: take back

Under `rule NAME`, indented, lines CONDITIONS`:` ACTION. The first line whose conditions all hold is done, the others not. If none holds: `stop`.

| condition | |
|---|---|
| `own`, `theirs` | whose hole it is |
| `store` | it fell into the store; none of the other conditions ever holds there |
| `empty`, `full` | nothing was in it before this seed, or something was |
| `has 3`, `has 2 or 3`, `has 2 to 5`, `has 4 or more` | what is in it now |
| `opposite full`, `opposite empty` | the hole on the other side of the table |
| `a3` | exactly this hole of the player's own |
| `not` before any of them | |
| `else` | always |

| action | |
|---|---|
| `stop` | the turn is over |
| `again` | the same player moves again |
| `go on` | take up everything in this hole and sow it on, the same way, starting in the next hole (this time no hole is skipped); then the rule is looked at again |
| `take` | this hole into the own store |
| `take opposite`, `take both` | the hole opposite, or both |
| `take back` | this hole, then the one before it if it fulfils the line as well (`empty` and `full` are not asked again), and so on until one does not |

After taking, the turn is over. In the `from` part the conditions are about the hole as it is before the move. **A move that goes on more than 200 times is not a move.**

## When the file is wrong

`games/mine.game: line 7: ...` on stderr, the line and what is wrong with it, exit 2. Unknown words, a `then` without its rule, a hole that does not exist.

## What uses it

`bao play GAME` with the file; without GAME it is Oware as always. `bao moves GAME POSITION` prints what is possible, in one line, holes in order, `>` before `<`; `none` if nothing is. A POSITION is a
record, or a file like this:

    south a 4 4 0 5 5 5
    south store 0
    north a 5 4 4 4 4 4
    north store 0
    turn north

Both rows from the player's own left. `bao replay RECORD` looks for the game by its name in the folder `games/`, or the one given with `--games DIR`.
