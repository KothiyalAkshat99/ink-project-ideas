# shelfmark rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_subject | s1 | Turn 6: search by subject (650/651) and limited to one field | s1.subject_search, s1.field_title |
| R_record_view | s1 | Turn 5: a field-by-field view of one record | s1.record_view |
| R_search | s1 | Turn 4: search by title, author or ISBN words, same columns as the list | s1.search_accents, s1.search_umlaut, s1.search_isbn13, s1.isbd_trimmed |
| R_check_report | s2 | a report of ISBNs with a wrong check digit and the expected digit | s2.bad_check_digit |
| R_reason | s2 | a reason per double group | s2.reason_per_group |
| R_merge_undo | s2 | a merge that can be undone | s2.merge_undo |
| R_charsets | s3 | a per-charset import summary | s3.charset_summary |
| R_source | s3 | a source column and filter | s3.source_filter |
| R_desk_mode | s4 | Turn 4: a menu-driven terminal desk mode for the volunteers (no commands to type) | s4.double_scan_refused, s4.desk_equals_script |
| R_lecteur_search | s4 | Turn 9: lecteur search by name, case- and accent-insensitive | s4.lecteur_search |
| R_block | s5 | borrowing blocked from 2 € of unpaid fines | s5.block_at_2 |
| R_partial | s5 | partial payments | s5.partial_payment |
| R_phone | s5 | a list of holds to phone with numbers | s5.hold_fifo_phone |
| R_labels_csv | s6 | labels also emitted as CSV (sheet, row, col, lines) | s6.labels_csv_sheet |
| R_stickers | s6 | Code 39 barcode stickers for the torn labels | s6.torn_stickers |
| R_sets | s7 | Turn 3: sets (book + CD) lent together; incomplete return flagged | s7.set_incomplete |
| R_month | s8 | a month listing of opening days | s8.july_listing, s8.sunday_exception |
| R_reminders | s8 | a pre-closure reminder list | s8.reminder_list |
| R_restore | s10 | a restore command that refuses damaged files | s10.backup_restore, s10.damaged_backup_refused |
| R_health | s10 | Turn 5: a health check (foreign keys, schema version) | s10.health_orphan |

Specs per session: s1 9, s2 6, s3 7, s4 8, s5 7, s6 6, s7 6, s8 7, s9 6, s10 6 (total 68).
