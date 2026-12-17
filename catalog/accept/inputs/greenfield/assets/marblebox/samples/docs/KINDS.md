# A kind of problem

One problem is boring, they copy it. A kind is a problem without its numbers. One file each, `kinds/cart.kind`:

    # Newton, easy
    pick m 2 .. 20 step 0.5 kg
    pick a 0.5 .. 4 step 0.25 m/s2
    find F = m * a in N
    en A cart of {m} gets faster by {a}. Which force does that need?
    so Gaadhi {m} ah ayaa karaarkiisu yahay {a}. Waa imisa xoogga loo baahan yahay?

* One thing per line. `#` at the beginning: a note. Empty lines mean nothing.
* `pick NAME FROM .. TO step STEP UNIT`: one of FROM, FROM + STEP, ... up to TO. It is written with as many places after the point as STEP has, or FROM, whichever has more: `12.0 kg`, `0.75 m/s2`.
* `fact NAME VALUE UNIT`: always the same: `fact g 9.8 m/s2`. Written as it is there.
* `find NAME = FORMULA in UNIT`: what is asked. Formulas: numbers, names, `+ - * /`, `^2` `^3`, `sqrt( )`, brackets. `^` before `*` and `/`, these before `+` and `-`, from left to right.
* `en` and `so`: the text in English and in Somali, one line, `{NAME}` is the number with a blank and its unit. Other names than those of `pick` and `fact`: a mistake.
* `{name}` will be for the papers. For now it is `a pupil` in English and `arday` in Somali.
* The unit `1` means: no unit. It is not written.

## marblebox problem FILE --seed 7 --lang so

prints the text. With `--answer` a second line, `F = 18 N`: at most three places after the point, a half goes up, no zeros at the end. The same seed gives the same problem, another seed usually another one; every value of every `pick` must have its turn now and then.

`--with m=12,a=1.5` takes these numbers instead of picking, so that I can check one by hand. All of them have to be there.

A mistake in a file: `FILE:LINE: what is wrong`, exit code 1, nothing else.
