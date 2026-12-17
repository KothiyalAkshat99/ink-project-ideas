# Measuring

    bits 2
    measure 0 -> 1     qubit 0 into bit 1
    reset 2            makes it 0, whatever it was
    if 1=1 x 2         the gate only if bit 1 is 1; two conditions: if 1=1 0=0 z 2

`bits N` stands anywhere before the first of them; all bits begin at 0. In OpenQASM: `creg`, in order as for qubits, `measure q -> c;` also for registers, `reset`, and `if(c==3) x q[0];`, where c[0] is the lowest bit of the number.

    qubitbench run teleport.qc --shots 1000 --seed 7

carries it out 1000 times and prints how often each row of bits came out, bit 0 on the left, sorted, only those that came out:

    00  251
    01  249

A circuit that measures needs `--shots`, otherwise exit code 2. Without `measure` in it, `--shots` prints `needs bits`, exit code 2.

# Chance

My professor wants to get the same numbers as I. So:

- Shot k (from 0) has its own 64-bit number, which begins as seed * 1000003 + k.
- For each `measure` and each `reset` that is carried out, also if the result is certain, take the next number of the shot: add 0x9E3779B97F4A7C15 to it; z = it; z = (z xor z>>30) * 0xBF58476D1CE4E5B9; z = (z xor z>>27) * 0x94D049BB133111EB; z = z xor z>>31; u = (z>>11) / 2^53. Everything modulo 2^64.
- The result is 1 if u is smaller than the probability of 1.
