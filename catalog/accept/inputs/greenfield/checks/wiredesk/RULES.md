# wiredesk rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_flash | s1 | Turn 2-4: a flash (urgency 1, headline only) still goes out, with an empty body, not dropped as broken. | s1.flash_goes_out |
| R_latin1 | s1 | Turn 2-5: some Kestrel desks still send ISO-8859-1 (declared in the XML header); pound signs must survive. | s1.latin1_pound |
| R_subheads | s1 | Turn 3-5: sub-headings (h2) in the body become their own paragraph, in place; inline bold/italic is plain text. | s1.subheads_and_inline |
| R_wire_log | s1 | Turn 3-6: a wire log CSV (time_utc,agency,item,version,action,detail), one row per delivered file; action published, skipped or quarantined for now. | s1.wire_log_rows |
| R_daemon_stop | s1 | Turn 4-6: the watcher picks up what is already in the drop folders when it starts, and Ctrl-C stops it cleanly. | s1.daemon_startup_and_stop |
| R_log_versions | s2 | Turn 2-4: the wire log says updated for a newer version and older-ignored for a version that arrived after a newer one. | s2.log_versions |
| R_history_marks | s2 | Turn 3-5: history lists every version received with its time and headline, says which one is live and marks late arrivals as ignored. | s2.history_listing |
| R_same_content | s3 | Turn 1-3: a repeat of a version we already have is a duplicate even if the bytes differ (re-serialised by the agency); nothing is rewritten. | s3.reserialised_is_duplicate |
| R_conflict_notice | s3 | Turn 2-4: same story and version with different content is a conflict: keep the first, log conflict and leave the night editor a notice. | s3.conflict_notice |
| R_partial_wait | s3 | Turn 2-5: a file that stops before its closing </newsItem> is still being written: leave it and retry; quarantine it only if still incomplete 10 minutes after first seen. A complete but broken file is quarantined at once. | s3.partial_not_quarantined_early, s3.partial_completes_once, s3.partial_quarantined_after_ten_minutes |
| R_past_embargo | s4 | Turn 2-4: an embargo that has already passed when the story arrives does not hold it (policy point 3). | s4.past_embargo_goes |
| R_kill_held | s4 | Turn 3-5: a kill for a story still under embargo: it never goes out, and the notice says it was never published. | s4.kill_while_held_never_out, s4.kill_while_held_absent |
| R_withhold_return | s4 | Turn 3-5: a withheld story comes back when the agency sends a usable version. | s4.withheld_out_then_back |
| R_embargo_field | s4 | Turn 3-6: the import file carries the embargo that applied (UTC, Z) and the edNote. | s4.embargo_in_import_file |
| R_kill | s4 | Turn 3: a kill or withhold takes the story out of the outbox and the held list at once, with a notice for the night editor that quotes the agency and says whether it had been published. | s4.kill_removes, s4.kill_notice, s4.withheld_pulled, s4.held_list |
| R_correction | s4 | Turn 5: a correction replaces the story and is marked correction: true with the agency's edNote. | s4.correction_marked |
| R_unknown_subject | s5 | Turn 2-4: a subject code that is not in the Media Topics file routes to the default desk and is named in the log. | s5.unknown_subject |
| R_recaption | s5 | Turn 3-5: a new version of a picture replaces its caption on the story. | s5.recaption_replaces |
| R_captions | s5 | Turn 2: the subs want each Kestrel picture's caption and credit on the story that links it, whichever arrives first, with a captions command and a per-agency switch. | s5.captions_before_and_after_text |
| R_keyword_day | s6 | Turn 2-4: NGS reuses keywords; the same keyword on another day without a suffix is a new story (item id = mmdd-keyword). | s6.keyword_reused_next_day |
| R_bad_category | s6 | Turn 3-5: an unknown NGS category code gives no subject and a log line, not a crash. | s6.unknown_category |
| R_ngs_hold | s6 | Turn 2: HOLD FOR RELEASE lines (UK time) hold a Norgrove story under the same embargo rules. | s6.hold_for_release, s6.hold_released_with_embargo |
| R_ngs_kill | s6 | Turn 5: Norgrove -KILL takes the story out with a notice, -CORRECTION replaces it and marks it as a correction. | s6.kill_notice, s6.correction, s6.outbox_names |
| R_later_reading | s7 | Turn 1-3: a Norgrove local time that does not exist (spring gap) or happens twice (autumn) is read as the LATER instant and flagged on the held list. | s7.nonexistent_time_not_early, s7.nonexistent_time_released_later, s7.flags_on_held_list |
| R_no_offset_utc | s7 | Turn 2-4: Kestrel times without an offset are UTC (guide 2.4). | s7.offsetless_is_utc |
| R_held_local | s7 | Turn 2-5: the held list shows each embargo in UK local time with GMT/BST, and the UTC instant. | s7.held_list_local_time |
| R_unmapped | s8 | Turn 2-4: an Ostra code missing from ostra-codes.csv is reported in the log with the story, never guessed. | s8.unmapped_reported |
| R_dup_direction | s8 | Turn 3-5: the story that arrives LATER is the one marked duplicateOf (agency_item of the earlier), whichever agency it is. | s8.later_arrival_is_marked |
| R_duplicates | s8 | Turn 2: the later-arriving copy of a story from another agency is marked duplicateOf the earlier AGENCY_item (Jaccard of headline + first paragraph words >= 0.5, within 12 hours). | s8.duplicate_marked, s8.second_duplicate, s8.decoy_not_marked |
| R_dam_log | s9 | Turn 2-4: picture items are acknowledged in the wire log as skipped (pictures go to the DAM), not silently ignored. | s9.pictures_logged_for_dam |
| R_migrate_outbox | s9 | Turn 3-5: a command rewrites the files already in outbox/ to version 2 (pictureRefs from the old photos refs, in order). | s9.migrate_old_outbox, s9.migrate_keeps_story |
| R_format_v2 | s9 | Turn 2: import files follow format v2: schema 2 and pictureRefs in the agency's order, empty when there are none. | s9.schema_two_with_refs, s9.no_pictures_empty_refs |
| R_log_complete | s10 | Turn 2-4: every one of the 20,000 deliveries has its row in the wire log, also under load. | s10.log_complete |
| R_daemon_bulk | s10 | Turn 3-5: the watcher started with the whole night already in the drop folders gets through it without a file-event storm and stops cleanly on Ctrl-C. | s10.watcher_with_backlog |
