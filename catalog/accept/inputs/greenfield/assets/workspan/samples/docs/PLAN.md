# When is there room

The mechanics ask me, not the computer: when can we have loom 212 for three hours?

## A slot

`work_slot(name, busy, start, minutes)`: the first span of so many minutes, not before start, that lies within one stretch of work (as `work_spans` gives them) and has nothing in common with the set `busy`. `busy` NULL: nothing is busy. Result is the span; NULL when there is none within 20 years. Minutes below 1: `0 minutes`.

## How many at once

`span_depth(start, stop)`, aggregate: the largest number of spans that lie on each other in the same minute. How many mechanics do I need in March. NULLs do not count; no rows: 0.

## Four days

The new crew works in fours: two days, two nights... no week in it at all.

    cycle 4 2026-01-05
    1 A 08:00-20:00
    2 B 20:00-08:00

Instead of lines with weekdays: `cycle N DAY`: DAY is day 1 of a circle of N days (1 to 100), before and after it. Then lines with numbers instead of weekdays, `1,2`, `3-5` the same way. A rule has either `cycle` (in the first line that is not `round` or `eve`) or weekdays. Days that are in no line are free.
Holidays, `eve`, names, `since` as before. `move_day`: on `worked` starts what would have started on the day `free`.

Mistakes: `line 1: cycle wants a number and a day`, `line 2: "5" is not a day of 4`, `line 2: "Mon" is not a day of 4`.
