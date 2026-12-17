# How my cousin Nacho plays (Montevideo)

Same calls, same points, but with a muestra: after the deal the next card is turned up on the table. Its suit has five
cards that beat everything, the piezas.

| pieza (of the muestra's suit) | 2 | 4 | 5 | 11 | 10 |
|---|---|---|---|---|---|
| for the bazas | best of all | 2nd | 3rd | 4th | 5th |
| for the envido | 30 | 29 | 28 | 27 | 27 |

If the muestra itself is one of those five, the 12 of that suit takes its place in everything. Below the piezas the ladder
is the usual one (1e, 1b, 7e, 7o, 3s ...).

Envido: with a pieza in the hand, the best pieza's points plus the highest single number among the other two cards,
whatever their suit (figures 0; another pieza counts its printed number). Without piezas, as always.

Flor (only with `con flor`): three of one suit; or two piezas or more; or one pieza and the other two cards of one suit.
Its points: without piezas 20 plus the numbers. With piezas, the best one in full, each other pieza only its last digit
(28 counts 8), and the other cards their numbers, figures 0.

Match files that use this start with `truco 2` and have `reglas uruguay` in the header; every hand has its muestra before the
cards:

    mano 1
    muestra 5c
    J1 2c 7o 11b
    J2 ...

The acta has the same `muestra 5c` line after the `mano` line; the view has `muestra: 5c` after its `mano` line. `match
--reglas uy` deals with docs/BARAJA.md, where the card after the deal is the muestra. The rivals play as in RIVALES.md
with this ladder and these points. A `truco 1` file is Argentine and nothing in it changes. Any other version is refused.
