# Everything is there

In a garden nothing may be lost and nothing may come from nowhere. That is the one test I believe in. `beltworks count GARDEN`:

    rice: 60 came, 53 used, 7 on the way, 0 in boxes, 0 in houses, 0 in the bag
    flour: 52 came, 0 used, 1 on the way, 0 in boxes, 51 in houses, 0 in the bag
    everything is there

- came: picked or made. used: gone into a work (when it begins). On the way: on belts and sharers, held, and waiting in machines. If a begun work is taken away its fruits were not used after all.
- one line for everything of which there is or was something, in the order rice, beans, sugar, strawberry, flour, paste, tteok, strawberry-tteok.
- came - used = all the others together. If not: last line `lost: flour 2, rice -1` in the same order, exit 1.
- so the save has to know what came and what was used. A garden that does not know it yet (an old save, one written by hand): what is in it when it is read counts as came.
- fruits still in the field do not count.

## Files written by hand

Seo-ah writes gardens herself now. What is wrong with a garden is said in one line on stderr, exit 2, with the line: `line 9: no such thing` (a thing or a direction that does not exist), `line 9: not possible there` (outside or on stone), `line 9: there is something already`, `line 3: unknown word gardn`, and for everything else that cannot be read (a letter on the map that is no field, a fruit that nobody knows, a number that is none) the line itself: `line 12: 4 2 belt right has=ric`. `no map` if there is none. The first mistake is enough.
