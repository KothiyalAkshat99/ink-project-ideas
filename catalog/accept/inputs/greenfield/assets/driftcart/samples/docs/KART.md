# how it feels (and how it is)

60 ticks a second. distances in tiles, speed in tiles per tick, so 0.2 is 12 tiles a second, on the screen that is 120 km/h. angle: one whole turn is 65536, 0 looks right, 16384 down (y goes down!).
a kart starts in the middle of its tile and stands still.

keys: `G` gas, `B` brake, `L` `R` steer, `D` drift, `I` item (does nothing yet). one tick for one kart, in this order:

1. steering: only if exactly one of L, R, and only if it moves (speed at least 0.02, forwards or backwards). 400 per tick. R adds, L takes away; driving backwards it is the other way round.
2. split the velocity into forwards and sideways, seen from the new angle.
3. top speed is 0.2, on grass 0.09.
4. gas (without brake): + 0.002, if it is below top speed. brake: - 0.004, backwards not faster than 0.05. neither: loses 1/64 of its speed.
   then, if it is above top speed: loses 1/16 of what is too much.
5. sideways is what makes it slide: keeps 3/4 every tick on the road, 0.85 on grass.
6. put it together again, that is the new velocity. `speed` is the forwards part.
7. move, first x, then y. the kart is a square, 0.3 to each side. if a corner would be in a wall it does not move in that direction, and that part of the velocity turns round and is half as big.

grass or road: the tile under the middle of the kart, before it moves. the gate or finish under the middle counts after it moved. after the last lap nothing is pressed any more, it rolls out.

### key files

    120 G
    30 GR
    14 GRD
    10 -

ticks and keys. after the end of the file nothing is pressed.

## part 2: the drift kick (you know from where i have this)

- it is drifting when D is held and the speed is at least 0.1 (the speed before this tick). then steering is 560 and sideways keeps 0.96.
- between 2 and 3: while drifting, every tick with exactly one of L, R charges by 1. in the first tick in which it is not drifting any more: charge 90 or more gives a boost of 60 ticks, 40 or more one of 25, less nothing, and the charge is 0 again. a boost never makes a longer one shorter.
- a pad `+` under the kart: a boost of 45.
- with a boost the top speed is 0.1 more (on grass too) and it gets + 0.0061 forwards right away, before gas, and one tick of the boost is gone.
- on oil `~` sideways keeps 0.99, whatever else is going on. otherwise grass comes before drifting.
