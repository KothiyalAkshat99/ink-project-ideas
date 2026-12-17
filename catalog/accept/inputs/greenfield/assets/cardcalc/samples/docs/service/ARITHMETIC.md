# How the K-61 calculates

(Service manual, section 4. I repaired these for six years, this is the part I know by heart. E.V.)

A register holds a sign, twelve digits d1 d2 ... d12 and an exponent from -99 to 99: d1.d2d3... times ten to the exponent. d1 is never 0, only the whole number may be. **Nothing is ever rounded in the machine. What does not fit is cut off.** Only the display rounds.

**+ and -** The number with the smaller exponent is moved to the right until the exponents agree. There are thirteen places for that, what goes beyond the thirteenth is lost. Then the thirteen places are added or subtracted (with the signs), moved so that d1 is not 0, and cut to twelve.
**\*** All digits of the product, cut to twelve. `SQ` is X * X, `PCT` is Y * X with the exponent two lower.
**/** The quotient, cut to twelve. `INV` is 1 / X. `SQRT`: the root, cut to twelve.
`INT`, `FRAC`: exact. `STO+` and its brothers as the keys.

**PI** is 3.14159265359.

**LN and EXP** work with fixed numbers of twelve places behind the point, again everything cut. The table in the ROM:

    L0  0.693147180559   (2)           L4  0.000099995000   (1.0001)
    L1  0.095310179804   (1.1)         L5  0.000009999950   (1.00001)
    L2  0.009950330853   (1.01)        L6  0.000000999999   (1.000001)
    L3  0.000999500333   (1.001)       LX  2.302585092994   (10)

LN of d1.d2...d12 with exponent e:

1. p = d1.d2...d12 with twelve places behind the point (there are eleven, the last one becomes 0), s = 0.
2. For k = 0 to 6: as long as p + p / 10^k is not larger than 10, make p that, and add Lk to s. (p / 10^k is cut to twelve places.)
3. The logarithm is e * LX + LX - s - (10 - p) / 10, the last one cut as well. Into a register, cut to twelve digits.

So LN of 1 is not quite 0. They all did that.

EXP of x:

1. x is cut to twelve places behind the point. For x of 230 and more: ERROR 1. For x of -230 and less: 0.
2. q = how often LX goes into x, downwards (for -1 it is -1), r = x - q * LX. So r is from 0 to below LX.
3. For k = 0 to 6: as long as r is at least Lk, take Lk away from r; nk counts how often.
4. p = 1 + r. For k = 6 down to 0: nk times p = p + p / 10^k (cut).
5. The result is p times ten to q; p may be 10 or a little more, then it moves. Cut to twelve digits.

YX is EXP of (X * LN of Y), where each step goes through a register. 0 to a positive power is 0. Five to the second looks like 25, and INT makes 24 of it. That is not a fault of the repair shop.
