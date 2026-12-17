# While she sleeps

She wants the garden to go on at night. The laptop is closed at night. So it has to happen when she opens it: `beltworks away GARDEN --days 3 --out FILE` (or `--ticks N`) is the same garden as if somebody had sat there and waited, tick by tick. 4 ticks a second, 345600 a day.

Not something like it. The same save as `wait 1036800`, to the last bean. She compares.

But nobody can wait for that. `--stats` prints on the last line of stderr `stats: steps=58460`: a step is one thing in one tick that the program really goes through (moving and working together are one step, also if nothing happens to the thing in that tick). Three days in my biggest garden are 154 million steps if one plays them all. I want **fewer than 3 million**, for any of the gardens we have.

## Waiting

`wait 1036800` in a file of things to do is the same and takes as few steps: `play --stats` says it too, all waits of the file together.

## The diary

`--diary` prints in the morning what happened, in order of time, then y, then x:

    day 1 00:05 the mill at 9,5 is tired
    day 1 08:19 the rice at 4,8 is gone
    day 2 11:40 the box at 25,7 is full

day and time since she went to sleep: the first 240 ticks are 00:00, the next 240 are 00:01. A box only the first time in one night; a tired machine every time it gets tired.
