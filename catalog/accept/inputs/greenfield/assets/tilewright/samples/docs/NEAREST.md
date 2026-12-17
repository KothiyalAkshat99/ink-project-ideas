# As close as it gets

    tilewright nearest chess.tile

If it cannot be covered: how few cells stay empty? First line `2 cells stay empty` (`1 cell stays empty`, `covered`), then the drawing and the tiles as `solve` prints them, with `_` for a cell that stays empty. Every number smaller than that must be impossible, not only not found.

`--hole R,C`, also several times: these cells have to stay empty, and are not counted. `--holes`: instead of one covering a map of all cells that can be the one that stays empty, if one does: the drawing of the shape with `o` for those that can and `x` for those that cannot. If it is not one: exit code 2, `2 cells stay empty`.
