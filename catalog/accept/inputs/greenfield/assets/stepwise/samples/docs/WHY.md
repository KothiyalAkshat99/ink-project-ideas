# Why is total 12?

This is the question. All day. `step why FILE NAME --at STEP` (without `--at`: at the end) gives the answer, and it has to be what happened in this run, not what usually happens.

    total = 25 after step 6
      step 6, line 5: set total to total + price
      from total = 12.5 (step 4, line 5), price = 12.5 (step 1, line 2)
      because of step 5, line 4: round 2 of 3

* Line 1: the name, its value, the step that was asked for. NAME can be `basket[2]` too. In an own word we are in the innermost one that is open then.
* Line 2: the last step up to there that gave it its value.
* Line 3: what was read for that, in the order in which it was read, each thing once, with the step it has its value from. Only what was really read: right of an `or` that did not matter, nothing. Nothing was read: the line is missing.
  * A thing from a list: `basket[2] = 9`, and the step that made *this* thing: the one that set or added it, or if it came with a whole list, the `set` of that list. A whole list: the last step that changed anything in it. `length of basket = 3`: the last step that changed the length or set the list. The number in the brackets is read too, before it.
  * An own word: `area gave back 12 (step 5, line 2)`, its `give back`. What was read for w and h belongs to the step in which the word began, not here.
  * `for each x in basket`: `basket[2] = 4`, the thing it took; its `done` read `length of basket = 3`. (If what stands behind `in` is not just a name: nothing.) `repeat`: what was read for the number belongs to the first step of the loop, the others read nothing.
  * `ask`: what was read for the question. Dice: `dice = 4`, without a step.
* Line 4: the last step of the innermost `if`, `while`, `repeat` or `for each` around that line (in an `otherwise`: the last condition that was looked at); if there is none, in an own word the step in which it began: `because of step 3, line 1: area begins: w = 3, h = 4`; in the program the line is missing.
* A name of an own word that was given: line 2 is the step in which the word began, line 3 what was read for it, line 4 belongs to the line that used the word.
* The name has no value there: `total has no value after step 2`, exit code 1.

`--deeper N` (later): after that, for everything in line 3 that has a step, the same again as it was at that step (for `area gave back 12`: `area gave back 12 after step 5`), two blanks further in, N levels deep, first one thing with everything under it, then the next. What has been explained already is left out.

`step why FILE line 8` (later): why a line was *not* done.

    line 8 was never done
      because of step 4, line 6: no
      from total = 12 (step 3, line 5)

or `line 8 was done 3 times, the last time in step 9` and then lines 2 to 4 as above. Never done: we look outwards for the first block whose line was done; its last step is the reason, and what was read for that. An own word that nobody used: `  nobody used area`.
And if everything did go the way to line 8 and it was still not done, then something left before: the `give back` of the last time, `  because of step 5, line 2: gives back 12` (nothing about what was read), or `  the program stopped before`.
