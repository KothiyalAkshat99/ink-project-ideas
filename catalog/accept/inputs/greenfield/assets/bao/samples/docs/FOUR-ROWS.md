# Four rows

Bao la kiswahili: two rows for each player, eight holes, and a hand full of seeds that are not on the board yet. Mzee Juma says no computer has ever understood it. games/bao.game is what he showed me, in these words.

    board 2 x 8                    a1 to a8 is the front row, next to the other player; b1 to b8 behind it, b1 behind a1
    hand 22                        seeds in the hand of each player at the start
    house a5                       each player's nyumba
    win last                       who cannot move has lost; seeds are not counted
    lose front empty               who has nothing in the front row has lost, looked at after every move (if both have nothing: the one who should move now)

**Sowing** with two rows stays on the own side: `right` is a1 to a8, then b8 to b1, then a1 again; `left` the other way. `front` and `back` are conditions for the own rows. `opposite` is only about front holes,
for a back hole neither `opposite full` nor `opposite empty` holds.

**The hand.** A `move` line that begins with `put 1 in` (instead of `from`) is for a player who still has seeds in the hand, and then only such lines count; `from` lines are for an empty hand.
The conditions are about the hole before the seed is put in.

    move namua: put 1 in front full opposite full; capture; then kula
    move takata: put 1 in front full not house; either; then takata
    move nyumba: put 1 in house; take 2; either; then takata

With a direction, the seeds of the hole (the new one too) are taken up and sown, beginning in the next hole; `take 2` takes up only two of them (or what there is). `must capture` in a `from` line: only if the very first sowing ends with the action `capture`.

**Capture**, as an action or in a `put` line: take everything out of the hole opposite and sow it on the own side, starting **in** a corner of the front row, the kichwa: from a1 to the right, or from a8 to the left.
From which, is decided by the hole where the capture happens:

- in a1 or a2: a1, to the right; in a7 or a8: a8, to the left. (On another board: the first two and the last two holes.)
- otherwise the way one is already going: right means from a1, left from a8. At the beginning of a move, in a `put` line, the player chooses, `>` or `<`; in the outer holes there is only the one.

Whichever way it went, that is the way from then on.

After it the last seed falls somewhere and the rule is looked at again. The action `capture` with nothing opposite is `stop`.

**The house.** The condition `house` holds for the player's own house hole as long as it has never been emptied: taken up whole, or captured by the other one. `take 2` does not end it. After that it is a hole like any other.
`choose` is an action: the player may stop there or go on. A move that comes to such a choice is written in two ways, `a6>` stops, `a6>*` goes on (at every choice of that move).

On the board: `b` rows behind the `a` rows, `hand 22` at the end of each a-row (stores only where seeds are counted), the house with a `*` as long as it is one:

    north   8    7    6    5    4    3    2    1
      b     0    0    0    0    0    0    0    0
      a     0    2    0    7*   1    1    0    0    hand 21
      a     0    0    0    0    6*   2    0    1    hand 21
      b     0    0    0    0    0    0    1    1
    south   1    2    3    4    5    6    7    8

Over: `over: south wins`; the third time the same position: `over: nobody wins`. In a position file also `south b 0 0 ...`, `south hand 22`, `south house yes`.

## tell

`bao tell GAME POSITION MOVE`, for when he does not believe me:

    $ bao tell games/bao.game game7.rec 'a5<'          (from the board above, south to move)
    put 1 in a5
    capture 1 from their a4, sow from a8 left
    last in a8
    go on with 2 from a8
    last in a6
    capture 1 from their a3, sow from a8 left
    last in a8
    stop

    north   8    7    6    5    4    3    2    1
      b     0    0    0    0    0    0    0    0
      a     0    2    0    7*   0    0    0    0    hand 21
      a     0    0    0    0    7*   3    1    1    hand 20
      b     0    0    0    0    0    0    1    1
    south   1    2    3    4    5    6    7    8

A line per thing that happens: `put 1 in a6`, `take 5 from a3, sow right`, `capture 2 from their a3, sow from a8 left`, `go on with 4 from b2`, `last in a5` after every sowing, `take 3 from their a2`, and `stop` or `again`; then an empty line and the board without
the line under it. The holes of the other one are `their a3`, the store is `the store`.
