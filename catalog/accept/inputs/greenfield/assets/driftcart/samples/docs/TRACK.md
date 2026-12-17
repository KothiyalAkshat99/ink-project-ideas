# tracks

a track is a text file, i can paint one in class and race it at home.

    track Vale dos Sinos
    laps 3
    start right            which way the karts look: right, down, left, up
    map
    ####################
    ###,,....=....,,####
    ...

`#` after the header lines up there is a comment, below `map` it is a wall. every letter is one tile:

| | |
|---|---|
| `.` | road |
| `,` | grass, slow |
| `#` | wall, also everything outside of the map and where a line is too short |
| `=` | finish line |
| `1` ... `9` | gates. you have to touch them in order, then the finish, that is a lap. touching a later one first does nothing |
| `+` | pad, a kick forward |
| `~` | oil, no grip sideways |
| `A` `B` `C` `D` | where karts 1 to 4 start (road) |
| `?` | a box, road until further notice |

empty lines below `map` are nothing. the first tile of the map is 0,0, x to the right, y down. the middle of a tile is at .5.
