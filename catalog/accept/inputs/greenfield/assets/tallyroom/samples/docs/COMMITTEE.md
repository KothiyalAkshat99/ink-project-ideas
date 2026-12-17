# The committee

`seats: 3` or more. People rank, and no vote is wasted: what somebody does not need goes on to the next name. And nothing gets lost on the way. Not a thousandth.

**Quota**: ballots that count (not blank, not spoilt), divided by seats plus one, cut to a whole number, plus one. 210 ballots, 3 seats: 53.

**A round**:
1. Every ballot lies with one name and has a value. At first 1.
2. Whoever has the quota or more is elected. Several at once: the one with the most first, a tie by the draw (earlier drawn first).
3. If all seats are taken: the end. If as many are left (elected ones not counted) as there are free seats: they are elected too, most votes first, and that is the end, whatever somebody still could pass on.
4. If an elected one has more than the quota and has not passed on yet: the one with the most too much passes on (tie: earlier drawn). **All** of their ballots go to the next name on them that is neither elected nor out, each with its value times (what is too much / what they had). Exactly that, as a fraction. They keep the quota.
5. Otherwise the one with the fewest goes out (tie: drawn later goes out), and all their ballots go on with the value they have.

A ballot without a next name: its value (or, from 4, that part of it) belongs to nobody any more. Only one thing happens per round, 4 or 5. Then the next round.

`count` prints for a committee, after the same first two lines, `quota: 53`, and then:

    round 2
    A Mpho Lehasa: 53 elected
    B Palesa Moloi: 41 8/67
    C Johan Pretorius: out
    D Dineo Sebolai: 61 22/67
    nobody: 3 4/67
    together: 210
    elected: D Dineo Sebolai
    passed on: 8 22/67 of D Dineo Sebolai

A value is a whole number, a blank, the rest as a fraction in lowest terms (`41`, `41 8/67`, `8/67`). ` elected` stands behind who was elected before this round. `nobody` if it is not 0. `together` is the sum of all lines above. `elected:` one line each. Last line of a round: `passed on:`, or `out: NAME`, or nothing in the last round. At the end `committee: A Mpho Lehasa, D Dineo Sebolai, ...` in the order of their election.

`--short`: values with two decimals, cut, not rounded, and whole ones without: `41.11`. `together` stays what it is, 210.

A chair (`seats: 1`) is counted as before.

## Somebody steps back

`withdrawn: B` in `election.txt`: B is on the paper, but is passed over on every ballot from the beginning, in a chair's count too. B stands in no round. A ballot with only B on it: in round 1 already with nobody (it is not blank, and for the quota it counts).
