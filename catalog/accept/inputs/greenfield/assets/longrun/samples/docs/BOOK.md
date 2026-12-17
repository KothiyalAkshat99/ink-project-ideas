# The book of form

Nine hundred days and `form` reads every run file again each time I ask. On the old phone in Termux that is twenty seconds.

`FOLDER/form.book` keeps what has been worked out. What is in it is up to you, I may delete it any time, and broken or old it must do no harm.

`--stats`, last lines on stderr: `runs read: 1` (files opened to work out a load), `days computed: 31` (days whose fit and tired were worked out new).

- Nothing changed: 0 runs, 0 days. To know that a file is unchanged you may look at its size and time, or read its bytes for a fingerprint, that does not count as reading the run.
- An old run corrected, added or deleted: only that run is read, and only the days from its day on are computed; up to 31 days before it may be done again if that is simpler for you. The others stay.
- `--to` a later day than last time: only the new days, with the same 31 to spare.
- What is printed is always what an empty book would give. A file that was replaced by another one **of the same size and time** (my sync does that, it sets the time back) must be noticed too. So time and size alone are not enough.
