# swarmgrid assets: Obinna's floors/, teams/, orders/, plans/ and docs/

Everything is own work (CC0), nothing is downloaded. The company, the hall in Emene and the people are invented; Enugu and Emene are real. Robots carry first names.

- `python3 gen/make_floors.py [OUTDIR]` writes floors, teams and orders (seeded).
- `gen/refgrid.cpp` (g++ -O2 -std=c++20) is a reference planner for all ten sessions; `python3 gen/make_truth.py PROGRAM [OUTDIR]` makes the plans and `truth/` with it. Pictures and meetings in truth/ are made by separate
  Python, not by the planner.
- `gen/joint.cpp` finds the best plan a second way (every split of a sum of steps among the robots), `gen/min_repair.py` proves the number of changed robots a second way. Both are only for confirming the numbers in the checks.
- `check_inputs/tools/gridcheck.py` runs the program, walks the plan square by square and knows nothing of how it was made.

| File | What it is | Session |
|---|---|---|
| `samples/docs/FLOOR.md`, `ALONE.md`, `SHOW.md`, `samples/floors/small.txt`, `hall.txt`, `samples/teams/monday.txt`, `hall-12.txt`, `samples/notes/hall.txt` | files, plans, meetings, the picture | s1 |
| `samples/docs/ORDERS.md`, `samples/orders/tuesday.txt` | orders | s2 |
| `samples/docs/TOGETHER.md`, `samples/floors/pocket.txt`, `samples/teams/pocket.txt`, `hall-25.txt` | nobody meets anybody | s3 |
| `samples/docs/CLOSED.md`, `samples/floors/emene.txt`, `.closed` | closings and arrows | s4 |
| `samples/docs/BEST.md`, `samples/floors/rooms/`, `samples/teams/rooms/` | six rooms | s5 |
| `samples/docs/FIRST.md`, `samples/teams/first.txt` | the mark `!` | s6 |
| `samples/docs/BROKEN.md`, `samples/plans/thursday.txt` | a breakdown | s7 |
| `samples/docs/NOFIRST.md`, `samples/teams/november.txt` | the mark goes | s8 |
| `samples/docs/FAST.md`, `samples/floors/big/`, `samples/teams/big/` | fifty and sixty robots | s9 |
| `samples/docs/SHIFT.md`, `samples/orders/shift.txt`, `samples/teams/shift.txt` | three hours of orders | s10 |
| `check_inputs/` | other floors, teams, orders and plans, the tool | checks |
