# All of it

The hymn books have four voices and more than one tone in a beat. People have typed them for me, everybody in their own way. From their files I need the same song that is on paper.

## Voices

`fasi` (the tune), `kanokano`, `tenoa`, `laulalo`. Each with the same number of bars. In my choir 3 is for fasi and kānokano the one from docs/TONES.md, for tēnoa an octave lower, for laulalo two octaves lower. Any of them can be missing. Names also with the macron and with a capital: `Kānokano`. A voice can have several lines, they follow each other.

## Beats

* More numbers in a beat share it equally: `34` two halves, `345` three thirds, `3456` four quarters.
* `-` counts like a number: `3-4` is two thirds and one third, `3--4` three quarters and one. At the beginning of a beat or a bar it goes on from before. After silence it is silence. The very first thing cannot be `-`.
* `0` is silence and counts too: `30`. An empty beat `: :` is silence.
* `:` and `/` between beats are the same. On paper the `/` is in the middle of the bar.
* `'` and `,` and `x` in any order behind the number.
* `||` ends a verse, as `|` otherwise. A bar line at the beginning or at the end of a line means nothing, `||` at the end of a line does.
* The first bar can be too short, if the last bar then is short by so much that both make one. In `tones` the beats of a short first bar count from the end: in 4/4 a single beat is beat 4.
* `time`: 2/4, 3/4, 4/4, 2/2, 3/2 have as many beats as the first number. In 6/8, 9/8, 12/8 a beat is three eighths: 2, 3, 4 beats.
* `lea` and then words: kept as they are, every line.

## chordcoach write FILE --out F.song

My way to write it. The same for everybody, and nothing is lost:

    # remarks, all of them, first
    title ...
    key F
    time 4/4
    speed 80

    fasi     |3:4/5:-|6-5:3/0:0||
    tenoa    |7:7/3:-|4:3/3:0||

    fasi     |...

    lea ...

* Name, filled to nine places, then four bars in a line (a short first bar is one of them), a bar line at both ends, no blanks. The voices of the same bars below each other, then an empty line. No empty line at the end of the file.
* As few numbers in a beat as it can be done with. In 4/4 and 12/8 `/` in the middle, otherwise `:`. `x` before `'` and `,`.
* A tone that goes on is `-` and a tone that is sung again is the number. These are two things.
* `play` plays all voices together, all of them can be heard, and never louder than a WAV can be.
* What `write` has written, `write` leaves as it is, to the byte. `tones` says the same before and after.

## tones, and back

`tones` gives beats and lengths as they are: `2`, `1/2`, `2+1/3`. After the voices: `double after 4` for each `||`, `lea` lines, and `bars 8`. `chordcoach notes F.tones --out F.song` makes the song again from this list, and it is what `write` would have written. Remarks are not in the list. `tones` starts with `title`, `key`, `time`, `speed`; a short first bar: `first 1` after them, the beats it has.
