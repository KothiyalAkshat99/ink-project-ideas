# Circuits

    # bell.qc
    qubits 2
    h 0
    cx 0 1

One gate per line, carried out from top to bottom, all qubits begin in 0. `#` begins a comment. `qubits N` is the first line that says something.

| gate | |
|---|---|
| `h q` `x q` `y q` `z q` `s q` `sdg q` `t q` `tdg q` | as in every book; `s` = diag(1, i), `t` = diag(1, e^(i pi/4)), `dg` is the inverse |
| `rx A q` `ry A q` `rz A q` | exp(-i A pi X/2) and so on. The angle is a fraction of pi: `1/4`, `-3`, `5/1024` |
| `p A q` | diag(1, e^(i A pi)) |
| `cx c t` `cz a b` `swap a b` `ccx c c t` | |

Qubit 0 is the leftmost in everything that is written.

    qubitbench run bell.qc

prints the state, one line for each place whose probability is not `0.000000`, in the order 00, 01, 10, 11: the place, real part, imaginary part, probability, six digits after the point, two spaces between them.

    00  0.707107  0.000000  0.500000
    11  0.707107  0.000000  0.500000

No `-0.000000`. Up to 24 qubits. If a line cannot be read: exit code 2 and `bell.qc:3: ` with what is wrong, also for a qubit that does not exist or is named twice in one gate.
