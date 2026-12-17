# How close was it?

People count on their fingers: "B lost by 9 in the last round, so ten more." That is wrong when there are more than two. Four more for somebody in round 2, and another one goes out, and everything after it is different.

`tallyroom close FOLDER`, only for a chair: the smallest number of **additional ballots** with which somebody else would have won. Ballots may say anything that a ballot can say. Nobody's ballot is changed or taken away.

    winner: A Mpho Lehasa
    4 more ballots, and B Palesa Moloi wins:
    3 x B
    1 x D>B

Any set of ballots of that number that does it is right. If several people could win with the same number: whoever you like. Letters in the `draw` decide ties there as always. `1 more ballot, and ...`.

With all orders in which people can go out it takes for ever: ten candidates, 3.6 million. With `--stats` the last line on stderr: `rounds looked at: 1234`, every time the program looks at who could go out of a set of people (one candidate tried as the next to go out = one). At most 10000 for ten candidates.

## --each

For every loser, in the order of `election.txt`, the smallest number with which just this one wins: `B Palesa Moloi: 4`. No examples. At most 12000 for seven.
