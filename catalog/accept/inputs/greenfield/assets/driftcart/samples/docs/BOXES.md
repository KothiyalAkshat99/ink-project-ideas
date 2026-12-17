# four karts and a lot of nonsense

`race TRACK --keys a.keys,b.keys,c.keys --seed 7 --name Thiago,Rafa,Bia` up to four. everything is in whole numbers as in FIXED.md, karts always in the order 1, 2, 3, 4. after all of them have moved (FIXED.md, 1 to 10), in this order:

**bumping.** every pair, 1-2, 1-3, 1-4, 2-3, 2-4, 3-4, with the positions as they are then. dx = x of the second - x of the first, same with dy. px = 39320 - |dx|, py = 39320 - |dy|. if both are above 0 they touch. if px <= py: the two swap their vx, m = (px >> 1) + 1, the first one moves by m away from the second in x and the second by m away from the first (dx = 0 counts as the second being right), but who would be in a wall then, stays. otherwise the same with y.

the results: first who has finished, by time; then by laps, then by next gate, then by number. same order for everything that asks who is in front.

    1. Rafa 0:31.23 (1874)
    2. Thiago not finished, lap 3 gate 2

## boxes

(only with two or more karts; alone a `?` is just road). first every empty box counts down by 1. then for each kart that has not finished, in this order:

1. I pressed, it has an item and does not spin: the item is used. 1 guaraná: boost of 60. 2 a peel: lies where the kart is. 3 a horn: every other kart less than 3 tiles away in x and in y, not spinning, not finished, spins for 30 ticks.
2. on a full `?` with nothing in hand: takes an item, and the box is empty for 300 ticks.
   which one: dice. dice starts as the seed. d ^= d << 13, d ^= d >> 17, d ^= d << 5, all in 32 bits without sign, and the item is d % 3 + 1. they roll only when somebody takes a box.
3. peels, from the oldest on: it slips if the peel is less than 39320 away in x and in y and it does not spin: spins for 45, the peel is gone. who dropped it is safe until it has been that far away once (and then not any more).

then gates and finish.

`race ... --watch 2 --at 300` prints the screen of kart 2 after tick 300 and nothing else: the others are their numbers (over everything, the lowest number on top, my own arrow above that), a peel is `%`, an empty box is `.`.

`--events` prints before that what happens, tick, who, what:

    214 Rafa takes a peel
    240 Rafa drops a peel
    571 Thiago slips

`takes guarana`, `takes a peel`, `takes a horn`, `drinks guarana`, `drops a peel`, `honks` (then `spins` for everybody it hits), `slips`, `lap 1`, `finishes`.

`--log FILE` writes the race down so that one can drive it again:

    race Vale dos Sinos
    seed 7
    result 1. Rafa 0:31.23 (1874)
    result 2. Thiago not finished, lap 3 gate 2
    keys Thiago
    120 G
    ...
    keys Rafa
    ...

`driftcart replay TRACK LOG` drives it, prints the results and `as it was written down`, or `NOT as it was written down`.

## catch-up

`--catchup`: like in the big ones. who is in front drives as always, the second has 820 more top speed, the third 1640, the fourth 2460 (places as they are at the beginning of the tick). in the log a line `catchup yes` after the seed.

## the cup

`driftcart cup LOG...` adds up races: 10, 7, 5, 3 points for those who finish, 0 for the others. `1. Rafa 27 points, 2 won`, by points, then by races won, then by name.
