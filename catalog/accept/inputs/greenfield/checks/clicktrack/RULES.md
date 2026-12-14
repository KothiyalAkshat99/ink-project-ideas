# clicktrack rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_window | s1 | Turn 2: detections between two times in a file can be listed on their own (to compare with the viewer). | s1.window_click |

Specs per session: s1 6, s2 4, s3 5, s4 4, s5 5, s6 5, s7 7, s8 4, s9 5, s10 5 (total 50).
