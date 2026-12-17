# The pen in the air

A pen in the air draws nothing and takes time. `--plan` with `draw` and `hpgl` puts the strokes in a better order, and turns a stroke round when its end is nearer than its
beginning. Nothing else changes: same strokes, same points, one pen after the other in rising order. Without `--plan` the order stays the one of the sketch.

`--stats` ends with one line on the error output:

    stats: strokes=20000 travel=31.40 looked=812345

- `travel`: the way of the pen in the air in metres, from 0,0 (upper left) to the first stroke and then from stroke to stroke as they stand in the file, also across a change of pens.
- `looked`: how often the program looked at a stroke to see whether it could be the next one or could be moved.

What I want, measured on these sheets:

| sheet | strokes | as I wrote it | planned: at most |
|---|---|---|---|
| sketches/01-first/milpa.fern | 225 | 5.4 m | 2.2 m |
| sketches/04-field/lluvia.fern | 20000 | 3522 m | 45 m |
| sketches/04-field/surcos.fern | 1800 | 351 m | 6 m |

and `looked` at most 400 for every stroke. I know that comparing everything with everything would find a good way too; on lluvia I went to buy tortillas and it was not done when I came back. Another sheet
of mine should come out just as well, so no tricks with the names.
