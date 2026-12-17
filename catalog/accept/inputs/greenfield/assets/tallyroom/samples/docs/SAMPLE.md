# Look for yourselves

The program can say what it likes. In the hall people trust dice.

Five people roll ten-sided dice in front of everybody. The digits are written on the board: 40718. Then:

    tallyroom sample FOLDER --dice 40718 --take 30

takes 30 papers that are fetched from the boxes and read aloud. Everybody with any computer must be able to work it out: all ballot numbers of the election in order, the first is 0. For i = 1, 2, 3, ...: SHA-256 of the text `40718,i` (so `40718,1`), the whole as one big number, modulo the number of ballots. What was drawn already is passed over. Until there are 30 (or all).

    30 of 214 ballots, dice 40718
    box 1: 0003 0017 0021
    box 2: 0101 0147

By box, in it by number. It does not say what is on them.

## What they read

`--read read.txt`: what the hall heard, lines like in a box file. Then instead of the list:

    0147: typed C>A, read C>B
    0021: not read yet
    1 of 30 is different

What counts is compared (`C>A>C` and `C>A` are the same). In the order of the numbers. If something was different, a last line: what comes out if these ballots are counted as they were read: `with these corrections: the same people are elected`, or `with these corrections: A Mpho Lehasa, B Palesa Moloi` (the committee or the winner, in order of election; the same means the same people, in any order). None different: only `0 of 30 are different` after the ones not read yet.
A number in `read.txt` that was not drawn: exit 1.
