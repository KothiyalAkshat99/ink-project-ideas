# Plotting through the night

A big sheet takes five hours. In five hours the current goes away once, and a pen runs dry. So the plotter gets a job it can go on with:

    fern plot FILE --job JOBFOLDER --port PORT

PORT is the serial line. For trying things out it is a file: everything that arrived at the plotter is in it, in the order in which it arrived, and nothing else. The program may read it
(the cable can do that too, the plotter answers what it has). It is only ever added to.

How the plotter takes it:

- It carries out a line when the newline has arrived. A line whose newline never came is not carried out, it waits. What is sent next is glued to it.
- The byte 24 (CAN) throws away the line that is waiting, lifts the pen, forgets which pen it had and where it was. After that it wants `IN;` first and then a pen.
- It draws `PD` from where it stands. So after a break somebody has to bring the pen back to the place.

What I want of a job:

- The same command again goes on with the job in JOBFOLDER. If it is finished it says so and sends nothing.
- However often the current goes away, in the end every line of the drawing is on the paper **once**. Nothing missing, nothing drawn twice, no line that was never in the sketch. If it
  went dark in the middle of a long stroke, the pen goes on in the middle of that stroke.
- The order is the planned one (docs/plan).

## Pulling the plug

I cannot pull the plug five hundred times. `FERN_STOP_AT=k` in the environment: the k-th time the program writes something, to the port or into the job folder, only the first half of those
bytes is written, and the program is gone at once with exit code 75. A write is one line for the port, one file for the folder. `--stats` ends with `stats: writes=N` on the error output.

## The pen ran dry

I look at the paper and see that the last strokes are pale. `--back 5` goes back five strokes before it goes on: these five are drawn again, with the new pen, and then the rest. If the
job was finished it draws the last five again.
