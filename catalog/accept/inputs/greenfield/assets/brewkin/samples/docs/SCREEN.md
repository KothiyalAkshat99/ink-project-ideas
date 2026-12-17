# `brewkin try`

A screen for my terminal, 80 columns and 24 lines, and the same without one:

    brewkin try clock.net --keys keys.txt --dump screens.txt

- Line 1: the file name, then `until 40`. Lines 2 to 19: a drawing, 72 columns wide from column 9, 18 high. Column c (0 to 71) is the time until * c / 71, the height is the amount from 0 to the greatest amount that any substance drawn reaches in these 72 moments, rounded to the nearest of the 18 lines, 0 is the lowest. Each substance is a letter, `a` for the first in the file, `b` for the second. If several are at the same place the first one is seen. In columns 1 to 8 of line 2 stands the greatest amount as `%8.2e`, otherwise they are empty.
- Line 20: empty. Line 21: the letters, `a A  b B  c I2`, those that are hidden in round brackets, `(b B)`. Line 22: the chosen number: `k1 = 0.5` or `A = 1`. Spaces at the end of lines are cut off.
- Keys, one per line: `next` and `back` choose a number: first all rate constants, then all amounts that the file sets, round and round. `more` and `less` multiply it by 1.25 or divide by it. `ten` and `tenth` the same with 10. `longer` doubles the time, `shorter` halves it. `hide a` and `show a`. `home` sets the chosen number as in the file. `quit`.
- The dump has the screen at the beginning and after each key except quit, with `---` after each. Numbers in line 22 as `%g` does it.
