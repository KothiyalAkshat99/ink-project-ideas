# What they did

They burnt down a town. Of course they did. From now on this is part of the world, in this campaign and not in others.

`atoll change DIR YEAR WHAT ...` adds one line to campaign.txt, `change YEAR WHAT ...`. The year is 1000 or later and not earlier than the change before.

| change | what it does |
|---|---|
| `burn PLACE` | the place is a ruin: an event `fall` |
| `take PLACE PEOPLE` | it belongs to that people now: an event `take`, other is who had it |
| `found X Y PEOPLE REACH NAME` | a new place on land, its id is `c1` for the first change of the campaign, `c2` for the second, and so on, whatever the others were: an event `found` |
| `height X Y H` | that cell is H metres high. Only dry land: not the sea, not a river; and it stays land |

- With `--campaign DIR` instead of the seed, `map` and `history` show the world as it is in this campaign. Without, nothing has changed.
- The events of the players stand in events.csv like all others, and `because` is `players`. The rules about who did what when are not for them, but playing the events one after the other still gives places.csv.
- Something that cannot be (a place that is not there, burning a ruin, taking what one has, a people 10, digging in the sea): exit code 2, a line why, nothing is written.

## A new name

`rename PLACE NAME`: the same place, another name, no event. They call everything after Keolu's dog.
