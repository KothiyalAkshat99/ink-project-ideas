# The newsletter

Between 1977 and 1983 the owners had a newsletter, typed on a typewriter, "Ang Kidlat". I have nineteen programs out of it that others have typed off again. Some of them never ran, and I want to know why before I show them to anybody.

`kidlat check FILE.prog ...` runs nothing. It prints one line for each thing that is wrong, `FILE:LINE: what`, in the order of the files given and the lines, and for each file without any `FILE: good, N steps`. Exit 1 if anything is wrong.

The second word is what I count, please exactly these:

    number    the step number is not the one that should come (after that go on counting from the number that is there)
    key       a key that does not exist
    operand   the number behind a key is missing, not allowed, or should not be there
    label     GTO or GSB to a label that is nowhere in the program
    unused    a label 0 to 9 nobody goes to (A to E are for the fingers)
    dead      a step that can never be reached, only the first of a row. What can be reached: from 000 and from every label, and then step by step; a question (X=0? and its sisters, DSZ) goes on with both the next step and the one after it; after GTO and RTN nothing follows; after GSB and RS the next step does
    long      the step with which the program has more than 100, once

(One line can have more than one thing, then in the order of this list.) `FILE:LINE: label 7 is nowhere`: what comes after the second word is free.
A step that is wrong (`key`, `operand`) does nothing when you look for `dead`.
