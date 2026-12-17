# Every co-op has its own

What is in the code is how **we** do it. Batho Pele does it differently, and both are fair. The rules go into files.

`election.txt` has a line `rules: FILE`, a path from the election's folder. No such line: our rules, and nothing changes.

    # rules of Batho Pele, 2024
    quota: hare
    ranks: 3
    ties: earlier

- `quota`: `droop` (ours, COMMITTEE.md) or `hare`: ballots that count, divided by seats, rounded up.
- `ranks`: `all` (ours), or a number: what stands behind this many names on a ballot does not count.
- `ties`: `draw` (ours), or `earlier`: in a tie the one who had more in the latest earlier round in which the tied ones were not equal (two of them compared at a time; "more" is better: elected first, stays in); only if they were always equal, the draw. For all ties, also who passes on first.

Every line at most once, unknown words or values: exit 1, `FILE:3: ...`, nothing is counted.

## In words

`tallyroom rules FOLDER`: for the meeting, one sentence per rule, always in this order:

    To be elected you need one vote more than a share of seats plus one.
    Every name on a ballot counts.
    A tie is decided by the draw made before the vote.

For the others: `To be elected you need a full share of the votes.`, `The first 3 names on a ballot count.` (`Only the first name on a ballot counts.`), `In a tie the one who was ahead earlier is ahead, and then the draw decides.`

`close` only knows our ranks and ties. With others it refuses (exit 1, says which line). I have not thought that through yet, and a wrong number starts a fight.
