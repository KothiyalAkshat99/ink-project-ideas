# Parts

A big sketch has parts, and I work on one of them while the others are finished.

    part sky pen 1 { ... }
    part agaves pen 3 { ... }

- Parts are drawn in the order in which they stand, one over the other. What stands outside is the part called `rest`.
- `pen N` after the name may be left out.
- **Every part has its own chance.** Its `rand` depends on the seed of the sketch and on the name of the part, on nothing else. If I draw one more star in
  the sky, not one leaf of the agaves may move. Nor if I put a new part between them.
- `--only sky,agaves` with `draw` and with `hpgl` draws these parts alone: the same strokes as in the whole, but solids of parts that are not drawn hide nothing.

`fern parts FILE` prints one line for each part, in the order in which they first appear, strokes counted and measured before anything is hidden, length in mm with one decimal:

    sky pens=1 strokes=240 length=1893.4
    agaves pens=1,3 strokes=33 length=1220.0
