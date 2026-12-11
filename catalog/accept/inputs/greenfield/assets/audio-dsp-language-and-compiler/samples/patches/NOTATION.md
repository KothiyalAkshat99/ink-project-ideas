# My patch notation (Ines, notebook copy)

This is how I have been writing patches on paper for years. One statement per line, `#` starts a comment.

    param NAME = VALUE            a control I can change while it plays (events: `set NAME VALUE`)
    NAME = EXPR                   a signal, computed once per sample, in the order written
    out = EXPR                    mono output; `out[0] = ...`, `out[1] = ...` for stereo
    in, in[0], in[1]              input channels (mono `in` = channel 0)
    NAME@k                        the value of NAME k samples ago (k a whole number >= 1, 0 before the start);
                                  this is how I write feedback: `y = in + 0.5 * y@4800`
    sr                            the sample rate

Built-ins: `phasor(f)` ramp 0..1 (starts at 0, steps f/sr per sample, wraps), `sin(x)` with x in CYCLES
(sin(0.25) = 1), `z1(x)` = x@1, `delay(x, n)`, `log(x)`, `exp(x)`, `abs`, `min`, `max`, `clip(x, lo, hi)`, `+ - * /`.

Modules (each use is its own copy with its own memory):

    module onepole(x, a) {
      y = (1 - a) * x + a * y@1
      return y
    }

Notes (polyphony): `voices N` at the top; inside, `note.freq`, `note.gate` (1 while held, 0 after note_off),
`note.vel`. Spectral blocks: `out = spectral(in, size=1024, hop=256, window=hann) { bins = bins }` gives me the
bins of each frame to change; with nothing changed it must give my signal back.
Libraries: `uses filters/onepole@1.1` pulls a module from my patch library folder.

Event lists (one per line, sample positions from the start of the render):

    37   note_on 1 440 1.0        id, frequency in Hz, velocity
    100  set gain 0.5
    900  note_off 1
Two events at the same sample happen in the order they are written.
