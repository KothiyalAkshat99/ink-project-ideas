# More than one file

    bytesmith asm src/room.s -c -o room.o        one source, not placed yet
    bytesmith link main.o room.o -o game.m8      in this order, one behind the other

What is inside a .o is your business; it must not need the source any more.

- Names belong to their file. `.export draw, score` lets others have them, `.import draw` takes one from another file. `=` names can be exported too.
- Imported names are addresses for us, also if somebody exported a 5 with `=`: long form.
- `.proc draw` ... `.endproc`: `draw` is a label at that place, and the names inside belong to it alone; inside one can see those of the file as well. Two procs can both have a `loop`. No .proc inside another.
- `.org` only in the first file.
- `asm -c` finds everything that is wrong in one file. The link finds: a name that nobody exports (reported where it is used, FILE:LINE:), a name exported twice (with both files). A branch cannot go to another file.
- `bytesmith asm` without -c is the same as both with one file.
