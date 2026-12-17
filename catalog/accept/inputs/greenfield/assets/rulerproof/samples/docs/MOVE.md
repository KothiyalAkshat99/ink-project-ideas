# Moving a point

    rulerproof move FILE --moves MOVES --stats

MOVES has one move per line: `A 1 2`, `B 7/2 -1`. Only free points can be moved.

First it prints all answers as `run` does. Then for each move the line `move A 1 2` and after it the answers that are different from before, in their order in the file.

- If something cannot be made any more because two circles have come apart or two points have fallen together, that is no mistake: it and everything that is made from it is lost. `say C: lost`, `ask equal A C B C: lost`, the line as it stands in the file. It comes back when it can be made again.
- Nothing may be worked out again that has nothing to do with the moved point. `--stats` prints at the end on stderr `stats: made=431`: how many points, lines and circles were worked out, from the beginning to the end, those inside tools included, and those that turned out to be lost too. One step that makes one thing is one; a free point counts when the file is read and when it is moved. lesson/pond.ruler has 400 of them, and I move one corner.
