# mboxer rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_summary | s1 | Turn 4: a short summary per source file or folder: how many mails, oldest and newest date. | s1.summary_counts, s1.summary_dates |
| R_flags | s1 | Turn 8: the Maildir read/replied/flagged state shows as a column in the list. | s1.maildir_flags |
| R_since_until | s1 | Turn 10: list only one year's mail with --since and --until, both days included. | s1.since_until_2015 |
| R_history | s2 | Turn 3: a history of import runs: when, which source, how many new, already there and broken; a cut-off mail counts as broken. | s2.import_history, s2.truncated_reported |
| R_verify | s2 | Turn 4: a verify command re-checks every stored mail against its record and changes nothing. | s2.verify_clean, s2.verify_detects_flip, s2.verify_readonly |
| R_doubles | s2 | Turn 6: a doubles listing: each mail found more than once, with all the places it came from. | s2.doubles_groups |
| R_charset_report | s3 | Turn 3: a charset report: claimed charset vs what was used to decode, with counts | s3.charset_report, s3.receptie_no_label_counted |
| R_attachments | s3 | Turn 5: an attachment listing (mail, decoded file name, size, sha256, type); files stored once by hash | s3.attachment_listing, s3.attachment_store_unique, s3.top_form |
| R_outline | s3 | Turn 6: show prints the MIME outline of a mail | s3.outline_missing_boundary |
| R_skipped | s4 | Turn 3: non-mail files in the export are skipped and listed with a reason | s4.skipped_files |
| R_labels | s4 | Turn 5: Outlook folder names map to the existing labels; project sub-folders keep their own | s4.labels |
| R_identity_explained | s4 | Turn 6: every doubles group names the rule that joined it | s4.rule_named |
| R_count | s5 | a count-only mode whose count equals the listed rows | s5.count_01, s5.count_02, s5.count_03, s5.count_04, s5.count_05, s5.count_06, s5.count_07, s5.count_08, s5.count_09, s5.count_10, s5.listing_matches_count, s5.scans_not_merged |
| R_waiting | s6 | Turn 4: a waiting-for-reply list as of a reference date | s6.waiting_list |
| R_person_filter | s6 | Turn 3: the conversation overview filtered by a person's address | s6.person_filter_ayse |
| R_overview | s6 | Turn 3: an overview of all conversations, one line each, with subject, number of mails, people, first and last date. | s6.conversations |
| R_checksums | s7 | Turn 3: a sha256 checksum file for the whole package | s7.checksums_pass |
| R_roles | s7 | Turn 4: a per-year/per-role count table | s7.role_table |
| R_paging | s8 | Turn 5: result paging (--limit/--offset) in a stable order | s8.paging |
| R_index_status | s8 | Turn 3: an index status command | s8.index_status |
| R_retention_summary | s9 | Turn 2: a dry-run summary per year and per folder label | s9.retention_by_year |
| R_erase_preview | s9 | Turn 4: an erase preview with held mails listed as kept | s9.erase_preview |
| R_hold_report | s9 | Turn 7: a hold report per held person | s9.hold_report |
| R_erase | s9 | Turn 4: complete erasure of a person: nothing left in the archive folder except what the hold list protects, and a re-import does not bring the mails back. | s9.erased_ids_gone, s9.attachment_files_gone, s9.no_resurrection |
| R_person_view | s10 | Turn 4: a terminal person viewer (and its scriptable twin) with a summary at the top | s10.person_summary, s10.viewer_scripted, s10.viewer_bad_pick, s10.control_chars_escaped |

Specs per session: s1 9, s2 8, s3 7, s4 6, s5 12, s6 4, s7 6, s8 7, s9 7, s10 7 (total 73).
