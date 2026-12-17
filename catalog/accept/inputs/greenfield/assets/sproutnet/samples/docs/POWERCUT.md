# Power cuts

CEB takes the power two hours at a time, and my laptop battery is dead.

- `--save-every N`: after every N steps (batches) `train` writes all it needs to go on into `MODEL.part`, next to the
  model it is making, and once more when it is finished.
- `--resume` with the same command line goes on from `MODEL.part`. No such file: it starts at the beginning. The finished
  model is the file I would have had without the cut, the same bytes.
- I cannot pull the plug at an exact step, so the program does it for me: with `SPROUT_CUT_AT=k` in the environment it
  dies at the start of step k (counted from 1 over the whole training), exit code 75, no goodbye, nothing flushed or
  tidied.
