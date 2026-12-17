# `--forgive` goes

- The option does not exist any more: exit code 2, and the line says `--forgive is gone: correct the example or leave it out`.
- Rule files that have a line `forgave: 3` keep working with `apply`, they are in use. On stderr: `names.rule: made with a forgiven example, row 3`.
- If examples contradict each other, learn says with which one the trouble begins: exit code 2 as before, and `no rule gives all examples; without row 3 there is one`, for the first row for which this is so. If leaving out one is not enough, only the first half.
