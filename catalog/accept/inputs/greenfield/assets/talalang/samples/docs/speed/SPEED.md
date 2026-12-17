# When there are forty drums

The sound is made in blocks of 256 samples, the last one may be shorter. `tala render ... --stats` ends with one line on the error output:

    stats: blocks=3750 strokes=41 looked=82

- `blocks`: how many blocks were made.
- `strokes`: strokes that begin inside the stretch that was rendered.
- `looked`: how often the engine took a stroke in its hand to find out whether it sounds in a block, starts, has ended, or comes next. Looking at
  the same stroke again counts again. Sounding itself is not looking.

What I expect of it: looking is in proportion to what sounds, not to what is written in the file or to how late we are in the piece. `looked`
stays under eight times the strokes that begin in the stretch or still ring into it (plus 2000 for getting started), with forty layers, with three
hundred, and in minute 59 as in minute 1. A block in which nothing begins costs only the voices that ring.

Memory: however long the piece is, at most 64 MB.
