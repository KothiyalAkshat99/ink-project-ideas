# pktgen rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_counts | s1 | Turn 2: a summary of a pass file gives the packet count in all and per packet type. | s1.counts |
| R_selftest_exit | s1 | Turn 3: the generated-code example exits non-zero on any mismatch and prints how many packets it checked. | s1.selftest |
| R_spec_line | s1 | Turn 5: layout-file errors name the line. | s1.bad_spec_line |
| R_dupes | s2 | Turn 2: the merge summary says how many duplicate packets it dropped. | s2.dupes |
| R_ist | s2 | Turn 3: pass start and end shown in IST next to UTC for the ops shift report. | s2.ist |
| R_layout_counts | s4 | Turn 2: the decode summary splits housekeeping counts by layout version. | s4.layout_counts |
| R_reject_reasons | s5 | Turn 2: the summary lists rejected records by reason. | s5.reasons |
| R_navic_utc | s6 | Turn 2: NavIC fixes show the fix time in UTC (and IST), from week and time of week. | s6.navic_utc |
| R_bands_label | s7 | Turn 2: array elements are shown with their index (bands[2].mean). | s7.bands_label |
| R_cal_source | s9 | Turn 2: calibrated values name the calibration they came from. | s9.cal_source |
| R_lost_packets | s10 | Turn 2: the summary says how many packets were lost to frame gaps. | s10.lost |

Specs per session: s1 7, s2 7, s3 5, s4 8, s5 20, s6 6, s7 9, s8 4, s9 5, s10 5 (total 76).
