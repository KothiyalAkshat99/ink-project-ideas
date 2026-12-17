# The power goes

In August the lights go out here. The old board forgot the line she was building. It took her four minutes. She did not say anything for the rest of the evening.

`run FILE HITS --keep FOLDER` keeps what she has: after every pick, before it is printed, the line (and what `{undo}` needs) is safe in FOLDER. `--keep` with a folder that has something goes on from there: the line is what it was, the light begins at row 1 of the first board at time 0.

`speakboard line FOLDER` prints the line that is kept, with blanks at its end left out. An empty folder, or none: an empty line. Never an error.

Nothing that was printed may be lost, and what is there must be a line that she really had: the one after the last printed pick, or after the one that was just being done. Never half a line, never an old one, never "file damaged". And what she *said* (`--log`) is in the log exactly once, after everything: the sentence that was being said when
it went dark is there after the next start, if its pick is kept.

**Pulling the plug.** If the environment variable `SPEAKBOARD_PLUG` is a number k, the program stops dead at its k-th write to a file, after half of the bytes of that write (rounded down), with exit code 9: no cleaning up, no more writes. Renaming and deleting a file count as writes too; they just do not happen. Writes to the terminal do not count. Without the variable nothing is different.
