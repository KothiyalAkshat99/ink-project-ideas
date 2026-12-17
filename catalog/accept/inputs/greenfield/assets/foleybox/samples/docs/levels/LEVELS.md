# Loud and soft

`foley levels DIR [--seed N]` renders every patch of the folder and prints

    patch,ms,peak,rms,loudest
    step_wood,212,14220,2101,2730

sorted by name (bytes). `ms` = samples / 32. `peak` = the largest absolute sample. `rms` = square root of the mean of the squares; `loudest` = the same over the loudest 3200 samples in a row, for a shorter sound as if zeros followed.
Both: divide the sum of squares in whole numbers, then the root, rounded down.

Peak says when it cuts, `loudest` says what one hears.
