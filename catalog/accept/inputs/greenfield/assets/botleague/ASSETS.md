# botleague assets: the club folder with docs/, bots/, seasons/, cups/, history/, notes/, stage/

Everything is own work (CC0), nothing is downloaded. Siga is a real old board game of the region, played on the ground with pebbles; the rules here are the
ones the (invented) club plays, written down in `samples/docs/SIGA.md`. The bots are called after food from Jordan. All people and the club are invented.

- `samples/bots/` and `check_inputs/bots-bad/` are hand-written Python programs (standard library), so they run anywhere python3 runs. `check_inputs/bots-bad/` hang, flood, die,
  cheat or leave processes behind on purpose.
- `gen/refleague.py` is a reference league in Python. `python3 gen/make.py [OUTDIR]` plays all seasons and cups with it and writes the seasons, results lists, inputs and `truth/` (about a minute).
- `check_inputs/tools/referee.py` is a second, separately written set of rules that replays game files.

| File | What it is | Session |
|---|---|---|
| `samples/docs/SIGA.md`, `PROTOCOL.md`, `RECORD.md`, `samples/bots/{mansaf,kunafa,shay,zaatar,falafel,mlukhia}` | the game, how a bot talks, the game file; six members' bots | s1 |
| `samples/docs/SEASON.md`, `WHY.md`, `samples/seasons/spring-2026` | a season, the table, why one bot is above another | s2 |
| `samples/docs/FAULTS.md`, `samples/notes/friday.txt`, `samples/bots/{harisa,shawarma}`, `samples/seasons/friday-test` | the test season that never ended | s3 |
| `samples/docs/CUP.md`, `samples/cups/open-day-2026`, `samples/bots/ful` | the cup, a guest from the first year | s4 |
| `samples/docs/WORKERS.md`, `samples/bots/nabulsi`, `samples/seasons/summer-2026` | many games at once; a bot that keeps notes | s5 |
| `samples/docs/ARBAA.md`, `samples/bots/{hummus,batata,labneh,sambusa}`, `samples/seasons/first-years` | four in a row for the first-years | s6 |
| `samples/docs/RATING.md`, `samples/history/*.csv` | three open seasons, 22 bots, round by round | s7 |
| `samples/docs/REPLACE.md`, `samples/bots/zaatar-2` | a new version in the middle of a season | s8 |
| `samples/docs/TIEBREAK-2027.md`, `samples/notes/vote-2026-12.txt`, `samples/seasons/{autumn-2025,winter-2027}` | the vote; an old season already played, the next one | s9 |
| `samples/docs/STAGE.md`, `samples/stage/` | one game on the big screen | s10 |
| `check_inputs/` | seasons, cups, crowds of invented results, typed games, results lists in another order | checks |
