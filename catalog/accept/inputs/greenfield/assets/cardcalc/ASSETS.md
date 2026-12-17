# cardcalc assets (more50 #18)

All own work, CC0. The Kidlat K-61, its manual, its service manual, the newsletter and all programs are invented for this card; no page or ROM of a real calculator is used.

Regenerate, from this folder: `python3 -I gen/make.py` (about a minute). `gen/k61.cpp` is an independent reference in C++, `gen/refcli.py` compiles and runs it, to try the checks. `gen/arith.py` has the arithmetic a second time, written from the page alone with Python's whole numbers; `make.py` stops if the two differ in one of 276 sums. `gen/plain_shorten.py` is a second, plain way to shorten, from his page alone, only to see that the limits of s10 are fair.
`make.py` also stops if one of the rows of s1 and s2 shows something else with ordinary floating-point numbers, so that those sessions do not ask for what comes in s3, and if a shortened program behaves differently from the long one.

| Files | What | Sessions |
|---|---|---|
| `samples/docs/<topic>/*` | Edgardo's typed-off manual and his own pages | s1-s10 |
| `samples/docs/printer/EXAMPLES.txt` | seven worked examples; the second has a wrong number in the manual, corrected in pencil beside it | s5 |
| `samples/docs/short/*.prog` | five programs to shorten, 60 to 111 steps | s10 |
| `samples/keys/monday.key`, `samples/programs/` | his own key file and five programs | s1-s10 |
| `samples/cards/benjie.card` | a card from Cebu, side 1 written twice | s4, s7 |
| `samples/newsletter/` | nineteen programs, eight of them broken in different ways | s8 |
| `check_inputs/s*/` | key rows, other programs, cards (whole, scratched, pulled), scripts | s1-s10 |
| `truth/` | displays, digits, tapes, cards in hex, lists | s1-s10 |
