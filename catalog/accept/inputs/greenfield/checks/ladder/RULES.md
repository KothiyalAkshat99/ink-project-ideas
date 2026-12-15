# ladder rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_error_pos | s1 | Turn 3: one line per compile error with file, line and column (as his editor counts them) and a message. | s1.error_line, s1.error_column_in_chars |
| R_roll_order | s2 | Turn 3: marksheet rows in roll-number order (the board's upload checks it). | s2.roll_order |
| R_run_stats | s3 | Last turn: --stats on run prints the most instructions any scan used (per task, once there are tasks). | — |
| R_old_notation | s3 | Turn 3: accept the old kit notation I0.1 / Q0.3 for now, as %IX0.1 / %QX0.3. | s3.old_notation_accepted, s3.library_fbs |
| R_stop_after | s4 | Last turn: a stop-after switch for his tests (LADDER_STOP_AFTER=<k> kills the run right after the k-th trainee's row). | — |
| R_fault_note | s4 | Turn 3: the marksheet notes a watchdog with the task and scan ('WD Fast @1499'). | s4.fault_note |
| R_build_stats | s5 | Last turn: --stats for builds: how many POUs it compiled and how many it reused, and the image hash. | — |
| R_upgrade | s8 | Turn 3: a command that upgrades a v1 scenario file to v2 (same meaning); a newer version is refused by name. | s8.upgraded_same_marks, s8.upgrade_output, s8.v3_refused |

Specs per session: s1 9, s2 7, s3 7, s4 6, s5 5, s6 8, s7 5, s8 7, s9 6, s10 4 (total 64).
