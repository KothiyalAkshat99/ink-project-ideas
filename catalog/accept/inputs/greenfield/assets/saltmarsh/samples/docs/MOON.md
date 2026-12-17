# Maramataka

A map with the line `moon 4` after its heights has a moon, and turn 0 is in night 4. Night n = (turn / 288 + 4) mod 30, the division rounded down, and the nights have names, as on the
calendar on Nanny Roimata's fridge (other iwi count them another way, this one is hers), 0 to 29:

Whiro, Tirea, Hoata, Ōuenuku, Okoro, Tamatea-a-ngana, Tamatea-a-hotu, Tamatea-a-io, Tamatea-kai-ariki, Huna, Ari, Māwharu, Maure,
Ohua, Atua, Ōturu, Rākau-nui, Rākau-matohi, Takirau, Oike, Korekore-te-whiwhia, Korekore-te-rawea, Korekore-piri-ki-Tangaroa,
Tangaroa-ā-mua, Tangaroa-ā-roto, Tangaroa-kiokio, Ōtāne, Ōrongonui, Mauri, Mutuwhenua.

Line 22 starts with `night of Hoata`, then ` | hunger 137`.

**Tides.** With k = n mod 15, the distance from the nearest spring tide is the smaller of k and 15 - k. From 5 up it is neap: the level
of MARSH.md is never under 2 and never over 6. Otherwise the level is as always.

**Spear.** Key `s`, always a turn: the pātiki with the lowest number within one step of you. On the nights of Ari, Tangaroa-ā-mua,
Tangaroa-ā-roto and Tangaroa-kiokio you get it. On all other nights only if die(0, 100) of this turn (before the counter goes up) is under 50.
A speared fish is yours and goes home with you. The save has `pātiki-caught 2` after the hunger line.

**Rāhui.** When somebody has drowned, or the beds need rest, a place is closed. `--rahui FILE`, one per line:

    rahui 40 5 52 9 nights 0 7      columns 40 to 52, lines 5 to 9, from night 0 to night 7, both included

Nobody digs there in those nights: `d` is not a turn. Walking through is fine.

**Nanny's list.** `--tasks FILE`:

    by turn 600: tuangi 20 patiki 1 | Karakia first. Then twenty and a flounder, the whānau is coming.

The tasks are numbered from 1. The first moment you stand on the crib at or before that turn with enough in the pot (and fish), it is done: they are taken
out of the pot and the fish, and the game says `task 1 done at turn 212`, the turn number before the counter goes up.
Looked at in order, right after the basket is emptied. A list given with a loaded save starts again from the top.
