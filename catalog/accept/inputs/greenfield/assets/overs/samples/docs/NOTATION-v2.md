# Book version 2 (Tariq, March 2026)

Why: two January matches were stopped by smog and one by bad light, Ramadan night fixtures have an iftar
interval, and the league's 2026 playing conditions (league/playing-conditions-2026.txt) now tell
"retired hurt" and "retired out" apart. Version 1 books must still load, unchanged in meaning.

Changes from version 1 (docs/NOTATION.md):

1. First line `overs-book 2`.
2. `stop REASON HH:MM` when play stops (after the last ball typed). REASON is one word:
   `rain`, `bad-light`, `smog`, `iftar`, `ground`, `other`. Times are Pakistan time, as on the umpires' sheet.
3. `restart HH:MM overs N` when play resumes; N is the overs this innings now has (the same N if nothing was lost).
   A reduction in the first innings applies to both sides. A reduction in the second innings sets a revised
   target by clause 12.4 of the playing conditions.
4. `retired hurt NAME` (not out; may come back with `resume NAME` when a wicket falls) and
   `retired out NAME` (out: counts as a wicket for the side and an out in averages, not the bowler's).
   A version 1 `retired NAME` means `retired hurt NAME`: that is how the league always treated it.
5. Anything else is as version 1. A book that says `overs-book 3` (or higher) comes from a newer program and
   must be refused, not guessed at.

The scorecard files stay as they are. The result line (`result.txt`) says when a target was revised, e.g.
`Mozang Gymkhana won by 22 runs (revised target 197 from 24 overs)`, and the card shows each stop and
restart under its innings.
