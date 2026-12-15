# Playback

## Frames and the clock

The engine works in frames of 44 per second (DMX's ceiling for a full universe). Frame f is at f/44 seconds. In the
building the clock is the real one; for everything else there is a simulated clock: `--clock sim` renders frame
after frame as fast as the machine can, with no waiting, and gives exactly the same frames as the real clock would.

## The stack

The cue stack starts with no cue: all channels 0. Commands:

- `GO`: the next cue by number (from no cue: the first). At the last cue, GO does nothing (logged).
- `BACK`: the previous cue. At the first cue or with no cue, nothing (logged).
- `GOTO N`: cue N. A cue that does not exist: nothing (logged).

Every command that changes the cue starts a crossfade at that frame, with the fade time of the cue it goes to.

## Crossfades

Say the command comes at frame g. For each patched channel, `a` is the channel's output at frame g-1 (0 at frame 0),
`b` is the new cue's level, and F is the fade time in tenths of a second. The output at frame f >= g, with
e = f - g frames into the fade, is

```
b                                     if F = 0 or e*10 >= F*44
a + round((b - a) * e * 10 / (F*44))  otherwise, rounded half away from zero, in exact integer arithmetic
```

So a fade from 0 to 255 over 2.5 s passes 128 at the right frame on every machine. A command during a fade starts a
new fade from wherever the outputs are at that moment. A command at frame g is applied before frame g is output.

## render

```
cuelite render SHOW --frames N --clock sim --out FRAMES [--script FILE] [--log FILE] [--artnet FILE]
```

- Without `--script` there is one `GO` at frame 0.
- A script (scripts/) has lines `@FRAME COMMAND` (`@0 GO`, `@640 GOTO 4.5`); comments with `#`; several lines may
  have the same frame and run in file order.
- FRAMES gets N frames; each frame is the 512 slots of every universe in the order of the `universe` lines.
- The log gets one line per event, in order:
  `frame F cue N "label"` when a cue starts,
  `frame F ignored: GO at the last cue`, `frame F ignored: BACK at the first cue`, `frame F ignored: no cue N`.
  Within one frame the command lines come first, then the effects' lines (EFFECTS.md) in the order of the
  effect lines.
- `--artnet FILE` writes the ArtDmx packets that the frames would be sent as, back to back (ARTNET.md).
- Exit status 0; a show or script it cannot read: a message on stderr and exit 2.

## run

`cuelite run SHOW --artnet-to ADDRESS` plays the show on the real clock and sends ArtDmx to UDP port 6454 of the
address (the building's broadcast address); it reads the same commands as scripts, one per line, from stdin
(without the `@FRAME`). This is what the box in the cellar runs; nothing in testing needs the network.
