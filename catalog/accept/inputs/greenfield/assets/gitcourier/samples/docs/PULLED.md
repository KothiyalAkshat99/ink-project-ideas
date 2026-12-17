# The boat does not wait

They pull the stick out when the boat hoots. It will not be different.

## A letter is whole or it is not there

Whatever the moment: afterwards every school can read that stick, and gets from us either what was on it before or the new letter. Nothing of others is touched.

- What is on the disk last is not always there: the name of a file may be right and half of its content missing. So a letter says whether it is whole: its second line is `sum` and the SHA-256, in hex, of everything behind this line. Letters without such a line are old ones; for them the pack has its own sum, git checks it.
- `read`, `look`, `visit`, `open` and `git fetch` pass over a letter that is not whole, and over files that are no letters, and use an older one of that school if there is one, or the news of others. `read` says `manono 7: broken` before its other lines, in the order of the names, and ends with 0: it is not her fault.
- A number that may have been on a stick is never used again for something else.
- Our repository is as it was, or as it should be. The same command once more does it.

To try it without the boat: `COURIER_PULL=5`: the stick is pulled out instead of the fifth thing that is done to it. Things are: making a folder or file, writing a block (up to 4096 bytes), renaming, deleting. The program ends at once with exit 9 and says nothing. Reading does not count.

## No room

Old sticks are small and full of music. `COURIER_ROOM=20000` says how many bytes are free (else the stick itself does). If the letter does not fit next to what is there: `no room on the stick: 4180 bytes too many`, exit 1, and the stick is as it was. Our own old letter is deleted for it only when the new one is whole and on it.

## Cleaning

`gitcourier clean STICK`: takes away what is left from a pulled stick: letters that are not whole, half files of ours, and letters of a school that has a newer whole one there. One line for each, by name: `away manono.6.letter`; else `clean`.
