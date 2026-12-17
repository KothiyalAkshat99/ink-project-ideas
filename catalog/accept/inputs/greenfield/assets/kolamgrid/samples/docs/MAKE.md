# Making puzzles

`kolamgrid make ROWSxCOLUMNS --seed N [--count K]`

A puzzle in the form of PUZZLE.md with `size: 5x6` and `seed: 12` above the picture; with `--count K` K of them, seeds N, N+1, ..., `---` between them.

- Exactly **one** way to solve it. Not "I have not found a second one".
- No clue too many: take away any one digit or any one given place, and there is more than one solution.
- Nothing is random. The seed is on the sheet, and the same seed gives the same puzzle today, tomorrow and at Lakshmi's.

`kolamgrid solve FILE` prints for every puzzle of the file the solution as a picture, or `no solution`, or `more than one:` and two different ones; `---` between puzzles.

## Stars

`stars: 1` to `stars: 5` under the seed: the dots without a digit, how many of a hundred (rounded down), divided by 20, plus 1, but not more than 5.

`kolamgrid list FILE`: a line per puzzle, number, size, stars, seed: `3 5x6 stars 2 seed 14`; what a puzzle does not have is left out.
