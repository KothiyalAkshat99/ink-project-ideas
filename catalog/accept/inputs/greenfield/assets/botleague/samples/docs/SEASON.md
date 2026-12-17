# A season

A season is a folder with a file `season.txt` (samples in `seasons/`):

    season spring-2026
    game siga
    seed 2026
    points 3 1 0                 win, draw, loss
    tiebreak head stones name
    limit-ms 1000                how long a bot may think about one answer (later, so far everybody is polite)
    bots ../../bots/mansaf ../../bots/kunafa ...

`#` starts a comment. Bot folders are relative to the season folder. Everybody plays everybody twice: in leg 1 the bot that is further left in the list goes first, in leg 2 the
other one.

The seed of a game is the CRC-32 (as a whole number without sign) of `SEED/LEG/FIRST/SECOND`, for example `2026/1/mansaf/kunafa`.

    botleague run seasons/spring-2026

plays all games and writes into the season folder

- `games/1-mansaf-kunafa.txt`: one game file per game (leg, first, second)
- `results.csv`: `leg,first,second,result,reason,stones_first,stones_second,turns`, sorted by leg, then by place in the list of `first`, then of `second`

# The table

    botleague table seasons/spring-2026

prints CSV, best first:

    place,bot,played,won,drawn,lost,points,stones
    1,mansaf,10,7,1,2,22,31

`stones` is all its own stones at the end of its games minus those of its opponents. Who has more points is higher. Level on points, the words after `tiebreak` are tried from left to right:

- `head`: take all bots with exactly these points, count only the games between them, more points (same 3 1 0) is higher
- `stones`: the higher number in the last column
- `name`: the alphabet (byte order)

A tie-break only looks at bots the ones before it left level: `stones` decides between bots that are equal on points and on `head`. `head` is counted once for the whole group on the same points.
