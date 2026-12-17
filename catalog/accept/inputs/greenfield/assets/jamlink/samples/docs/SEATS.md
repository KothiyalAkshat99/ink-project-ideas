# 6. Who sits where

In a room with 10 m between two of us sound takes 29 ms and nobody complains. It is worse if everybody has another distance.

`ways.txt` in the evening's folder: `3 5 14.5`: from number 3 to number 5 one way takes 14.5 ms (at most one digit). Each direction is its own line. Missing: exit 1, `no way from 5 to 3`.

## 6.1 jam seats

    jam seats FOLDER
    Odile hears all after 22.0 ms: Rémi +7.5, Bastien +0.0
    ...
    slowest way: Bastien to Odile, 22.0 ms
    a sixteenth is four times as long up to 170 beats per minute

Each listener adds to each way what is missing to their longest one. Names in the order of evening.txt. Slowest way: the first in this order (by sender, then listener). The last line: a sixteenth is 60000 / (4 x beats) ms; the largest whole number of beats with a sixteenth >= 4 x the slowest way.

## 6.2 without

`jam seats FOLDER --without 5`: as if this one were not there. `jam seats FOLDER --worst`: one line per person by how much better it would be without them: `without Rémi: 12.0 ms, 312 beats per minute`, the best first, the same: by the order of the file. With two people: exit 1.
