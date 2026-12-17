# The recipe book

She has invented eleven recipes this week and I am tired of compiling. They go into a file. books/first.book is what we have, and without `--book FILE` it is as always; with it, every command (`play`, `count`, `away`) uses that one.

    book 1
    item rice r                                    name and letter (map, screen)
    make mill M 6: 1 rice -> 1 flour               machine, letter, ticks: what it takes -> what it makes
    make pot O 10: 2 beans + 1 sugar -> 1 paste

- items in this order are the order of `count`. Everything else is sorted by name, as before.
- belt, picker, sharer, box and house are not in the book. Any item can be a field, if its letter is on the map.
- always exactly one thing comes out. `#` begins a comment. A machine still has room for twice what it needs.
- a save that was made with another book than 1 has a line `book 2` after the first one.

## Is it a good book

`beltworks book FILE`: `book 1: 8 items, 4 recipes, fine`, or everything that is wrong, line by line, exit 1 (other commands refuse such a book, exit 2, with the file and the first problem on stderr). One per line, the first of these that is true:

    line 3: unknown word itme                       (also for `item` and `book` with too many or too few words)
    line 3: rice is there already
    line 3: one letter please
    line 3: the letter r is taken                   (by another item)
    line 9: that is no recipe                       (the line does not look like the ones above; 0 of something; ticks not from 1 to 9999)
    line 9: nobody knows sugr                       (an item that does not stand above; the first in the line)
    line 9: mill is there already                   (also for belt, picker, sharer, box, house)
    line 9: the letter M is taken                   (by another machine, or one of P B Y H > < ^ v)
    line 9: twice the same in one recipe

A line with a mistake does not count for the lines after it.

## What do I need

`beltworks needs strawberry-tteok`: everything for one of them, down to what grows, sorted as in the book, and the ticks of all machines together:

    strawberry-tteok: 2 rice, 2 beans, 2 sugar, 1 strawberry, 42 ticks

A fruit needs itself: `rice: 1 rice, 0 ticks`. If a recipe goes round in a circle (egg, hen): `egg goes round in a circle`, exit 1, with the item that was asked for. If two machines make the same, the one that stands first. `nobody knows egg` on stderr, exit 2.
