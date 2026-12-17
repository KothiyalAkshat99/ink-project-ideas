# Everybody for himself

    swarmgrid alone floors/small.txt teams/monday.txt --out alone.txt

writes a plan in which every robot takes one of its shortest ways, as if it had the floor for itself, and prints

    ama 11
    chidi 16
    steps 27

in the order of the team.

# Who meets whom

    swarmgrid meets alone.txt

reads a plan and prints every meeting, one per line, by time, then by the order of the team:

    7 ama chidi at 6,1
    9 ama efe between 4,3 and 5,3
    2 meetings

- `at`: both stand on the same square at that time, also if one of them has arrived long ago
- `between`: they change places from that time to the next; first the square of the one named first
- A robot may move onto a square that another one leaves in the same step, that is no meeting. Also four in a circle.
