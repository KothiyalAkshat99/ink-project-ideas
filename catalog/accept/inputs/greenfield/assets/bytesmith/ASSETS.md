# bytesmith assets (more50 #19)

All own work, CC0. The Maritsa 8, its ROM, its memory card, the club and the game are invented for this card; the processor is a 6502 with its official instructions, and MIK is the encoding Bulgarian DOS machines really used (letters only).

Regenerate, from this folder: `python3 -I gen/make.py` (under a minute). `gen/smith.cpp` is an independent reference in C++, `gen/refcli.py` compiles and runs it, to try the checks. Three things are made a second way: the bytes of all 151 instructions come from the simulator's own table, the sizes of all branches from a separate loop in `make.py`, and every program with banks or a squeezed head is run. `gen/plain_squeeze.py` is a second, plain squeezer from his page alone, only to see that the limits of s10 are fair.

| Files | What | Sessions |
|---|---|---|
| `samples/docs/<topic>/*` | Radoslav's pages | s1-s10 |
| `samples/tools/m8.py` | his simulator | s1-s10 |
| `samples/first/*.s` | hello, and a table of squares | s1 |
| `samples/examples/*.s` | a chain of branches; two programs with banks | s4, s6 |
| `samples/disk14/*.A65` | three old sources in MIK, with what is behind the end of the file | s5 |
| `samples/game/` | the game: 21 sources, two includes, a title, game.proj | s8, s9 |
| `samples/tape/*.m8` | three programs to squeeze | s10 |
| `check_inputs/s*/` | other sources, projects and programs; for s9 what each source line becomes | s1-s10 |
| `check_inputs/tools/smithtool.py`, `m8.py` | runs programs, checks banks, the map, squeezed programs and the tape | s1-s10 |
| `truth/` | programs in hex, screens, places of mistakes | s1-s10 |
