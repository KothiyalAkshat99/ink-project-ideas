# Four at the table

J1 and J3 against J2 and J4, sitting round the table in the order J1 J2 J3 J4. A file with four names after `jugadores` is
a match for four and starts with `truco 2`. No flor with four.

- The mano goes round: J1 in hand 1, J2 in hand 2, ... J1 again in hand 5. Four cards in a baza, played round the table
  from whoever leads.
- The highest card takes the baza for its pair. Two partners with equal cards do not tie: the baza is theirs. If both
  pairs have the highest, parda. The winner of the baza leads the next; with equals, the one of them who played first.
- Three pardas: the pair of the mano.
- A call is answered by the next player round the table, for the pair. If that one raises, the next one round the table
  answers.
- Envido before you have played your own first card, as with two.
- Saying the points: from the mano round the table, each one says his number if it beats the best said so far, or
  `son buenas` if not; a partner of the one who is winning says nothing.
- `mazo` sends the whole pair to the mazo.

In the acta and in the points lines a pair is called by its first seat: `baza 1: J2`, `envido: J1 +2`, `puntos:` with the
pair of J1 first. The first and last lines name the pairs: `partida Joaco y Rulo / Elsa y Tincho a 30`, `gana Elsa y
Tincho 30 a 22`.

## Señas

Between partners, at any moment, cards are told with a face. In the file: `J3 seña 1e`, `J1 seña 3`. It is nobody's turn
and it is not counted by `--at`. The acta prints the line as it is. Only the partner sees it: in the view of J1 there is a
line `seña de J3: 1e` for each one in this hand, in order, just before `te toca`. The other two see nothing at all.
(Catching the other pair's señas is for another day.)

## Playing it

`trucodeck match --cuatro --seed S ...`: I am J1. Elsa (J2) and Tincho (J4) play like the Timbero, Rulo (J3), my partner,
like the Manso. For the die, c is 0 to 3 for J1 to J4. The Manso with a partner: if the best card on the table so far is
his partner's, or ties with it, he plays his lowest.
