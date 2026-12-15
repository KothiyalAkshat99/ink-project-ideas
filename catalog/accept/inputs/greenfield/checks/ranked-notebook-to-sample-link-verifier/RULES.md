# ranked-notebook-to-sample-link-verifier rule ids used by the check specs

Hand-written from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_double_scans | s1 | Turn 4 (add): the vials scanned twice in the intake list are listed as double scans. | s1.double_scans |
| R_unmatched_notes | s2 | Turn 4 (M): after the vial lines, the notes no vial matched, then counts per status. | s2.notes_without_vial |
| R_same_twice | s2 | Turn 5 (T): the same files give the same output, run after run. | s2.same_twice |
| R_refuse_bad_pick | s3 | Turn 5 (add): a decision naming a vial that is not a candidate of the note, or a vial already picked, is refused with a message and the note stays held. | s3.refuse_bad_pick |
| R_piped_answers | s3 | Turn 2 (add): the review takes answers piped in, one line per held note (the candidate number, or h to hold). | s3.piped_answers |
| R_decisions_file | s3 | Turn 5 (add): a decisions file (CSV note_key,choice) is replayed in place of the questions; saved choices show as reviewed. | s3.decisions_file |
| R_print_offset | s4 | Turn 3: print the offset found and the waypoints (anchors) it came from. | s4.offset_and_anchors |
| R_both_times | s4 | Turn 2 (add): vial lines from the reset clock show the original stamp, the inferred time and a "clock reset, inferred" flag. | s4.inferred_time, s4.flagged_inferred |
| R_status_counts | s6 | Turn 4 (add): counts per status at the end of the report, missing and discarded counted apart. | s6.status_counts |
| R_discarded_returned | s6 | Turn 3 (add): a vial in the discard log that came back stays linked and is flagged "discarded but returned". | s6.discarded_but_returned |
| R_local_display | s7 | Turn 3 (M): every note time in the output is shown in Chile local time with its offset. | s7.local_times |
| R_withheld_reasons | s8 | Turn 4 (add): the withheld list is its own file with one reason per vial (consent no, consent pendiente, flag). | s8.withheld_list |
| R_damaged_log | s9 | Turn 3 (reliability): a damaged last line of the decision log is skipped with a warning and the answers before it still count. | s9.damaged_log |
| R_replay_stale | s9 | Turn 4 (add): on a corrected export a saved decision counts only if its note is still held and the vial is still a free candidate; otherwise it is reported as stale and the note is worked out again. | s9.replay_on_reexport |
| R_remarks | s10 | Turn 5 (add): occurrenceRemarks says how each vial was linked (exact, partial, reviewed, time inferred). | s10.remarks |
| R_readme | s10 | Turn 8 (wrap): a README for next season's technician: load, link, review, export. | s10.readme |
| R_register | s10 | Turn 2 (add): the Darwin Core occurrence register, one row per released vial, columns per the collection manager's mapping. | s10.dwc_rows, s10.inferred_and_night_dates, s10.header_terms, s10.excluded |
| R_unresolved | s10 | Turn 4 (add): vials that cannot be resolved go to their own CSV with the reason. | s10.unresolved |

Specs per session: s1 7, s2 8, s3 8, s4 5, s5 4, s6 4, s7 4, s8 5, s9 4, s10 9
