# Water comes down

In Hilo it rains three hundred days a year and on the other side of the same mountain they grow cactus. The trade wind comes from the north-east.

Three more parts in the map file, and `=` in `[water]` for a cell with a river (it is land).

- `[flow]`: 0 where there is no river, else how much water, a whole number from 1.
- `[down]`: where the water goes, like the keys of the number pad: 8 north, 9 north-east, 6 east, 3 south-east, 2 south, 1 south-west, 4 west, 7 north-west. `.` where there is no river.
- `[rain]`: how much rain, a whole number from 0, for land cells. At sea 0.

What must hold for every river cell:

1. `down` points to a cell that is a river too, or to the sea.
2. The next cell is not higher.
3. Who follows the water comes to the sea. No circles, no river that stops in a field.
4. The next river cell has at least as much flow as all river cells together that run into it.
5. An island with 2000 cells of land or more has rivers, at least a hundredth of its land cells and at most a quarter.

Rain: on every island with a mountain of 600 m and 2000 cells of land or more the mean rain on the half that looks to the wind is at least half as much again as on the other half. The line goes through the highest cell (hx,hy): a cell is on the wind side if (x - hx) - (y - hy) is greater than 0, and on the other if it is smaller.
