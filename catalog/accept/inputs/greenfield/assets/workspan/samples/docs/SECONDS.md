# Seconds, and the old databases

The new looms report seconds. And there are eleven databases: payroll 2022 to 2025, one per hall, two on the laptops of the mechanics, one that was burnt on a CD for the inspection.

## Seconds

- Times may have seconds: `2026-03-20 22:00:17`. What comes out has them when they are not `:00`. So nothing that was there before looks different.
- `span_minutes`, `worktime`, `worktime_in`, `minutes` in the tables: a whole number as before when it is one, else with a fraction: 90 seconds are 1.5. `work_after` takes such minutes too, to the second, rounded to the nearest one, half up.
- Rules of calendars stay in minutes.

## The new form of spanindex

Texts of 16 letters, twice, 100,000 times. New tables keep numbers:

    stops_data(id INTEGER PRIMARY KEY, start INTEGER NOT NULL, stop INTEGER NOT NULL, ...)

seconds since 1970-01-01 00:00, without any time zone. Further columns as before. And every database into which the new version has written one of its tables for the first time says so: `workspan_meta(key TEXT PRIMARY KEY, value)`, row `version`, `2`. In a database without it: version 1.

## The old ones

- A database of the first version, as docs/CALENDAR.md, SHIFTS.md and JOIN.md describe it, or only a part of these tables, opens and works: everything in those documents, reading and writing. Read-only, too.
- **It stays what it is.** Hall 2 has the old extension. After my SELECTs, INSERTs, `calendar(...)` and `holiday(...)` with the new one the same file must still be one that the old one can use: no new tables but those of these documents, texts in `stops_data`, no `workspan_meta`. A time with seconds can not go into an old spanindex: `seconds need workspan_upgrade()`.
- Indexes and generated columns with `span_minutes(...)`, views, triggers: as before.

## Moving

`workspan_upgrade()` makes version 2 of it, all spanindex tables, and returns how many. All or nothing, like any statement. On one that is 2 already: 0. Afterwards every query gives what it gave, in the same connection too.

`workspan_version()`: 1 or 2. A database whose version is higher: every function and table that needs its tables says `made by a newer workspan (version 3)`. `span(...)` and its like work all the same.
