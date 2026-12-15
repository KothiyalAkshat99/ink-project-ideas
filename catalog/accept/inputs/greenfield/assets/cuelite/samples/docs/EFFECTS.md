# Effects

Visiting designers write effects in Lua 5.4 (the copy in third_party/, built into the engine). A cue may carry
effect lines after its level entries:

```
  effect wallwave ../effects/wave.lua @WALL dim speed=0.5 spread=8
```

name, script (relative to the show file's folder), target (a fixture or a group), the channel it drives, and
parameters `key=value` (no spaces).

## What the script sees

When its cue starts, every effect of the cue gets a fresh Lua state of its own; nothing is shared between effects
or between two starts of the same cue. Before the script runs:

- `N` is the number of fixtures in the target, in the target's order;
- `params` is a table of the parameters: a value that reads as a Lua number is a number, anything else a string.

The script's main chunk runs once, at the frame its cue starts. It must define a global function `frame`.

## Every frame

While its cue is the current cue, the engine calls `frame(t, out)` once per frame, starting at the frame the cue
starts:

- `t` is the time since the cue started, in seconds: frame number since the start divided by 44, as a Lua float
  (0, 1/44, 2/44, ...);
- `out` is a table with `out[1..N]` set to the cue's level for the driven channel of each fixture.

After the call, for each i in 1..N: if `out[i]` is a Lua number (not a string that looks like one), the channel's
level for this frame is that number clamped to 0-255 and rounded with floor(x + 0.5) (NaN counts as 0); anything
else leaves the cue's level. These levels take the place of the cue's levels for the crossfade (PLAYBACK.md): during
a fade into a cue with effects, the fade goes towards the effect's moving values. When the next command changes the
cue, the effects of the old cue stop being called; their last values are where the fade starts from.

Effects of one cue apply in the order of their lines; a later effect on the same channel wins.

## Libraries

Available: the basic functions, `string`, `table`, `math`, `utf8`. Not available: `io`, `os`, `debug`, `package`,
`require`, `dofile`, `loadfile`, `load`, `collectgarbage`, `string.dump`, `math.random` and `math.randomseed` (a show
must look the same every night; effects bring their own generators).

`print(...)` writes one line to the render log (and the run log): `frame F effect NAME: TEXT`, the arguments
converted with tostring and joined by tabs. Designers use it to see what their effect is doing.

## When a script fails

A script whose main chunk or `frame` raises an error (or that has no `frame`) is stopped for the rest of its cue:
the log gets `frame F effect NAME stopped: error: MESSAGE`, and from that frame on its channels have the cue's levels.
The rest of the show goes on.
