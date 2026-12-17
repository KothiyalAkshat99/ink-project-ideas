# schematics, and two R9

## Schematics

`.kicad_sch` merges like a board, docs/MERGE.md, without nets. In addition:

- Everything there has a `uuid`.
- `lib_symbols` is a drawer: each `symbol` in it is found by its name and taken whole.
- `instances` is taken whole, like anything else.

## Two R9

I add a resistor, KiCad calls it R9. Halima adds one, R9 too. Merged: two R9. It opens. The shop gets a list with one resistor too few.

- After merging, if several things have the same reference, and not all of them had it in BASE already: one keeps it, the others get new ones.
- On the schematic: the one that BASE had keeps it. If BASE had none, the one with the smallest `uuid`.
- The others, smallest uuid first: same letters, the smallest number that nobody has, neither in the result nor in BASE, OURS or THEIRS.
- A symbol has its reference in two places, the property `Reference` and in `instances`. Both.
- References that begin with `#`, or end with `?`, are left alone.
- **The board has to come to the same answer.** git merges the two files one after the other, and the board does not know the schematic. A footprint knows its symbol: the last id in its `path`. So on
  the board it is the symbol's uuid that counts, not the id of the footprint. No `path`: its own id.
- stderr, one line for each, for a clean merge too: `R9 is now R12`. If both have conflicts and new numbers, the numbers first.
- The conflicts say the reference as before.

## Rules

Halima places, I route. I don't want to be asked about every `at`. A file `kimerge.rules` in the folder where `merge` runs:

    # who wins
    prefer theirs at
    prefer ours width

`prefer ours|theirs PART`: a conflict whose `part` is this, or ends with ` / ` and this, is decided. It goes into the file and is not in the conflicts. stderr: `2 decided by rule`. First rule that fits. `#` is a comment.
