# strobekit rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_timeline_errors | s1 | Turn 4: a timeline value it cannot read (a decimal comma rate, a missing field) is an error naming the key. | s1.decimal_comma_rate_refused |
| R_angle_table | s1 | Turn 2: a table with the time and the true angle of spoke 0 for every frame. | s1.angle_frame7, s1.angle_wraps |
| R_fields | s2 | Turn 3: 50i samples motion per field: 50 samples a second, two fields per frame. | s2.fifty_i_fields |
| R_ambiguous | s3 | Turn 3: within 10% of half a spoke step per frame the direction cannot be seen: flag it as ambiguous. | s3.wheel_50i_ambiguous |
| R_field_shutter | s4 | Turn 3: for 50i the shutter angle applies per field (180 deg = 1/100 s). | s4.smear_50i_per_field |
| R_measure | s4 | Turn 2: a measure command reads a rendered PNG back and reports the spoke smear in degrees. | s4.measure_reference_frame, s4.own_render_smear |
| R_jump | s5 | Turn 3: show how far the wheel appears to jump at each skip (mod the spoke symmetry). | s5.jump_seen_backwards |
| R_ticker_landmark | s6 | Turn 3: the sponsor-centred landmark on the ticker counts too (pixels, not degrees). | s6.ticker_24p_missed |
| R_threads_flag | s7 | Turn 1: a thread count she can set (default all cores). | s7.hashes_one_thread, s7.hashes_eight_threads_identical |
| R_wall_cadence | s8 | Turn 4: say what 50 fps content on the 60 Hz wall does to motion (cadence), even for safe speeds. | s8.wall_cadence |
| R_ticker_safe | s8 | Turn 2: the ticker speeds that move a whole number of pixels per content frame are listed too. | s8.ticker_whole_pixels, s8.ticker_no_fractional |
| R_seamless | s9 | Turn 3: warn when a loop does not land on a whole frame or an element does not finish whole turns. | s9.not_seamless_rates, s9.logo_not_whole_turns |
| R_rerun | s10 | Turn 2: anyone can re-run the analysis from the pack alone and get the same report. | s10.rerun_report_identical, s10.rerun_stable |

Specs per session: s1 6, s2 5, s3 6, s4 6, s5 4, s6 4, s7 4, s8 4, s9 5, s10 4 (total 48)
