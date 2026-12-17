# chiproll 2

I know more now than in April. A song that begins with `chiproll 2` is calculated better:

- Periods are rounded to the nearest, not cut (high notes were audibly too high!). Same formula, half up.
- Volumes too: (list * pattern) / 15 rounded to the nearest, half up.
- `vib` has its depth in eighths of a semitone, so that it is the same high and low: instead of the depth D take D * (period of the note - period of the next higher note) / 8; then * t / speed as before, all in one and cut towards 0 at the very end. The note is the one with arp; for B-8 the next higher one is calculated too.
- At the start the volume is C and not F, so that there is room for accents.
- Everything else as before.

**And all songs that begin with `chiproll 1` stay as they are.** The same log, byte for byte, at 50 and 60, in the WAV, packed. There are sixty of them, some are on cartridges. The tracker writes a `chiproll 1` song as a `chiproll 1` song.

In a `chiproll 2` song these lines (above `order`) bring back single things: `pitch cut`, `loudness cut`, `vibrato periods`, `start F` (any hex digit: the volume at the start). In a `chiproll 1` song they are a mistake. The tracker writes them behind `pan`'s old place, in this order, if given.
