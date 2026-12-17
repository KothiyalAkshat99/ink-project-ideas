# Rivals

Numbers are steps of the ladder in REGLAS.md, so "a 3 or better" is 3, 7o, 7e, 1b, 1e.

## El Manso

Plays like my uncle: says what he has, never lies. On his turn, the first of these that applies:

1. With flor in the match and a flor in his hand, he sings it. To a flor of the other one with his own in hand: `flor`
   from 30 up, otherwise `achico`; to a contraflor `quiero` from 35 up.
2. An envido waiting: `quiero` from 27 up, otherwise `no quiero`. He never raises.
3. If he may still say envido and has 29 or more, `envido` (also when a truco is waiting).
4. A truco, retruco or vale cuatro waiting: `quiero` with a 3 or better among the cards he still has (with none left,
   the one he played last), otherwise `no quiero`.
5. From the second baza on, if nobody has said truco in this hand and he still has a 7o or better: `truco`.
6. A card. Leading, his best. Following, the lowest that wins the baza, or else one that ties, or else his lowest.
   Between equal cards, the one dealt to him first.

## El Timbero

Throws a die for everything. His die is splitmix64 (docs/BARAJA.md) started for each hand at
S * 1000003 + 500000 + K * 64 + c, with S the seed of the match, K the hand and c = 0 for J1, 1 for J2.

1. A flor he may sing, or may answer with, he sings. To a contraflor he says `quiero`.
2. Otherwise r = next() mod 100.
   - Something waits for his answer: r < 55 `quiero`; r < 75 raise with the first of these that is allowed: `retruco`,
     `vale cuatro`, `envido`, `real envido`, `falta envido` (and `quiero` if none is); from 75 `no quiero`.
   - Nothing waits: r < 15 and he may say truco or raise it: he does; 15 to 29 and he may say envido: `envido`;
     otherwise he plays the card number next() mod (cards in his hand), counted from 0 in the order dealt.

## `trucodeck match --rival manso|timbero` and `trucodeck hand ... --rival ...`

In a match the rival's name is `Manso` or `Timbero`. A match stopped and taken up again is the same match.
In a single `hand`, S is 0 and K is 1.
