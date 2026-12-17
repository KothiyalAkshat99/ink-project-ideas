# Simplifying

    qubitbench simplify long.qc --rules basic.rules --out short.qc

A file with rules, one per line:

    hh:     h a ; h a ->
    ss:     s a ; s a -> z a
    flip:   h b ; cx a b ; h b -> cz a b

Left and right are gates with letters for qubits, different letters are different qubits. Nothing on the right: they go away.

- The gates of the left side do not have to stand next to each other. It is enough that between the first and the last of them no other gate uses one of the qubits of the rule.
- A gate fits only as it is written: `cz 1 2` is not `cz 2 1`.
- Rules are applied as long as one fits. A rule may have as many gates on the right as on the left, so take care that it ends: never more rounds than 100 times the number of gates.
- Printed: `gates 120 -> 84`, then for every rule of the file how often it was used, `hh 12`, also 0.
- The new file is a circuit as in docs/CIRCUIT.md, `qubits` first. Circuits that measure are not simplified: exit code 2.

With angles: `add: rz v a ; rz w a -> rz v+w a`. `v` and `w` stand for any angle; on the right there can be `v+w`, `v-w`, `-v`, `v+1/2`. `rz 0 a` on the left is only the angle 0, and also 2, 4, -2: whole turns do not count.

# `--drop`

`--drop 1/1000`: rotations (`rx ry rz p`) whose angle is smaller than that, without sign, are left out at the end. One more line: `dropped 7`.
