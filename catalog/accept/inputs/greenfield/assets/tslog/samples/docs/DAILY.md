# Daily summaries for the Someș group

The hydrology group we share data with keeps its sheets in hydrological days, like the paper sheets of the old
gauge readers: a day runs from 07:00 local time (ora României: EET in winter, EEST in summer) to 07:00 local the
next morning, and is named by the date it starts on. Days with a clock change are 23 or 25 hours long.

## tslog daily CARD --channel NAME --csv OUT [--from-day D] [--to-day D]

CARD is a v3 card or a legacy folder. One line per day that has at least one record of the channel, in date order;
`--from-day` / `--to-day` (inclusive, `2025-06-01`) limit the days. Header and columns:

* sample channels: `day,hours,n,min,max,mean`
* counter channels: `day,hours,n,sum`

`hours` is the length of that hydrological day (23, 24 or 25); `n` the number of records in it. min, max and sum
with the channel's decimals; mean with one decimal more, rounded half away from zero (compute it from the stored
integers, not from floats). A day at the start or end of the card is reported with whatever records it has.
Prints `daily: NAME days=N`.
