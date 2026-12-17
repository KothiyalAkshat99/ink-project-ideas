# Kidlat K-61: the keyboard

(Typed from my copy of the manual, pages 3 to 21. What is in brackets is mine. E.V.)

The machine has a stack of four registers X, Y, Z, T, the register LASTX, twenty storage registers 00 to 19, and a red display of ten digits that shows X.

`kidlat keys "2 ENTER 3 +"` presses these keys, with blanks between them, and prints the display. `kidlat keys --file FILE` takes them from a file, in as many lines as you like, `#` begins a remark. With `--all` there is one line for every key: the key, a TAB, the display after it.

(Digits and the point may stand together: `7.5` is the three keys `7` `.` `5`, also three lines with `--all`.)

**Numbers.** `0` ... `9`, `.`, `CHS` (changes the sign), `EEX` (the next digits are the exponent, two of them; of more the last two count). At most ten digits; what comes after is not taken. A second `.` is not taken.
While one is typing, the display shows what was typed: `2`, `2.`, `.5`, `-1.50`, `1.5E03`, `1.5E-03` (CHS after EEX is for the exponent), `1E00` (EEX alone means 1). Any other key ends the number.

**Stack.** `ENTER` copies X to Y (Y to Z, Z to T, T is lost), and the number typed next takes the place of X. `CLX` makes X zero, and the number typed next takes its place as well. After all other keys a new number, `RCL`, `PI` or `LASTX` lifts the stack: T is lost, X goes to Y.
`XY` exchanges X and Y. `RDN` rolls down: Y to X, Z to Y, T to Z, X to T. `CLR` clears the four.

**Two numbers** `+` `-` `*` `/` `YX` : Y with X, the result in X; Z comes down to Y, T to Z, and T stays in T as well. `/` is Y by X, `YX` is Y to the power of X. `PCT` is X percent of Y, and Y stays where it is.
**One number** `SQRT` `SQ` (square) `INV` (1/x) `LN` `EXP` `INT` (without what is behind the point) `FRAC` (only that) `ABS` : X.
Each of these eleven and the five above put the old X into LASTX. `LASTX` brings it back. (`CHS` does not, as one might think.)

**Storage** `STO 05` `RCL 05`, always two digits. `STO+ 05` `STO- 05` `STO* 05` `STO/ 05`: the register with X, X stays. `CLRG` clears all twenty.

**Display** `FIX 2`: two places behind the point (0 to 9), rounded, a five goes up. When switched on it is FIX 2. If there are too many digits before the point for ten in all, fewer places are shown; from 10000000000 on it goes over to `SCI 9`.
`SCI 4`: `1.2346E02`, `-5.0000E-07`. Only the display is rounded, never X. Zero in SCI 4 is `0.0000E00`. (A small negative number in FIX 2 is `-0.00`. It really does that.)
FIX and SCI do not end ... (the page is torn here: they end a number like all other keys.)

**Errors** The display shows `ERROR 0`: division by zero, root or logarithm of what has none, zero to a power that is not positive, a negative number to any power. `ERROR 1`: larger than 9.99999999999E99. X and the stack stay as they were before that key. The next key clears the error and does nothing else.
(Smaller than 1E-99 becomes 0 without a word.)

A key that does not exist: exit 2 and say which, before any key is pressed.
