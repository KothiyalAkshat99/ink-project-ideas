# The language

It is called Step. A program is a text file, `price.step`, one instruction per line. `#` begins a note, which goes to the end of the line. Empty lines and blanks at the beginning of a line mean nothing. Words of the language are written small.

    # three tins of milk
    set price to 12.50
    set total to 0
    repeat 3 times
      set total to total + price
    end
    say "You pay", total, "cedis"

## Instructions

* `set NAME to VALUE`
* `say VALUE, VALUE, ...` one line; the values with one blank between them.
* `ask VALUE into NAME` says the question and waits for a line. If it is a number (as below, perhaps with `-`), the name gets a number, otherwise a text. `step run FILE --input FILE` takes the answers from a file; then the question and the answer are printed in one line with one blank between. Blanks around an answer do not count. No more answers: an empty text, and nothing behind the question.
* `if CONDITION` ... `otherwise if CONDITION` ... `otherwise` ... `end`
* `repeat NUMBER times` ... `end` (a whole number, 0 or more, worked out once)
* `while CONDITION` ... `end`
* `add VALUE to NAME` puts something at the end of a list.
* `set NAME[NUMBER] to VALUE` changes one thing in a list.
* `for each NAME in LIST` ... `end`. The list is looked at once, at the beginning. Afterwards NAME has the last thing.

## Values

* Numbers are numbers as in class, not as in a computer: exact, with up to six places after the point (more are rounded, a half away from 0). `0.1 + 0.2` is `0.3`. At most 15 digits before the point, more is a mistake. Printed without zeros at the end: `37.5`.
* Texts in `"..."`, nothing special inside. `yes` and `no`. Lists: `[3, 4, 5]`, also empty, `basket[1]` is the first thing (only a name can have `[ ]` behind it), `length of basket` (of a text: its letters). A list is a thing in a box: `set b to a` makes a second box with the same things, changing one does not change the other.
* `+` `-` `*` `/`, `remainder` (whole numbers; `7 remainder 3` is 1; the sign is that of the first number), brackets. `*`, `/` and `remainder` before `+` and `-`, from left to right. `-` in front of a value. `+` between two texts joins them.
* `is`, `is not`, `<`, `>`, `<=`, `>=`: one comparison, not two in a row. `is` works with everything (a number is never a text), the others with numbers. `not`, then `and`, then `or`. What stands right of `and` and `or` is only worked out if it matters.
* Names: letters of any alphabet, digits, `_`, beginning with a letter. `say` prints texts without quotes, inside lists with them: `["Esi", 3]`.
* A name that has no value yet counts as 0. They always forget that line.

## step run FILE

prints what the program says. A mistake in how the program is written: nothing is run, `FILE:LINE: what is wrong`, exit code 1. A mistake while it runs (a text minus a number, divided by 0, the fifth thing of three): what it said until then, then the same.
