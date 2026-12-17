# Fast

`near --stats` prints one more line on the error stream: `compared 812 of 6000`. A comparison is one time that the distance between two whole signs is worked out, for whatever reason, also against signs chosen to sort the others.

`signscore index FILE` writes `FILE.idx`, which may look as you like, and prints `index: 6000 signs`. `near` uses it when it is there and belongs to the file as it is now, whatever it compared back then is not counted again. If the file has changed since, `near` works without it, as before,
and says on the error stream `index is old`. What is printed is exactly the same with and without.

For a dictionary of 6,000 signs, twenty questions together with an index: not more than 20,000 comparisons. Without it is 120,000, and my laptop has a fan.
