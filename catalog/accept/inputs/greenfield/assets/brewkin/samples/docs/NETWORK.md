# A network, written down

    # first order, then back
    A = 1.0
    B = 0
    A -> B : 0.5
    B -> A : 0.1
    2 NO2 -> N2O4 : 3.2e-2

- `NAME = NUMBER`: how much there is at the beginning (mol/l). A substance without such a line begins at 0.
- `LEFT -> RIGHT : k`: a reaction and its rate constant. Substances with numbers in front, `+` between them. One side may be `nothing` (something flows in or out).
- The rate is k times the amount of every substance on the left, each as often as its number says: `2 A + B -> C : k` has the rate k [A] [A] [B]. A falls by 2 times the rate, B by 1, C grows by 1.
- `LEFT <-> RIGHT : k1 k2` is two reactions, the second one backwards.
- Names begin with a letter; then letters, digits, `( ) + - * _`. Spaces stand around `+`, `->` and `:`, and so `Fe(CN)6` and `H+` are names.
- `#` begins a comment.

    brewkin run decay.net --until 10 --every 1

prints a table with tabs: a first line `t` and the names in the order in which they first appear in the file, then one line for t = 0, 1, 2 ... 10 with six digits in the form `1.234560e-03`. The numbers must be right to a ten-thousandth of the value or 1e-9, whichever is more.

Mistakes: exit code 2, `decay.net:4: ` and what is wrong.
