# Weeks, pauses, days in a row

`longrun weeks FOLDER`: all `.run` files in it, per week (Monday to Sunday, ISO numbers), weeks in between without a run too:

    2026-W31  4 runs  38.20 km  3:20:11
    2026-W32  0 runs  0.00 km  0:00

## Pauses

Traffic lights, goats. From pause to go on the clock does not count. A pause without a "go on" lasts until the end. `show` then has the running time in the first line and for the pace, and one more line after the pace: `stopped 3:20`. Moments of the kilometres: also in running time. (A point recorded during a pause counts for the second in which the pause began.) `weeks` counts running time too.

## Days in a row

`longrun streak FOLDER --today 2026-08-20`: `12 days in a row, best 31`. A day counts if there is a run of at least 1 km on it. Today without a run does not end it yet. Never: `0 days in a row, best 0`.

`streak.txt` in the folder may hold days that count as run although I did not, one per line with a reason: `2026-08-11 malaria`. I allow myself that only when I really could not.
