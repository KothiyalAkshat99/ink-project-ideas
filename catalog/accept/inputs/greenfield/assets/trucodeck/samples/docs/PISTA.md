# The coach

Typing `pista` on my turn prints one line per card still in my hand, in the order dealt:

    pista 3c: gana 24, empata 3, pierde 8

Against how many of the cards I have not seen (not in my three, not on the table) this one would win a baza, tie it, lose
it. It is not a turn, I still have to play. The match file keeps a line `J1: pista` so I can see later when I leaned on it;
`replay` prints nothing for it.
