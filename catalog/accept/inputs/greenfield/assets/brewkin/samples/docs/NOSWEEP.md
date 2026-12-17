# `--set k3` is gone

Whoever puts a line into the file sweeps another reaction and does not notice it. I did.

- Reactions can have a name: `bind: E + S <-> ES : 1 0.5`. The two of a `<->` are `bind` and `bind'`.
- `--set bind=...`, `--set bind'=...`. `--set k3=...`: exit code 2, `k3 is gone, name the reaction in line 7`, with the line where the third one is (if there is no third one: `there is no k3`). Unless a substance or a reaction of this file is called k3.
- `brewkin names FILE` writes a name in front of each reaction that has none, `r1:`, `r2:`, by its number as it was with k (for `<->` the first of its two numbers), everything else stays as it is, letter for letter, and prints how many: `named 5`. If a name is taken: the next letter, `s3`, `t3`.
- The screen of `try` shows the names instead of k1, k2; a reaction without a name is `line 7`, or `line 7'` for the way back.
