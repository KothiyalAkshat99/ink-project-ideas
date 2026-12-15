# ratingshift rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_out_of_rating | s1 | Turn 2-4: a stage below the first or above the last table point is reported as out of rating (no number), never extrapolated. | s1.out_of_rating_not_extrapolated |
| R_bad_rating | s1 | Turn 4-6: a rating whose discharges do not increase is refused with a message naming the line or stage. | s1.bad_rating_refused |
| R_missing_published | s2 | Turn 5: times without a published discharge are skipped in the comparison, never counted as zero. | s2.missing_published_skipped |
| R_compare | s2 | Turn 2: a computed series can be compared with the published discharge file: values compared, values within 0.5 %, the largest difference and its time. | s2.wabash_comparison, s2.patapsco_comparison_shows_gap |
| R_pair_by_time | s3 | Turn 2-3: each Discharge pairs with the MeanGageHeight of the same visit AND time; a visit with two discharges gives two rows. | s3.two_discharges_one_visit |
| R_no_rating | s3 | Turn 2-4: a measurement made before the rating's begin time is listed with status "no rating", not compared. | s3.wabash_table, s3.patapsco_table, s3.orin_table |
| R_auto_shift | s3 | Turn 4-6: --auto-shift adds one shift per 2026 measurement outside its band where no shift of hers lies within an hour, written into the shift file marked auto. | s3.auto_shift_patapsco |
| R_shift_file | s3 | Turn 3: her shift file is applied to a series: a hold shift stays flat until the next one, a prorate shift moves linearly in time to the next, and a shift is linear in stage between its points. | s3.patapsco_series_with_shifts, s3.orin_series_with_shifts, s3.hold_does_not_prorate |
| R_compare_published | s4 | Turn 3: the comparison uses the published (rounded) values when asked to publish, over both downloads and from a given time, and counts the identical ones. | s4.wabash_identical_from_6_oct |
| R_round_edges | s4 | Turn 4: rounding is half away from zero: 999.5 -> 1000, 0.005 -> 0.01; never more than two decimals. | s4.rounding_small_values |
| R_overlap | s4 | Turn 2: several downloads of one gauge make one series: one value per time, the newer download wins. | s4.wabash_merged_published, s4.patapsco_merged_published, s4.orin_merged_published |
| R_lock | s5 | Turn 4: approving a period (from, to, by) locks it: a change that would alter it is refused with a message; changes outside it are saved. | s5.locked_edit_refused, s5.edit_outside_saved |
| R_reopen | s5 | Turn 4: an approved period can be reopened only with a reason; the reason, who and when are kept in the approval log. | s5.reopen_needs_reason_logged |
| R_station_meas | s5 | Turn 3: the station's own measurement log gives the same measurement table, each measurement against the rating in effect at its time. | s5.measurements_against_rating_in_effect |
| R_mst_day | s6 | Turn 6: exchange days are Mountain standard time days (00:00-23:45 MST), not UTC days. | s6.exchange_missing_day |
| R_corrections | s6 | Turn 3: staff gage minus logger reading at each visit is a gage-height correction, prorated linearly between visits, held after the last, added to the logger stage. | s6.cg07_logger_series, s6.corrections_prorated |
| R_exchange | s6 | Turn 4: daily means are exported in the State Engineer's exchange format for a period, approved days marked A. | s6.exchange_file |
| R_history | s7 | Turn 3-4: a revised shift keeps its earlier value in the history: both values and when each was recorded are listed. | s7.history_keeps_old_value |
| R_approval_migrates | s7 | Turn 2-4: approvals are part of the workspace; an October approval imported from the folder still locks October. | s7.approval_survives_import |
| R_revision | s7 | Turn 3: a shift in the workspace can be revised, and the series follows the revised value. | s7.revision_applied |
| R_sign | s8 | Turn 3-4: a draft (former auto) shift counts only after a hydrographer signs it with initials and a reason. | s8.sign_draft_counts |
| R_suggestion_kept | s8 | Turn 1-3: the measurement table still shows the shift each measurement suggests. | s8.suggested_shift_still_shown |
| R_recompute_window | s9 | Turn 2: an edited shift changes values from the previous shift of that rating when that one prorates (it now prorates toward the edit) up to the next shift; the program recomputes exactly that window and says which station and from when. | s9.edit_window_reported, s9.edit_summary |
| R_add_draft | s10 | Turn 3: from the screen, a draft shift can be added from a selected measurement (its suggested shift); it appears as draft until signed. | s10.add_draft_from_measurement |
