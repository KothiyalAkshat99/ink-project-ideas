# Looking inside

`pebble debug GAME [--keys FILE] --script FILE` reads commands from a file, one in a line, and prints what they say. (Without `--script` it asks in the terminal; same commands.)
Before each output stands the command itself after `> `. `;` in front of a line is a comment, it is not printed.

    > step 3            three instructions. Prints where it is then
    > frame 2           until two more frames have ended (if a `fill` ends several at once: where it stands after them)
    > break loop        stops there from now on. Address or label
    > clear loop        no more
    > run               goes on until a breakpoint, halt or a fault, at most 100000 frames
    > regs              one line: r0=0x0000 r1=... r6=... sp=0xe000
    > mem 0x0200 20     rows of 16 bytes: `0200: 00 01 ff ...`, the last one may be shorter
    > where             where it is

"Where it is" is one line, for `step`, `frame`, `run` and `where`:

    #1042 frame 3 cycle 118 0x010c again+4: stb r1, [r0]

`#` the number of instructions done so far (`halt` counts, a fault does not), the frame, the cycles used in it, the address, the nearest label at or before it (+ bytes, if not 0; nothing if there is none), and the instruction. Instructions print in small letters, numbers as 0x and four digits, `[b]` without `+0x0000`, jump targets as numbers. An unknown number: `nop`.
If it stands at a breakpoint, ` (break)` comes after it; after halt ` (halt)`, after a fault ` (fault: division by zero)`. Then `step`, `frame` and `run` do nothing but print it again.
`run` from a breakpoint first leaves it. `step` goes over breakpoints, `frame` stops at them. `break` and `clear` print nothing.
A command that cannot be understood prints `?` and the rest goes on.
