# `brewkin run` in other people's units

The colleagues in the hospital write minutes and nanomol. A network can have in its first lines:

    time min          s (as without this line), ms, min, h
    amount nM         M (as without), mM, uM, nM

Then everything in this file is in these units: amounts, rate constants, also `--until`, `--every`, `--at` and the table. `--in h,mM` after `run` prints the table in others; until, every and at are still in those of the file.

`use other.net` takes over the reactions of another file, with its units turned into ours; amounts at the beginning are not taken over. `use` inside of it too. The same reaction twice is two reactions.

A rate constant of a reaction with n substances on the left (counted as often as they react) has amount to the power 1-n per time. For `nothing -> A` n is 0.
