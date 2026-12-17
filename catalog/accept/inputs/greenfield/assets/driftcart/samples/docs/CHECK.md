# tracks from other people

the game jam in São Leopoldo: 41 people painted tracks, on phones, in Word, with their feet. `driftcart check TRACK` says `fine`, or what is wrong, all of it, in this order, exit 1:

    line 2: unknown word lapz                      above `map`: not track, laps, start, a comment or an empty line
    line 3: laps what                              laps without a number from 1 to 99, or start without one of the four words (`start what`)
    no map                                         no line `map`, or nothing under it; nothing more is said then
    too large                                      wider or higher than 500; nothing more is said then
    line 9: unknown sign X at 14                   only the first one in a line; lines are counted from 1 in the file, signs from 0 in the line
    no start A
    no finish
    gate 3 is missing                              there is a higher one
    open at 63,4                                   a tile at the edge of the map that is not a wall; only the first one, from the top, left to right
    gate 2 cannot be reached                       from A, walking over everything that is not a wall, in four directions; the same for `finish cannot be reached`
    gate 2 can be missed                           one can walk from gate 1 to gate 3 without touching any other gate or the finish line

for "can be missed": the one before gate 1 is the finish line, the one after the last gate too. it is not said for gates that are missing or cannot be reached, or when one of the two beside it (a gate or the finish) is missing or cannot be reached, and not at all with fewer than three gates. `cannot be reached` is not said for something that is missing, and without A for nothing. all `cannot be reached` come before all `can be missed`.

unknown signs count as road for the rest. windows line ends and blanks at the end of a line are fine.

## and all the others

`drive`, `trial`, `race`, `net`, `bot` take no track that has one of these problems: exit 2 and the first problem in one line on stderr. only `can be missed` does not bother them. and `no start C` if there are three karts and no C.

a ghost, log or key file that makes no sense, or that is longer than an hour (216000 ticks), is refused in one line on stderr too, exit 2. no file may crash it or keep it busy for ever, whatever is in it.
