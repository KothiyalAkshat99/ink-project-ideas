# ranked-modular-digital-twin-reconciliation rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_order_summary | s1 | Turn 3: per order, how many parts came out and how many were NOK at the camera. | s1.order_nok |
| R_passthrough | s1 | Turn 4: per station, parts processed versus parts that only passed through (grey covers at ST20). | s1.passthrough |
| R_snapshot | s2 | Turn 3: a snapshot at a given clock time: released, out, in the line, still waiting in the magazine (must add up). | s2.snapshot_conserved |
| R_station_table | s2 | Turn 4: per-station utilisation over the 08:00-12:00 run and mean waiting time. | s2.press_util, s2.mag_wait |
| R_flow_compare | s3 | Turn 3: mean flow time real versus model for the whole day. | s3.flow |
| R_csv_out | s3 | Turn 5: the residual table as CSV for the lab report. | s3.csv |
| R_violations | s4 | Turn 4: count the rows where a part arrives somewhere before it left the previous station (before alignment). | s4.violations |
| R_use_fit | s6 | Turn 4: simulate with the fitted distributions and a seed, same seed same numbers. | s6.seeded |
| R_gap_list | s7 | Turn 3: list the parts whose camera events are missing, so the students can see them. | s7.missing_count |
| R_press_util | s8 | Turn 3: predicted against actual press utilisation over the double shift. | s8.press_util |
| R_actual | s8 | Turn 3: the prediction next to what the real log of Thursday shows. | s8.actual_flow |
| R_provenance | s9 | Turn 3: every parameter in a revision says where it came from (data sheet, stopwatch, fit on which logs). | s9.provenance |
| R_exercise | s10 | Turn 3: the exercise folder has the line file without the press fix, the logs and an empty answer sheet. | s10.no_answers_in_exercise |

Specs per session: s1 8, s2 7, s3 7, s4 6, s5 6, s6 6, s7 6, s8 6, s9 6, s10 5 (total 63).
