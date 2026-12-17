# Tihai

A phrase three times, with the same gap between, so that the last stroke of the third time is sam. Everybody in the hall counts along and
everybody breathes out together. Working out where to begin is arithmetic, and I do it on my fingers on the tram.

`tala tihai PIECE --phrase "[dha ti] [ge na] dha"` takes the taal (and the bols and names) from PIECE and prints every way it fits:

    cycles 1 start 8+1/2 gap 1/4 length 8+1/2

- Gaps from 0 to 4 matras, in steps of a quarter.
- `length`: from the first stroke's matra to the last stroke, that is three phrases and two gaps, but the last phrase only up to where its last
  stroke begins. Rests at the end of the phrase count between the repeats, not after the last one.
- It begins in the first of `cycles` cycles, at matra `start`, and its last stroke is the sam right after them. `start` lies inside that first cycle.
  At most 3 cycles.
- Shortest first; with the same length, the smaller gap first.
- Numbers the way the stroke list writes them: `7`, `1/4`, `14+1/2`.
