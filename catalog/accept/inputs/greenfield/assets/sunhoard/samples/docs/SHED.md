# 3. Give up the kettle before the fridge

In the house file a load can have a rank, and for a rank there can be a line:

    load fridge 120 W rank 1
    load tv 90 W rank 4
    shed 4 below 65 back 72

At the beginning of every minute, after the day's lines, look at the battery: below 65 % (exactly: stored x 100 < 65 x capacity) rank 4 is shed: those loads do not run although they are switched on. They come back when the battery is at 72 % or more. In between it stays as it was. While ZESA is on nothing is shed, and the states are set back to not shed. At 00:00 nothing is shed (then the first minute looks).
A load without a rank is never shed.

`day` is the same as before. With `--log` the changes come first, one per line, smaller ranks first in the same minute, then an empty line:

    19:42 shed 4
    06:55 back 4

## Rest

A compressor must not be started right after it stopped. `rest fridge 5`: once the fridge stops running, for whatever reason (switched off, shed, dark), it stays off for the next 5 minutes; from the 6th it may run again. Minutes in which it waits do not count as load. Printed in the log as `19:50 fridge waits`, once, in the first minute in which it would run but has to wait.
(The order in a minute: the day's lines; shedding; resting; then load, inverter, sun, battery.)
