# stationrun rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_reading | s1 | Turn 2: every result record keeps each step's reading with its limits. | s1.reading_kept |
| R_check_files | s1 | Turn 4: `stationrun check` reads a plan and a limits file without the bench and names what is wrong with them, with the line. | s1.bad_plan |
| R_retest_limit | s2 | Turn 3: a serial already tested max_attempts times on any station is refused. | s2.retest_limit |
| R_history | s2 | Turn 2: a history per serial across all stations sharing one results store. | s2.history |
| R_abort | s3 | Turn 3: Ctrl-A then the supervisor PIN aborts the unit; a wrong PIN does nothing. | s3.abort, s3.wrong_pin |
| R_by_version | s5 | Turn 3: a report of results by limits version. | s5.by_version |
| R_hashes | s5 | Turn 2: every record carries the SHA-256 of the plan file and the limits file as stored. | s5.hash_stamped |
| R_attempt_shown | s6 | Turn 2: the summary and the screen show the attempt number (attempt 2 of 3). | s6.attempt_number |
| R_wear | s7 | Turn 3: the fixture's pogo cycles are counted per clamp and the station locks at the service limit. | s7.wear_lock |
| R_not_settled | s8 | Turn 2: a step that never settles fails as not settled, not with the last reading. | s8.not_settled |
| R_pareto | s9 | Turn 2: the failure Pareto counts failing steps per station, product and limits version. | s9.pareto |

Specs per session: s1 5, s2 4, s3 5, s4 3, s5 4, s6 4, s7 4, s8 4, s9 3, s10 4 (total 40).
