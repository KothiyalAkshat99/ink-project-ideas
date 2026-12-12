# switchsheet rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dead_nodes | s1 | Turn 3: the state lists dead nodes, not just a customer count. | s1.dead_nodes |
| R_per_step | s2 | Turn 2: the replay shows customers off after every step. | s2.per_step |
| R_step_numbers | s3 | Turn 2: every rule hit names its step number. | s3.step_numbers |
| R_rule_in_tui | s5 | Turn 3: the step view shows rule hits at the step they occur. | s5.rule_hit |
| R_suggest | s6 | Turn 4: suggest a schedule to isolate and earth a node. | s6.suggest |
| R_cmin | s9 | Turn 2: the score includes customer minutes lost. | s9.trainee_b |

Specs per session: s1 5, s2 4, s3 4, s4 4, s5 3, s6 5, s7 3, s8 3, s9 4, s10 3 (total 38).
