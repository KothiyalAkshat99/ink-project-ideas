# The screen

Chidera has started with us, youth service, one year. Knows soldering, does not know git. Conflicts in a text file with ids in it: no.

`kimerge settle FILE --screen`. 80 columns, 24 rows. Keys from the keyboard, or `--keys KEYS` from a file, one key per line, with `--dump OUT`: the screen at the beginning and after each key, 24 lines each, a line of 80 `=` after each one. Blanks at the end of a line cut off.

    sunbox.kicad_pcb                                                  2 of 5 settled

    > R5     value                                                              ours
      R7     position                                                              ?
      U1     pad 3, size                                                           ?
      net N$1 name                                                            theirs

- Row 1: the file's name without folder, left; `N of M settled`, right, ending in column 80.
- Row 2 empty. Rows 3 to 12: the conflicts, in their order. Ten at a time; when there are more, the list moves only as far as it has to so that the marked one is seen.
- `> ` in front of the marked one, else two blanks. Then the thing, at least six wide, a blank, the part in words. Right, ending in column 80: `ours`, `theirs`, `base` or `?`. What is too long is cut so that one blank is left.
- The thing: reference; without one, the word of it (`segment`, `file`); for a net `net X`.
- The part in words: for `property X / words`, and `fp_text ... / words`: `value`, `reference`, `user`, or the name of the property, small letters; `at` is `position`; `all` is `deleted or kept`; `pad ID / size` is `pad 3, size` with the pad's name on the board; anything else as it stands in the file.
- Row 13 empty. Rows 14 to 16: `base`, `ours`, `theirs` of the marked one: the word, filled up to eight, then the value, cut at column 80. An `at` is `120, 80` or `120, 80, turned 90`; words without quotes, for a property or an `fp_text` without its first word (`value`); everything else as in the file. For `all`: `deleted` or `kept`. Nothing there: `nothing`.
- Row 17 empty. Rows 18 to 22: the board around the thing, below.
- Row 23 empty. Row 24: the last message, or `j k  o ours  t theirs  b base  u undo  w write  q quit`.

Keys: `j`, `k` down, up (they stop at the ends). `o`, `t`, `b` decide the marked one and go on to the next one that is open, behind it, then from the top; none open: stay. `u` takes back the last decision and marks that one, as it was before; again and again. `w` writes:
with open ones into `FILE.conflicts` and it stays (`saved, 3 open`), else it settles as `settle` does and ends. `q` ends without writing. Any other key: nothing. What was in `take` already is there at the start.

## The small map

Rows 18 to 22, for conflicts of things on a board whose part is `at` (the part itself, not a text or pad in it). 78 columns from column 2, 5 rows. The outline as in docs/SHOW.md, but both ways: a column is (x1 - x0) / 78 mm, a row (y1 - y0) / 5. `.` everywhere, `B` where it was, `O` where ours has it, `T` where theirs has it, in that order, a later one
on top. Outside of the board: left out. For all other conflicts the rows are empty.
