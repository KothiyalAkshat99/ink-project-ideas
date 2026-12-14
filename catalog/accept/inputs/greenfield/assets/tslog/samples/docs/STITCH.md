# One series from many cards

Volunteers swap a station's card every twelve days or so. At a swap the logger writes its RAM copy of the last 24
hours onto the new card first, so consecutive cards overlap by about a day. Sometimes the RAM copy differs from
what the old card got (it was re-calibrated in between, or a sensor was replaced that morning).

## tslog stitch CARD... --channel NAME --csv OUT [--gap SECONDS]

* All cards must be of the same station id: otherwise exit 2, `stitch: CARD is RO-AP-07, not RO-AP-06`, nothing
  written. Cards may be given in any order.
* OUT: header `utc,value`, one line per distinct time of the channel over all cards, in time order.
* The same time on two cards with the same value is a duplicate (written once). With different values it is a
  conflict: the card whose last record is newest wins (it was written later).
* `--gap` (default 3600): two consecutive rows further apart than this are a gap.

Stdout, exactly:

    stitch: RO-AP-06 cards=3 rows=48960 duplicates=1430 conflicts=10 gaps=1
    conflict: 2026-05-25T05:00:00Z kept=1.521 dropped=1.514
    gap: 2026-05-10T23:59:00Z .. 2026-05-13T00:00:00Z

`duplicates` counts the extra copies dropped; one `conflict` line per conflicting time in time order (kept and
dropped value); one `gap` line per gap in time order (the rows on either side).
