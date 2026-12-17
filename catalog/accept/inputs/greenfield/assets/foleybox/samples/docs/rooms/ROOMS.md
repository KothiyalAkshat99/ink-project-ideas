# Rooms belong to the game now

The level designers draw rooms, and the engine puts the room on every sound: stairwell, kitchen, under the bridge. Our echo comes on top, and the stairwell sounds like two stairwells. So `echo` in patches goes.

- An `echo` line is read and not played: the file is what it would be without that line, also its length.
- It is no error, old patches stay as they are on disk. One line on stderr for each: `FILE:LINE: echo is not made any more`. A wrong number after `echo` is still an error.
- A patch with an echo line may go into a bank now; the bank does not know about it.
- `render`, `play`, `bank`: all the same.
