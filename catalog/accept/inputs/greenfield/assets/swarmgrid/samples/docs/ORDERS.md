# Who takes what

Orders are a file like this:

    o17  3,2 > 18,9
    o18  5,2 > 18,9

pick up at the first square, bring to the second.

    swarmgrid assign FLOOR TEAM ORDERS --out NEWTEAM

gives every order to one robot, at most one each, so that the sum of all ways is the smallest possible: from the robot's start (the first square of its line; what else it had to visit does not count) to the pick-up, from there to the drop, everybody for himself. It prints

    ama o18 21
    chidi -
    efe o17 34
    sum 55

in the order of the team, and writes a team file with the new ways (who has no order: its start and nothing else). More orders than robots: every robot gets one, the cheapest choice of all, and the line `left: o21 o22` in the order of the file stands
before the sum.
