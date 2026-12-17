# The neighbourhood championship

`trucodeck campeonato FILE [--hasta N] [--dir DIR] [--final]`

    campeonato Barrio Echesortu 2026
    semilla 4100
    a 15
    Elsa: manso
    Rulo: timbero
    Joaco: yo

Everybody against everybody once. With n players there are n - 1 fechas. Put them in the order of the file. For fecha f,
the first one stays and the others have moved f - 1 places to the right (the last becomes the second). Then the first in
the list plays the last, the second plays the last but one, and so on: those are mesa 1, mesa 2, ... The one nearer the
front is J1, except that in even fechas mesa 1 is the other way round.

The match of fecha f, mesa m is played with the seed semilla + f * 100 + m. `--dir DIR` keeps the match files,
`f01m1.truco` for fecha 1 mesa 1. Printed in order, one line per match:

    fecha 1 mesa 1: Elsa 15 a 9 Rulo

then the table, as CSV, after the last fecha asked for:

    pos,nombre,pj,pg,pp,tf,tc,dif,pts

played, won, lost, points for, against, difference, and 2 for every match won. Order: pts, then dif, then tf, then the
order in the file.

Somebody whose style is `yo` is a person. If DIR has the file of that match and it is finished, its result counts;
otherwise the line says `fecha 1 mesa 2: Joaco - Elsa pendiente` and the match is in nobody's numbers.

An odd number of players: one more called `libre` at the end of the list. Whoever draws it rests: `fecha 2: Rulo libre`,
in the place where that match would be. It is not a mesa, the mesas are counted without it.

`--final`: after the table, first against fourth and second against third, the better placed as J1, seeds semilla + 9001
and semilla + 9002, then the final between the two winners in that order, semilla + 9100:

    semifinal 1: Elsa 15 a 3 Tito
    semifinal 2: Rulo 15 a 12 Nilda
    final: Elsa 9 a 15 Rulo
    campeon: Rulo

Saved as semi1.truco, semi2.truco, final.truco.
