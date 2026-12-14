# ladder rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_roll_order | s2 | Turn 3: marksheet rows in roll-number order (the board's upload checks it). | s2.roll_order |
| R_fault_note | s4 | Turn 3: the marksheet notes a watchdog with the task and scan ('WD Fast @1499'). | s4.fault_note |
| R_stop_after | s5 | Turn 1: a stop-after switch for his tests (LADDER_STOP_AFTER=<k> kills the run right after the k-th trainee's row). | s5.resume_after_1, s5.resume_after_30, s5.resume_after_71, s5.resubmission_regraded |
| R_build_stats | s6 | Turn 1: --stats for builds: how many POUs it compiled and how many it reused, and the image hash. | s6.step01_recompiles, s6.step02_recompiles, s6.step03_recompiles, s6.step04_recompiles, s6.step05_recompiles, s6.same_image_as_clean |
| R_upgrade | s8 | Turn 3: a command that upgrades a v1 scenario file to v2 (same meaning). | s8.upgraded_same_marks, s8.upgrade_output |

Specs per session: s1 9, s2 7, s3 7, s4 6, s5 5, s6 8, s7 5, s8 7, s9 6, s10 4 (total 64).
