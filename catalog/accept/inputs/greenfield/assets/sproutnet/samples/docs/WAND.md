# Two layers for the wand

A wave of the wand is 40 steps of three numbers (x, y, z). In the CSV they come step after step: x00, y00, z00, x01 ...
A net file says `input 40 x 3`.

    conv 12 9 relu     12 patterns, each 9 steps long, slid along the wave one step at a time
    pool 4             the largest value of every 4 steps in a row, for each pattern by itself

- **conv C K**: for step t the K steps t .. t+K-1 go in, all their numbers. Out comes C numbers per step and K-1 steps
  fewer. No padding at the ends. In the model file there is one line per pattern: the weights of step t first (x, y, z),
  then t+1 ..., then `b`.
- **pool P**: steps 0..P-1 give step 0, the next P give step 1. Steps left over at the end are dropped. It has no
  weights, so in the model file it is only its own line.
- A `dense` after them sees all numbers, step after step.
