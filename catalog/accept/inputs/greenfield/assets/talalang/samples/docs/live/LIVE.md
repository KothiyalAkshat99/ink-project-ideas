# Changing a piece while it plays

On stage I keep the piece open in the editor. Every time I save, the new file should be what we hear, from the next sam, and nobody in the
room should hear a seam. To work on this at home without a stage I write the evening down:

    # when, which file
    0:10.5 v2.tala
    0:21 v3.tala

`tala live start.tala --script edits.txt --to 0:30 --strokes played.csv --log evening.log --out evening.wav`

`start.tala` plays from the beginning. At each time in the script the file named there (next to the script) has been saved. `--to` is where the evening
ends. `--strokes` is the list of what was played, in the form of `tala strokes`, up to the end (a stroke exactly at the end is not in it). What falls together
is in the order of the layers' names. `--only` works here too. Any of the three outputs can be left out.

## What a save does

- It takes effect on the next sam. A save exactly on a sam counts for that sam.
- A layer is **changed** when it would play something else: other strokes, another length, another level. Spelling it differently, moving it in
  the file, renaming a `let`, or a comment is no change.
- A layer that did not change goes on as if nothing had happened. My line of 7 over 16 must come round where it would have come round without the save.
- A changed layer begins its new line from its first matra on that sam; so does a new one. A layer that is not in the file any more stops there.
- Strokes that are already ringing ring to their end.
- A file with a mistake is not taken. We go on with what we had, and the next good save works as usual.
- Taal, tempo, kit and lean stay those of `start.tala` for the whole evening.

## The log

One line for each save, the time as it is written in the script:

    0:10.5 v2.tala: on cycle 3 changed right
    0:21 refused v3.tala:5:24
    0:40 v4.tala: on cycle 6 changed bell,right new tanpura gone seven
    0:52 v5.tala: nothing changed

changed, new, gone in this order, each only when there is something; names in order of the alphabet, with commas.

The laptop also runs the projector. With `--stats`, `stats: layers_built=N` as the last line on the error output: how many layers
were worked out from their text into strokes to play, all of `start.tala` and after that only layers that changed or are new. A save that
touches two of forty layers is two.
