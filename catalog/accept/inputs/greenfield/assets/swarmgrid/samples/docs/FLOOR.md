# Floors and teams

A floor is a text file, one line per row, all lines equally long:

    ##############
    #............#
    #.##.##.##.#.#
    #............#
    ##############

`.` a robot can stand here, `#` it cannot. Every square is named `x,y`, from the top left corner, which is `0,0`: x to the right, y down.

A team is a text file with one robot per line: name, start, then the squares it has to visit, in this order. The last one is where it stays.

    # monday, early
    ama    1,1 > 12,1
    chidi  12,3 > 4,2 > 1,3

`#` starts a comment. In one step a robot moves to one of the four squares next to it or waits. A square to visit counts as visited as soon as the robot stands on it in its turn.

# A plan

    floor floors/small.txt
    team teams/monday.txt
    ama: 1,1 2,1 3,1 4,1 5,1
    chidi: 12,3 11,3 11,3 10,3

One line per robot, in the order of the team: where it stands at time 0, 1, 2 and so on until it has arrived for good; after that it stays there. The first two lines say which files were meant, as they were typed.

The **steps** of a robot are the time at which it has arrived for good, that is the number of squares in its line minus one. The steps of a plan are the sum over all robots. If it starts where it ends and has nothing to visit, 0 steps.
