# No more visits

notes/principal.txt. I wanted to know whether the red stick had been in Safotu. He wanted to know who comes to school at which hour.

## Gone

- `visit`, `send` and `push` write no name of a person on a stick: no `courier/visits.txt`, no `by`. `look` shows no names and no visits, also when they are there.
- Whoever writes a letter on a stick takes `courier/visits.txt` away from it.
- News that came to us with `by` are passed on without it.
- The authors of commits stay. That is their work and has their name.

## Wash

There is a drawer with nineteen old sticks. `gitcourier wash STICK...`: from each, the file of visits goes, and from every letter, whoever wrote it, all lines `by` (and the `sum` is right again). Number, refs, pack and everything else stays to the byte, also in letters that are older than others. Broken ones are left alone. One line for each stick: `/media/red: 3 letters, 41 visits`, the number of letters that were changed and of lines in the file; `/media/blue: clean`. A folder without `courier/` is clean as well.

## Without names

I still want to know where the red stick has been. `look STICK --ways`: below the letters and an empty line, for each school that has a letter or news on this stick, what the newest letter on it says about the others: `manono: salelologa 12, apia 8`: the numbers it had read when it wrote; schools in the order of the alphabet, highest number first in the line, at the same number by name. Schools and numbers, nobody's hour.
