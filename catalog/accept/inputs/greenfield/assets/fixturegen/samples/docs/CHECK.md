# Checking a schedule

`fg check --season DIR --schedule FILE --report OUT` checks a GIVEN schedule against the draw and the
season, writes every problem to OUT and prints one line:

    check hard=H soft=S cost=C

(H = number of hard rows in the report; soft rows and cost come later and are 0 for now). The exit code is 0
whatever it finds; it is a report, not a judgement.

Report columns: `code,fixture,team,detail`. `detail` is free text for people. Rows sorted by fixture id, then
code, then team (plain character order). Exactly these rows, one per problem:

| code | row(s) |
|---|---|
| MISSING | a draw game (not a bye) whose id is not in the schedule. team empty. |
| UNKNOWN | a schedule row whose id is not a draw game (bye ids included), or whose grade, round, home or away differ from the draw. |
| DUPLICATE | the second and later rows with the same id. |
| SLOT | unreadable date, start or court; a venue that does not exist; a court outside 1..courts; a start not in the venue's start times. |
| DATE | the date is not the date of the game's round. |
| GRADE_VENUE | the venue does not take the grade. |
| COURT | two games overlap on the same date, venue and court (start up to start + 60 minutes). Order the games on a court by start, then id; each game that overlaps any earlier one gets a row. |
| TEAM_DAY | a team plays more than once on a date. Order that team's games of the date by start, then id; every game after the first gets a row with the team. |

A row with UNKNOWN, DUPLICATE or SLOT is reported once and left out of every other rule (it is not MISSING
either: its id was seen). Every other row goes through all rules.
