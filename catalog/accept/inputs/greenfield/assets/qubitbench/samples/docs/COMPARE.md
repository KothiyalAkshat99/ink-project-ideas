# Where it goes wrong

In the lab course everybody builds the same circuit, and the sheet has marks in it: lines `mark prepare`, `mark oracle`.

    qubitbench compare right.qc wrong.qc

Both have the same marks in the same order, otherwise exit code 2. At each mark, and at the `end`, the circuits from the beginning up to there are the same or not, as in docs/PROVE.md.

    same at: prepare
    same at: oracle
    differs at: spread
    for input 010 the result is another one

It ends with the first that differs. `same at: end` and nothing more if all is right. Exit code 0 or 1. It can be that they differ at one mark and are the same again later; the first one counts.

## Which gate

`--suspects`: which single change in the wrong circuit, between the last mark that is the same and the first that differs, makes them the same at that mark? One line for each, by line number, and for one line in this order:

    line 14: without t 2
    line 14: tdg 2 instead of t 2
    line 15: cx 2 1 instead of cx 1 2

Leaving out a gate; the inverse of it (`s t sdg tdg`, and `rx ry rz p` with the other sign); `cx` with control and target exchanged. If there is none: `no single gate`.
