# Effects

(The sound of a chip is what you do to a note after it has begun!)

More words in a cell, behind note, volume and instrument, in any order. All counting is in steps of 1/60 second.

- `up:3` `down:3`: the period gets smaller (or larger) by 3 in each step, from this row on (in its first frame it is still 0). It goes on until a new note, `===`, or another one; `up:0` stops it where it is. (The old one still makes its step into that frame, and the new one begins from there.)
- `to:8` with a note: no new note begins, the voice glides from where it is to that note, 8 in each step, and stays there. Instrument, vibrato and arp go on as if nothing had happened (so `@lead` beside it is a mistake). If the voice is silent it is a normal note. (The way to go is the difference between the periods of the two notes without arp, plus what was slid before.)
- `vib:46`: vibrato, depth 4, speed 6 (two hex digits, speed not 0). With s = steps since the note began, q = s mod 24 (four times the speed): first up 0 to 6, then down to -6, then back to 0, so t = q for q <= 6, 12 - q for q <= 18, q - 24 above. The period gets 4 * t / 6 added, cut towards 0. `vib:0` ends it.
- `arp:047`: semitones 0, 4, 7, one in each step since the note began, round and round, instead of the arp of the instrument. Hex digits, one to four of them. `arp:` with nothing behind it goes back to the instrument's.
- `cut:5`: silent 5 steps after this row began (1 to 99), like `===`, but only for the volume: everything else goes on counting, and only a new note ends the silence. For `to:` such a voice is not silent.

A new note ends all of them, unless they stand beside it. They can also stand in a cell without a note. The period is: the table for note + arp, then the slides, then the vibrato, at the end never below 1 and never above 4095.
A word nobody knows, a number that is not allowed, the same kind twice in a cell, two of `up` `down` `to` in one: a mistake in that row.
