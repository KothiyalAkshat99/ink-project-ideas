# Undo!!

I pressed `:drop B` at two in the morning.

- Keys `undo` and `redo`. One key or one command that changed the song is one step. Moving, octaves, `:save`, `:screen` and what could not be done are none. Nor is something that leaves the song exactly as it was (`:volume 8` where there is an 8).
- For everything in the song, in one row: notes, rows, patterns, instruments, order, tempo, title. Back to the moment when the file was opened, how many steps it ever were.
- `undo` also puts the cursor where it was before that step (place in `order`, row, voice), so that I see what happens; `redo` where it was after it. Not the octave.
- After an undo something new: what could be redone is gone.
- `:save` does not end anything, one can go back behind it. The `*` in line 1 says whether the song is another one than the saved one. If I go back to exactly what was saved, it is gone.
- If there is nothing to undo: nothing happens.
- My large song with 5000 steps: not more than 150 MB for everything.
