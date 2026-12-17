# qubitbench assets: Wei-Ting's circuits, rules and docs/

Everything is own work (CC0), nothing is downloaded. Bell, Grover, teleportation, Cuccaro's adder and the 15-gate Toffoli are textbook circuits, typed anew. People are invented.

- `python3 gen/make_files.py [OUTDIR]` writes all circuits, rules and terms.
- `python3 gen/make_truth.py [OUTDIR]` writes `truth/` and `check_inputs/want/` with the machine in `check_inputs/tools/qcheck.py` (Python, half a minute).
- `gen/refqubit.cpp` is a reference in C++; it made nothing in `truth/`, both agree everywhere.
- `qcheck.py` simulates with states and with rows of signs, reads `.qc` and OpenQASM on its own, and compares circuits with 60 decimals for every input.

| File | What it is | Session |
|---|---|---|
| `samples/docs/CIRCUIT.md`, `samples/bell.qc`, `fourier.qc` | the group's own format | s1 |
| `samples/docs/QASM.md`, `samples/others/` | OpenQASM from others | s2 |
| `samples/docs/MEASURE.md`, `samples/teleport.qc` | measuring, shots, chance | s3 |
| `samples/docs/LARGE.md`, `samples/codes/` | codes with 119 and 300 qubits | s4 |
| `samples/docs/SIMPLIFY.md`, `samples/basic.rules`, `angles.rules`, `long.qc`, `chain.qc` | rules, long circuits | s5 |
| `samples/docs/THREADS.md`, `samples/spins.qc`, `terms.txt` | expectation values | s6 |
| `samples/docs/NODROP.md` | `--drop` goes | s7 |
| `samples/docs/PROVE.md`, `samples/paper.rules`, `samples/prove/` | the same or not | s8 |
| `samples/docs/COMPARE.md`, `samples/lab/` | the lab course | s9 |
| `samples/docs/PARTS.md`, `samples/parts/` | circuits that fall apart | s10 |
| `check_inputs/`, `check_inputs/want/` | other circuits, rules, the tool; expectation values | checks |
