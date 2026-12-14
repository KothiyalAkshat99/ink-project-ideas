# Reports for clubs and centres

    fg travel --season DIR --schedule FILE --csv OUT
    fg club --season DIR --schedule FILE --club NAME --csv OUT

Both skip POSTPONED games (docs/WASHOUT.md).

travel: one row per team of the season, sorted by team id: `team,games,minutes,longest,bridge,earliest_leave`
= games in the schedule, total one-way minutes, the longest one-way drive, games whose drive crosses the
bridge, and the earliest leaving time (start - minutes - 30) as HH:MM over its games; 0 / empty when no games.

club: every game of the club's teams, and its byes from the draw: `date,start,venue,court,grade,team,opponent,ha,status`
(ha H or A; a bye: venue `BYE`, start/court/opponent/ha/status empty). Sorted by date, start, team.
NAME is the club as in teams.csv. An unknown club: exit 2 and `error: no club NAME`.
