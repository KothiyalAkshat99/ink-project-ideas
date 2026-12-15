# chanmap rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_window_stats | s1 | Turn 2: every channel's raw stats in volts inside each window of the typed stimulus schedule. | s1.stats_p1_mean, s1.stats_p1_std, s1.stats_negative_counts, s1.stats_t1_window |
| R_vi_ini | s2 | Turn 2: what was found is written as a mapping in the INI layout the VI reads, [AIn] sections with Sensor=, also when something moved. | s2.swap_found, s2.untouched_channels, s2.cooling_probe_not_reacting, s2.cross_type_swap |
| R_saturated | s3 | Turn 4: a channel pinned at full scale (P4 on AI3, transmitter over-range) is reported as saturated and P4 as unverified. | s3.p4_saturated |
| R_clip | s4 | Turn 5: a point where the channel touches full scale (+10 V) in its settle window is left out of the fit and named. | s4.clipped_point_dropped |
| R_tc_cal | s4 | Turn 4: the dry-well run for the thermocouples, same INI. | s4.tc_gain |
| R_no_log | s5 | Turn 5: without the PLC log the overlapping steps are reported as not separable, never guessed. | s5.no_log_not_guessed |
| R_gap | s7 | Turn 5: a hole in the Kipling timestamps is reported (where and how long), and windows use the timestamps. | s7.stats_after_gap, s7.gap_reported |
| R_no_fixture_id | s8 | Turn 5: a capture with an empty fixture id is refused unless a fixture is named. | s8.no_fixture_refused |
| R_trailing | s9 | Turn 5: the partial last frame is reported (bytes dropped), never read as data. | s9.trailing_bytes |
| R_unreadable | s10 | Turn 4: Marek ran it on a half-copied capture; any input it cannot read must exit 3, never 0 or a crash. | s10.unreadable_input |
| R_tc_not_exercised | s10 | Turn 5: the pre-run pokes only pressure; thermocouples are listed as not exercised and do not fail the check. | s10.tc_not_exercised |

Specs per session: s1 7, s2 5, s3 5, s4 6, s5 4, s6 4, s7 5, s8 4, s9 5, s10 6 (total 51)
