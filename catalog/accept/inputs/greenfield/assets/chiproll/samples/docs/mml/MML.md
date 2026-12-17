# Uncle's listings

My uncle typed music into his MSX in 1986 and has kept the printouts in a biscuit tin. He has typed four of them in again. Music is in the BASIC command PLAY, three texts, one for each voice:

    10 ' SUMMER 1986
    20 A$="T120V12O4L8CDEFG4R4"
    30 B$="V10O3L2CG"
    40 PLAY A$,B$
    50 PLAY A$,B$,"O5L16CECE"

`./chiproll import summer.bas -o summer.roll` makes a song that sounds the same: each note in the frame in which its exact time lies, at 50 and at 60.

- Lines: a number, then one command. `'` or `REM`: a remark. `NAME$="..."`: a text (a name is a letter and perhaps a digit). `PLAY` with one to three texts or names, also with `+` between them. Everything else (`CLS`, `GOTO`, ...) is skipped, and on stderr `FILE:LINE: skipped`. Large and small letters are the same, blanks in texts mean nothing.
- In a text: `C D E F G A B`, with `#` or `+` behind for higher, `-` for lower. Then perhaps a length: `C4` a quarter, `C8` an eighth, 1 to 64; without one that of `L`. A point makes it half as long again (`C4.`), two points three quarters. `R` is a rest, also with length and points.
- `L8`: the length for all that follow. `O4`: octave (1 to 8; O4A is 440 Hz, our A-4), `>` one up, `<` one down. `T120`: quarters in a minute, 32 to 255. `V12`: volume, 0 to 15. `S` and `M` with a number: skipped, with a note.
- At the start each voice has T120 O4 L4 V8. O, L, V stay for a voice from one PLAY to the next. `T` only counts in the first text, at its beginning, and then for all three and from there on; elsewhere it is a mistake.
- Notes of the same pitch one after the other are one long tone, the MSX did it like that. A rest is silence.
- The next PLAY begins when the longest of the three is through; the others are silent until then.
- The title is the first remark, or the name of the file. Our song may have `beat` up to 16 only, and patterns up to 64 rows; how you cut it is your business. If a listing needs finer rows than that, say so and stop.
- A mistake: exit 2, FILE:LINE:, all of them. The line is that of the PLAY in which it would sound, also if the wrong text stands further up.
