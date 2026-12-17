# Closed for a while

A floor can have a file next to it with the same name and the ending `.closed`:

    # the cleaning machine
    10..35 4,1 5,1 6,1 7,1
    # new shelf is delivered, for good
    60.. 9,3
    # one way, only to the right, Kelechi painted arrows
    oneway 1,5 > 12,5

- `A..B SQUARES`: nobody may stand there from time A to time B, both ends included. Without B: for ever.
- `oneway FROM > TO`: the squares from FROM to TO in a straight line; from one of them to the next one only in this direction. Entering and leaving to the side is allowed, waiting too.

All commands respect it. A robot that stands on such a square when it closes is a mistake like a meeting; `meets` prints it as `10 ama closed 4,1` or `12 ama wrong way 5,5 to 4,5`, and counts it: by time, after the meetings of the
same time, in the order of the team. `closed` once, at the first time it stands there while the square is closed, also after the end of the longest line if a robot stays on a square that closes later.
