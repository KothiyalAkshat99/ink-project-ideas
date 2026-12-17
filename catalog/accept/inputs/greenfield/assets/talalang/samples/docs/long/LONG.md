# Long pieces

Shreya's choreography is one hour. Nobody renders an hour to hear ten seconds, so:

- `tala render FILE --from 58:40 --to 59:00 --out w.wav` gives just that stretch. Times are `mm:ss`, `h:mm:ss`, with or without
  `.mmm`. The stretch has exactly `(to - from) * 48000` samples.
- It is the same sound as if I had rendered the hour and cut the stretch out with scissors: a tanpura string struck before
  58:40 is still ringing when the file begins.
- `tala strokes FILE --from-cycle 700 --cycles 1` starts the list at cycle 700. `sample` still counts from sam of cycle 1.
- A stroke is where the arithmetic says, in the last cycle as in the first. 3 in the time of 16 against 7 in the time of 16 never
  settles on whole samples; every stroke is rounded on its own and no rounding is carried to the next.

## Layas that change

    tempo 72
    tempo 84 from cycle 41
    tempo 137.5 from cycle 201

A tempo holds from sam of its cycle until the next one begins. Tempo lines can stand in any order.

## Where are we?

`tala where FILE 47:12` answers with the matra in which that moment falls:

    cycle 268 matra 6
