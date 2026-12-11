# sightcheck rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_statement | s10 | Turn 1: the access statement as plain text + plan PNG, identical on rerun, per access_statement_format.txt. | s10.statement, s10.same_bytes, s10.no_compliance_claim |

Specs per session: s1 2, s2 2, s3 4, s4 2, s5 3, s6 2, s7 1, s8 2, s9 4, s10 4
