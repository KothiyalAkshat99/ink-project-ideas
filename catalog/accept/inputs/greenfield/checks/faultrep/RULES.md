# faultrep rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_missing_dat | s1 | Turn 5: a CFG whose DAT never arrived is skipped and named in the ingest report (not a crash, not a half record). | s1.missing_dat_named |
| R_resent | s1 | Turn 4: a recording delivered twice (the 'resent' copies) is held once. | s1.resent_held_once |
| R_bad_file | s1 | Turn 6: a truncated or malformed CFG/DAT pair is refused with a message naming the file; the rest of the drop still ingests. | s1.truncated_pair |
| R_register | s1 | Turn 3: a folder of recordings is taken into a register, and the register lists them by station, relay and trigger time. | s1.register_list |
| R_no_fault | s2 | Turn 2-4: a recording without a current step (manual or test trigger) is summarised as no fault (fault_type none), not forced into a type. | s2.manual_trigger |
| R_ct_saturation | s2 | Turn 3-5: a fault whose CT saturates (flat-topped current) is still classified by type; its current is the one-cycle fundamental of the stated window. | s2.saturated_ct_typed |
| R_plots | s2 | Turn 6: an SVG plot per recording summary (three currents and voltages, inception and trip marked), kept in the register. | s2.plot_per_recording |
| R_dated | s3 | Turn 2-4: the settings in force are the latest change order whose effective time is at or before the asked time. | s3.ewd_f03_after_change, s3.curve_changed |
| R_ground | s3 | Turn 3: earth elements (51G) see the residual current; the relay operates on the fastest element. | s3.earth_element |
| R_cff | s4 | Turn 3: the single-file .cff form (CFG, INF, HDR, DAT sections; BINARY and ASCII DAT) reads like a CFG/DAT pair. | s4.cff_binary_peak, s4.cff_ascii_peak, s4.ref615_types, s4.ref615_currents |
| R_float32 | s4 | Turn 1-3: 2013 BINARY32 and FLOAT32 DAT files are read with the 2013 CFG's extra lines (time code, leap second). | s4.float32_peak |
| R_signoff | s5 | Turn 4: signing off an event removes it from the open queue and records who signed and when; signed events stay in the history. | s5.queue_after_signoff |
| R_margin | s5 | Turn 3: grading margin = upstream relay's expected time at its own measured current minus the downstream relay's measured operate time; below 0.30 s is flagged. | s5.margin_flag |
| R_sotf | s6 | Turn 2-4: a breaker closing onto a fault (low second harmonic) stays a fault event with its verdict. | s6.sotf_is_fault |
| R_summary | s6 | Turn 3: the summary files these recordings as energisations (inrush), with the second-harmonic ratio. | s6.summary_word |
| R_breaker_baseline | s7 | Turn 3: a breaker's baseline is the median clearing time (trip bit to 52a drop) of its first five operations in the register, recent = median of its last three; slow when recent > 1.2 x baseline and at least 10 ms more; at least 8 operations needed. | s7.slow_breakers, s7.normal_drift_not_slow |
| R_no_settings | s7 | Turn 5: relays in relays.csv without any settings record are listed. | s7.no_settings |
| R_plot_request | s8 | Turn 2-4: asking for plots the old way gets a clear message that plots are gone and how to extract channels instead, not a silent no-op or a traceback. | s8.plot_request_answered |
| R_extract_cff | s8 | Turn 3-5: extracts work on .cff recordings and REF615 channel names too. | s8.extract_cff |
| R_incremental | s9 | Turn 2-4: an ingest through a newer listing only reads the files that are new or changed and says how many it added. | s9.incremental |
| R_index_only | s9 | Turn 3-5: statistics, trends and review queries answer from the register index; they work with the DAT files gone. | s9.without_dat |
| R_frozen | s10 | Turn 2-4: an event signed off before a settings correction keeps its sign-off (who, when, verdict at the time); the re-review adds a new item instead of overwriting it. | s10.signoff_frozen |
| R_effective | s10 | Turn 3-5: a change order in the export that takes effect after an event does not apply to it. | s10.future_change_not_applied |
| R_diff | s10 | Turn 3: settings diff shows what changed between versions of a relay's settings. | s10.settings_diff |
