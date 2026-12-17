# A hundred steps

The loan program for the cooperative with everything on the tape has 111 steps, and the machine has 100. In 1980 I sat a whole night with a pencil to make such a thing fit.

`kidlat shorten FILE.prog --out NEW.prog` makes a program with fewer steps that does the same: for each way to use it from the keyboard with A to E, RS after a stop, and numbers, the same displays at each stop, the same tape, the same stack, registers and LASTX at the end, the same errors.
Step numbers and labels 0 to 9 are nobody's business. It may be given programs of up to 300 steps. It prints `111 steps, now 80`.

What one can do, as I know it:

- labels 0 to 9 nobody goes to, steps nobody can reach
- GTO to the label that comes next anyway
- GSB n right before an RTN is GTO n (but think of the three calls)
- GTO to a place where there is only another GTO or RTN
- the same ending in two places: one of them, and a GTO from the other
- the same piece in two or more places: a subroutine, if it is long enough

What must come out at least, for the five programs in this folder:

| | has | at most |
|---|---|---|
| loan_table.prog | 111 | 80 |
| water.prog | 92 | 72 |
| triangle.prog | 104 | 100 |
| cooperative.prog | 104 | 80 |
| digits.prog | 60 | 50 |

A program that gets no shorter stays as it is. In TRACE they are different, of course.
