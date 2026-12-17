# Whose rules

Sione from the other church has borrowed the program. His choir ends on 3 and 7 without a 5, has for a hundred years, and the machine says `missing`. My rules are in `parts`, in `check` and in `line`, each time a little different. So: one place, and a file.

`--rules FILE` for `parts`, `check`. Without it: mine, and everything is as it was, to the byte.

    # Sione
    range laulalo D2 D4
    far 16
    without missing
    without hidden
    only parallel 5 8
    leap laulalo 12 10
    order 4 5 57 1
    chords 1 1b 4 5 57

* `without NAME`: this rule does not exist. All names of docs/HARMONY.md but `range`.
* `range VOICE FROM TO`. `far N`: half tones.
* `only parallel 5`: only fifths; `8`: only octaves.
* `leap VOICE N`: not more than N for this voice. Numbers behind N: these are forbidden for it, instead of 6 10 11.
* `order X Y Z`: after X only these.
* `chords`: only these chords are used, others in a file are a mistake: `3: chord`, before all other mistakes of this number.
* Something else: `FILE:LINE: what`.

`rules/mine.rules` should be written so that it gives what the program does without a file.
