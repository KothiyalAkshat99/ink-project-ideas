# lexpress rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_stats | s4 | Last turn: --stats prints 'stats: built N', 'stats: reused N' and 'stats: compiled N' at the end of a build (notes/old_statutes.txt). | — |

Specs per session: s1 8, s2 3, s3 7, s4 8, s5 3, s6 3, s7 4, s8 3, s9 5, s10 3 (total 47).
