# redline rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_ignore_whitespace | s1 | Turn 5: lawyers dislike whitespace-only and tab-only changes: a switch that hides them. | s1.ignore_whitespace |
| R_author_date | s1 | Turn 8: tracked changes must carry Sofia's name as author and a proper revision date. | s1.author_on_changes |
| R_exit_codes | s1 | Turn 6: exit codes for her shell loop: 0 no changes (the CSV has only its header), 1 changes, 2 an error with one line on stderr. | s1.identical_exit_0, s1.changed_exit_1, s1.missing_file_exit_2 |
| R_text | s1 | Turn 4: a text command prints any .docx, and a redline as accepted or as the original. | s1.accepted_is_new_lease_local2, s1.original_is_old_lease_local2, s1.accepted_is_new_lease_rent, s1.original_is_old_lease_rent, s1.accepted_is_new_lease_deposit, s1.original_is_old_lease_deposit, s1.accepted_is_new_lease_city, s1.original_is_old_lease_city, s1.accepted_is_new_lease_delete, s1.original_is_old_lease_delete, s1.accepted_is_new_lease_empty, s1.original_is_old_lease_empty |
| R_csv | s1 | Turn 2: a CSV of what changed beside the redline, one row per changed paragraph. | s1.csv_rows_lease_delete, s1.csv_rows_lease_empty, s1.csv_rows_lease_city |
| R_value_deltas | s2 | amount, date and percentage changes show old value, new value and the difference (Spanish number format) | s2.amount_delta, s2.dates_and_percent |
| R_clause_filter | s2 | a lawyer responsible for some clauses gets a summary limited to them (7 means 7, 7.x and 7.x(y)) | s2.clause_filter_7, s2.clause_filter_7_11 |
| R_table_summary | s3 | table changes appear in the summary labelled by row name, prices with the % difference | s3.price_delta |
| R_ignore_formatting | s4 | Turn 4: a switch that hides formatting changes for the partner who only reads wording. | s4.ignore_formatting |
| R_paragraph_format | s4 | Turn 5: paragraph-level changes (alignment, indent, heading style) are tracked as formatting changes too. | s4.paragraph_format_tracked |
| R_no_moves | s5 | a switch showing moves as plain delete plus insert for the lawyer who dislikes Word's move markup | s5.no_moves_switch |
| R_stale_refs | s6 | Turn 5: after renumbering, typed references now pointing to the wrong clause, and field references whose target is gone. | s6.stale_typed_ref, s6.valid_refs_not_flagged, s6.broken_ref_field |
| R_against_rejected | s7 | Turn 5: an option to compare against their draft with their changes rejected. | s7.against_rejected |
| R_comments_csv | s7 | Turn 4: their comments as a CSV by clause (author, clause, anchored text, comment). | s7.comments_csv |
| R_open_changes | s7 | Turn 4: a list of their still-open tracked changes (author, kind, clause). | s7.open_changes_listed |
| R_untracked | s7 | Turn 5: an edit they made without tracking it stands out in the summary. | s7.untracked_edit_flagged |
| R_unused_terms | s8 | terms defined but never used are listed too | s8.unused_terms |
| R_endnotes_footers | s8 | endnotes and footers get the same treatment as footnotes and headers | s8.endnote_redlined, s8.footer_in_summary |
| R_terms_report | s8 | Turn 2: a defined-terms report: terms added, removed and redefined, and terms used but never defined. | s8.terms_report, s8.terms_added_removed |
| R_odd_files | s9 | Turn 3: files from outside the firm: a .docx without styles/numbering, an Excel file renamed, a tiny zip that unpacks to gigabytes. | s9.broken_lista_de_precios_cliente, s9.hostile_oferta_comprimida, s9.minimal_docx |
| R_stats | s9 | Turn 6: a --stats line showing paragraphs, tokens, changes and where the time goes. | s9.stats_line |
| R_whitespace_removed | s9 | Turn 5: the switch that hides whitespace-only changes goes, because it hid a real one; scripts that still pass it fail with a message saying it was removed. | s9.whitespace_switch_removed |
| R_unreadable | s9 | Turn 3: a file it can't read (old .doc, truncated, password-protected, crafted by an unknown sender) ends in one clear line and exit code 2. | s9.broken_contrato_arrendamiento_antiguo, s9.broken_lease_from_email, s9.broken_spa_protegido, s9.hostile_unknown_sender_offer, s9.hostile_unknown_sender_offer2 |
| R_bad_file_continues | s10 | one bad file must not stop the closing run; it gets status error | s10.bad_file_does_not_stop |
| R_pairing_file | s10 | odd names are paired by hand from a small pairing file; a line naming a missing file is reported, not fatal | s10.pairing_file |
| R_windows | s10 | Lucía runs it on the office Windows PC offline: wheels, colorama, cp1252 console, .bat | s10.cp1252_console, s10.colorama_marker, s10.windows_wheels_resolve, s10.readme_windows |

Specs per session: s1 26, s2 8, s3 13, s4 9, s5 7, s6 9, s7 11, s8 8, s9 14, s10 11 (total 116).
