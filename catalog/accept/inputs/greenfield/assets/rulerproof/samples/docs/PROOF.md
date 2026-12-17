# Always, or only here?

    rulerproof prove FILE

takes the `ask` lines of a file with `equal`, `right` or `parallel`, one after the other, as claims: for all places of the free points for which the construction can be made. `say` lines are ignored. For each claim either a proof or a counterexample.

    claim: ask equal A C B C
      1  equal A C A B       circle c
      2  equal B C A B       circle d
      3  equal A C B C       chain 1 2
    proved

    claim: ask equal A M M B
      A = 0 0
      B = 3 1
      A M = sqrt(10)/3
      M B = 2*sqrt(10)/3
    not always

Between two claims an empty line.

## What may stand in a proof

Every line has a number, a fact, and the reason. Facts: `equal A B C D` (A and B, C and D can be exchanged, and the two pairs, here and in the next ones), `on P A B` (P is on the line through A and B, the three in any order), `right A B C D` (the line AB is at a right angle to the line CD), `parallel A B C D`.

| reason | gives | from |
|---|---|---|
| `circle c` | `equal O P O A` | P was made on `c = circle O A`, by `meet` or as A itself; for `circle O A B`: `equal O P A B` |
| `line g` | `on P A B` | P was made on `g = line A B` by `meet` |
| `chain i j` | `equal A B E F` | i: `equal A B C D`, j: `equal C D E F` |
| `bisector i j` | `right P Q A B` | i: `equal P A P B`, j: `equal Q A Q B`: two different points as far from A as from B |
| `bisector-point i j k` | `equal R A R B` | i and j as before, k: `on R P Q` |
| `along i j` | `right P R A B` | i: `right P Q A B`, j: `on R P Q` |
| `both-right i j` | `parallel A B E F` | i: `right A B C D`, j: `right E F C D` |
| `thales i j k` | `right C A C B` | i: `on M A B`, j: `equal M A M B`, k: `equal M C M A` |
| `carry i j` | `right A B E F` | i: `right A B C D`, j: `parallel C D E F` |

`ask right A B C` is the fact `right A B B C`. `ask parallel g h` is about the two points each line was made with. Points with different names may be at the same place by accident, that is no concern here. With these reasons everything that is always true in prove/ can be shown. A proof has no line that is not needed for the last one.

## A counterexample

The places of all free points, then both sides for `equal`, exactly, as in docs/EXACT.md; for `right` and `parallel` nothing more. If neither is found: `neither proved nor refuted`, and that is an honest answer.

Tools are opened: things made inside are called `middle1.P`, the number counts the uses in the file.
