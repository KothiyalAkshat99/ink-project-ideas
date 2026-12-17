# Studio

Moving things by hand, after the sketch has been grown. The sketch file stays as it is. For now I write down what I would do, one command on a line:

    fern studio FILE --script steps.txt --out-dir FOLDER

| command | does |
|---|---|
| `move PART 12 -3.5` | moves the part |
| `turn PART 15 100 70` | turns it by 15 degrees around 100,70 |
| `pen PART 3` | everything in it with pen 3 |
| `reseed PART 8` | grows the part anew, as if the seed of the sketch were 8 for this part alone. Its moves, turns and pen stay |
| `drop PART 14` | takes out the 14th stroke of the part as it is now, counted from 1, before anything is hidden |
| `copy PART NAME` | a second one with a new name, on top of everything; from then on a part like any other |
| `front PART` | brings it on top of everything |
| `delete PART` | away with it |
| `undo`, `redo` | one step back, one step forward |
| `list` | the parts from the bottom to the top, with the number of their strokes |
| `save NAME.svg` | the drawing as it is now, into FOLDER, like `fern draw` |

For every command one line on the output, with the number of its line in the script: `3 ok`, `4 refused: no part agavez`, `7 sky:240 agaves:33`, `9 saved b.svg`. Empty lines and comments
are skipped.

- `undo` takes back any command that changed something, whatever it was. The drawing is then what it was, to the byte, also the strokes I had dropped from a part that was grown
  anew in between.
- A refused command changes nothing and is not a step. `save` and `list` are not steps.
- After an `undo`, a new command that changes something throws away what could be redone.
- `undo` with nothing left, `redo` with nothing left: refused.
- Dropped strokes are gone from the part until `reseed`; the newly grown part has all its strokes again.
