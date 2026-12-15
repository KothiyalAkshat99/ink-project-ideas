# lockstep rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_hash | s1 | Turn 2: `--hash-every K` prints the state hash of notes/state_hash.txt at tick 0, every K ticks and at the last tick. | s1.courtyard, s1.orchard |

Specs per session: s1 5, s2 3, s3 6, s4 4, s5 7, s6 4, s7 8, s8 4, s9 4, s10 6 (total 51).
