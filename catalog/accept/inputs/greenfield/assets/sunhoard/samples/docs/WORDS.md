# 8. The rules on the refrigerator door

My wife wrote them, so they are in words. One rule per line, `#` is a remark.

    geyser never from 18:00 to 05:00
    pump only from 09:00 to 15:00
    lights always from 18:00 to 22:00
    tv never when battery below 45
    pump always when battery above 95
    kettle and geyser never together
    fridge always

- `always`: must be on. `never`: must be off. `only`: must be off **outside** of what follows.
- `from A to B`: from A, up to but not including B. B may be past midnight. Without it: the whole day.
- `when battery below N` / `above N`: whole percent, less than N / more than N. Battery is 0 to 100. Without it: any. Both parts may stand in one rule, `from` first; then both must hold. (`only from A to B when battery above 60`: off unless both hold.)
- `X and Y never together`: not both on.

## Clashes

`sunhoard rules FILE` looks for moments (a minute of the day and a battery percent) in which the rules cannot all be kept, before the house finds one by itself:

    clash: 3 and 7: lights, first at 18:00 with battery 0
    clash: 2, 5 and 6: kettle and geyser, first at 06:30 with battery 81

- two rules, one wants the load on and the other off at the same moment. Numbers are line numbers, smaller first
- or a `together` rule and one rule each that want X on and Y on
- `first`: the earliest minute of the day, and for it the lowest battery
- sorted by the line numbers. No clash: `no clashes`

A rule it does not understand: `rules.txt:5: I do not understand: tv sometimes`, exit 2. All of them, not only the first.

## Now

`sunhoard now FILE --at 18:30 --battery 40`: for every load in the rules, in the order in which they first appear: `lights on (3)`, `tv off (4)`, `pump free`. In brackets the first rule that says so. Both at once: `lights clash (3, 7)`, all that say something, by number. `together` rules come last: if X and Y are both on: both lines end with ` not with geyser (6)` / ` not with kettle (6)`.

## Stronger

A rule that ends with `!` wins over rules without: where they disagree there is no clash, and `now` shows the stronger one only. Two strong ones can still clash. A `together!` rule: the load that is not wanted by a strong rule gives way, in `now` it is `off (6)`; both wanted weakly: the one named second gives way; both strongly: clash.
