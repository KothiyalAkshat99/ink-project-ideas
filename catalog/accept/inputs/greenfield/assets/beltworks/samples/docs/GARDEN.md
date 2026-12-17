# The garden

Rules agreed with Seo-ah on Sunday. She decides what there is, I write down how it works exactly, because at work I have learned what happens otherwise.

## The file

    garden Seo-ah's garden
    fields rice=300 strawberry=200
    map
    ........##........
    .rrr..............
    things
    3 2 picker right
    4 2 belt right
    9 2 mill right

- Above `map`: the name, and how many fruits there are in **every single tile** of a field. `tick 120` there says how late it is, 0 otherwise. Lines that begin with `#` are comments, but not inside the map.
- `map`: `.` grass, `#` stone (nothing can be built), letters are fields: `r` rice, `b` beans, `s` sugar, `e` strawberry. Short lines go on with stone. The first tile is 0,0, x to the right, y down.
- `things`: x, y, what, and which way it looks: `up`, `right`, `down`, `left`. Then what is in it, if there is something (see Saving).

## The things

- **picker**, stands on a field. Every 4 ticks it has picked one fruit from the tile under it, and holds it. While it holds one it does not pick.
- **belt**, carries one thing.
- **house**: the rabbit lives there and eats everything.
- the **kitchen machines**. Each makes one thing at a time and holds it when it is done:

| machine | takes | makes | ticks |
|---|---|---|---|
| `mill` | 1 rice | 1 flour | 6 |
| `pot` | 2 beans, 1 sugar | 1 paste | 10 |
| `steamer` | 2 flour, 1 sugar | 1 tteok | 12 |
| `table` | 1 tteok, 1 paste, 1 strawberry | 1 strawberry-tteok | 8 |

## One tick

A second has 4 ticks. In every tick first everything moves, all at once, then everybody works.

**Moving.** Whoever has something for it (a belt, a picker, a machine that is done) gives it to the thing on the tile it looks at, if that one takes it:

- A belt takes when it is empty, or when its own thing moves on in this very tick. So a full line moves on as a whole, and so does a ring in which every belt is full.
- A machine takes only what it needs, and not more than for two times: a steamer has at most 4 flour and 2 sugar waiting. Counted as it was at the beginning of the tick.
- The house takes everything. Pickers take nothing.
- Every thing takes one per tick. If several want to give: first the one behind it, then the one on its left, then the one on its right (seen the way it looks). Whoever comes too late waits, even if the first one brings something that moves nowhere. One that brings what is not taken does not count.
- Nobody takes from the front, where it looks itself. Only the house does, after the other three.

**Working.**

- A picker that holds nothing and has fruit under it works one tick; after the fourth it holds one, and the tile has one less.
- A machine that is not working, holds nothing and has all it needs takes it out and begins; this tick is already the first one of its work. After the last one it holds what it made. What arrives in a tick can be used in it.

## Saving

`--save` writes the same kind of file: `garden`, `tick`, `fields` (by name), `map`, `things`, the things ordered by y, then x, and behind each thing what is in it, in this order, only what there is:

    has=rice            on a belt
    work=3              ticks of work still to do; for a picker: ticks it has worked already
    in=flour:2,sugar:1  what waits in a machine, by name
    hand=flour          what it holds
    got=flour:12        what the rabbit has eaten

After the things a line `left 3 2 240` for every field tile that is not full any more, by y, then x. You may write more lines below that, if you need them, with a word of your own in front; I will not look at them.
