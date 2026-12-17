# Where did my vote go?

Everybody tears off the number of their ballot and keeps it. Nobody else knows it. So everybody can ask, and I ask nobody why.

    tallyroom follow FOLDER 0147

    ballot 0147: C>A>B>D
    round 1: with C Johan Pretorius, worth 1
    round 2: with C Johan Pretorius, worth 1; elected
    round 3: with C Johan Pretorius, worth 1; passes on 3/19, keeps 16/19
    round 4: with A Mpho Lehasa, worth 3/19
    round 5: with A Mpho Lehasa, worth 3/19; out, goes on
    round 6: with nobody, worth 3/19
    in the end: 16/19 helped to elect C Johan Pretorius, 3/19 lies with nobody

One line for every round of `count`, with exactly the numbers of `count`. What an elected one keeps stays there and is not named again until the end. The part behind `;` in the round in which that happens; both in one round: `; elected, passes on 3/19, keeps 16/19`. The end: first what helped elected ones, in the order of their election, then `N lies with NAME` (not elected), then nobody; parts of 0 are left out. Together it is always 1. Someone elected in the last round helped with what they hold.

The chair the same way: everything is worth 1, `; out, goes on`, and in the end `1 helped to elect NAME` or `1 lies with nobody`.

Blank: `ballot 0150: blank`. Spoilt: `ballot 0151: spoilt (C>>A)`, as it was typed. No such number: exit 1.
The first line shows what counts of it. If something was cut off: `ballot 0163: C>A (written: C>A>C>B)`.

## The other way round

`tallyroom pile FOLDER --round 3 --of A`: all ballots that lie there in this round, by number: `0147  3/19`, and at the end `together: 41 8/67`, the number that `count` shows. `--of nobody` too. With an elected one: the quota's ballots with the part each one left there.
