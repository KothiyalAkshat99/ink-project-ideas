# Keys from a file

Six keys, one bit each in the byte at 0xEF00: up 1, down 2, left 4, right 8, a 16, b 32.

`pebble run GAME.s --keys FILE ...` takes them from a tape:

    # frame  keys that are held from then on
    0
    12 right
    40 right a
    41 right
    90 -

Frame numbers go up (the first frame is 0). `-` or nothing: no key. The byte at 0xEF00 is written when a frame begins, also for frame 0, before its first instruction; a program may overwrite it, until the next frame.
Without `--keys` it is 0 at each beginning. A key that does not exist, or frames that do not go up: exit 2, FILE:LINE: ...
