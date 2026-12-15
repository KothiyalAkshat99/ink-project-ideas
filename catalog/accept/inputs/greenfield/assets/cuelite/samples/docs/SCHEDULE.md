# The schedule

Jonas, May 2026 (notes/opening-hours.txt, notes/permit-2026.txt). Nobody presses GO in the building: a show file
can end with a schedule section that says when cues start and when the district's light permit caps the facade.

```
schedule
  at 10:00 tue-sun go 2
  at 11:00 holidays go 2
  at 22:00 daily go 6
  cap @FACADE dim 102 from 22:00 to 06:00
```

## Rules

- `at HH:MM DAYS go N`: start cue N (as GOTO, with its fade) at that local time on those days.
  DAYS is `daily`, `holidays`, or weekdays `mon tue wed thu fri sat sun` as a list (`sat,sun`) or a range
  (`tue-sun`; ranges may wrap: `fri-mon`).
- Weekday rules do not fire on public holidays; `holidays` rules fire only on public holidays; `daily` fires every
  day, holiday or not.
- `cap TARGET CHANNEL LEVEL from HH:MM to HH:MM`: between the two local times (across midnight when the end is
  earlier than the start), the channel's output on the target is at most LEVEL. The cap acts on the final output,
  after fades and effects, from the frame the window starts; it does not fade. Crossfades start from the stack's
  own values, not from the capped output, so a cue that starts under the cap fades as if there were no cap.

## Time

Local time is Berlin's: CET (+01:00), and CEST (+02:00) from 01:00 UTC on the last Sunday of March to 01:00 UTC on
the last Sunday of October.

- A time that does not exist (02:00-02:59 on the March night) fires at 03:00 CEST.
- A time that happens twice (02:00-02:59 on the October night) fires once, the first time (+02:00).

## Public holidays (Berlin)

New Year's Day (1 January), International Women's Day (8 March, a holiday in Berlin only), Good Friday, Easter
Monday, Labour Day (1 May), Ascension Day, Whit Monday, German Unity Day (3 October), Christmas Day and Boxing Day
(25 and 26 December). Good Friday is Easter Sunday - 2 days, Easter Monday + 1, Ascension + 39, Whit Monday + 50
(Gregorian Easter). For checking: Easter Sunday is 5 April 2026 and 28 March 2027. A holiday on a Sunday is still a
holiday (the holiday rules replace the Sunday ones).

## `cuelite schedule`

```
cuelite schedule SHOW --from 2026-03-01 --to 2026-03-31
```

prints every event whose local date is in the range, in time order (same instant: in the order of the rules), one
per line:

```
2026-03-08 11:00 +01:00 go 2
2026-03-08 22:00 +01:00 cap on @FACADE dim 102
2026-03-09 06:00 +01:00 cap off @FACADE dim
```

## Rendering a day

`cuelite render SHOW --frames N --clock sim --at 2026-03-08T21:59:50+01:00 --out FRAMES` renders from that moment
(frame 0 is at that instant; always a whole second) and lets the schedule drive the stack: an event fires at the
first frame whose time is at or after it. Coming up after a power cut, the engine starts the last cue the schedule
started in the 8 days before the start instant at frame 0 with no fade (an event exactly at the start instant counts
as before it), and applies any cap window that is open. With `--at` and no `--script` there is no GO at frame 0.
