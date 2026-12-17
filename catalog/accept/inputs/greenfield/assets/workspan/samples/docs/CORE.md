# Without SQLite

Rustam is foreman in the hall. He has an old computer without any database, and one question a day: when will this order be through?

## Two things

- The counting of time and calendars is a library of its own, plain C, that knows nothing of SQLite: no include, no symbol of it. `workspan.so` is the thin layer above.
- `wspan`, a program with that library:

      wspan hall.cal minutes "2026-03-19 06:00" "2026-03-24 06:00"
      wspan hall.cal after "2026-03-19 06:00" 4800
      wspan hall.cal spans "2026-03-19 06:00" "2026-03-24 06:00"

  One line with the number, the time, and for `spans` one line per stretch: `2026-03-19 06:00/2026-03-21 06:00 2880`. No answer: `never`. Mistakes: one line on stderr, exit 1, the same texts as in SQL.
  `hall.cal/C` is the shift C.

What SQL gives does not change by one minute.

## A calendar file

    calendar hall
    Mon-Sat A 06:00-14:00 B 14:00-22:00 C 22:00-06:00
    eve 60
    since 2026-07-01
    Mon-Sat A 07:00-15:00 B 15:00-23:00 C 23:00-07:00
    holiday 2026-03-21 Navro'z
    moved 2026-03-23 2026-03-14

First line `calendar NAME`. Then the rule as in docs/CALENDAR.md and SHIFTS.md, `since DAY` begins the next one, then holidays (`holiday DAY TITLE`) and moved days (`moved FREE WORKED`). Empty lines and lines with `#` do not count. Mistakes with the line number of the file: `line 3: "Stu" is not a day`.

## To and fro

- `calendar_text(name)`: this text from the database: the rules as they were given, but `;` becomes a new line and blanks at the ends of lines and empty lines go; changes by day, holidays by day, moved by the free day. Ends with a new line.
- `calendar_load(text)`: the other way. Replaces everything the calendar with this name had. Returns the name. Wrong: an error, and nothing has changed.
