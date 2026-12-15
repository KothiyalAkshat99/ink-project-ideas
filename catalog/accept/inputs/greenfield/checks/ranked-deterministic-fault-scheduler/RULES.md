# powercut (ranked-deterministic-fault-scheduler) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_wrap_log | s1 | Turn 2/4: the operation log notes when a program wrapped inside its page. | s1.wrap |
| R_op_count | s2 | Turn 4: report how many flash operations a run used. | s2.ops |
| R_torn_header | s4 | Turn 4: run schedules/torn_header.json (3 bytes of a header written): recovery must not crash or count it. | s4.torn_header |
| R_sweep_repeat | s5 | Turn 2/4: the sweep is replayable: the same workload gives the same report. | s5.repeatable |
| R_trace_fixed | s8 | Turn 2/4: the field trace replayed on the fixed store passes. | s8.current_passes |

Specs per session: s1 3, s2 3, s3 2, s4 3, s5 3, s6 3, s7 4, s8 3, s9 4, s10 4
