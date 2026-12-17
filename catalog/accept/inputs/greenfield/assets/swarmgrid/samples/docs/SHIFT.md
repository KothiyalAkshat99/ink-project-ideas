# A whole shift

A file with orders that come in during the day, with the time in front:

    0    o1  3,2 > 18,9
    12   o2  5,2 > 18,9

    swarmgrid shift FLOOR TEAM ORDERS --out PLAN

- The team file gives the robots and where they start; other squares are ignored. Robots know nothing of an order before its time.
- Every order is done by one robot: it stands on the pick-up square at a time not before the order came, and later on the drop square, with no other order in between.
- Nobody meets anybody. The plan is one plan as in docs/FLOOR.md, from time 0 until the last order is done. Robots without an order have to get out of the way.
- A second file, `--log LOG`, one line per order in the order of the file: `o1 ama 7 31` (who, picked up at, dropped at).
- It prints `done 60 orders at 412, waiting 23.5`: the time of the last drop, and the average time from coming in to being dropped, one digit after the dot.

I do not ask for the best here. Waiting should be at most five times what it would be if every order had a robot standing next to it and the floor for itself.
