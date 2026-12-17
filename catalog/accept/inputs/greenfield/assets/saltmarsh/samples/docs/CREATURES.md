# Who lives there

A map can say who is there at the start, in a line after the heights:

    animals pāpaka 90 tōrea 7 pātiki 14

pāpaka are mud crabs (`c`), tōrea oystercatchers (`T`), pātiki flounder (`p`). On a square with several the first of T, p, c is
shown; a hidden crab is not shown.

## The die

Nothing is random, everything is a die you could throw again. `mix(z)` is the finisher of splitmix64, all in 64 bits, wrapping:

    z += 0x9E3779B97F4A7C15
    z = (z xor (z >> 30)) * 0xBF58476D1CE4E5B9
    z = (z xor (z >> 27)) * 0x94D049BB133111EB
    z = z xor (z >> 31)

    die(id, sides) = mix(seed + turn * 0x9E3779B97F4A7C15 + id * 0xC2B2AE3D27D4EB4F) mod sides

`turn` is the number on the screen after this turn, the counter has gone up already.

## Newcomers

Every animal has a number, 1, 2, 3, ... in the order they came; numbers are not used twice. A newcomer tries squares until one
fits: try q = 0, 1, 2, ...: r = mix(seed * 31 + number * 1009 + q), column r mod width, line (r >> 32) mod height. A crab needs
a free square (below), a tōrea takes any, a pātiki needs `.` `,` `"` or `:` with height 0 or 1. At the start the crabs of the
map come first, then the tōrea, then the pātiki. Food on arrival: crab 12, tōrea 25, pātiki 15.

A square is **free** for a crab when it is `.` `,` `"` or `:` and no other crab is on it. Any number of the others fit on a square.

## Weed

Mud holds up to 6 weed, saltgrass up to 12, everything else none. At turn 0 there is half of that. A square (x, y) grows one more,
if it is not full, in every turn t where (t + 7x + 13y) is a multiple of 30.

## A turn of the marsh

After the water has moved (docs/MARSH.md), in this order:

1. At midnight (turn a multiple of 288) every bed with 1 to 4 tuangi gets one more, and so does an empty one that had, just
   before, a neighbour with some.
2. In turns that are a multiple of 96, of the kinds that the map's `animals` line names: if there are fewer than 40 crabs, ten come; fewer than 4 tōrea, one comes; fewer than 6
   pātiki, one comes. In that order.
3. Every animal that is there, in the order of the numbers. One born now waits for the next turn; one eaten before its turn has no turn.

"Within n steps" counts diagonal steps as one. "Nearest" means fewest steps, then the lowest number. The eight directions are
tried, and numbered for the die, in the order N NE E SE S SW W NW. A step "towards" goes one column and one line closer where
they differ.

**Crab.** If a tōrea is within 2 steps, or you are: it hides, and that is its turn. Otherwise it is not hidden and
 - if its square has weed: eats one, food +1 (at most 40);
 - if not: steps to the free neighbour with the most weed (first in order when equal); if no free neighbour has any, the direction
   die(number, 8), if that square is free; else it stays.
 - Then, with food 30 or more: a young crab with food 10 on the first free neighbour, and 12 food less for the parent. No free
   neighbour, no young.
 - Food -1 in turns where turn + number is a multiple of 5.

**Tōrea.** With food under 24 it looks for the nearest crab within 6 steps that is not hidden and stands in a depth of 1 at most.
 - Found: flies two steps towards it, over anything. If it ends on the crab, it eats it: food +8 (at most 40).
 - Not found (or not hungry): if food is under 24 and it stands on a dry bed with tuangi, it takes one, food +4. Otherwise it goes
   two squares in the direction die(number, 8), but not past the edge of the map (column and line each stop there).
 - Midnight, food 30 or more and die(number, 4) = 0: a young one with food 15 on the same square, 15 less for the parent.
 - Food -1 when turn + number is a multiple of 8.

**Pātiki.** Lives in water.
 - Depth 2 or less where it is: it goes to the neighbour (`.` `,` `"` `:`) with the greatest depth, if that is deeper than here (first
   in order when equal), and that is its turn. On dry ground it also loses 1 food, and its turn is over even if it cannot move.
 - Otherwise, with food under 20: one step towards the nearest crab within 4 steps that is not hidden and stands in water. Without one
   (or not hungry) the direction die(number, 9), where 8 means stay. It only goes to squares `.` `,` `"` `:` with water. On the
   square of the crab it was after, it eats it: food +8 (at most 50).
 - Midnight, food 22 or more: a young one with food 10 on the same square, 12 less for the parent.
 - Food -1 when turn + number is a multiple of 8.

The "Food -1" lines count in every turn, also in one that was over early. Food 0 or less at the end of its turn: it dies.
