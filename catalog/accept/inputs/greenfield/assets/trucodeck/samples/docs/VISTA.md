# What one seat can know

`trucodeck view FILE --seat J2 --at K` prints the table as that seat sees it after the first K things said or played in
the file (the lines with a colon, counted from the start of the match). Without `--at`, at the end of the file.

    vista de J2
    partida Joaco / Tincho a 15
    mano 2 (J2)
    puntos: 3 a 1
    tus cartas: 4c 6o
    baza 1: J2 1b, J1 7e -> J2
    baza 2: J2 11c
    cantos: J1 envido, J2 quiero
    tanto: J2 25, J1 son buenas
    te toca: no

`tus cartas` are the ones still in the hand, in the order they were dealt, `-` when there are none. A baza that is not
finished has no arrow; `parda` after the arrow when nobody won it. `cantos` is everything said in this hand except cards.
Lines with nothing in them are left out. `te toca` is whether the game waits for this seat. When the K-th thing ends a
hand, the view still shows that hand, with the new score.

The rule: if two matches look the same from a chair, this text is the same, letter by letter. Cards that were never shown,
the number behind a `son buenas`, the seed, anything that would let somebody work them out: not here.
