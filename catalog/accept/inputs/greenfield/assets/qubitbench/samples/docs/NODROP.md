# `--drop` is gone

- `simplify ... --drop` : exit code 2, `--drop is gone, a small angle is an angle`, and no file.
- But what it was good for can be asked: `qubitbench small FILE 1/1000` lists rotations with a smaller angle, one line each, `line 14: rz 1/2048 3`, and at the end `12 rotations, together 3/512`: the sum of their angles without sign, as a fraction of pi.
