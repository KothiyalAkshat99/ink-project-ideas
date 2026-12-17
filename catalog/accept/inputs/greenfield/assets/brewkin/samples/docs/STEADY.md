# When nothing changes any more

    brewkin steady FILE

prints the amounts that a network comes to from its beginning, when all changes have gone below 1e-9 of the amounts per unit of time: a line for each substance, name, two spaces, six digits as in the table, right to a thousandth. Last line `stable` or `not stable`: whether it comes back if one pushes it a little (all eigenvalues of the matrix, without those zeros that come from something that is kept, have a negative real part). If it never comes to rest: `does not settle`, and in the next line `period 12.34` if it swings, right to a hundredth, taken from the last ten swings of the first substance that swings, and nothing after it if it does not. After 1000 swings, or at the time 1e6, one may stop waiting.

    brewkin kept FILE

What cannot change whatever the rates are: a line for each independent sum, with whole numbers without common divisor, like `E + ES = 1` or `2 N2O4 + NO2 = 3.5`, the number on the right from the beginning, as `%g`. No minus if it can be written without; together they give every other one. Nothing kept: `nothing is kept`.
