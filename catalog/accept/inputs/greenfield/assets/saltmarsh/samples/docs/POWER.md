# When the laptop dies

`--autosave N` with `play --save FILE`: the save is written in every turn that is a multiple of N, and at the end. After each one the game
says `saved turn 40`, on its own line, at once.

What I want: if it has said `saved turn 40`, then whatever happens afterwards `play --load FILE` gives me turn 40 or later. Never a
half file, never nothing.

I cannot pull the battery all day, so the program does it itself: with the environment variable `SALTMARSH_KILL_AT=k` it
stops dead (exit 75, no clean-up) just before the k-th thing it does to files for saves: writing, flushing to disk, renaming, deleting each count as
one. If the k-th is a write, half of the bytes are written first. `--stats` says at the end, on stderr, how many there were:

    stats: turns=60 looks_max=10558 file_ops=18

## What is in the folder

`saltmarsh saves DIR`, one line for every `*.save` there, by name:

    april.save papanui turn 390 home 45
    ferry.save broken

A save that is not one (empty, cut, not ours) is `broken`. Loading it says so and stops with exit 2, and the file stays as it is, also when I said
`--save` with the same name: maybe I can still read something in it.
