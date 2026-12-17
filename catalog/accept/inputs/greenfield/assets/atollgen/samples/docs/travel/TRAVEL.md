# How long does it take

Every session, three times. "How long to there?" And I say "two days" and look at the ceiling.

`atoll route SEED --box X,Y,W,H --from X,Y --to X,Y` (or `--campaign DIR`): the quickest way inside the box.

    minutes 1385
    128 128
    129 127
    ...

The first line, then every cell of the way, from the first to the last. One goes from a cell to one of the eight around it:

| step | minutes |
|---|---|
| land to land | 15, and 1 more for every full 10 m upwards |
| from a cell without a river into one with a river | 15 more |
| sea to sea | 5 |
| from land to sea or from sea to land | 30 |
| slanting | all of that times 1.4, then only the whole minutes |

A reef cannot be crossed. No way: exit code 2. Several ways equally quick: any of them.

`--on foot`: only over land.
