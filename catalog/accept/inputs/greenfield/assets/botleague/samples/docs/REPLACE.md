# A new version in the middle of a season

It happens every time. The rule we voted on: a new version may come in between the legs, never inside one. Leg 1 stays as it was played.

    botleague replace seasons/summer-2026 zaatar ../../bots/zaatar-2 --from-leg 2

- writes a line `replace zaatar ../../bots/zaatar-2 2` at the end of `season.txt` (folder as typed, relative to the season folder, then the leg)
- games of that bot from that leg on which have already been played are thrown away, the files too; `run` plays them again. All other game files are not touched
- name in the new `bot.txt` must be the same; another name is refused
- the bot is called the same in the table, its games count together
- `--from-leg 1` is refused: that would be another bot
