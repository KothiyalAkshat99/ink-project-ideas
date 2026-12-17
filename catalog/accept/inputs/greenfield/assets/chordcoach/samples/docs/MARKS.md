# Marks that are fair

They hear a line twice and write numbers. In the old way of marking, one who begins a step too high and then hears everything right has nothing right. That is not fair and it is not true either: she made one mistake.

`chordcoach mark ANSWER --for FILE`: both with one voice, the fasi. I want the smallest number of slips that explains the answer.

**What is one slip:**

* From a tone on, all are the same number of steps too high or too low: one, for as long as it lasts. Coming back to the right height is none. From two too high to one too high: another one, and back to two again another. Silence in between does not end it. A single wrong tone is also such a slip. (3 to 4 is a step, 9 to 3' too. `x` forgotten or too much: a slip for this tone alone, `x` wrong.)
* A tone is missing: one. A tone too many: one.
* A wrong length: one. Two neighbours with wrong lengths that are together as long as they should be: one for both. A wrong height in them is a slip for itself.
* Silence is like a tone, but has no height: instead of a tone, or a tone instead of it: one.

What begins later because something before was missing or too long is not wrong. Bars do not count, only what is sung.

**Marks:** tones and silences of FILE are the points. Each slip takes one away, never below 0: `9 of 12`.

`--why`: below, each slip in order, with the bar and beat in FILE:

    9 of 12
    bar 1 beat 3: 1 too high, 4 tones long
    bar 3 beat 1: missing
    bar 3 beat 2: too many, after this one
    bar 4 beat 1: wrong length, with the next one

Also `2 too low`, `x wrong`, `wrong length`, `silence`. Too many at the very beginning: `at the beginning: too many`. How long a shift is: the tones of the answer in it, silence is not counted, and it is always `tones`, I do not need better English from a machine. If the same number of slips can be explained in two ways, either.
