# The spinning hall

The office was easy. The hall runs in three shifts, and this is where every report of the last six years was wrong.

## The night

`22:00-06:00`: a stretch whose end is not later than its start goes on into the next day. It **belongs to the day on which it starts**: the night of Saturday ends on Sunday at six, and if Sunday is in no line, it ends at six all the same.

A holiday takes away the stretches that start on that day. So on the 21st nobody comes at 06:00, 14:00 or 22:00, but the night of the 20th is worked to its end, until six on the holiday.

## New hours

`calendar(name, rule, since)`: from this day on. Table

    CREATE TABLE workspan_change(calendar TEXT NOT NULL, since TEXT NOT NULL, rule TEXT NOT NULL, PRIMARY KEY(calendar, since))

For a day counts the latest `since` that is not after it, before the first one the rule in `workspan_calendar`. A night that has started goes on to its end as it was when it started. Where old and new lie on each other, the time counts once.

## Moved days

Before the long holidays the government moves days: "Monday the 23rd is free, for that Saturday the 14th is worked".

`move_day(name, free, worked)`, table

    CREATE TABLE workspan_moved(calendar TEXT NOT NULL, free TEXT NOT NULL, worked TEXT NOT NULL, PRIMARY KEY(calendar, free))

- On `free` nothing starts.
- On `worked` starts what would have started on the weekday of `free`, with the hours that are valid on the day `worked`. What `worked` itself would have had does not.
- A day that is the `free` of one line and the `worked` of another is free.
- A holiday is stronger: if `worked` is a holiday, nothing starts.
- The same `free` again replaces it. `worked` NULL takes it back.

All functions of docs/CALENDAR.md work with this, for years at a time, forwards.

## The day before

By law the day before a holiday is an hour shorter. Line `eve 60` in the rule: on a day before a holiday (of `workspan_holiday`; moved free days do not count) the stretch that starts last ends 60 minutes earlier. If it is not longer than that, it goes. If that day has no stretch, nothing happens, also not on the day before it. Of several that start last at the same time: each of them.

## Which shift

`Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00`: a word in front of a stretch is its name: letters and digits, a letter first. Wherever a name of a calendar is wanted, `hall/C` means: only the stretches called C. `hall` alone is all of them. `eve` looks at all stretches of the day first, and then one takes those called C. No stretch with this name in any rule of the calendar: `no shift "D" in "hall"`. So there is no `/` in the name of a calendar: `"a/b" is no name`, nor is the empty text one.
