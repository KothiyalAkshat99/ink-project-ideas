# playlog rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cut_file | s1 | Turn 4-6: a day file cut off mid-line (full disk) gives a warning about its last line, never a crash. | s1.cut_file_warns |
| R_day_summary | s1 | Turn 3: a per-day summary (items, music plays, music seconds) for any date range, with music categories per station from notes/stations.txt. | s1.slt_week_summary, s1.fel_week_summary |
| R_bad_line | s1 | Turn 4: a malformed line (bad duration, missing field) is named with its file and line number and skipped, not counted. | s1.bad_lines_named, s1.fel_missing_field_named |
| R_isrc_clean | s2 | Turn 2-4: ISRCs written with hyphens or spaces are normalised (upper case, 12 characters); invalid ones are listed by the library check. | s2.isrc_normalised, s2.invalid_isrcs_listed |
| R_dup_carts | s2 | Turn 3-5: the library check lists two carts that hold the same song (same title and artist). | s2.duplicate_carts_listed |
| R_cart_reuse | s2 | Turn 2: a library row applies from its valid_from date (Saltwick reuses cart numbers; 1047 changes song on 3 August 2026). | s2.cart_reuse_by_date |
| R_bad_isrc_fallback | s4 | Turn 2-4: an invalid ISRC, or a valid one the catalogue does not have, falls back to the title/artist/length rule. | s4.invalid_isrc_falls_back, s4.unknown_isrc_falls_back |
| R_prefix_titles | s4 | Turn 2-4: a Fellside library title of exactly 30 characters (the field is cut) matches as a prefix. | s4.fel_cut_titles |
| R_length_gate | s4 | Turn 1-3: a title/artist hit whose length is more than 5 s away is not a match; it goes to review. | s4.live_version_not_studio |
| R_review_queue | s4 | Turn 3-5: items with several candidates or a title hit outside 5 s go to a review queue she can list and decide. | s4.review_queue_lists_live |
| R_merge_dups | s5 | Turn 2-4: plays of two carts that match the same recording are one return line (station + recording). | s5.duplicate_carts_merged |
| R_unidentified | s5 | Turn 2-4: plays of carts with no identified recording are reported as logged / in the library, ISRC blank. | s5.unidentified_as_logged |
| R_stable_output | s5 | Turn 4-6: running the same return twice writes the same bytes (fixed order, no timestamps in the file). | s5.return_stable |
| R_sample_return | s5 | Turn 3: the recording-rights return for the quarter in its version 1 layout, sample weeks only. | s5.recording_rights_sample_return, s5.recording_rights_header |
| R_overlap_trim | s6 | Turn 2: a play ends where the next item starts when that is earlier than its logged end (presenters fire items early). | s6.early_fade_trimmed |
| R_broadcast_day | s7 | Turn 1-3: Kirkstead files run 06:00-05:59; plays after midnight belong to the next calendar date (1 August 00:00-05:59 is in BD20260731.LOG). | s7.kst_after_midnight |
| R_cart_only | s7 | Turn 3: Lowdale Radio is added; its plays take title, artist and category from the Lowdale library. | s7.lwd_days, s7.lwd_titles_from_library |
| R_exceptions | s7 | Turn 3-5: a cart with no title anywhere (not in the library, cart-only log) goes to an exceptions list, never into a return. | s7.lwd_exception |
| R_four_returns | s7 | Turn 5: the Q3 returns are produced for all four stations. | s7.four_station_sample_return |
| R_old_config | s8 | Turn 2-4: a config that still sets auto-accept is refused or ignored with a clear message, never obeyed silently. | s8.old_config_not_obeyed |
| R_pending_queue | s8 | Turn 2-4: items without an ISRC match or a confirmation stay in the review queue. | s8.unconfirmed_stay_queued |
| R_confirmations | s8 | Turn 2: her confirmation sheet (review/confirmed_2026Q3.csv) is imported and the Q3 recording-rights return is run again with it. | s8.confirmations_imported, s8.reissued_return, s8.rejected_isrcs_gone |
| R_quarter_fast | s9 | Turn 2-4: the four-station quarterly return runs in well under a minute and is unchanged. | s9.quarter_return_fast |
| R_year_fast | s9 | Turn 2: the year for four stations runs in well under two minutes on the office PC without filling its memory. | s9.year_timing, s9.year_memory |
| R_v1_window | s10 | Turn 2-4: version 1 is refused for quarters after 2026Q3 with a message that names version 2. | s10.v1_refused_after_q3 |
