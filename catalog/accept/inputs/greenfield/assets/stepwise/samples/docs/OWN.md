# Own words

    to area(w, h)
      give back w * h
    end

    say "The room:", area(3, 4)

* `to NAME(NAMES)` ... `end`, anywhere in the file, not inside another block; with `()` if it needs nothing. It is not done when the program passes it, only when somebody uses the word.
* Used in a value, `area(3, 4)`, or as an instruction of its own, `greet("Esi")`. `give back VALUE` ends it. A word that gives nothing back cannot be used in a value; that is a mistake, place: the name.
* An own word sees only what it is given and its own names, not those of the program. Lists are given as copies. It may use other own words and itself.
* Steps: when the word begins, in the line with `to`: `area begins: w = 3, h = 4` (`greet begins` if it needs nothing). Then its steps. `give back`: `gives back 12`. The instruction that uses the word is done after all that, an instruction of its own is `greet is done`.

## Dice

`dice(6)` is a number from 1 to 6. It is a list of numbers I can write on the blackboard: x begins with the number after `--dice` (or 1); each throw makes x to x · 48271 remainder 2147483647, and the dice shows x remainder 6, plus 1. With the same `--dice` everybody gets the same game.
