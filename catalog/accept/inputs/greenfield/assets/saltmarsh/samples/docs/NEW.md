# New marshes

`saltmarsh new --seed S [--size 80x20] [--name NAME] --out FILE` makes a map nobody has seen, in the format of MARSH.md, with an
`animals` line. Same seed and size, same file, byte for byte; another seed, another marsh.

What it has to be, because I have made twenty by hand and half of them were unfair:

- one `@`, one `H`, and from the `@` you walk home with dry feet even at high water (level 8);
- at low water (level 1) at least 30 beds can be reached from the `@` without getting wet;
- along the bottom line there is a channel of height 0, and from its first or last square the water goes on, at least as many squares of it as the map
  has lines, also at low water: the fish need somewhere to be;
- there is a trip that works: leave the crib at turn 0, never stand deeper than 2, be ten or more turns on a dry bed that has another bed
  next to it, and be back in the crib before turn 149.

It should still look like a marsh, not like a car park: a creek that winds, beds in patches, saltgrass where it is higher.
