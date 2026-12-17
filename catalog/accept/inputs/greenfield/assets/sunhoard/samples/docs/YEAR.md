# 10. A year, hour by hour

For planning an hour is fine enough. A folder `year/`:

- `house.txt`: `battery 9000`, `lowest 3000`, `start 6000` (Wh).
- `hours.csv`: `day,hour,sun,base,zesa`: Wh of sun and of everything that runs anyway, and 1 if ZESA was there. What really happened.
- `forecast.csv`: `day,hour,sun,zesa`: what was said at midnight about that day: the weather service about the sun, ZESA about its cuts. Both lie a little.
- `jobs.csv`: `name,wh,hours,first,last,every`: the geyser takes 1500 Wh in each of 2 hours in a row, the first not before hour 5 and the last hour is at most 17, on every day (`every` 1; 7 means on days 6, 13, 20 ... counted from 0).

**Each hour**: need = base + the jobs that run. Sun first. If there is too much, it goes into the battery up to full, 90 of 100 stay (rounded down). If it is too little: with ZESA the rest is bought; without, the battery gives down to `lowest`, and what is still missing is **dark**. ZESA does not charge this battery.

**Points**, and few are good: 1 for every 10 Wh bought, 1 for every Wh dark, 3000 for every job that was not done that day. Whole numbers, at the very end rounded down.

`sunhoard year FOLDER --way early|noon|plan` prints one line per job and day, `day,name,start`, in the order of days and then of jobs.csv (a job left out: `day,name,-`), and as the last line `points 184210`.

- `early`: every job at its first possible hour.
- `noon`: every job so that its middle is as near to 12:30 as possible; the earlier one of two.
- `plan`: yours. The plan for a day is made at midnight. It may use: everything about the days before, the battery as it is, forecast.csv for **this** day, and the jobs. Not hours.csv for today or later. I will find out.

I have kept books about both simple ways for a year. Yours has to have at least **5 % fewer points** than the better one of them, in any year I give it, or we stay with noon.
