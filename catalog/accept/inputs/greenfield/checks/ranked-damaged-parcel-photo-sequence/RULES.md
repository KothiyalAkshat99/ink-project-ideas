# dockproof rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unmatched_reason | s1 | Turn 3-5: unmatched photos are listed with the reason (unknown parcel, no scan within 5 minutes). | s1.unknown_parcel |
| R_ambiguous | s2 | Turn 2-4: a photo that could be either parcel of a consignment is listed as ambiguous, never guessed. | s2.matches, s2.ambiguous_not_shared |
| R_snapshot | s3 | Turn 2: the window can be opened on a parcel without a screen and saved as a picture plus its state. | s3.state_in_checkpoint_order, s3.snapshot_png |
| R_unknown_code | s4 | Turn 3: codes outside the agreed list (the old DMG) are refused with the line, not imported. | s4.dmg_refused, s4.bad_rows_refused |
| R_no_earlier_evidence | s5 | Turn 2: damage with no OK photo anywhere before it says so (last OK NONE, uncertain). | s5.no_earlier_evidence |
| R_missing_evidence | s5 | Turn 3: a checkpoint with no photo is shown as missing evidence on the timeline and in the window, never as fine. | s5.timeline_shows_missing |
| R_damage_vs_damage | s6 | Turn 3-5: DENT against CRUSH is still damage, not a dispute; only OK against a damage code is. | s6.dent_vs_crush_not_disputed |
| R_valid_from | s7 | Turn 3-5: a handheld resynced at 12:00 has no offset after that time (valid_from in the clock list). | s7.matches_corrected, s7.resync_respected |
| R_keep_time | s8 | Turn 3-5: keep the photo time in the metadata (only location goes), and never touch the original. | s8.time_kept_original_untouched |
| R_stale_only_if_changed | s9 | Turn 2: a decision is only stale when the new evidence changes the call, not for every new photo. | s9.unchanged_not_stale |
| R_stale | s9 | Turn 2: a recorded decision is marked stale when the evidence now gives another call. | s9.stale_decisions |
| R_withheld_list | s10 | Turn 2: photos marked withhold are left out and listed with the reason. | s10.withheld_out_and_listed |
| R_checksums | s10 | Turn 3: the packet has a SHA-256 list of every file in it, in sha256sum format. | s10.checksums_match_originals |

Specs per session: s1 5, s2 3, s3 4, s4 5, s5 4, s6 4, s7 4, s8 4, s9 4, s10 5 (total 42)
