# occtime rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_pc_csv | s1 | Turn 4: the capture-PC CSV (B_abashiri_pc.csv) gets the same summary, recognised from its header. | s1.B_fps, s1.B_first |
| R_subframe | s4 | README_kenji.txt + turn: use the LED brightness for sub-frame offsets. | s4.B_offset_subframe |
| R_station_e | s5 | Turn 2: station E sends FITS frames in GPS time (TIMESYS); give them in UTC. | s5.E_gps_scale, s5.E_frames, s5.E_fps |
| R_faint | s6 | Turn 3: station F has a faint, flickering star; D must still be right. | s6.F_noisy_D |
| R_other_times | s6 | Turn 4: D's FITS frames and C with offset and drift corrected give D and R too. | s6.D_fits_R, s6.C_D_drift_corrected |
| R_shadow_offset | s8 | Turn 3: the weighted time offset of the shadow against Occult's prediction, flagged stations left out. | s8.dt |
| R_trimmed | s9 | Turn 2: station K was trimmed and lost its start flashes: say so, do not report a time shift; use the end markers. | s9.K_trimmed, s9.K_offset_from_end |
| R_generated_from | s10 | report_format.txt: generated_from with sha256. | s10.report_inputs_hashed |

Specs per session: s1 7, s2 2, s3 3, s4 3, s5 4, s6 6, s7 4, s8 2, s9 5, s10 4
