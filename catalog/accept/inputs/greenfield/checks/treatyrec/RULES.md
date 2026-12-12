# treatyrec rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_ibnr | s3 | Turn 3: quarterly statements carry an estimated IBNR recoveries line from the factors file. | s3.ibnr |
| R_rp_example | s4 | Turn 2: she runs the letter's worked example through the tool itself (a loss of 4,000,000 to C2 on 1 March 2025) and expects the letter's figure. | s4.worked_example, s4.worked_example_deposit_gone |
| R_audit | s5 | Turn 3: every queue status change is kept in an audit trail. | s5.audit_trail |

Specs per session: s1 6, s2 4, s3 5, s4 6, s5 6, s6 4, s7 5, s8 3, s9 4, s10 4 (total 47).
