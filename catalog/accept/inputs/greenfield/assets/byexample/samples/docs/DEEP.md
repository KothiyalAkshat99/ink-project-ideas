# A part of a part

    take piece 1 by "|" > word 2
    take word 1 > piece 3 by "-", first 2

The second part is taken from what the first one gives. Two parts, not three. The cost is the sum of both. `all` is not used in front or behind.

# How long it may search

`learn ... --stats` prints at the end on stderr

    stats: tries=18211

A try is one step that is carried out on one cell to see what it gives, with its cut and its letters. `word 2` on three examples is three tries, `word 2, first 1` on them three more. Copying a letter of my examples for a `write` is none.

100,000 is the most I want to see for anything in deep/. The results there are up to 90 letters long, and on my laptop the first version was still running after lunch.
