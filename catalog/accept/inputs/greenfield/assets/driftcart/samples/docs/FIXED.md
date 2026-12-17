# whole numbers

Rafa's ghost does not finish on my laptop. same track, same keys, his program, my program. decimals are not the same everywhere, the compiler may put them together as it likes, sin() is whatever. so: no decimals in the physics. none. this is docs/KART.md again in whole numbers, and where the two are different, this one is right.

- a tile is 65536. position, velocity, speed are in these units. half a kart is 19660.
- `>>` is a shift to the right and **rounds down**, also below zero: -5 >> 1 is -3. every time a number is cut here, it is with `>>`.
- tables/sine.txt: the sine of 256 directions, times 16384, put it into the program, i do not want to carry a file along. direction = angle >> 8. cosine = the sine 64 directions further on. nothing else knows what a sine is.

one tick of a kart (f forwards, g sideways, c cosine and s sine of the **new** angle):

1. `spin` is above 0 (nothing makes it spin yet): spin - 1, angle + 1500, no keys. the race is over for it: no keys.
2. steering: if exactly one of L, R and speed is <= -1311 or >= 1311: 400, or 560 drifting (D and speed >= 6554), plus for R, minus for L, backwards the other way round, angle is kept in 0..65535. `speed` is the one from the last tick.
3. f = (vx * c + vy * s) >> 14, g = (vy * c - vx * s) >> 14
4. charge, boost and pad as in KART.md (`drifting` still as decided in 2).
5. top = 13107, on grass 5898. if boost > 0: boost - 1, top + 6553, f + 400.
6. G without B: f + 131 if f < top. otherwise B: f - 262, but not below -3277. otherwise: f - (f >> 6).
7. if f > top: f - ((f - top) >> 4) - 1
8. g = (g * keep) >> 8, keep is 253 on oil, else 218 on grass, else 245 drifting, else 192
9. vx = (f * c - g * s) >> 14, vy = (f * s + g * c) >> 14, speed = f
10. x: the corners are at x + vx ± 19660 and y ± 19660, a corner is in the tile (position >> 16). one of them in a wall: x stays, vx = -(vx >> 1). otherwise x + vx. then the same with y and vy, with the x of now.

then the gate or finish under the middle. when there are more karts one day: **all** karts do 1 to 10 first, then whatever they do to each other, then the gates.

## the state in text

`--state FILE` writes everything after the last tick, `--trace N` prints it every N ticks:

    tick 300 dice 1
    kart 1 x 3725013 y 786432 a 16042 vx 13 vy 6554 speed 6554 charge 0 boost 0 spin 0 next 2 lap 0 done 0 item 0

next: the next gate (one more than the last gate means the finish), lap: how many are finished, done: the tick in which it finished, 0 before. item is for later, 0. dice too: `race` takes `--seed 7`, 1 if nobody says anything, and it stands there.
for one kart and for `race TRACK --keys FILE`, which is the same as `trial` without the talking: it ends when the keys are used up or everybody is done, and prints

    1. kart 1 0:08.25 (495)

or `1. kart 1 not finished, lap 1 gate 2`. `--name Thiago` for another name.

same track, same keys, same numbers: whatever compiler, whatever flags, whatever laptop.

## who is wrong

`driftcart where A B`: two files from `--trace`, Rafa's and mine. `all 15 the same`, or the first number that is not, and exit 1:

    tick 120 kart 1 vx 13 / 14

in the order in which it is written down (`dice` is `tick 120 dice 1 / 2`). if one is shorter and the same until there: `the second one ends after tick 90` (or the first one).

`drive --record FILE` writes a key file of what was driven, by hand or from `--keys`: the fewest lines, letters in the order G B L R D I, up to the tick in which it finished, `--at` or the end of the keys.
