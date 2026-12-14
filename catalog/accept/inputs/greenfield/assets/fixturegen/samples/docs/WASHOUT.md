# Washouts and the status column

## Schedule files, version 2

Schedules get a tenth column, `status`: empty, `MOVED` or `POSTPONED`. Files without the column read as all
empty; the tool always writes it from now on.

- POSTPONED: the game keeps its old date and slot in the file but is not played there: `fg check` skips it
  completely (no rule looks at it, it is not MISSING).
- MOVED: the game was moved off its round's date. DATE then means: the date is not one of the grade's
  playable dates. Everything else applies as usual.

## fg washout

    fg washout --season DIR --schedule FILE --washed WASHED.csv [--constraints FILE] --out NEW

WASHED.csv: `date,venue,from` (from empty = all day). A game is washed out when it is not POSTPONED, at that
venue on that date and starts at or after `from`. It prints

    washout washed=W moved=M postponed=P

Every washed game is taken out, then they are placed one by one in order of date, start, venue id, court, id:

1. Catch-up dates of the game's grade: its playable dates after the game's date that are no round's date of
   the grade (the spare Saturdays at the end of the season), earliest first.
2. On a date, slots in order of start, then venue in venues.csv order, then court.
3. The first slot where the game breaks no hard rule (docs/CHECK.md, docs/TRAVEL.md and the hard rules of
   `--constraints`) given everything already in the schedule, and that is not itself washed out
   (WASHED.csv may name future dates), gets the game: date/start/venue/court set, status MOVED.
4. No such slot on any catch-up date: status POSTPONED, old slot kept.

## Pins

Rules may now pin a game (the regional channel streams two premier games a month):

    hard pin "P-03-2" at "Kōwhai Arena" court 1 on 2026-05-16 at 15:00

A pin's game must be in the draw (E_UNKNOWN at the string). show: `line=L weight=hard kind=pin fixture=ID
venue=V court=N date=D start=HH:MM`. Check: one row `C<line>` for the game (team empty) when it is not at
exactly that date, start, venue and court (or it is POSTPONED, UNKNOWN, a duplicate or bad slot... it is
simply not there).
