# Storms

A world may say what could happen:

    prices 1,9%
    dollar 1.480 pesos +1%
    maybe 4% prices +9%
    maybe 2,5% dollar +35%
    maybe 1% without flor for 5 months

In **every** month each of these has that chance, by itself, whatever happened before. `prices +9%`: that month's percentage is 9 points higher. `dollar +35%` the same for the dollar's climb. `without NAME for N months`: the line of that name does not happen in this month and the N−1 after it. (In the start month prices and the dollar
are what they are.) Two at once add up.

`rainyday storms FILE --futures 10000 --seed 7 [--world W]` goes through that many made-up futures and says for every idea, in the order of `ideas`:

    base | short in 1.234 of 10.000 (12,3%) | half of them by 2027-09
      no-job | short in 0 of 10.000 (0,0%)

Short: some month ends below zero. Percent with one decimal, halves up. `half of them by`: the earliest month by which at least half of those futures had their first short month; left out if there are none.

- All ideas are tried in **the same** futures, otherwise I compare luck.
- The same seed gives the same lines.
- 10.000 futures are only bearable if nothing is done twice: in one future, ideas that are still alike share the month, and an idea that has run short needs no more months. `--stats` counts the months as in MEMORY.md. My file of sixty ideas for 36 months, alike for the first two years: at most 1.100 months per future, all ideas together. It must not need more memory for more futures.
