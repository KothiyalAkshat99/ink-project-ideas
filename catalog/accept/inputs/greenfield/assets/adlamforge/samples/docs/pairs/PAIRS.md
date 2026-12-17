# Two letters in one movement

In my notebook nun and daali after each other are one stroke. A drawing for two:

    pair nun daali
    advance 980
    joint right 900,35
    joint left 110,35

- The first letter of the pair is the one that is written first, so it is on the right.
- Wherever the two stand next to each other in a word, the pair is shown instead, automatically (feature `rlig` in `adlm`). It joins to the letter before and after it like any letter, with its own `joint`s and `in` forms.
- A mark between the two keeps them apart: then they are two joined letters as before.
- In nun nun daali the second nun is in the pair. In nun daali daali the first daali.
- Sheets show pairs as well.
