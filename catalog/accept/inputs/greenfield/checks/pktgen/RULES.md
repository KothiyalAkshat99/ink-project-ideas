# pktgen rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_counts | s1 | Turn 2: a summary of a pass file gives the packet count in all and per packet type. | s1.counts |
| R_selftest_exit | s1 | Turn 3: the generated-code example exits non-zero on any mismatch and prints how many packets it checked. | s1.selftest |
| R_spec_line | s1 | Turn 5: layout-file errors name the line. | s1.bad_spec_line |
| R_gaps | s2 | Turn 2: the summary reports the sequence gaps per APID, also over a merged pass. | s2.gaps, s2.blr_gap_filled |
| R_dupes | s2 | Turn 4: the merge summary says how many duplicate packets it dropped. | s2.dupes |
| R_ist | s2 | Turn 4: pass start and end shown in IST next to UTC for the ops shift report. | s2.ist |
| R_c_header | s3 | Turn 3: `pktgen emit-c` writes a C99 header for the payload packets with the imager team's c_name names. | s3.c_header |
| R_layout_counts | s4 | Turn 5: the decode summary splits housekeeping counts by layout version. | s4.layout_counts |
| R_reject_reasons | s5 | Turn 3: the summary lists rejected records by reason. | s5.reasons |
| R_limits | s6 | Turn 2: `pktgen limits` reports the alarms of a pass from the OP-07 limit sets, per spacecraft and with persistence. | s6.limit_alarms, s6.no_false_alarms, s6.nila2_limits |
| R_navic_utc | s6 | Turn 4: NavIC fixes show the fix time in UTC (and IST), from week and time of week. | s6.navic_utc |
| R_bands_label | s7 | Turn 2: array elements are shown with their index (bands[2].mean). | s7.bands_label |
| R_cal_source | s9 | Turn 3: calibrated values name the calibration they came from. | s9.cal_source |
| R_lost_packets | s10 | Turn 2: the summary says how many packets were lost to frame gaps. | s10.lost |

Specs per session: s1 7, s2 7, s3 5, s4 8, s5 20, s6 6, s7 9, s8 4, s9 5, s10 5 (total 76).
