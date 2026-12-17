# A year

Two rehearsals a week, two new exercises in each. In October they know them by heart, because I have forty.

`chordcoach year --from 2027-01-12 --weeks 50 --seed 1 --out year/`: for each week `year/01/a.song` to `year/01/d.song`, 01 to 50, four voices, as from `parts`, with a title `2027-01-12 a`: a and b on the first day, c and d two days later, the next week seven days later. All rules of docs/HARMONY.md.

* Four bars, 4/4. The fasi follows docs/SIGHT.md: weeks 1 to 15 level 1, then to 35 level 2, then level 3.
* Key: week after week F, G, D, E, C, and again.
* **No repeats** in the whole year: the fasi as numbers with their lengths is never the same; the row of chords is never the same.
* In any four weeks one after the other, no two begin with the same four tones.
* No rehearsal in the seven days before Faka Me, the first Sunday in May, the children need the hall. Then this week has no folder, but keeps its number.

The laptop is slow and I am not patient any more. `--stats` says on the error output `looked at N chords`: each time four tones are put together and held against the rules for a single chord (1 to 6) is one, also if the same four were tested before. Whether one chord may follow another is not counted. For one year: at most 200,000.

## --after DIR

Another year: what is in DIR does not come again, neither the fasi nor the row of chords.
