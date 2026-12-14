# viewshed rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_threads | s4 | Last turn: a --threads N option on visibility and zvi (notes/threads.txt comes in s5; here only the option, any result order). | — |
| R_stats | s6 | Last turn: --stats prints 'stats: tiles recomputed N', 'stats: tiles reused N' and 'stats: terrain tests N' (docs/stats.txt). | — |

Specs per session: s1 3, s2 5, s3 3, s4 3, s5 5, s6 4, s7 3, s8 3, s9 3, s10 2 (total 34).
