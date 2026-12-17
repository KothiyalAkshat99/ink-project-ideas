# merge

git merges lines. A board is not lines. Two people add a net, both get number 23, git is happy, the board opens, and LOAD is connected to TX.

## What is the same thing

- A thing is a bracket directly in the file that has a `tstamp` (or `uuid`). Same id, same thing, wherever it stands.
- A thing has parts. A bracket inside with its own id is found by the id, a `property` by its name, any other by its word: `at`, `layer`, `size`. If a word is there more than once,
  all of them together are one part. The plain words behind the opening word are one part too, I call it `words`.
- Pads, `fp_text`s and properties have parts of their own, the same way. Everything else inside a thing is taken whole: an `at` is one part, not three.
- Nets are their name. The number is nothing, never a change, never a conflict.
- What has no id and stands directly in the file (`paper`, `layers`, ...) is found by its word and taken whole, except `general`, `title_block` and `setup`: of those each line for itself.
- Order, blanks, `1.50` or `1.5`, quotes or none: the same.

## Merging

`kimerge merge BASE OURS THEIRS PATH`: that is what git calls with `%O %A %B %P`. Result goes into OURS. PATH is only the name.

For each part: both have the same: that. One has it as in BASE: the other one's. Both changed it, differently: conflict. Coming and going are changes too.
One deletes a thing and the other did not touch it: gone. One deletes it, the other changed something in it: conflict about the whole thing.

Nets: a net is in the table when it is in BASE and nobody took it out, when somebody brought it, or when something uses it. Number 0 is the empty one.
A net was **renamed** by one of us when its name is gone from that table, everything that had it in BASE and is still there has one and the same new name, and BASE does not know that name. Then the
other one's things on the old name get the new name as well: her new track on `N$1` belongs to `VIN` now. Renamed by both, differently: one conflict for the net, not forty for the pads.

Who merges whom is all the same. No conflict: both ways the same file, byte for byte. What nobody touched stays as it was written in BASE.

## Conflicts

Exit 0: clean. Exit 1: conflicts. OURS is then still a board that opens: everything merged that can be, and in the conflicts what OURS had. No `<<<<<<<` in it, ever.
The conflicts are in `OURS.conflicts` next to it (the name of the file OURS plus `.conflicts`), and on stderr one line: `sunbox.kicad_pcb: 2 conflicts` (or `1 conflict`), the name is the one of PATH without folders. With git that file is a temporary one, so when PATH exists the conflicts go to `PATH.conflicts` instead.

    conflict 1
    thing footprint 5f0c2c7e-0c0b-4c62-a3f1-5d6c1f0e7a11 R5
    part fp_text 1b6e07a2-90c4-4d5e-a3b8-7e12c4d5f601 / words
    base value "10k"
    ours value "12k"
    theirs value "15k"
    take

- `thing`: its word, its id, and for parts the reference (BASE's, else OURS', else THEIRS'). For a net: `net N$1`, part `name`. For what has no id: `file`.
- `part`: the way there, with ` / ` between. A bracket with an id: word and id, `pad 11aa.../ size` has the full id. The whole thing: `all`.
- The three values: the text of the file, each run of blanks one blank, none behind `(` or in front of `)`; nets with their name only, `(net "PV+")`, also in pads. Something that is not there: `-`. For net names the bare name.
  If one word is there more than once, all of them, a blank between.
- Order: nets by name; then `file`; then by id; within a thing by `part`, plain byte order.
- Exchange OURS and THEIRS and `ours` and `theirs` are exchanged, nothing else.

## Settle

I write `ours`, `theirs` or `base` behind each `take`. `kimerge settle FILE` reads `FILE.conflicts`, puts the values in, deletes `FILE.conflicts`, exit 0.
While a `take` is empty: `3 of 5 still open`, exit 1, both files stay as they are.
