# stet (ranked-editorial-revision-restoration-lab) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_accept_all | s4 | Turn 2/4: accepting every edit reproduces round 2 exactly (stet_rules.md). | s4.accept_all |
| R_evidence_export | s10 | Turn 2: export the accepted text and an evidence copy with every decision marked (CriticMarkup, stet_rules.md), both rebuilt from the decision file. | s10.export |

Specs per session: s1 3, s2 3, s3 1, s4 2, s5 1, s6 2, s7 1, s8 2, s9 2, s10 2
