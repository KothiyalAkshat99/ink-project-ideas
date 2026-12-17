# pebblevm assets (more50 #17)

All own work, CC0, written for this card. The machine, its instruction set and the language Pip are invented.

Regenerate, from this folder: `python3 -I gen/make.py` (Python standard library and `g++`, fixed seeds, under two minutes). `gen/pebble.cpp` is the reference for machine, debugger and compiler, run through `gen/refcli.py`; `gen/pipwalk.py` interprets Pip from its text and writes the truth for s7 and s8, and the two have to agree. `gen/plain_pip.py` is a second, plain compiler from her pages alone, only to see that the budgets of s8 are fair.

| Files | What | Sessions |
|---|---|---|
| `samples/docs/<topic>/*` | Zodwa's pages; `fast/*.pip` are the five programs to make faster | s1-s10 |
| `samples/games/*` | dot.s (s1), surf.s (s2), bounce.pip (s7) | s1-s10 |
| `samples/tapes/ayanda.txt` | a first tape | s2 |
| `check_inputs/s*/` | sources, tapes, scripts for the debugger, cartridges, a contest | s1-s10 |
| `truth/` | states, screens, transcripts, cartridges in hex, lists of lines | s1-s10 |
