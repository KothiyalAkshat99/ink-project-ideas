# 1. One day of the house, on paper

Units: watts and watt-hours. Inside the program everything is counted in whole **watt-minutes** (60 to a watt-hour). No fractions, no floating point. In 1979 we did this with a slide rule and it was accurate enough because we knew where we rounded.

**The house** (`house.txt`):

    battery 4800 Wh
    inverter 3000 W
    start 80 %
    load fridge 120 W
    load kettle 1800 W

**A day** (`days/monday.txt`), what happens at which minute. From that minute on it stays so until the next line about the same thing. At 00:00 everything is off and there is no sun. Lines are in order of time.

    06:10 sun 80
    06:30 on kettle
    06:36 off kettle

**Each minute**, 00:00 to 23:59, first the lines of that minute, then:

1. `load` = watts of everything that is on. `sun` = watts from the panels.
2. Sun is enough (sun >= load): the rest goes into the battery. Of every 100 that go in, 85 stay: add (sun - load) x 85 / 100, rounded down. What does not fit any more is spilled.
3. Not enough: the battery gives load - sun. But a lead battery is never taken below half of its capacity. If it cannot give all that is missing, the whole house is **dark** for that minute: nothing runs, the battery gives nothing, and the sun of that minute goes into the battery as in 2 (load is 0).

**`sunhoard day HOUSE DAY`** prints the state at the beginning of every hour before anything of that minute happens, 00:00 to 24:00, and then three lines:

    00:00   80%  3840 Wh
    ...
    24:00   63%  3040 Wh
    used 5210 Wh
    spilled 130 Wh
    dark 12 minutes, first at 21:48

Percent and watt-hours rounded down; percent in 3 places. `used`: what ran (in dark minutes nothing). `dark 0 minutes` if there were none. The start is capacity x percent / 100, rounded down.

A line that makes no sense: `house.txt:4: ...` or `monday.txt:9: ...` on stderr, exit 2. A load that is not in the house, a time out of order, a watt number with a minus are such lines.
