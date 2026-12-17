# Stitches change, patterns do not

In the workshop `inc` was always the raised increase between two stitches: it takes none and makes one. Since the course with Doña Nieves everybody works the increase out of a stitch: knit one and leave it, pick up behind it: takes one, makes two. The new people write `inc` and
mean that. And `kfb` nobody wants to see any more, it leaves a bump. And there is a cable now.

The stitch file gets blocks. The first lines, as they are, are edition 1. Then

    edition 2
    inc  uses=1 makes=2 symbol=* back=inc en=lifted_increase es=aumento_en_el_punto
    gone kfb

What stands under `edition 2` is said anew on top of edition 1; `gone` takes a stitch away; everything else stays. `edition 3` would go on top of that. The block for now is in `docs/editions/edition2.txt`.

- A pattern says `stitches 2` if it is written for edition 2. **A pattern that says nothing is edition 1, for ever.** The same for a file of motifs: it has its own.
- All we have knitted so far must come out stitch for stitch as before.
- A pattern in edition 2 can `use` a motif from a file in edition 1. The motif keeps its stitches. Where such a stitch is not the same thing in the pattern's own edition (other uses, makes or symbol, or gone), `sw knit` writes it with its edition: `inc@1`, `kfb@1x3`.
- `c6` is new. In an edition-1 pattern it is what it was: a name somebody gave with `let`, or a mistake.
