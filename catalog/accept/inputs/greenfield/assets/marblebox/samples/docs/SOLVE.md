# One answer, and a sane one

Mr. Cabdi's class had a ball that is at 12 m twice, on the way up and on the way down. Half the class had one answer, half the other, and both were right and both were marked wrong. And a goat that was lifted with 90,000 N.

## The other way round

    find t in s from 0 .. 20 where h = v*t - g*t^2/2

`find NAME in UNIT from LOW .. HIGH where LEFT = RIGHT`: the number between LOW and HIGH (both included) that makes both sides equal. NAME can be there several times, alone or with `^2`, never under a `/` or in `sqrt`. If there is none, or more than one (of any size, as long as it is between LOW and HIGH), then nobody gets these numbers. If every number would do: the same.

## What else has to be

* `need a < 4 and F >= 10`: conditions with `< <= > >=`, formulas on both sides; several lines: all of them. Also the answer can be there. Numbers count in the unit in which the name is picked, given or asked.
* `by-head`: the answer, worked out exactly, has at most two digits: 45, 0.3, 1200, 0.015. Zeros at both ends do not count. They have no calculators.
* Dividing by 0 or a root of something below 0: nobody gets these numbers.

`problem` and `paper` only give problems that keep all this, always, also when it is hard to find them: there are kinds where one of fifty thousand numbers will do. If there is none at all: `no numbers fit`, exit code 1. `--with` is not asked: it says `two answers`, `no answer` or `does not fit` after the text instead of the answer, and exit code 1.

`marblebox problems FILE --count 40 --seed 7 --lang en` prints that many, one line each, all with different numbers; with `--answer`, behind a tab, the answer. If there are not enough: only `there are 23`, exit code 1. `--count all` prints every one there is, in the order of the first `pick`, then the second, and so on, small numbers first.
