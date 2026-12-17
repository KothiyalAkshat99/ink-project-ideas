# Units and digits

## Units

Until now a unit was only a word behind a number. `truck.kind` has 60 km/h and 45 min and the answer said 2700 km.

* From these everything is made: `m kg s`, also `g t`, `min h`, `N J W Pa L`. In front of `m g N J W Pa`: `k` (1000), `c` (a hundredth), `m` (a thousandth); `L` with `m` too. `kg` is `k` and `g`. t is 1000 kg, L is a thousandth of a m3, N = kg\*m/s2, J = N\*m, W = J/s, Pa = N/m2.
* A unit is one of them or several with `*` and `/` between, each with a number behind it for the power: `km/h`, `g/cm3`, `kg*m/s2`, `J/kg`. Everything behind a `/` counts for that one only: `J/kg/s`. `1` is no unit.
* Formulas are worked out with all that in mind. Adding m and s is a mistake in the file, and so is an answer in J where the formula gives N, a root or a power that is none, a comparison of kg with s. `FILE:LINE:`, as always. Plain numbers have no unit, except that in `need` and in LOW and HIGH they have that of the name they are compared with: in `need` the name that stands alone on the other side of the sign.
* Temperature differences in `K`.

## Digits

How we do it in class, and the examiner too:

1. The digits of a given number are all it has, beginning with the first that is not 0: `12.0` has 3, `0.50` has 2, `1200` has 4. The number 0 itself has 1.
2. The answer has as many digits as the given number with the fewest. `pick`s and `fact`s count if the formula uses them, not the numbers in the formula; `exact` at the end of the line (`pick n 2 .. 6 step 1 1 exact`) means: counted, not measured, does not matter here. Nothing but exact ones: as until now.
3. We never round on the way. A half goes up.
4. It is written in full if that works without zeros that do not count: `18.0 N`, `0.047 m`. Otherwise, and below 0.001: `1.8 x 10^2 N`, `4.7 x 10^-4 m`. One digit before the point.

For `find ... where` the same: what is in the equation counts.
