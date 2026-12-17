# qubitbench rule ids used by the check specs

A spec carrying a rule id is skipped until the planner releases that rule (the person has asked for it).

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_angles | s5 | Turn 3: rules with angles v and w, last part of docs/SIMPLIFY.md. | s5.angles, s5.chain |
| R_drop | s5 | Turn 5: `--drop`, the paragraph at the end of docs/SIMPLIFY.md. | s5.drop |
| R_large | s8 | Turn 3: `prove` for hundreds of qubits, last part of docs/PROVE.md. | s8.large, s8.largeother |
| R_suspects | s9 | Turn 3: `--suspects`, second part of docs/COMPARE.md. | s9.sign, s9.turned, s9.inverse, s9.extra_gate, s9.twice |
