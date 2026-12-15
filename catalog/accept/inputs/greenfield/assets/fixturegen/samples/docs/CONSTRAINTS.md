# The constraint language (.fgc files)

`fg constraints check --season DIR FILE` prints `constraints ok rules=R sets=S` (exit 0) or the first error
(exit 2):

    error line=L col=C code=CODE: message

`fg constraints show --season DIR FILE` prints every rule on one line in file order (format below), or the
same error. `fg check` and `fg schedule` take `--constraints FILE`.

## Lines and tokens

One statement per line; empty lines and lines with only a comment are fine. `#` starts a comment to the end
of the line (outside strings). A file may start with a UTF-8 BOM (not counted) and use CRLF line ends.

A line is first split into tokens: spaces and tabs separate them; `"..."` is a string (no escapes, no line
breaks); `YYYY-MM-DD` a date; `H:MM` or `HH:MM` a time; digits a number; letters, digits and `_` starting with a
letter or `_` a word; and the punctuation `= ( ) + - & , ..`. Anything else is an error (E_CHAR) and a `"` with
no closing quote is E_STRING. A token error anywhere on a line is reported before any other error on that line.

Lines and columns count from 1. A column counts Unicode code points as written (a tab is one, a macron vowel
written as one character is one); the column of an error is the column of the first character of the token it
is about, or one past the last character when the line ends too early.

Words are case sensitive; keywords are lower case.

## Grammar

    statement := "set" NAME "=" teams
               | weight rule
    weight    := "hard" | "soft" NUMBER                          (1..1000)
    rule      := "teams" teams "not" ("before"|"after") TIME [when]
               | "teams" teams "off" dates
               | "teams" teams ("only"|"never") "at" venues [when]
               | "teams" teams "travel" "at" "most" NUMBER "min" [when]   (1..600)
               | "venue" STRING "closed" dates ["from" TIME] ["until" TIME]
               | "apart" "team" STRING "," "team" STRING "by" NUMBER "min"   (1..600)
    teams     := term { ("+" | "-") term }        union / difference, left to right
    term      := atom { "&" atom }                intersection binds tighter
    atom      := "all" | NAME | "team" STRING | "club" STRING | "grade" STRING | "region" STRING | "(" teams ")"
    venues    := vatom { "," vatom }
    vatom     := STRING | "region" STRING | "indoor" | "outdoor"
    when      := "on" dates | "in" "school" "holidays" | "in" "term" NUMBER     (1..4)
    dates     := drange { "," drange }
    drange    := DATE [".." DATE] | "holiday" STRING | "weekend" "of" "holiday" STRING

- A set NAME cannot be a keyword and is defined once (E_DUPLICATE at the name); a NAME must be defined on an
  earlier line.
- `team` matches a team id or name, `club`/`grade`/`region` the teams.csv column; a venue STRING matches a
  venue id or name; `holiday` a holidays.csv name. Nothing matching is E_UNKNOWN at the string (or at the NAME).
- `weekend of holiday X`: the holiday and, for a Friday holiday the Saturday and Sunday after it, for a Monday
  the Saturday and Sunday before, for a Saturday or Sunday the other weekend day.
- `in school holidays` = season dates outside every term; `in term N` = season dates inside term N.
- E_TIME for a time that does not exist (24:00, 9:75); E_DATE for a date that does not exist; E_RANGE for a
  number outside its range, a date range that ends before it starts (at the first date), or `until` not after
  `from` (at the until time); E_EMPTY when the teams of a rule are empty (at the word `teams`); E_SYNTAX for
  anything else, at the token that cannot be there.
- Errors are reported in reading order: the first line with an error, and on it the first problem met reading
  left to right (a whole team expression is read before E_EMPTY).

## Meaning (what `fg check` reports)

Rule ids are the line number: hard rule on line 12 gives report code `C12` and counts as hard; soft rule on
line 12 gives `W12`, counts in `soft=` and adds its weight to the cost for each row. Dates in a rule only ever
match the season's calendar dates. For a game (not left out by docs/CHECK.md) and each of its teams in the rule's
teams, when the game's date is in the rule's dates (all dates when there is no `when`):

- not before T: start < T. not after T: start > T. off: always. only at: venue not in the list. never at:
  venue in the list. travel at most N: the travel minutes > N. One row per (game, team).
- venue closed: a game at that venue on one of the dates with from <= start < until (defaults 00:00 and 24:00);
  one row, team empty.
- apart a, b by N: like LINK with N minutes: one row for b's game with team b.

## show

One line per rule:

    line=L weight=hard|soft:W kind=K [value=...] [venue=...] [teams=...] [venues=...] [dates=...]

- kind: not_before, not_after, off, only_at, never_at, travel_max, closed, apart.
- value: the time HH:MM (not_before/not_after), the minutes (travel_max, apart), `HH:MM-HH:MM` for closed.
- venue: the venue id (closed). teams: team ids sorted, comma separated (apart: the two teams as written).
  venues: venue ids sorted.
- dates: every rule but apart: the matching season dates sorted, comma separated, `*` when the rule has no
  `when`, empty when none of its dates is a season date.
