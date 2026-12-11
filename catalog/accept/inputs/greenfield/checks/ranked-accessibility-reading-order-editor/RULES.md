# readorder rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_audit | s10 | Turn 1: before/after reading sequences and the change list as plain text, the same every run. | s10.audit, s10.same_bytes |

Specs per session: s1 3, s2 2, s3 3, s4 1, s5 3, s6 1, s7 1, s8 2, s9 3, s10 3
