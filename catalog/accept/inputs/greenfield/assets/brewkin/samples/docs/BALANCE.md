# Balancing

    brewkin balance reactions.txt

One equation per line without numbers, and for each of them one line in the same order:

    KMnO4 + HCl = KCl + MnCl2 + H2O + Cl2
    2 KMnO4 + 16 HCl = 2 KCl + 2 MnCl2 + 8 H2O + 5 Cl2

- Whole numbers, as small as possible, no common divisor, the 1 is not written. Not "right to ten digits": exactly.
- Formulas: `Ca(OH)2`, `K4[Fe(CN)6]`, `CuSO4*5H2O` (5 times H2O), charges at the end after `^`: `MnO4^-`, `Fe^3+`, `SO4^2-`. The electron is `e^-`. Charge has to balance too.
- `cannot be balanced`: there is no solution in which every substance has a number above 0.
- Some equations have more than one balance that has nothing to do with the others, like a mixture of two reactions. Then no number is *the* right one. The line is `2 independent balances:` and then come as many lines, each beginning with two spaces: an equation in whole numbers without common divisor, which may leave out a substance, but none on the wrong side. Together they must give every other balance, if one may multiply by fractions, add and subtract; and none of them may follow from the rest. If there is one with every number above 0, such lines always exist.
- A line that is no equation: `reactions.txt:7: ` and what is wrong, go on with the next one, exit code 1 at the end.
