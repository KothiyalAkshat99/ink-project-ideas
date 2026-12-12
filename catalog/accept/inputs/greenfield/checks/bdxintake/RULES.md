# bdxintake rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_override | s6 | Turn 3: a per-file date-order override, recorded with the file. | s6.july_override |

Specs per session: s1 6, s2 6, s3 4, s4 4, s5 3, s6 4, s7 5, s8 4, s9 5, s10 5 (total 46).
