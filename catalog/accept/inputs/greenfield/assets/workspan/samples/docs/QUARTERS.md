# To the minute

notes/inspection.txt. The labour inspection was here. Quarters of an hour are over: what was worked is paid, to the minute.

## Gone

- `round` does nothing any more. `worktime`, `worktime_in`, `wspan minutes`: to the minute, for all calendars.
- It stands in calendars and calendar files of four years. There it is accepted as before, with any number from 2 to 60, and has no effect. `calendar_text` leaves the line out.
- A new `calendar(...)` with `round` in it: `line 3: round is gone, see docs/QUARTERS.md`, nothing is stored. `calendar_load` the same; the line counts as in the text. My own INSERT of course goes through, and then it is as if the line was not there.

## What we owe

We have to pay back since January. `rounded_off(name, start, stop)`: how many minutes `worktime` gave less than was worked, with the `round` that stands in the rules: exact minutes minus rounded ones. Negative when it was more. Rule by rule: each stretch is rounded with the `round` of the rule under which it started. No `round`: 0. Where stretches of
different rules lie on or against each other they were one stretch to `worktime`; the earlier one's rule counts then.

And per month, table-valued: `rounded_off_months(name, start, stop)`: `month` (`2026-01`), `exact`, `paid`, `owed`. Months in order, also those with nothing. The first and the last are cut at start and stop. As payroll did it, each month for itself: a stretch over the end of a month is two.
