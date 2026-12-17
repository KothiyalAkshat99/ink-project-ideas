# How a person solves it

Three things I would accept from a pupil. In each of them one looks at one dot.

- **count**: the number of a dot is already reached, then its open places are bars; or it needs all that are open, then they are crossings. All open places of the dot
  in one step.
- **loop**: at a place beside the dot one of the two choices would close a line while there is still something else (other places open, or other lines). Then it is the other one. One place.
- **try**: at a place beside the dot one makes one choice in pencil and goes on with *count* and *loop* only, as far as they go, and it breaks: a number cannot be right any more, or every
  choice at some place closes a line. Then it is the other one. One place, the pencil is rubbed out.

Always the easiest: *loop* only when *count* gives nothing anywhere, *try* only when neither does. Which dot comes first is free.

`kolamgrid steps PUZZLE`:

    1. count at 1,2: right of 1,2 is x, down of 1,2 is x, left of 1,2 is x
    2. count at 2,1: right of 2,1 is x, up of 2,1 is x
    3. count at 2,3: right of 2,3 is x, left of 2,3 is x, up of 2,3 is x
    4. count at 2,4: up of 2,4 is x
    5. loop at 1,3: right of 1,3 is bar
    level: medium (count 4, loop 1, try 0)

for

    o . 3 . o . o
    .   .   .   .
    2 . o . 3 . 2

`left of`, `right of`, `up of`, `down of` the dot of the step; `x` or `bar`. The level is the hardest thing needed: `easy` only count, `medium` with loop, `hard` with try. If
the three do not finish it: `stuck: 7 places open` before the last line, and the level is `beyond`.

`make ... --level easy|medium|hard` makes only puzzles of that level, and every new puzzle has `level: hard` under its seed. Such puzzles may have clues too many, as long as
they have one solution.
