# No more stars

`level` is gone, with everything that knows about stars.

Files with lines like `  * 3` under a name are still read by all commands, as if the line were not there. Anywhere else a line with a star is a mistake, as it always was.

`signscore clean FILE --out NEW` copies a file without its star lines, everything else to the last blank as it was, and prints `stars gone: 12`.
