# treatyrec rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_ibnr | s3 | Turn 3: quarterly statements carry an estimated IBNR recoveries line from the factors file. | s3.ibnr |
| R_audit | s5 | Turn 3: every queue status change is kept in an audit trail. | — |

Specs per session: s1 6, s2 4, s3 5, s4 4, s5 5, s6 4, s7 5, s8 3, s9 4, s10 4 (total 44).
