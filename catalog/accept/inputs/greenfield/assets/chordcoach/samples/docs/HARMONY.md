# Four voices

`chordcoach parts FILE --seed 3 --out F.song`: FILE has a fasi, I get the other three, one chord for each tone of the fasi, all voices together. It writes my notation, with a line `chords` after the voices, an empty line between: `chords 1 4 5b 1`.

The chords: 1 is 3 5 7, 2 is 4 6 8, 4 is 6 8 3, 5 is 7 9 4, 57 is 7 9 4 6, 6 is 8 3 5. With `b`: the second tone (the third) is in the laulalo; only 1b, 2b, 4b, 5b. Without `b` the first tone (the root) is in the laulalo.

A choir hears a mistake before it knows its name. These are mine, from forty years:

1. **range** C4 to G5 fasi, G3 to D5 kānokano, C3 to G4 tēnoa, E2 to D4 laulalo.
2. **crossing** Nobody below the voice below. The same tone is allowed.
3. **far** Not more than an octave between fasi and kānokano and between kānokano and tēnoa.
4. **missing** All tones of the chord are there, somewhere. Only in 57 and in the last chord the 7 of 1 and the 4 of 57 may be missing.
5. **other** No tone that is not in the chord, and the right one in the laulalo.
6. **double** 9 never twice, 6 in 57 never twice. The third twice only in 2 and 6 (not in 2b).
7. **parallel** Two voices that both move, a fifth or an octave (or the same tone, or with octaves between) apart before and again the same afterwards. Also if they move against each other.
8. **hidden** fasi and laulalo move in the same direction into a fifth or octave (with octaves between), and the fasi moves more than two half tones.
9. **leading** 9 in 5, 5b or 57, next chord 1, 1b or 6: that voice goes to the 3 just above.
10. **seventh** 6 in 57: that voice goes to the 5 just below.
11. **leap** Nobody leaps 6, 10, 11 or more than 12 half tones. Kānokano and tēnoa not more than 7.
12. **overlap** Nobody goes above the tone the next higher voice has just left, nobody below the tone the next lower one has just left.
13. **order** After 1, 1b: all. After 2, 2b: 5, 5b, 57. After 4, 4b: 1, 1b, 2, 2b, 5, 5b, 57. After 5, 5b: 1, 1b, 6, 57, 5, 5b. After 57: 1, 6. After 6: 2, 2b, 4, 4b, 5, 5b. The same chord again: always.
14. **end** First chord 1. Last two 5 1 or 57 1.

If there is a way, it finds one. If not: `no way`, exit code 1. A fasi with silence, with `x`, or with tones outside its range: `no way`.

## chordcoach check FILE

For songs of other people, with a `chords` line: every mistake, one line, `3: parallel kanokano laulalo`. The number of the chord (the second of the two, if it takes two), the name above, the voices from top to bottom. In the order of chords, then 1 to 14, then voices, from the top. No voices for `missing` and `double`, but the number: `3: double 9`, 3 before 4. One voice for `range`, `other`, `leading`, `seventh`, `leap`. None for `order` and `end`. Nothing wrong: `nothing to say`.
