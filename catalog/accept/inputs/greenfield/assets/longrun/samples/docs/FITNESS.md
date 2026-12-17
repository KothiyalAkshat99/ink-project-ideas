# Fit and tired

Every run has a **load**: for each kilometre line of `show` (also the last one, which is not full), its time in seconds times a factor by its heart: under 130: 1, 130 to 144: 2, 145 to 159: 3, 160 to 171: 5, from 172: 8; no heart: 2. The sum divided by 60, rounded down. Two runs on one day: added.

Two numbers for every day, in thousandths, whole numbers only. Start 0 on the day before the first run.

    fit   = fit   + (load x 1000 - fit)   / 42
    tired = tired + (load x 1000 - tired) / 7

Division rounds towards minus infinity (-1 / 42 is -1). Days without a run have load 0.

`longrun form FOLDER --to 2026-08-31` prints each day from the first run to that day:

    2026-08-03  load 214  fit 5.0  tired 30.5  form -25.5

One decimal, cut towards minus infinity; form = fit - tired, worked out in thousandths first, then cut.

## The book

`FOLDER/form.book` may hold what has been worked out. See BOOK.md when there is one.
