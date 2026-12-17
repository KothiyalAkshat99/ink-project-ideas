# 2. Graphs

I have drawn curves for 38 years. A number without a curve is a rumour.

Lateness of a packet = arrival - 5000 x place, and from that the smallest one of the recording subtracted. So the fastest packet has 0. Microseconds, integer.

## 2.1 jam graph

    jam graph evening.rec

      0-2    ms ################################################## 812
      2-4    ms ############# 203
      4-6    ms  0
      ...
      >100   ms # 2
    half within 1.204 ms, 99 of 100 within 24.011 ms, all within 131.090 ms

- Classes of 2 ms: lateness from 0 to below 2000 is the first. From 100000 on: the last row. Rows from the first to the last one that is not empty; those between also if empty.
- Two blanks, the class left aligned and six wide, ` ms `, the bar, a blank, the count.
- The bar: 50 for the largest class, others count x 50 / largest, rounded up.
- Packets that are there twice: only the first. `--who` as with `play`.
- "half within": the packets sorted, the one at position ceil(n x 0.5), from 1. 99 of 100 the same with 0.99.

## 2.2 jam lane

    jam lane evening.rec

       0.0 s    1.2   14.0 |#######
       1.0 s    0.8  131.1 |##################################################+  2 missing

One row per second of **arrival**, from the first packet on (a row for seconds without packets too: `-` in both columns and no bar). Columns: start (`%6.1f s`), the smallest and the largest lateness in it in ms (`%6.1f`, a blank before each), ` |`, one `#` per 2 ms begun of the largest, at most 50, then `+`. `missing`: places between the lowest and the highest place that arrived in this second, for which no packet ever came. If 0: nothing.
Rounding to one digit: half goes up.
