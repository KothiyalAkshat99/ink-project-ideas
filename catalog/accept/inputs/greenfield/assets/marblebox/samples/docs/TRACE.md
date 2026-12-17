# How did she get 2700?

A wrong answer is a right answer to something else. `marblebox trace FILE --with v=60,t=45 --said "2700 km"` says what that was.

First what is right: `45.0 km is right`. With the wrong number of digits: `right, but with 2 digits, it should be 3`. The number right and the unit not: `right, but J is not the unit` (or `right, but the unit is missing`). Another unit for the same thing is no mistake: `45.0 N` and `0.0450 kN` are the same. If his unit does not fit or is missing, his number is taken as one in the unit that was asked for.

Otherwise the mistakes, one line each, two blanks in front, after `2700 km can come from:`

In this order:

1. the `wrong` lines of the file, in their order, with their text;
2. `did not convert v`: for every `pick` and `fact` the formula uses whose unit is not already in m, kg, s (kN, km, min are not; N, J, Pa are): the number as it is written. In the order of the file;
3. `did not convert the answer`, if the unit of the answer is such a one: the number in m, kg, s written with the unit that was asked for;
4. for the formula from left to right, by the place of the sign: `did not square t` (instead of `t^2`: `t`; `^3`: `did not cube t`), `doubled t instead of squaring it` (right after it, only `^2`), `divided the wrong way round: v/t` (both sides of this `/` changed; not if one side is a plain number), `forgot the 2` (a plain number that multiplies or is divided by, also with a point in it: as if it were not there), `forgot the root` (`sqrt`), `+ instead of -`, `- instead of +`;
5. `left out g`: every `fact` in the formula, as if it were 1. In the order of the file;
6. `the point is in the wrong place`: ten times too much or a tenth.

In the text stands that part of the formula as it is written in the file, without blanks.

**The same**, what is that? His number has N digits; then the number of the mistake, rounded to N digits, is his number. With one digit only: exactly his number (but the right answer may have one digit if it should have one). Zeros at the end of a whole number may be digits or not (`2700`: 2, 3 or 4 digits, at least 2); one of them is enough. Below 0 is never the same as above 0.

**Two at once.** If no single one gives it: all pairs of 1 to 6 in this order, `did not convert t, forgot the 2`. Not two from number 1, and not both from number 6; not two at the same sign of the formula; not the same name left out and not converted; with one from number 1 only 2, 3 and 6, and 2 only for names in its formula.

Nothing: `I do not know how to get 2701 km`, exit code 0, that is an answer too. A `find ... where` has no formula: only 1, 3 and 6.
