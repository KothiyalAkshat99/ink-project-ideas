# Counting the work (`--stats`)

Jonas, April 2026 (notes/pi-load.txt). With `--stats`, `cuelite render` prints one line on stderr when it is done:

```
stats frames=4400 lua_instructions=9312400 lua_allocs=6831
```

- `frames`: the frames rendered.
- `lua_instructions`: Lua VM instructions run by all effects (main chunks and `frame` calls) over the whole render,
  from the same count hook as the sandbox (counting in steps of 100 is fine: report 100 per hook call).
- `lua_allocs`: calls to the effects' allocators that hand out a new block or grow one (frees and shrinks do not
  count), over the whole render, including creating the states.

The numbers are about the work the engine makes the Lua side do, so they are the same on the box in the cellar and
on a laptop. Time is not a measure here: the simulated clock runs as fast as it can.
