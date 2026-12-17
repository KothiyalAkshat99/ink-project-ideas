# The same, or not

Two circuits are the same if they do the same to every state, up to one phase for the whole.

    qubitbench prove short.qc long.qc

prints `the same` (exit code 0) or where they differ (exit code 1), one of

    for input 010 the result is another one
    the phase between inputs 000 and 011 is another one

The first: the smallest input, read as a binary number, for which the results differ by more than a phase. The second, if there is no such input: the smallest one whose phase compared with that of input 00..0 is another.
"The same" has to be certain, not to nine digits: `rz 1/1048576 0` is not nothing. Angles are fractions of pi. Up to 10 qubits.

# Rules

    qubitbench check basic.rules

prints for each rule `hh: proved`, or `flip: refused, for input 10 the result is another one`, with the letters of the rule as qubits, in the alphabet's order, the first on the left. With angles v and w: for all angles. Exit code 1 if one is refused.

`simplify` does this first. If a rule is refused it prints these lines for the refused ones on stderr, writes no file, exit code 2.

# Large ones

`prove` also for circuits of docs/LARGE.md, up to 1000 qubits. Then, if they differ: `for qubit 17 X becomes something else`, or Z: the first qubit for which X or Z on it at the beginning is another product at the end, X before Z.
