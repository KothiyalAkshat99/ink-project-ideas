# switchsheet rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dead_nodes | s1 | Turn 3: the state lists dead nodes, not just a customer count. | s1.dead_nodes |
| R_devices | s1 | Turn 2: named devices can be opened or closed from the normal state, and the customers off are counted. | s1.cb_open |
| R_per_step | s2 | Turn 2: the replay shows customers off after every step. | s2.per_step |
| R_step_numbers | s3 | Turn 2: closing onto an earth is caught as well, and every rule hit names its step number. | s3.step_numbers |
| R_four_rules | s3 | Turn 5: all four standing orders are checked: earth on live, close onto earth, disconnector breaking load, paralleling different sources. | s3.hits |
| R_mapping_report | s4 | Turn 3: the import prints what came in as what and lists the element kinds the model has no place for, with counts. | s4.ieee13_report |
| R_redirects | s4 | Turn 4: the 123-bus feeder comes in from its master with the redirected loads and regulators files. | s4.ieee123 |
| R_rule_in_tui | s5 | Turn 3: the step view shows rule hits at the step they occur. | s5.rule_hit |
| R_suggest | s6 | Turn 4: suggest a schedule to isolate and earth a node. | s6.suggest |
| R_same_day | s6 | Turn 2: the schedules of one day are checked together, steps merged in time order from the register's state. | s6.cross |
| R_faults | s9 | Turn 2: every breach of a standing order in an answer is a fault, shown next to the customer minutes. | s9.trainee_b |

Specs per session: s1 5, s2 4, s3 4, s4 4, s5 3, s6 5, s7 3, s8 3, s9 4, s10 3 (total 38).
