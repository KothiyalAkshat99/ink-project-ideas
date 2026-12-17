# 10. One page

There are four places in the program that read packets, and they do not agree about `far`. One reader for all. What the commands say stays as it is, with one difference: `graph`, `lane`, `who` and `breaths` know chapters 7 and 9 too: thrown away is thrown away, a new start is a new start. (`graph` and `lane` after a new start: place as in 7.3.)

## 10.1 jam page

    jam page FOLDER
    samedi, chez Odile
    Odile      violon        4:12  lost  1.2 %  half  3.1  99 of 100  24.0 ms  ▁▁▂▁▇▂▁
    Rémi       accordéon     4:12  lost  0.0 %  half  0.9  99 of 100   2.2 ms  ▁▁▁▁▁▁▁

Name ten wide, blank, instrument twelve wide, blank, then minutes:seconds of `play` (seconds cut, `%5s`), `  lost `, `%4.1f %%` (missing of all places, saved ones are not lost), `  half `, `%4.1f`, `  99 of 100 `, `%5.1f ms`, two blanks, the curve. Longer names are cut. One digit: half goes up.
The curve: the recording from the first to the last arrival in 20 equal parts (a packet at the very end belongs to the last), in each the largest lateness, as one of `▁▂▃▄▅▆▇█`: below 5 ms, 10, 20, 30, 40, 60, 80, and more. A part without packets: a blank; none at the end of the line.

## 10.2 jam compare

`jam compare FOLDER1 FOLDER2`: for each name in both, in the order of the first: `Odile: lost 1.2 -> 0.1 %, 99 of 100 24.0 -> 9.1 ms, better`. Better: both not larger and one smaller, as printed. The other way round: `worse`. Both the same: `the same`. Otherwise `different`. No name in both: exit 1.
