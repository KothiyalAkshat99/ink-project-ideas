# take

Halima has a good power stage on her branch. I want that. Not the rest.

## Parts

`kimerge take FROM --parts R5,J4 --into MINE --out FILE`

- The footprints with these references come over as they are in FROM: pads, texts, position, id.
- If MINE has a footprint with the same id, it is replaced, in its place. Else it goes behind the last footprint.
- Nets go by name. A net that MINE does not have gets the next free number at the end of the table. Numbers of FROM mean nothing in MINE.
- If MINE has another footprint (another id) with that reference: nothing is written, `R5 is there already`, exit 1.
- A reference that FROM does not have: `no R99`, exit 1. Also nothing written.
- Nothing else changes in MINE. Not one byte of the other lines.

## With tracks

`--tracks`: also the segments, arcs and vias of FROM that end on a pad of a taken part, and what goes on from there, as long as it does
not reach a pad of a part that was not taken. Precisely:

- Two ends touch when they are the same point (0.001 mm) on the same layer. A via touches on F.Cu and B.Cu. A pad touches with its centre, on the layers it
  has (`*.Cu` is both).
- Start at the pads of the taken parts. A piece that touches something taken is taken too, if both its ends are free of pads of other parts. A piece with one end
  on a pad of a part that was not taken stays away.
- Same id in MINE already: replaced.

Position of a pad: part position, plus the pad's `at` turned by the part's rotation. KiCad turns against the clock with y going down: x' = x cos a + y sin a, y' = -x sin a +
y cos a. The angle inside the pad's `at` has the part's rotation in it already; not needed here.

## Again, somewhere else

`--at X,Y` moves the taken things: the first part named ends up at X,Y, the others and the tracks along with it. And `--as R20,J9`: new references, in the order of `--parts`.
With `--as` everything taken gets new ids: the new id of a thing is made from the old one and the new reference of the first part, however you like, but the same call gives the same
file, and ids stay in their usual form (8-4-4-4-12). Their `path` goes, there is no symbol for them. That way I can put the same stage on a board four times.
