# Several lines at once

`play` is one line. A piece has more, and each is a layer:

    layer theka level 0.5: dha dhin dhin dha | dha dhin dhin dha | dha tin tin na | na dhin dhin dha
    layer right level 0.9:
       dha ti [te dha] ti | te dha tu na
    layer tanpura level 0.4: pa - - - sa - - - sa - - - SA - - -

- `level` multiplies the loudness of everything in the layer. Left out, it is 1.
- All layers begin together on the first sam. Each goes round in its own length: `right` above is 8 matras and goes round twice in a
  cycle; a line of 7 matras would begin somewhere else in every cycle. That is wanted.
- A bar must stand where a vibhag begins, counted from the start of the layer, round and round.
- Several `kit` lines may stand in a file. They add up; of two bols with the same name the later one counts.
- `play` is simply a layer with the name play. Two layers with one name is a mistake.
- `dha!` is struck half as hard again (1.5 times the level), `dha?` at half. `*3` after a bol or a `[ ]` says it three times: `[ti te]*3`.
- `tala strokes` shows all layers together. What falls together comes in the order of the layers in the file.
- `--only theka,tanpura` plays only these, `--mute right` all but these, with `render` and with `strokes`.

## A hand, not a machine

`human 8 seed 3` in a file moves every stroke by chance, up to 8 ms early or late. The same file and the same seed give the same
file again, to the byte. The `matra` column still shows what is written, `sample` shows what is played. Nothing is played before the start.
