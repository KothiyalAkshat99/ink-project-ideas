# Spans

A span is a piece of time from a minute to a minute: `2026-03-20 22:00/2026-03-21 06:00`. The first minute belongs to it, the last one does not. So two shifts that follow each other do not overlap.

A set is several spans with `,` between: sorted, none of them overlapping or touching. `2026-03-20 08:00/2026-03-20 12:00,2026-03-20 13:00/2026-03-20 17:00`. One span is a set too. There is no empty span; where nothing is left, it is NULL.

Times are text, as SQLite has them: `YYYY-MM-DD HH:MM`. With `T` instead of the blank, or with `:00` seconds at the end, is accepted; what comes out has the blank and no seconds. A day alone is its midnight. Years 1900 to 2199. We have one time zone and no summer time.

## Functions

| | |
|---|---|
| `span(start, stop)` | the span |
| `span_start(s)`, `span_stop(s)` | first start, last stop of a set |
| `span_minutes(s)` | minutes, all spans of the set together, an integer |
| `span_overlaps(a, b)` | 1 if they have a minute in common, else 0. Sets too |
| `span_and(a, b)` | what they have in common: a set, or NULL |

- If an argument is NULL, the result is NULL.
- A set that is not in order when it comes in (overlapping, touching, unsorted) is put in order first.
- Wrong input is an error, not NULL. NULL is for "nothing". I have been looking for such NULLs for half of my life.

      "2026-02-30" is not a time
      "2026-03-20 22:00" is not a span
      2026-03-21 06:00 is not before 2026-03-20 22:00

  The last one when start is the same or later; both as they come out. The text in quotes as it came in.
- They can be used in an index, a generated column and a CHECK.

## Putting together

- `span_or(a, b)`: both together. If one is NULL: the other one.
- `span_minus(a, b)`: a without b. If b is NULL: a.
- `span_union(s)`: aggregate, all together, touching ones become one. NULLs do not count, no rows at all is NULL.

## Taking apart

`span_each(set)`, a table-valued function: columns `n` (from 1), `start`, `stop`, `minutes`. NULL gives no rows. I want to join it with the set from another table.
