# Things nobody wants

My daughter lives with four others and they do not talk to each other because of a bathroom. The same question the other way round.

`kind: chores` in `estate.txt`. Points now say how much somebody hates it. 1000 each, as before.

- `turns`: each takes of what is left what they hate least (same: first in the list). `Salome has 190 of 1000: bins, plants`. Fewer is better.
- `look`, `wishes`: the same.
- `split`: for chores there is only the first promise, and it reads: nobody would rather have somebody else's share, if one thing is taken out of **their own**: the one they hate most. The proof:

      Salome: own 260, without bathroom 110; Dato 150; Keti 300

  `without ...` only where the other share is less than the own one. One time per line is enough: behind `own`. At the end `promise kept`.
- `best`: the one who has most has as little as possible, with this promise: `nobody has more than 240`. `--at-least` is not for chores: exit 1.
- `together`, `sealed`, `will` as before. `after`: as `look`, and the promise in its other form.

No line `kind:`, or `kind: things`: everything is exactly as it was. Anything else: exit 1.

## Every week

`fairshare weeks FOLDER --count 10`: the split of `split.txt` goes round. Week 1: as it is. Week 2: Nino has what the next one in `people` had, and so on, the last one what the first one had. `week 1: Salome bins, plants; Dato bathroom`. After as many weeks as there are people everybody has had everything.
At the end, after an empty line, the points so far, `Salome: 2510`, for all weeks together.
