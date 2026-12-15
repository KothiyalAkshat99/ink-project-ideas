# ranked-smart-plug-standby-diary rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_skip_reasons | s1 | Turn 4 (add): the summary lists skipped lines (empty power fields) and dropped duplicates. | s1.skip_reasons |
| R_dwell_option | s2 | Turn 4 (M): the minimum mode length is an option; she tries 10 minutes on the set-top box. | s2.dwell_600 |
| R_too_short | s3 | Turn 4 (add): a low-power period under 15 minutes says "too short" and gives no value. | s3.too_short |
| R_legacy_import | s4 | Turn 4 (add): import last year's workbook export and compare it with this year's corrected numbers. | s4.legacy_import |
| R_counter_gap | s5 | Turn 3: a gap whose plug counter did not go down is exact (counter difference); a reset gap stays a range. | s5.counter_rule |
| R_protocol_file | s5 | Turn 5 (M): poll interval, gap factor, edge readings, dwell and thresholds come from protocol.yaml. | s5.protocol_gapfactor5 |
| R_split_at | s8 | Turn 4 (add): split one week log at a given UTC time instead of two files. | s8.split_week11 |
| R_fast | s9 | Turn 2: the full survey runs in seconds. | s9.fast |
| R_same_output | s9 | Turn 3: the same output on every run. | s9.deterministic |
| R_index_problems | s9 | Turn 4 (M): files missing from disk and files not in the index are listed at the end, not an error. | s9.index_problems |
| R_import_removed | s10 | Turn 2 (remove): the old import-sheet command is dropped with a clear message. | s10.import_removed |
| R_readme | s10 | Turn 6: a README for next year's technician: kit files in, report out. | s10.readme |

Specs per session: s1 7, s2 4, s3 5, s4 6, s5 5, s6 4, s7 3, s8 4, s9 4, s10 5
