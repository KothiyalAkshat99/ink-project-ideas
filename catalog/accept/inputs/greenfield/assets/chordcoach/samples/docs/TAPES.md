# To practise at home

Half of the tenors work on the wharf in three shifts. They have phones.

`chordcoach tape FILE --voice tenoa --out t.wav`: the whole song, as `play` (all voices that are there), but

* this voice is loud, all others together are quieter: each has a quarter of its strength (its numbers in the WAV are a quarter as big).
* before it: their first tone, alone, for two beats, then one beat of silence.
* `--slow 70`: 70 of 100 of the speed, same tones.
* `--bars 3-6`: only these, with the first tone this voice has in them. A tone that has begun before bar 3 begins there.

`chordcoach tapes FOLDER --out DIR`: for each song in the folder four files, `NAME-tenoa.wav` and so on, only voices that are there.

`play` with several voices: all equally loud, and never louder than a WAV can be.
