# A better sea, the same world

I want reefs. What is an atoll world without reefs. But the Friday campaign is two years old, and the islands they know must stay as they know them, also the side they have not seen yet, because I have told them about it.

**Generation 2**: around the islands lie reefs. In `[water]` a reef cell is `r`, its height is 0 or less, it is not farther than 8 cells from land (in x and in y), and an island of 500 cells or more has at least 20. Everything else may stay as it was.
Generation 1 has no `r`.

- `--gen 1` or `--gen 2` for every command that takes a seed. Without: 2.
- A campaign has its generation in campaign.txt, a line `gen 2`. `atoll campaign` writes it from now on. **A campaign without that line is of generation 1.**
- But in a campaign of generation 1 only these stay as they were: every island of which they have seen a cell or on which they have changed something, the whole island with the sea for 8 cells around it; and every cell they have seen. Islands farther away are of generation 2.
- Wherever old and new meet, the map is one map: all rules of RIVERS.md hold, and what they did is still done.

## When I say so

`atoll lift DIR X Y`: the island on which (X,Y) lies gets its reefs although they know it. One line `lift X Y` in campaign.txt. There was an earthquake.
