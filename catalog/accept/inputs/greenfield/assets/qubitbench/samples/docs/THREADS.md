# Expectation values

    qubitbench expect big.qc terms.txt --threads 8

terms.txt has one term per line, `Z0 Z5` or `X2 Y3 Z4`. For each of them one line, the term as it stands there, two spaces, the expectation value with 17 significant digits (`%.17g`), so that I can compare every bit of it.

- With 1, 2, 3 or 8 threads the same bytes. Also `run` takes `--threads`, with and without `--shots`.
- The group's computer has 8 cores, mine 4. Up to 22 qubits here, not more than 300 MB.
