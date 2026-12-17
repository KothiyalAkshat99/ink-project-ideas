# The box of papers

Somebody writes: "problem 3 on paper 14 is wrong, and we have thirty copies of the other ones already". So:

`paper ... --box box` remembers what was printed, in `box/`, in a form that is yours. The name of the paper file without `.paper` is its name there. Printed again: the new one counts.

After I have corrected something, `marblebox reprint --box box --kinds kinds --shared shared --out new` writes all papers of the box again: `new/form2.txt` and `new/form2-answers.txt`, and prints a line for each, alphabetical:

    form2: the same
    form3: changed 1 4, answers 4
    form4: changed 2, answers 2, new numbers 2

* **The numbers stay.** What was printed is out there. Same problems, same order, same numbers, whatever I have done to the kinds: other ranges, other steps, a new `pick` in another kind, a new `wrong`.
* Only if these numbers do not fit any more (outside the new range or not on a step, a `need`, two answers, not enough choices), or the `pick`s do not have the same names and units, this one problem gets new ones, and they are not those of another problem of that kind in this paper. All others stay.
* What does not use the thing that was corrected is the same **to the byte**. Paper and answers.
* `changed`: the problems whose text (with its four answers) is not the same as before; `answers`: whose line in the answers is not; `new numbers`. A part that has nothing is left out. The title or the language of a paper belongs to the box, as it was printed.
* Then the box knows the new ones.
* A kind that is gone, or has a mistake now: the paper is not printed, `form5: cart.kind is missing` or `form5: ` and the mistake; the others are. At the end exit code 1. What the box knew of it stays.
