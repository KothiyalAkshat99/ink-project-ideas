# When it does not stop

Every term somebody writes `while x > 0` and forgets the rest, and then the laptop is "spoiled". It is not spoiled. It is the best lesson of the year, if one can look at it.

Every command stops a program by itself, exit code 1, and says why, after what the program said. What has been done until then can be looked at with `tour`, `steps` and `why` as ever; the last step is the one before it was stopped.

**It never ends.** When a `while` looks at its condition, and everything is as it was at one of the last 100 times this `while` looked: all names with their values, the open words, the rounds of loops around it, the answers that are left, the dice. Then, and only then, we may say never. It stops after that step:

    This never ends.
      line 3: while x > 0
      after step 14 everything is as it was after step 11

(The latest of those times, if there are several.)

**Too long.** After 5000000 steps, or `--most N`:

    I stopped after 20000 steps.
      line 3: while x > 0
      the last round: x 6665 to 6666, y 1 to 2

The line of the innermost loop that is running (in the innermost open word that has one); then the names of that word (or the program) whose value was not the same at the last two steps of this loop's line, in the order of their first value, before and after. None: `the last round: nothing changed`. Only one such step: the line is missing. No loop: both are missing.

**Too deep.** More than 1000 own words open in one another:

    I stopped: 1000 words are open, and none has come back.
      line 4: say count(n - 1)
      open: ... count, count, count

The line that wanted to begin one more, and the last three names. This step does not count.

`tour`: `  here it stopped` as with a mistake, with the line of the last step.
