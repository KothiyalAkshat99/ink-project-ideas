# Leaning on a matra

    lean 3 +12ms
    lean 1 -2.5ms

Every stroke that is written in matra 3, from its beginning up to the next matra, in every cycle and every layer, is played 12 ms late; what is written in
matra 1 is played 2.5 ms early. One decimal at most. The matra in the stroke list stays the written one, only `sample` moves. Nothing is played before
the start of the piece: what would come earlier comes at 0. The order of the list stays the written order.

## From a recording

`tala lean TAPS.csv` reads measured taps (`matra,ms`, many per matra) and prints the lines to paste into a piece:

    lean 1 -2.4ms
    lean 3 +11.3ms

The plain average for each matra, rounded to a tenth of a millisecond, a half away from zero. Always with its sign and one decimal. In order of the
matras. A matra whose average comes out as 0.0 gets no line.
