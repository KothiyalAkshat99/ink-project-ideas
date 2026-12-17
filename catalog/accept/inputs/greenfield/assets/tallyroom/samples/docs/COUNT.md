# How we count the chair

One folder is one election.

`election.txt`:

    title: Chair of Phahameng Housing Co-operative
    date: 2026-11-07
    seats: 1
    candidates:
      A Mpho Lehasa
      B Palesa Moloi
      C Johan Pretorius
    draw: C A B

`draw`: the order in which the names came out of the hat, before anybody voted, with everybody watching. It decides every tie, and nothing else does.

`boxes/*.txt`, one file per ballot box, one line per ballot: the number printed on the paper, then the order the person wrote: `0147 C>A`. Nobody has to rank everybody. Only a number: a blank ballot.

## `tallyroom count FOLDER`

Each ballot counts for the first name on it that is still in. In each round the one with the fewest goes out, until one is left. In a tie the one who was drawn later goes out. The last one left wins.

    Chair of Phahameng Housing Co-operative, 2026-11-07
    214 ballots, 3 blank

    round 1
    A Mpho Lehasa: 72
    B Palesa Moloi: 70
    C Johan Pretorius: 69
    out: C Johan Pretorius

    round 2
    A Mpho Lehasa: 80
    B Palesa Moloi: 98
    nobody left on the ballot: 33
    out: A Mpho Lehasa

    winner: B Palesa Moloi

Candidates in the order of `election.txt`. `nobody left on the ballot` only when there are such. Blank ballots are in no round. I write every round to the end, also when somebody has more than half: people want to see it.

## Ballots with mistakes

A ballot counts as far as it is clear. Reading stops at the first mistake: a name a second time, a letter that is no candidate, two names without `>` between them. `C>A>C>B` is `C>A`, `C>AB` is `C`, `C>>A` is `C`; a `>` at the end is no mistake. If the mistake comes before any name: spoilt. The second line is then `214 ballots, 3 blank, 2 spoilt` (nothing about spoilt if there is none).

## --by-box

After everything an empty line, `first names by box`, then one line per box file in order of its name: `1: A 30, B 22, C 19`; each candidate, also with 0.
