# asof rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_snapshots | s2 | Turn 1: daily snapshot files that the training build reads when present (live until s8). | s2.snapshot |

Specs per session: s1 5, s2 4, s3 7, s4 4, s5 4, s6 4, s7 6, s8 4, s9 10, s10 5 (total 53).
