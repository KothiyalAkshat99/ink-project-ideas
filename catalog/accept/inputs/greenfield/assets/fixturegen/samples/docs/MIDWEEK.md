# Midweek grades (term 3)

From 22 July the zone also runs the secondary schools' Wednesday competition. A season folder may now have:

- grades.csv: `day` (`sat` or `wed`, empty = sat) and `minutes` (game length, empty = 60). Secondary games are
  40 minutes.
- venues.csv: `wed_starts` = Wednesday start times (empty = no Wednesday games there). `starts` stays the
  Saturday list.
- calendar.csv: Wednesdays as well as Saturdays.

Rules that change:

- A grade's playable dates are the calendar dates on its own weekday (the rest-weekend rule is for Saturday
  grades only; holidays and the school rule apply to all).
- SLOT: a Wednesday game must start at one of the venue's `wed_starts`.
- COURT: overlap uses each game's own length (start to start + minutes).
- EARLY on a Wednesday: start - minutes < 15:15 (the team leaves school at 15:15; no warm-up allowance).
- The bridge's +20 is for Saturdays only. The travel report's earliest_leave looks at Saturday games only.

Everything else, and every season without these columns, works exactly as before.
