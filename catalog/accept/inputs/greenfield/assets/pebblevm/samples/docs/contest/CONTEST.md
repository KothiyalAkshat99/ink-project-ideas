# The contest

In a folder: `contest.txt`, cartridges, and one file NAME.rec for each try.

contest.txt, one line for a game: the cartridge and the address of the word with the score

    surf.cart score 0x0410

A .rec file:

    player Ayanda M.
    cart surf.cart
    claim 412
    frames 1800
    tape
    0
    9 right
    22 -

(after `tape` a tape as always; before it the order does not matter; `#` as always)

`pebble contest DIR` plays every one of them from the start and prints, sorted by file name:

    file,player,cart,claimed,score,verdict
    01.rec,Ayanda M.,surf.cart,412,412,ok

score is the word at that address after `frames` frames, or when it halted. The verdict is the first that fits:

- `broken`: something is missing in the head, the cartridge is not in contest.txt, not there or damaged, a line of the tape cannot be read, or more than 36000 frames. Then score is empty; player, cart, claimed as far as they were read.
- `poked`: there is a `poke` on the tape
- `fault`: the game ended with one
- `wrong`: another score than claimed
- `ok`

Exit 0. One broken file does not stop the others.
