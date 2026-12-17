# Fractions

    guesswork run MODEL.gw --exact

Everything is worked out in whole fractions, from the first number to the last. `0.12` is 3/25 and nothing else. What is printed:

    ask dengue
      yes 135/157
      no 22/157
    seen 157/2500

Numerator and denominator without a common factor, however long they get; a whole number without `/1`. Two models that say the same thing in another order print the same.

Values (not probabilities) that are not whole are printed with a dot if that is possible, otherwise as a fraction: `0.05`, `1/3`. This also goes for the output without `--exact`.

Without `--exact` the six digits are the correctly rounded ones.

# By trying

    guesswork sample MODEL.gw --runs 20000 --seed 7

plays the model that many times and counts, only among those that agree with the observations. Printed like `run`, with six digits, and at the end `kept 1264 of 20000` instead of `seen`. Same seed, same output, to the
letter; another seed, another output.
