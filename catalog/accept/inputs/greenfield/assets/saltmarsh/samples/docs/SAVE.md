# Saves

Text, so that I can look at it. One thing per line:

    saltmarsh 1
    map papanui
    seed 5
    turn 412
    player 12 7 cold 3 basket 14 home 20
    hunger 31
    over swept                          (only if it is)
    bed 31 12 4                         column, line, tuangi; only beds that do not have 5
    weed 30 11 2                        column, line, weed now; only squares something has eaten from at some time
    pāpaka 17 33 10 food 22 hidden      number, column, line, food, `hidden` if it is
    tōrea 91 40 3 food 25
    pātiki 98 20 18 food 15
    next 131                            the number the next newcomer gets
    end 131                             how many lines come before this one

Beds and weed line by line from the top, left to right; animals by number, all kinds mixed. `map` is the name of a file in the maps
folder (`--maps DIR`, otherwise `maps/`). A file whose last line is not a right `end` line is not a save: exit 2 and say so.

- `saltmarsh play MAP ... --save FILE` writes it at the end; `saltmarsh play --load FILE --keys K` goes on from one and first says
  `loaded turn 412`. A run that was cut in two with a save is the same run.
- `saltmarsh census FILE`:

      turn 412
      pāpaka 88 food 1203 hidden 9
      tōrea 7 food 160
      pātiki 14 food 170
      weed 4120
      tuangi 881

  how many, their food added up; all the weed and all the tuangi there are.

## The world goes on without you

`saltmarsh away FILE --days N --out FILE2` (or `--turns N`): you are at home, the marsh is not. N days of 288 turns pass with nobody on
it: no crab hides from you, the tide does not take you, your cold, basket and pot stay. Then it says what is different, one line each:

    turn 412 -> 1276
    pāpaka 88 -> 102
    tōrea 7 -> 8
    pātiki 14 -> 11
    weed 4120 -> 3900
    tuangi 881 -> 902
