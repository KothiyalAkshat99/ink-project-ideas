# irqreplay rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_all_errors | s1 | Turn 5: a broken scenario lists every bad event (index, value, why), not only the first. | s1.broken_errors |
| R_time_forms | s1 | Turn 6: all the time forms in scen/FORMAT.md (HH:MM:SS.mmm, ms, s, min, h, d, plain integer). | s1.time_forms |
| R_door | s2 | Turn 4: the two-hour cold-room scenario with the door excursion runs quickly. | s2.door_two_hours, s2.door_speed |
| R_noprio | s3 | Turn 3: a scenario without a priorities file keeps the old behaviour (all priority 0, IRQ number order). | s3.no_priorities_default |
| R_at_yield | s4 | Turn 5: events can land at a numbered yield point inside a pass (notes/yield-points.md). | s4.lost_update_shows, s4.lost_update_fixed |
| R_fix_clean | s4 | Turn 3: Davide's uart_cmd_fix.c must come out clean. | s4.fix_is_clean |
| R_sweep | s5 | Turn 3: a sweep cuts the power after every flash operation of a scenario and says which cut points break which rules. | s5.sweep_field_breaks |
| R_v2 | s5 | Turn 6: the 2.4 draft (field_v2: flash_ring_v2.c) must pass the same sweep. | s5.sweep_v2_clean |
| R_brownout | s5 | Turn 7: the unit 0311 brownout scenario (a power_cut event in the file). | s5.brownout_field, s5.brownout_v2 |
| R_same_file | s6 | Turn 4: comparing a file with itself says the runs are identical. | s6.identical_tables |
| R_v2_replay | s7 | Turn 5: the same field replay against the 2.4 draft. | s7.replay_v2_passes |
| R_minute | s9 | Turn 2: the whole set of 2,000 scenarios must take under a minute on the CI runner. | s9.ci_speed |
| R_check | s9 | Turn 4: a check mode against stored digests that fails and names the scenario that changed. | s9.change_detected, s9.no_false_alarm |
| R_docking | s10 | Turn 4: the docking-station v1 file too. | s10.v1_docking |

Specs per session: s1 5, s2 5, s3 4, s4 6, s5 6, s6 4, s7 5, s8 4, s9 4, s10 5 (total 48)
