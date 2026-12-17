# The rules of its year

Old minutes are in `old/`. Somebody says 2019 was stolen. It was counted with the rules of 2019, by hand and with a pocket calculator, and these were other rules. So: count it again **with those**.

More lines in a rules file:

- `values`: `exact` (ours) or `cut 2` (any number 0 to 6): when ballots are passed on, the new value of each ballot is cut to so many decimals. What is cut off is lost; the round then has a line `lost: 0.35` behind `nobody` (all that is lost so far) and `together` contains it. With `cut` all values are printed as decimals with exactly so many digits, never as fractions.
- `surplus`: `all` (ours) or `last`: an elected one passes on only the ballots that came in the last time ballots came to them (in the first round: all). Each gets the value: what is too much, divided by the number of these ballots, but never more than the value it had. They keep everything else, so they may keep more than the quota.
- `empty`: `stay` (ours) or `free`: with `free`, ballots without a next name are left out when the new value in a surplus is worked out (`all`: too much / value of those that have a next name; `last`: / their number), again never more than the value it had; what they were worth stays with the elected one.

In `rules FOLDER` a sentence each, only if it is not ours: `Values are cut after 2 decimals.`, `Only the ballots that came last are passed on.`, `Ballots without a further name stay where they are.`

## `tallyroom verify FOLDER`

`published.csv` in the folder: what was published then. First line `round,name,votes`; then `3,B,31.20`; `3,nobody,2.10`; at the end `elected,A,` one line per person, in order. `lost` is not there, they did not know.

    old count of 2019-06-15: 7 rounds, the same

or every number that is different, rounds from the first on, candidates in order:

    round 4, B Palesa Moloi: published 31.20, counted 31.02
    round 5, nobody: published nothing, counted 2.10
    elected: published A, C, D, counted A, D, C
    not the same

Numbers are compared as numbers (`31.2` is `31.20`; with exact values `12 1/3` stands in the file too), and what was published is shown as it stands there. `nobody` that is 0 may be missing. Exit 0 if it is the same, otherwise 1. For elected people only those still not elected before a round are in the file; more lines than that are not wrong if the number is right. A chair too.
