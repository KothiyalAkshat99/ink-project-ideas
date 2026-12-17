# the new season

**without catch-up.** `race --catchup` says `there is no catch-up any more` on stderr, exit 2. nobody gets more top speed for being behind.
the old races stay what they were: in `cup` a log with `catchup yes` counts like every other, its results stand in it. `replay` can not drive it again, so it prints `with catch-up, as it was written down` and below that the results from the file, and does not need to drive anything.

**the best three.** `cup --best 3 LOG...`: only the three races in which somebody got the most points count for them, who comes every evening should not win by that. `won` still counts all races.

**a head start, but said before.** Bia's idea: whoever wants to make it fair says so before the race, aloud. `race --wait 0,90,45`: the keys of kart 2 do nothing in the first 90 ticks and those of kart 3 in the first 45 (they are gone, not later). in the log a line `wait 0 90 45` after the seed, only if it was used, and `replay` does the same.
