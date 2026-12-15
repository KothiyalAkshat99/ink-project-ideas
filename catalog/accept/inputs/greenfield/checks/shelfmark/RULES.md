# shelfmark rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_subject | s1 | Turn 6: search by subject (650/651) and limited to one field | s1.subject_search, s1.field_title |
| R_record_view | s1 | Turn 5: a field-by-field view of one record | s1.record_view |
| R_search | s1 | Turn 4: search by title, author or ISBN words, same columns as the list | s1.search_accents, s1.search_umlaut, s1.search_isbn13, s1.isbd_trimmed |
| R_check_report | s2 | Turn 6: a report of ISBNs with a wrong check digit and the expected digit | s2.bad_check_digit |
| R_reason | s2 | Turn 4: a reason per double group | s2.reason_per_group |
| R_merge_undo | s2 | Turn 5: a merge that can be undone | s2.merge_undo |
| R_isbn_search | s2 | Turn 3: ISBN search with or without dashes, 10 or 13 digits, X included | s2.x_digit_valid |
| R_region | s2 | Turn 8: doubles in the county's 40,000-record file in under a minute | s2.region_speed |
| R_charsets | s3 | Turn 3: a per-charset import summary | s3.charset_summary |
| R_source | s3 | Turn 3: a source column and filter | s3.source_filter |
| R_export | s3 | Turn 4: the records go back to the county exactly as they came (ISO 2709) | s3.untouched_roundtrip, s3.untouched_bytes_equal |
| R_desk_mode | s4 | Turn 4: a menu-driven terminal desk mode for the volunteers (no commands to type) | s4.double_scan_refused, s4.desk_equals_script |
| R_lecteur_search | s4 | Turn 9: lecteur search by name, case- and accent-insensitive | s4.lecteur_search |
| R_old_loans | s4 | Turn 3: the current loans come in from the old Excel list, leading zeros and two-digit years read right | s4.excel_zeros, s4.two_digit_year |
| R_block | s5 | Turn 5: borrowing blocked from 2 € of unpaid fines | s5.block_at_2 |
| R_partial | s5 | Turn 5: partial payments | s5.partial_payment |
| R_phone | s5 | Turn 3: a list of holds to phone with numbers | s5.hold_fifo_phone |
| R_fines | s5 | Turn 2: fines of 0,10 € per day late for adults, none for children, at most 5 € per book | s5.adult_fine, s5.child_no_fine, s5.cap_5 |
| R_labels_csv | s6 | Turn 3: labels also emitted as CSV (sheet, row, col, lines) | s6.labels_csv_sheet |
| R_stickers | s6 | Turn 7: Code 39 barcode stickers for the torn labels | s6.torn_stickers |
| R_labels | s6 | Turn 3: spine labels on A4 sheets as a PDF | s6.labels_pdf_text |
| R_sets | s7 | Turn 3: sets (book + CD) lent together; incomplete return flagged | s7.set_incomplete |
| R_availability | s7 | Turn 4: search shows how many copies are in, n of m | s7.third_copy_availability |
| R_database | s7 | Turn 6: loans, reservations and fines move into the sqlite database with nothing lost | s7.migration_keeps_loans |
| R_overdue_speed | s7 | Turn 8: the overdue list answers at once on the library PC | s7.overdue_speed |
| R_month | s8 | Turn 4: a month listing of opening days | s8.july_listing, s8.sunday_exception |
| R_reminders | s8 | Turn 5: a pre-closure reminder list | s8.reminder_list |
| R_nouveautes | s9 | Turn 4: the 'nouveautés' list is removed; old settings that mention it get a message | s9.nouveautes_removed |
| R_restore | s10 | Turn 3: a restore command that brings a backup back and refuses damaged files | s10.backup_restore, s10.backup_while_desk_open, s10.damaged_backup_refused |
| R_health | s10 | Turn 5: a health check (foreign keys, schema version) | s10.health_orphan |
| R_import_speed | s10 | Turn 7: the 40,000-record regional file imports in seconds | s10.region_import_speed |

Specs per session: s1 9, s2 6, s3 7, s4 8, s5 7, s6 6, s7 6, s8 7, s9 6, s10 6 (total 68).
