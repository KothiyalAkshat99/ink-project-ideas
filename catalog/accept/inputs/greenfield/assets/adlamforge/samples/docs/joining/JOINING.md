# Writing by hand: the letters hold hands

Adlam is written from right to left, and the letters of a word are joined on the line. All 68 letters (U+1E900 to U+1E943) join on both sides. The program that shows the text decides which form a letter has and asks the font for it through the features `init`, `medi`, `fina` (script `adlm`); the plain character is the form that stands alone.

| form | before it (right) | after it (left) |
|---|---|---|
| isol | nothing | nothing |
| init | nothing | a letter |
| medi | a letter | a letter |
| fina | a letter | nothing |

In the drawing:

    joint right 450,35
    joint left 110,35
    in isol fina: curve 100,35 100,-120 260,-120     # only in these forms. stroke, curve and use can stand after in

- When a letter comes before, a straight stroke goes from `joint right` to the right edge of the letter (x = advance) at the height `line` of font.txt. When one follows, one goes from `joint left` to the left edge (x = 0) at the same height. These strokes are made with the pen of font.txt. Both ends are round like all others, so in a word they lie over each other.
- No `joint` on a side: nothing is added there.
- The advance is the same in all forms.

## Marks

    mark 1E944 above          # instead of char; above or below
    anchor 150,0

A mark has no width. It sits on the letter before it, its `anchor` exactly on the letter's `top` (above) or `bottom` (below), in every form (feature `mark`, mark to base). It does not part the two letters beside it: alif, lengthener, daali are joined. A letter that has no such point: the mark is not placed, I will see it.
