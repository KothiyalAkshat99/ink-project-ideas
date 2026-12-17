# Match files (`*.truco`)

A match file says who played, what was dealt and what was said and played. Everything else (bazas, points, who won) is
worked out again by whoever reads it.

    truco 1
    jugadores Joaco, Tincho
    a 15
    mano 1
    J1 7e 3c 12o
    J2 1b 4c 6o
    J1: envido
    J2: quiero
    ...
    mano 2
    ...

J1 is the mano of hand 1, J2 of hand 2, and so on in turns. Empty lines and what follows a `#` do not count. After `a 15`
there can be more header lines: `con flor` (docs/FLOR.md) and `semilla N`, the seed the cards came from
(docs/BARAJA.md).

## `trucodeck replay FILE`

Prints the whole match: the line `partida Joaco / Tincho a 15`, then the acta of every hand (docs/ACTA.md), then
`gana Joaco 15 a 9` (the winner's points first). If the file stops before somebody wins, the last line is
`sin terminar` instead.

A file that breaks a rule (a card the player does not have, an answer nobody asked for, a play out of turn, a card dealt
twice) is refused: exit 2 and a message that starts `linea N:` with the line of the file.

## `trucodeck match --seed S [--to 15|30] [--flor] [--script FILE] --save FILE`

Plays a whole match, me as J1 against the machine as J2, and saves the match file. The names are `Joaco` and the
machine's name (`Muda` for the one that throws its cards in order). When a script runs out the match is saved as it
stands; `trucodeck match --resume FILE --save FILE2` goes on from there, with the rival
whose name is in the file. The file keeps the seed, so the next hands are the ones that would have come.
