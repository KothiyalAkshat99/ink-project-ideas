# otsift rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_select | s1 | Turn 2: SELECTs are listed in the timeline but marked as not executed. | s1.select_only |
| R_counts | s1 | Turn 3: a per-station count of executed controls at the end of the timeline. | s1.retransmission_counted_once |
| R_iec104 | s1 | Turn 4: IEC 60870-5-104 controls are in the same timeline as the DNP3 ones. | s1.iec104_execute |
| R_answer | s1 | Turn 5: each control shows the outstation's answer, and one it refused or timed out shows as failed. | s1.failed_attempt |
| R_matched | s2 | Turn 2: after the findings, every execution with the order step or permission it matched. | s2.retry_uses_step, s2.loose_tag_match, s2.window_past_midnight, s4.after_gap, s6.sol_standing, s7.wadi_matched, s10.corrected_in_window, s9.sol_exact_tags_unchanged |
| R_other_findings | s2 | Turn 4: the other two findings of the rules: MISSING_CONFIRMATION and NOT_EXECUTED. | s2.missing_confirmation, s2.not_executed |
| R_truncated | s3 | Turn 2: the run summary says how many frames were cut by the snap length. | s3.snaplen_reported |
| R_report | s5 | Turn 3: a monthly summary per finding type with the compliance team's OTCC reference and owner. | s5.otcc_report |
| R_state | s5 | Turn 2: a state view, one equipment's position at a given time. | s5.state_after_trip, s5.state_after_close, s5.failed_close_no_change |
| R_sequence | s6 | Turn 2: OUT_OF_SEQUENCE when a step runs before the step it must follow (`after`). | s6.out_of_sequence |
| R_sheets | s8 | Turn 3: archived typed sheets are traced to their step line too. | s8.trace_sheet_line |

Specs per session: s1 8, s2 10, s3 10, s4 4, s5 7, s6 15, s7 5, s8 7, s9 4, s10 5 (total 75).
