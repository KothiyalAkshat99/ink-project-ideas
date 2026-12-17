# The marsh, second version (with Hana)

Hana does marine science and read CREATURES.md on the bus. What was wrong, and what we do now. Everything not here stays.

**Crabs have a burrow.** A crab's burrow is the square where it was born or arrived.

- Danger (tōrea, kuaka or you within 2 steps): on its burrow it hides. Away from it, it is not hidden and takes one step towards the
  burrow, if that square is free; that is its turn.
- Looking for weed it only goes to free neighbours at most 6 steps from its burrow.
- If none of those has weed it still takes the direction of the die; if it can go there, it digs: that square is its burrow from now on.
- The young one's burrow is where it is born.

**Kuaka** (godwits, `K`) come from Alaska. Day d = (turn / 288) mod 365, rounded down. At midnight at the start of day 60, before everything else of that turn,
they come, on every map that has animals: one for every ten beds on the map (rounded down), numbered as always, on line 0, column die(900000000 + i, width) for the i-th
from 0, food 30. At midnight at the start of day 210 all of them leave. They live like tōrea, but look 5 steps far, leave the tuangi alone and
have no young here. Food -1 when turn + number is a multiple of 6. They are drawn after T, before p.

**Saves** say `saltmarsh 2`. A crab's line ends with its burrow: `pāpaka 17 33 10 food 22 hidden burrow 33 10`. Kuaka have lines like
everybody. The census has a `kuaka` line after pātiki when there are any, `away` has one when there were or are any.

**Old saves** (`saltmarsh 1`) still open. The crabs take the square they are on as their burrow, and from the next turn on the new rules count.
Saving writes version 2.
