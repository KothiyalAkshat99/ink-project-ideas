# 4. The controller

The box under the stairs gets one reading per second on its input: seconds since it was switched on, battery volts, watts from the sun.

    1 50.12 640
    2 50.11 655

Volts always with two decimals. It has to decide with what it has seen. Guards are lines in the house file:

    guard tv off when lowest volts in 600 < 48.00
    guard tv on when lowest volts in 3600 >= 49.60
    guard geyser on when average sun in 900 >= 800
    guard geyser off when average sun in 300 < 500

`in 600`: the readings of the last 600 seconds: those with a time greater than now - 600, including the one just read. Seconds can be missing (the meter sleeps, sometimes for an hour). If there are fewer readings, then those that there are.
`lowest`, `highest` and `average`, of `volts` or `sun`; `<` or `>=`. Average exact: compare the sum with the limit times the number of readings. No rounding.

Every guarded load starts off. After each reading the guards are tried in the order of the file; if a guard's condition holds and the load is not yet so, it is switched. `sunhoard control HOUSE < readings` prints each switching at once: `5210 geyser on`.

## The box is small

It ran on 8051s in my time. You have more, but not as much as you like:

- It must run for years. Nothing that grows with the number of readings.
- **Every second is a deadline**, not the average second. A tick that is quick a thousand times and then works for a minute has missed its deadline and I have seen what happens then.

Count it. A **step** is: one stored reading (or one stored sum, or other entry kept per reading) looked at, written or thrown away. With `--stats`, at the end on stderr:

    most steps in one tick: 143
    most entries kept: 9120

My limit: for each guard at most 120 steps per tick, however long its window is, also after the meter has slept; and for each guard at most 3 entries kept per second of its window, in all.
