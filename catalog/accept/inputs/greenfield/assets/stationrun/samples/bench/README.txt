The offline bench (simbench.py) - test engineering, SMT-2
Run the station under the bench:
  python3 bench/simbench.py --profile bench/boards_lot2511.csv --queue queues/lot2511.txt [--dmm A|B] -- <station command>
It makes bench-links/psu, bench-links/dmm and bench-links/fixture (pseudo-terminals) for as long as the command runs.
Station configs point at those links. Boards come off the queue file in order on each FIX:CLAMP. Read the docstring at
the top of simbench.py for the instrument commands.
