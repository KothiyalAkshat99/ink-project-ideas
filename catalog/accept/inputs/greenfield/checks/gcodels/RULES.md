# gcodels rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_hover | s2 | Turn 3: hover on a system variable shows its description from docs/system_vars.csv. | s2.hover |
| R_stats | s4 | Last turn: --stats in replay prints, for every document change, how many lines it re-parsed (for the big posts coming next). | — |

Specs per session: s1 7, s2 6, s3 3, s4 5, s5 3, s6 10, s7 4, s8 4, s9 5, s10 3 (total 50).
