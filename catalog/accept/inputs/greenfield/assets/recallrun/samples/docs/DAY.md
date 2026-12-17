# My day ends at 4

At 00:30 I am not in tomorrow. I am still studying.

## Study day

A study day goes from 4:00 to 4:00, and has the date on which it began. 02:15 on 3 March is 2 March. Which clock: the one where I was.

* A line with an offset (`+06:30`): that offset.
* A line with `Z`: the phone writes these. It does not know where it is. `me/where.txt` knows:

      2026-02-10T09:00:00+06:30 +08:00 Singapore
      2026-02-21T19:30:00+08:00 +06:30 Mandalay

  From this moment on, this offset. Before the first line, or without the file: `+06:30`. The lines can be in any order. `--now` and `--at` with `Z`: the same.

## Due

* An interval of N days: due on study day D + N, D is the study day of the review. The whole day, from 4:00 on. 23:50 or 03:10, no difference.
* `again`: 10 minutes after, as before, real minutes.
* Today, for `due`: the study day of `--now`.

Printed: `due since 2026-03-04`, `next 2026-03-04`, `due 2026-03-04` for days. After `again` the moment, as before. `due` first has the days, oldest first, then the `again` ones, oldest first. Same: order of the decks.

Flying to Singapore makes my day shorter by an hour and a half, flying back makes it longer. No card may be lost or come twice because of it. A date can also come twice or never when somebody flies far. So: dates are compared, not counted.

## recallrun day --now TIME

    study day 2026-03-02, ends in 1 h 45 min
    31 answers, 6 again
    4 due, 12 new

Answers of this study day, each by its own clock. Due now. Cards that could be new now, all of them, not only five. Minutes: what has begun counts, `0 h 1 min` one second before 4.
