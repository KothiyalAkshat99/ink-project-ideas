# Back, and I mean back

`BST` on the real one moved the pointer back one step and did nothing else: the registers stayed as they were, and the tape was printed. I have wished for fifty years that it took everything back.

`kidlat steps [--prog F] [--card F] --script FILE [--tape FILE]` reads one command in each line, prints `> ` and the command, and then what it says. `#` begins a remark.

    key 7.5 A        keys from the keyboard. A key that runs a program (A to E, RS, GSB) only starts it: the machine stands before the first step
                     (while a program runs: prints `a program is running` and does nothing more)
    step 3           does three steps of the running program (fewer if it stops)
    run              until it stops (a million steps at most)
    back 3           takes three moments back
    back run         to the moment before the program was started last; if there is none: to the beginning
    back line 4      to the moment before line 4 of the tape was printed (the first line is 1)
    goto 250         to moment 250, backwards or forwards
    stack            `T 0.00 | Z 0.00 | Y 4.00 | X 3.50 | L 4.00` as the display would show them
    regs             those that are not 0, as PRG, one in a line
    tape 5           the last five lines of the tape as it is now

A moment is one key or one step done. Every moment is as it was: stack, registers, display mode, a number half typed, errors, the calls it remembers, the step where it stands, and the tape, which gets shorter again. From there one can go on, also with other keys; what was the future then is forgotten.

key, step, run, back and goto print where it is:

    #14 step 003 * | 3.50              the moment, the step it stands at and what is there (`-` if it is empty), the display
    #14 step 003 * | 3.50 running      while a program runs

`goto` further than what was done: stops at the last moment (of a running program: goes on up to there, or until it stops).
Going back must not cost more than 40 MB of memory for three million moments, and may not do everything again from the start: with `--stats` the last line says `again N`, the most moments that one command has done again beyond its way; at most 20000.
The tape in `--tape` is written at the end: as it is then.
