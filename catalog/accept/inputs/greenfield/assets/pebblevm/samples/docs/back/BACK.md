# Backwards

In `pebble debug`:

    > back 5            five instructions back
    > back frame        to the beginning of this frame; if it is there already, to that of the one before
    > goto 120000       to the moment when so many instructions were done, forwards or backwards
    > back run          backwards to the last breakpoint (the moment before that instruction was done), or to the start if there is none

All print where it is then. Before the start there is nothing: `#0`.

Every moment is exactly as it was: registers, memory, screen, keys, random numbers, cycles. From there one can go forwards again, and it comes out the same.

- Any moment since the start, also after twenty million instructions, and the program needs at most **100 MB** for all of it.
- Not by running everything again: for one command at most 400000 instructions more than the way it goes. With `--stats` the last line is `replayed N`: of all `back`, `goto` and `who`, the largest number of instructions calculated beyond the distance between where it was and where it is now (`nobody` and "to the start" do not count).
