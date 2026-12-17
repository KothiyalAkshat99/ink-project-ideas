# The acta: how a hand is written down

One line per thing that happens, in the order it happens. J1 and J2 are the seats.

    mano 3 (J1)                 hand number, and who is the mano
    J1 7e 3c 12o                the three cards each one got, in the order they got them
    J2 1b 4c 6o
    J1: envido                  what a player says or plays
    J2: quiero
    tanto J1: 7                 the points as said at the table, mano first
    tanto J2: son buenas
    envido: J1 +2               who takes the envido and how much
    J1: 7e
    J2: 1b
    baza 1: J2                  who won the baza, or `parda`
    ...
    mano: J2 +1                 who takes the hand and how much
    puntos: 2 a 1               the score, J1 first

Words a player can say: `truco`, `retruco`, `vale cuatro`, `envido`, `real envido`, `falta envido`, `quiero`,
`no quiero`, `mazo`. When the match ends inside an envido, the `puntos:` line follows the `envido:` line and the hand
stops there.

## `trucodeck hand DEALS N [--script FILE] [--acta FILE]`

Plays hand N of a deals file. I am J1 and J1 is the mano. J2 is the machine. DEALS has one hand per line:

    3: 7e 3c 12o | 1b 4c 6o

`--script FILE` has what I type, one entry per line (`7e`, `truco`, ...); `#` starts a comment. `--acta FILE` writes
the acta of the hand when it is over, from the `mano` line to the `puntos:` line.
A single hand counts as the first of a match to 15, nothing to nothing.

## The machine, for now

Nothing clever. It throws its cards in the order of the deals file. It never calls. It wants any truco, retruco or
vale cuatro if one of the cards still in its hand is a 3 or better (with no cards left it looks at the one it has just
played), otherwise it does not want. It wants any envido, real or falta if it has 27 or more, otherwise not.
It never raises.
