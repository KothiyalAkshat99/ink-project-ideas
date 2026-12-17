# The marsh (Wiremu's rules, version "just make it work")

## A map

    marsh: Aramoana
    size 80 20
    (20 lines of 80 squares)
    heights
    (20 lines of 80 digits)

Squares: `.` mud, `,` saltgrass, `"` rushes, `:` a bed of tuangi (cockles), `#` rock, `=` boardwalk, `H` the crib (the hut),
`@` where you start (mud underneath). Rows go down the page (south), columns to the right (east), both from 0.
Later maps may have more lines after the heights; a line you do not know is skipped.

## Time and water

A turn is five minutes, 288 to a day. From one low water to the next is 149 turns. The level in turn t is

    TIDE[ (t mod 149) * 24 / 149 ]        (rounded down)
    TIDE = 2 1 1 1 2 2 3 3 4 5 6 7 7 8 8 8 7 7 6 5 4 4 3 2

The depth of a square is level - height, never less than 0. Boardwalk and crib are always dry. The tide is `rising` if the
next level that differs from this one is higher, otherwise `falling`.

## You

Keys: `h j k l` west south north east, `y u b n` northwest northeast southwest southeast, `.` wait, `d` dig.

You cannot walk into rock, off the map, or into a depth of 3 or more. `d` takes one tuangi out of the bed you stand on, when the
square is dry, the bed has some left (every bed starts with 5) and your basket has fewer than 50: fifty is what one person may
take. A key that cannot be done is not a turn, nothing happens.

Order of a turn: you act, with the water as it is; if you stand on the crib then, the basket is emptied into the pot (`home`);
the turn counter goes up by one and the water moves; then the marsh does what it does. After that:

- depth 3 or more where you stand: the tide takes you, the run is over (`swept`);
- cold: +1 if you stand in water, -1 (not below 0) if dry, 0 on the crib. At 60 the run is over (`cold`).

After the end no key does anything.
