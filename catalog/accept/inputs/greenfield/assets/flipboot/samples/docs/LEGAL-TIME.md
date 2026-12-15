# Legal time in the schedule block (Youssef, October 2026)

Schedules stay in local time, which is what farmers and agronomists use. The schedule file gains lines that give
the legal-time changes; the field team publishes them per year with the schedule (schedules-2026/):

    offset +01:00                     # the offset before the first change
    change 2026-02-15T02:00Z +00:00   # from this UTC instant the offset is +00:00
    change 2026-03-22T02:00Z +01:00

A schedule without change lines keeps meaning exactly what it meant before.

Local times that happen twice (15 February 2026, 02:00-03:00 local) or never (22 March 2026, 02:00-03:00 local):
- a window whose start time happens twice starts at the first occurrence and lasts its minutes of real time;
- a window whose start time does not exist that day starts at the moment the clocks jump (03:00 local, 02:00Z on
  22 March 2026) and lasts its minutes of real time;
- days are local days; the 15-minute guard before a start is real time as well.
