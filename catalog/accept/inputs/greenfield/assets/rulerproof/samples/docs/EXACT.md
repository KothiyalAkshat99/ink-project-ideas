# Equal means equal

`ask` gives the truth about the construction, not about the first twelve decimals of it. There is no "nearly".

    say exact C
    say exact A C

prints

    C = 2, 2*sqrt(3)
    A C = 4

Exact means: whole numbers, `+ - * /`, brackets and `sqrt( )`, also one inside the other. No decimals, no dots. It can be written in many ways and I do not mind which one, as long as it is right and not longer than 2000 letters for the files in exact/.
Something that is a whole number or a fraction has to be written as one: `4`, `-7/2`, and not `sqrt(16)` or `sqrt(5+2*sqrt(6)) - sqrt(2) - sqrt(3) + 4`.
