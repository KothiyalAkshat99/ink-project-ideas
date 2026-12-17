# A book for a school

`kolamgrid book --plan PLAN --seed N --out FILE`

    300 of 3x4
    300 of 4x4
    250 of 5x5 level easy
    150 of 5x6

In this order, one file, `---` between. Over each puzzle `sheet: 17`, counted through, then `size:` (or `pulli:`), `seed:` (the one that `make` would need for exactly
this puzzle) and `level:`.

**No two sheets are the same.** Children turn paper round, and hold it against the window. If the answer of one sheet can be laid on the answer of another by turning or mirroring,
it is the same sheet, whatever digits are printed on it.

Of the smallest there are not many: 3 by 3 dots have 35 different good kolams and no more. If a plan wants more than there are, `not enough different 3x3` on stderr, exit 2,
no book; not a program that looks for the thirty-sixth all night.

Same plan and seed, same file, byte for byte.
