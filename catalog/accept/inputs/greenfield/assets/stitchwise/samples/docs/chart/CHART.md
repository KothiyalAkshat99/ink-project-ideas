# The chart

Doña Justa has knitted for fifty years and reads no rows, she reads squares. `sw chart FILE` prints them. A band of holes, `row: [yo, k2tog, k] to end` between two plain rows, all in the round:

         ...... 3
         ./o./o 2
         ...... 1

- One character for each thing the hands do, from the stitch file (`symbol`). The lowest line is row 1.
- It is seen from the right side. A right side row is read from **right to left**, so its first stitch is the last character, and its number stands on the right. A wrong side row (only in flat pieces) is read from left to right and its number
  stands on the left.
- Exactly: four characters for the number on the left (right-aligned, or four blanks), a blank, the symbols pushed to the right to the width of the widest row, and for right side rows a blank and the number.
- Then an empty line, and one line for each symbol that occurs, `o yarn over`: the symbol, a blank, its English name, in the order of the characters in ASCII.
- `--rows 21-30` prints only these.
