# Ratings

One number per bot that goes on from season to season. Everybody starts at 1500.

A results list is a CSV `round,first,second,result` with result `1-0`, `0-1` or `1/2-1/2` (history/*.csv). Rounds count from 1.

For one game, seen from one bot:

    expected = 1 / (1 + 10 ^ ((other's rating - own rating) / 400))
    change   = K x (score - expected)          score 1, 0.5 or 0

- **All games of a round are worked out with the ratings everybody had before the round.** In which order the results came in does not matter, they come in as
  the laptops finish.
- K is 40 as long as the bot had played fewer than 10 games before the round, then 20.
- Every change is rounded to a thousandth by itself (halves away from zero). Ratings are whole thousandths, so adding them up is exact.
- A bot that is not in a round keeps its rating.

`botleague ratings FILE.csv [FILE2.csv ...]` goes through the files one after the other and prints, best first, equal ones by name:

    bot,rating,games
    mansaf,1612.307,44

Always three digits after the dot.
