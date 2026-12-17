# KiCad 8

Halima's laptop updated itself. Now half of our branches are version 8, and 8 writes everything differently. It is the same board. I checked; below is everything that is different in our files.

## Boards: 7 -> 8

| 7 | 8 |
|---|---|
| `(version 20221018) (generator pcbnew)` | `(version 20240108) (generator "pcbnew") (generator_version "8.0")` |
| `(tstamp 5f0c...)` | `(uuid "5f0c...")`, same id |
| `(fp_text reference "R5" (at ..) (layer ..) .. (effects ..) (tstamp ..))` | `(property "Reference" "R5" (at ..) (layer ..) .. (uuid ..) (effects ..))` |
| `(fp_text value "10k" ...)` | `(property "Value" "10k" ...)`, the same way |
| `(fp_text user ...)` | stays |
| `(property "Sheetfile" "x")`, `(property "Sheetname" "y")` in a footprint | `(sheetfile "x")`, `(sheetname "y")` |
| any other `(property "MPN" "x")` in a footprint | `(property "MPN" "x" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid ..) (effects (font (size 1 1) (thickness 0.15))))` |
| nothing | properties `Footprint`, `Datasheet`, `Description`, empty, like the line above, in each footprint that has none |
| `hide`, `locked` as a bare word | `(hide yes)`, `(locked yes)` |
| `true`, `false` in `pcbplotparams` | `yes`, `no` |

The uuids that 8 invents for properties are new every time somebody opens the file. They are nothing.

## Schematics: 7 -> 8

`(version 20230121) (generator eeschema)` becomes `(version 20231120) (generator "eeschema") (generator_version "8.0")`; uuids get quotes; `hide` inside `effects` becomes `(hide yes)`; each symbol gets `(exclude_from_sim no)`.

## So

- `merge`: if one of the three is 8, the result is 8, and complete: no `tstamp`, no `fp_text reference`. Opening and saving in 8 is not a change: not a conflict, not a deletion. If all are 7, it stays 7 as before.
- If one of us moved the reference text and the other one only updated: that is one change, not a conflict.
- `show` and `diff` read both, also one of each. `diff` of a board and the same board from 8: `no changes`.
- The parts in a conflict are called as they are in the result: `property Value / words`.
- Other versions: `version 20171130: too old`, or `too new` for anything above 20240108 (boards) or 20231120 (schematics); exit 2. In between them, and anything below 20221018 (20230121): too old.

## Back to 7

The shop in Kano that does our panels still has 7. `kimerge back FILE --out FILE7`: the table read from right to left, boards and schematics.

- `Footprint`, `Datasheet`, `Description` go when they are empty. With something in them they become `(property "Datasheet" "x")`. Their position and size are gone; that is fine.
- What 7 can not say, it says on stderr, one line each, and writes nothing, exit 1: a symbol with `(exclude_from_sim yes)`: `R5: exclude_from_sim`. By reference, in the order of `show`.
- A 7 file goes through as it is.
- There and back again is the same board.
