# Making a schedule

    fg schedule --season DIR --seed N --out FILE [--stats]

places every game of the draw so that `fg check` finds no hard rows, and with as low a cost as it can. It
prints

    scheduled fixtures=F hard=H cost=C

(the same H and cost as `fg check` on the file it wrote) and exits 0 when H = 0, 3 when it could not get to 0
(it still writes its best schedule).

- The seed makes it repeatable: the same season, the same files and the same seed must give the same bytes.
  Any randomness comes from a generator seeded with N, never from the clock.
- `--stats` adds one more line: `stats nodes=N`, where a node is one attempt to put a game into a slot
  (date, start, venue, court) whether or not it is kept. Checking a finished schedule does not count; trying
  a slot and finding the court taken does.
