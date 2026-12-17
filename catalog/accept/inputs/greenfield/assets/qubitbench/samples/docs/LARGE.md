# Hundreds of qubits

If a circuit has only h, x, y, z, s, sdg, cx, cz, swap, measure, reset and `if` with these, one does not need the state: it is enough to know which products of X and Z leave it as it is (Gottesman and Knill, Aaronson and Gottesman). 2n rows of 2n+1 bits instead of 2^n numbers.

- Such a circuit may have up to 1000 qubits. The numbers of docs/MEASURE.md are used in the same way: a measurement whose result is open has probability 1/2.
- Not more than 100 MB of memory, whatever is in codes/.
- What stands before the first measurement or reset is the same in every shot. `--stats` prints at the end on stderr `stats: gates=10234`: every gate, measurement and reset that was carried out, over all shots. For codes/wide.qc with 400 shots 100,000 is more than enough, and not two million.
- Any other circuit with more than 24 qubits: exit code 2 and `needs 30 qubits at once: line 14 is no Clifford gate`, for the first such line.
