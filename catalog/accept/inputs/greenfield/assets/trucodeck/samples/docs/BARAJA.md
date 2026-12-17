# The shuffle

I want the same cards for the same seed on every machine, so it is written down.

The deck starts in this order: espada, basto, oro, copa, and in each suit 1 2 3 4 5 6 7 10 11 12.

The random numbers are splitmix64. For hand K of seed S the state starts at S * 1000003 + K (64 bits, wrapping):

    next():  state += 0x9E3779B97F4A7C15
             z = state
             z = (z xor (z >> 30)) * 0xBF58476D1CE4E5B9
             z = (z xor (z >> 27)) * 0x94D049BB133111EB
             return z xor (z >> 31)

Shuffle: for i from 39 down to 1, j = next() mod (i + 1), swap cards i and j (counting from 0).
Deal: one card at a time, the mano first, three rounds. The card after the deal is not used here.
