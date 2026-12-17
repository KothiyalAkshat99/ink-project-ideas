# When it gets big

Going through all combinations is fine for ten things and hopeless for sixty. Multiply only what belongs together and forget a thing as soon as nobody needs it any more; the order matters.

    guesswork run ward.gw --stats

prints at the end on stderr: `stats: largest_table=128 multiplications=5321`

- largest_table: entries of the largest table that was made on the way
- multiplications: how many times two probabilities were multiplied, over all `ask`

What I expect, for the models in models/big/:

| model | largest_table at most | multiplications at most |
|---|---|---|
| weeks.gw | 2,000 | 200,000 |
| ward.gw | 8,192 | 500,000 |
| contacts.gw | 256 | 50,000 |
| houses.gw | 400,000 | 5,000,000 |
