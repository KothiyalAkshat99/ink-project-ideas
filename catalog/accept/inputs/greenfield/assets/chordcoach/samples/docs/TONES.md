# From numbers to tones

Our notation has numbers for do, re, mi: 3 4 5 6 7 8 9. We do not write 1 and 2, they would sound like other words when one sings them. In a file:

    title First tones
    key F
    time 4/4
    speed 80
    fasi 3:4:5:- | 6:5:3:0

* `key`: which tone is 3. C, D, E, F, G, A, B, and with `b` or `#` behind: `Bb`, `F#`.
* `time`: beats in a bar, and what a beat is. `speed`: beats in a minute. Without these lines: C, 4/4, 80.
* A voice: its name, then the beats, `:` between two, `|` between two bars. A number is sung for one beat. `-`: the tone goes on. `0`: silence.
* Behind a number: `'` an octave higher, `,` an octave lower, also twice. On paper these are dots above and little tails below.
* `x` behind the number, before the `'`: the number is struck through, half a tone higher. The twelve tones are 3 3x 4 4x 5 6 6x 7 7x 8 8x 9. There is no 5x and no 9x.
* Blanks mean nothing. `#` at the beginning of a line: a remark.
* Something else, or a bar with another number of beats: `FILE:LINE: what`, exit code 1, nothing is written.

How high is 3? In `key C` it is middle C, in the other keys the one between middle C and the B above. A above middle C is 440 Hz, twelve equal half tones.

## chordcoach play FILE --out F.wav

WAV, 16 bit, one channel, 22050 samples a second. The sound is yours, friendly please. But the tone that is written has to be the strongest in it, and it must not click where one ends. A tone begins exactly on its beat. Length of the file: exactly all beats, rounded to the nearest sample.

`--click`: a short tick on every beat, 1500 Hz, quieter than the voice.

## chordcoach tones FILE

The same as a list, so that I can read what the machine has understood:

    key F
    time 4/4
    speed 80
    fasi 1 1 1 3 F4 349.23
    fasi 1 2 1 4 G4 392.00
    fasi 1 3 2 5 A4 440.00

Voice, bar, beat in this bar, how many beats, the number as it is written, the name, Hz with two places. Names: the one of the scale of this key for 3 to 9, with `x` the same letter one half tone up (`F#4`, `B4` becomes `B#4`, `Bb4` becomes `B4`, `F#4` becomes `F##4`). Silence has no line. A title comes first, if there is one; key, time and speed are always there.
