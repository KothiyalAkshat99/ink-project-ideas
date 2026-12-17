# Parts

Two blocks of 20 qubits that have nothing to do with each other are not 40 qubits. They are two times 20.

- `run` with `--shots`, for circuits whose qubits fall into parts: two qubits belong together if a gate uses both of them. A condition `if` does not bring qubits together: the bit is known by then. Each part is carried out in the way that fits: rows as in docs/LARGE.md if it has only such gates, otherwise its state. The limits, 24 and 1000 qubits, are for a part and not for the whole.
- The result is the same as if all were one, number for number: the numbers of a shot are taken in the order of the file.
- `qubitbench parts FILE` prints one line for each, by its smallest qubit: `3 qubits, state: 0 1 5` or `200 qubits, rows: 2 3 4 ...` with all of them.
- The memory is what the largest part needs, or all together, but not the product.
