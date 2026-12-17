# Calendars

## The week

    SELECT calendar('office', 'Mon-Fri 08:00-12:00 13:00-17:00
    Sat 08:00-13:00');

One line per rule: days, then stretches. Days `Mon Tue Wed Thu Fri Sat Sun`, `Mon-Fri` from to, `Sat-Mon` goes over Sunday, several with `,`: `Mon,Wed,Fri`. Instead of a new line also `;`. A day that is in no line is free. In several lines: all of them.
Stretches `HH:MM-HH:MM`, the second one later, `24:00` is allowed as the end. Those that overlap count once.

`calendar(name, rule)` stores it and returns the name; the same name again replaces it. Mistakes are errors, with the line: `line 2: "Stu" is not a day`, `line 1: "8-12" is not a stretch`. Then nothing is stored.

It stands in an ordinary table, made at the first use:

    CREATE TABLE workspan_calendar(name TEXT PRIMARY KEY, rule TEXT NOT NULL)

with the text as I gave it. I look into it, and **I also write into it with my own SQL.** What stands there counts, at once.

| | |
|---|---|
| `worktime(name, start, stop)` | minutes of work from start to stop |
| `is_work(name, t)` | 1 or 0 |
| `work_after(name, start, minutes)` | the first moment at which that many minutes of work have passed since start. 0 minutes: start itself |

- start later than stop: an error as in docs/SPANS.md. The same: 0.
- No such calendar: `no calendar "ofice"`.
- `work_after`: negative minutes: `-5 minutes`. When within 20 years there are not enough: NULL.
- NULL in, NULL out.

## Holidays

`holiday(name, day, title)`: that day is free. With title NULL it is not one any more. Returns the day. In a table too, made when it is needed:

    CREATE TABLE workspan_holiday(calendar TEXT NOT NULL, day TEXT NOT NULL, title TEXT NOT NULL, PRIMARY KEY(calendar, day))

## Quarters

Payroll counts quarters of an hour. A line `round 15` in the rule: `worktime` then rounds **each stretch that was worked**, after cutting it at start and stop: up to 7 minutes over are dropped, from 8 on it is the next quarter. Any other number of minutes from 2 to 60 the same way, half and more goes up.
`is_work` and `work_after` do not round.

## One by one

`work_spans(name, start, stop)`, table-valued: `start`, `stop`, `minutes`, the work between the two, cut at both ends, in order, touching ones as one. Not rounded.
