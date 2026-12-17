# Time

Two things in one week. Mateusz in Łódź played my song on his MSX, and there it has 50 frames in a second: everything slow and low, the arps like a washing machine. And I put `tempo 140` in by hand as 6 6 7 6 6 7 ..., and after eight minutes the video and the music are three seconds apart.

- **Time is exact.** A row has 60 / (tempo * rows in a beat) seconds, no more and no less, and nothing is ever rounded and then added up. Row number k of the song begins in the frame in which its exact time lies: frame = time * rate, cut. The end of the song too.
- `--rate 50` or `--rate 60` (if nothing is said) for `log` and everything else that makes frames. The log says it in its first line.
- `tempo` may be anything from 30 to 300, with at most two digits behind the point: `tempo 132.5`.
- `beat 3`: rows in a beat, 1 to 16; 4 without the line. `swing 2 1`: of each two rows of a pattern (0 and 1, 2 and 3, ...) the first gets 2 parts of their time and the second 1. Parts from 1 to 9, and neither more than three times the other. Also if a pattern has an odd number of rows: the last one is then a first one.
- `tempo:150` in any cell: from this row on (its own length included), for the whole song that follows. If two cells of a row have one, the right one counts. It does not go back at the end of a pattern.
- Lists, effects, everything that counts steps of 1/60 second goes on doing so **at 50 frames too**: in the frame that is f frames after the one in which the note (or the row, for slides and `cut`) began, the step is f * 60 / rate, cut. So at 50 some steps are never heard, and nothing gets slower.
- Pitch is the same: same clock in both machines.
- WAV: frame f begins at sample f * 44100 / rate, cut.
