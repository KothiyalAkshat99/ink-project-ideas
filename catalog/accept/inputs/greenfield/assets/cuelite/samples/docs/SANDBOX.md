# The sandbox

Jonas, March 2026, after the "Glut" opening (notes/glut-opening.txt). Guest scripts run in the building for weeks
with nobody watching. Whatever a script does, the rest of the show must go on exactly as if that script had never
been there, frame for frame.

## Limits per effect

| What | Limit | Counted how |
|---|---|---|
| Instructions in the main chunk | 500,000 | Lua VM instructions, with a count hook (`lua_sethook`, `LUA_MASKCOUNT`) |
| Instructions in one `frame` call | 50,000 | the same, counted again from 0 for every call |
| Memory | 512 KiB | all bytes the effect's Lua state holds, counted by the state's own allocator (`lua_newstate` with a counting allocator); an allocation that would go over is refused |

The hook may count in steps (every 100 instructions is fine); nothing in the building is near the limits on
purpose, an honest effect uses a few thousand per frame.

## What happens

- Over an instruction limit: the effect is stopped, `frame F effect NAME stopped: instructions`.
- An allocation refused: the effect is stopped, `frame F effect NAME stopped: memory`.
- An error (including calling something the sandbox does not have): `frame F effect NAME stopped: error: MESSAGE`.

A stopped effect stays stopped until its cue starts again. From the frame where it was stopped, its channels have
the cue's levels; the values it may have written in that call are not used.

A script cannot talk its way out: catching the error with `pcall` does not help. Once a call has gone over its
instruction limit or had an allocation refused, the effect is stopped when the call returns, whatever the script did
with the error; a loop around a `pcall` must not keep running.

## What a script must not be able to do

- Reach files, processes, the network or the clock (`io`, `os`, `require`, `load` and friends are not there).
- Change what another effect sees (each effect has its own state: replacing `math.sin` in one script changes
  nothing for the others).
- Stop or slow the frames: the engine keeps producing every frame, on time on the real clock.

## Testing it

`guest/` has the scripts from this spring. Jonas tests the engine by rendering shows/glut.show with
scripts/glut.txt on the simulated clock and reading the log; the frames of the effects that behave must be
the same as if the bad ones were not there.
