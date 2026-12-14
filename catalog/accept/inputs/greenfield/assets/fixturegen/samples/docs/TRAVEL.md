# Travel rules and cost

exports/travel-2026.csv and exports/linked-2026.csv go into the season folder as `travel.csv` and
`linked.csv`. The rules below apply when the season folder has those files (a season without them is checked
as before).

travel.csv: `base,venue,minutes,bridge` = Saturday-morning driving minutes from a team's base to a venue, and
Y if the drive crosses the Auckland Harbour Bridge. linked.csv: `team_a,team_b` = two teams that share
players (people who play up a grade).

New report rows (same rules for leaving rows out as docs/CHECK.md):

| code | row(s) |
|---|---|
| TRAVEL | for each team of a game: no travel.csv row for (team's base, venue), or minutes > the grade's `max_travel`. |
| EARLY | for each team of a game: the team would leave home before 07:00, i.e. start - minutes - 30 < 07:00 (30 minutes to warm up). Not reported when there is no travel row. |
| LINK | for each linked pair (a, b) and each pair of games, one with a, one with b, on the same date, different games, starts less than 60 minutes apart: one row for b's game with team b. |

Cost (the `cost=` of the check line): for every game in the schedule that is not left out, for both teams, the
travel minutes plus 20 when the drive crosses the bridge and the game starts before 11:00. Integer.
