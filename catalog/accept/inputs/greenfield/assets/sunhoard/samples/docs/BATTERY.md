# 9. The new battery

Lithium. Everything in DAY.md about "half" and "85 of 100" was about lead and stood in the program. It belongs into a file. In the house file: `battery file lithium.txt` (next to the house file) in the place of `battery 4800 Wh`. The file:

    capacity 5120 Wh
    lowest 10 %
    stays 96 %
    most in 2500 W
    most out 3000 W

- `lowest`: never taken below that. `stays`: of 100 that go in.
- `most in`: before the losses, sun and charger together; what is more is spilled as if it did not fit, after the losses as well: spilled counts (more) x stays / 100, rounded down, separately. Missing: no limit.
- `most out`: if load - sun is more than that: dark, as with the inverter. Missing: no limit.
- `stays` may have steps: `stays 96 % below 90`, `stays 80 %`: the line with the smallest limit that is above the battery's percent at the beginning of the minute (exactly, stored x 100 < limit x capacity); a line without `below` counts when no other does, and there is always one.

A house with `battery 4800 Wh` has a lead battery as always: lowest 50, stays 85, no limits. The same program, the same lines printed.

Everything that works out a day goes through it: day, can, when, tips.
