# The season folder

One folder per season, plain CSV files. `season/` is the 2026 pilot (four grades, 32 teams, three venues).

Reading rules for every CSV here and in schedules:

- UTF-8, comma separated, the first row is the header, quoting as in RFC 4180 (a field may be in double quotes;
  a doubled quote inside is one quote).
- Columns are found by their header name, in any order; header names are matched without case and without
  surrounding spaces. Extra columns are ignored.
- Blank lines are ignored. Values are taken without surrounding spaces.

| File | Columns | Notes |
|---|---|---|
| grades.csv | code, name, legs, school, max_travel | `legs` 1 or 2 (a second leg repeats the first with home and away swapped). `school` Y/N. `max_travel` is for the travel rules (later); ignore it for now. Row order is the grade order. |
| teams.csv | id, name, club, grade, region, base | Row order within a grade is the draw order. `base` is where the team travels from. |
| venues.csv | id, name, region, surface, courts, starts, grades | `courts` numbered 1..courts. `starts` = the Saturday start times, space separated, HH:MM. Every game is 60 minutes. `grades` = space-separated grade codes allowed at the venue, or `*`. |
| calendar.csv | date | The zone's Saturdays (ISO dates). |
| holidays.csv | date, name, rest | NZ public holidays. `rest` Y = the zone does not play the Saturday of that long weekend. |
| terms.csv | term, start, end | State school terms (inclusive). |

## Which Saturdays a grade plays

A grade's playable dates are the calendar dates, in order, minus:

1. any public holiday date itself;
2. the Saturday of the long weekend of a holiday with `rest` = Y: the day after a Friday holiday, two days
   before a Monday holiday, or the holiday itself if it falls on a Saturday. In 2026 that is Matariki
   (Friday 10 July), so no grade plays Saturday 11 July;
3. for a school grade (`school` = Y), every date that is not inside a school term (the school holidays).
   Term 2 ends Friday 3 July and term 3 starts Monday 20 July, so school grades also miss 4 and 18 July.
