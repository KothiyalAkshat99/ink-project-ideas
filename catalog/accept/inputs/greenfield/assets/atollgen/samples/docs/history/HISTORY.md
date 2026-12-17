# Why is there a ruin?

They always ask. "Who lived here? Why did they leave? Why does the border run up this hill?" I want an answer that was true before they asked.

`atoll history SEED --box X,Y,W,H --out-dir DIR` writes three files about the islands in and around the box. The story of the world ends in the year 1000. There are nine peoples, with the numbers 1 to 9.

## events.csv

    id,year,event,place,people,other,reach,because

Sorted by year, then id. `id` is a word of your own, without commas. Cells that do not apply are empty.

| event | what is filled in | because |
|---|---|---|
| arrive | people | `sea`, or the id of an earlier event |
| found | place (a new id), people, reach | `river`, `coast`, or an id |
| grow | place, people, reach (larger than before) | a word, or an id |
| war | people against other | a word, or an id |
| take | place, people (new), other (before), reach as before | the id of a war between these two, not more than 30 years earlier |
| eruption, drought | nothing more | `nature` |
| fall | place, people: from now on a ruin | the id of a war of that people, an eruption or a drought, not more than 30 years earlier |
| settle | place (a ruin), people, reach: lived in again | a word, or an id |

- An id in `because` is always an event that stands in the same file, before this one (in the year or earlier).
- Nobody founds, fights or settles before their people arrived on some island of the file. Nothing happens to a ruin except `settle`.
- `found`: on land. `river`: a river cell is not farther than 3 cells away (in x and in y). `coast`: the same with the sea.
- reach is from 1 to 40.

## places.csv

    place,x,y,people,state,reach,name

How it is in the year 1000. state is `lives` or `ruin`. For a ruin people and reach are the last ones. It is exactly what comes out when somebody plays the events one after the other. `name` is empty for now.

## owners.txt

Like a map file, with one part `[owner]`: for each cell the number of the people it belongs to, 0 for nobody. **A land cell belongs to the living place that is nearest, if it is not farther than that place's reach** (by x² + y²). Equally near: the one that was founded earlier; in the same year, the one whose `found` event has the smaller id. The sea belongs to nobody.
So every border can be explained.

## What is in the files for a box

All places whose reach touches the box, with their whole story, and as many others as are needed to explain them. A place tells the same story in every box.
In 1024 x 1024 cells there are at least ten places, three ruins, two wars, and the story is at least 500 years long.
