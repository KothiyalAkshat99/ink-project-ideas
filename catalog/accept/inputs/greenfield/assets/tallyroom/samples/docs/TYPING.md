# Two people type

Each box is typed twice, by two people who do not speak meanwhile: `boxes/1.a.txt` and `boxes/1.b.txt`. Folders with one file per box stay as they are.

They are tired, so the files look like it. The same thing, always: capital and small letters; spaces anywhere; `,` or `-` or `/` instead of `>`; Windows lines; a mark in front of the first line that editors leave; empty lines; a number without its zeros (`147` is `0147`: always four digits); `#` and what is behind it; the same line twice in one file. Two lines with one number that say different things: that is a difference inside one file.

## `tallyroom match FOLDER`

    box 1
      0147  a: C>A  b: C>B
      0150  a: -  b: A
      0163  a: A>B / A  b: A>B
    box 2 is the same in both
    3 differences

By box (by name; numbers as numbers), in it by ballot number. `-`: blank. `no line`: the number is not in that file. Two different lines in one file: both, in the order of the file, with ` / `. Compared is what is written, after the cleaning above, and not only what would count. One: `1 difference`. None: only the box lines. Exit 0 without differences, otherwise 1.

`count` refuses while there are differences (exit 1; the message says how many and in which boxes).

## Decided

The three of the counting team look at the paper together and write `boxes/1.decided.txt`, lines like the others: `0147 C>A`. That is then true for this number, whatever a and b say. `0150 none`: there is no such ballot. `match` shows such a ballot no more, but ends with a line `decided: 2` (if there are any). A decision for a number on which a and b agree: used too.

## printed

A line `printed: 0001-0240` in `election.txt`: these papers were handed out. A number outside is a difference too, also when both typed it: `0999  a: A  b: A  (not printed)`. `not here: 12` at the end of `match`: printed and in no box. That is normal, people go home.
