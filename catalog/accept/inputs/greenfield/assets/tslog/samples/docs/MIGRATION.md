# Migrating the legacy archive

## tslog migrate DIR CARD --blocks N --report FILE

Reads a legacy v2 folder (docs/LEGACY.md rules, all of them) and writes a new v3 card CARD of N blocks with the
same station id, the name in comma-below form, and channels CH1.. as ids 1.. with their names, units, decimals and
kind. Records go in in file order. A record whose UTC time is earlier than the last record already migrated is
skipped (a clock reset on the old loggers); everything else is kept. If the records would not fit in the ring
without wrapping, exit 2 and write nothing.

The report FILE, exactly:

    migrate: RO-AP-02 Gârda de Sus
    source: legacy-v2 days=14 lines=6406
    ignored: DATA/20241030 (2).TXT
    channel level records=2022
    channel temp_w records=2022
    skipped: DATA/20241029.TXT:151 time goes backwards
    skipped: DATA/20241103.TXT:457 torn last line
    result: records=6403 skipped=3

* `days`: data files; `lines`: lines read from them, a torn last line included.
* one `ignored` line per file in DATA/ that is not a data file, in name order.
* one `channel` line per channel, in STATION.TXT order: records written to the card.
* one `skipped` line per line not migrated, in reading order: `FILE:LINE` (from 1) and the reason, one of
  `bad line`, `unknown channel`, `nonexistent local time`, `time goes backwards`, `torn last line`.
* `result`: records written, lines skipped.

Prints `migrate: DIR -> CARD records=R skipped=S` on stdout.
