# wardshift rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_reused | s9 | Turn 5: after a correction the tool says how many parcels were reused, recomputed and dropped. | s9.recomputed |
| R_csv_gone | s10 | Turn 3: the old CSV-only export and its options are removed. | s10.csv_only_removed |

Specs per session: s1 2, s2 2, s3 2, s4 3, s5 1, s6 1, s7 1, s8 2, s9 2, s10 4
