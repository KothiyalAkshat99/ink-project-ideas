# slugline rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_byte_identical | s1 | Stretch: two renders of one script are byte-identical, and /Info Title comes from the title page or the file stem. | s1.render_byte_identical |
| R_crlf_bom | s1 | Turn 7: Dev writes on Windows; a script with CRLF line endings and a UTF-8 BOM must read exactly like the same script with LF. | s1.crlf_bom_reads_the_same |
| R_page_breaks | s1 | Turn 3: the === lines in her draft are explicit page breaks and must start a new page (printing nothing). | s1.explicit_page_breaks |
| R_page_number_dot | s1 | Turn 5: page numbers carry a trailing dot (12.), top right, from page 2. | s1.page_number_dot |
| R_centred_lyrics | s1 | Turn 3: centred text (>THE END<) is centred on the text line, lyrics (~) print at the action indent, and >CUT TO: without the closing < stays a transition. | s1.centred_text, s1.lyrics_and_forced_transition |
| R_scene_csv | s1 | Turn 8: a CSV of the scenes with their start page, and a per-page CSV (page, first and last line, scenes on the page). | s1.v1_scenes_listed |
| R_break_reasons | s2 | Turn 4: the pages CSV gets a column saying why each page breaks where it does (one stated code per page). | s2.break_reason_column |
| R_cross_scene_contd | s2 | Turn 1 (option): an option carries the automatic (CONT'D) across a scene break when the same character ends one scene and opens the next. | s2.contd_cross_scene_option |
| R_lint | s2 | Stretch: slugline lint lists cues with no dialogue, headings that are neither INT./EXT. nor forced, and transitions not ending in TO:. | s2.lint_traps |
| R_emphasis | s3 | Turn 6: underscore emphasis prints underlined, *italic*/**bold** print in the Courier style, escaped \* prints a literal asterisk. | s3.emphasis_markers_not_printed |
| R_notes_report | s3 | Turn 3: a notes list of every [[note]] with its scene and page, and a scene commented out with /* */ does not exist for numbering. | s3.notes_list_edge, s3.boneyard_scene_not_numbered |
| R_numbers_left_only | s3 | Turn 4: an option prints scene numbers on the left only (the office printer cuts the right side). | s3.numbers_left_only |
| R_unclosed_warning | s3 | Stretch: an unclosed [[ or /* gives a warning naming the line where it opens. | s3.unclosed_warnings |
| R_eighths_decimal | s4 | Stretch: --eighths decimal shows 1 3/8 as 1.375. | s4.eighths_decimal |
| R_min_eighth | s4 | Turn 5: Kasia wants every scene under 1/8 to count as 1/8 (industry norm). | s4.min_one_eighth |
| R_page_shares | s4 | Turn 4: a strip view in the pages CSV: the scenes on each page with their eighths. | s4.page_shares |
| R_dn_inherit | s5 | Turn 4: LATER, MOMENTS LATER and CONTINUOUS inherit day/night from the previous scene of the same location (else the previous scene); Kasia needs D or N. | s5.dn_inherited |
| R_location_filter | s5 | Turn 5: any report can be filtered to one location (e.g. HARBOUR, which is not HARBOUR WALL). | s5.harbour_filter |
| R_one_liner | s5 | Turn 6: a one-liner: scenes grouped by location then day/night with total eighths per group, quick even on the 131-page feature. | s5.one_liner_feature_fast |
| R_lock_stable | s6 | Turn 8: a render never rewrites the lock file and locking the same draft twice gives a byte-identical file. | s6.lock_file_stable |
| R_lock_status | s6 | Stretch: lock --status prints lock date, current and next colour, A-page count and OMITTED count. | s6.lock_status |
| R_pink_only | s6 | Turn 5: pink pages show only the pink asterisks, not the old blue ones. | - |
| R_revised_pages_pdf | s6 | Turn 4: just the revised pages as one PDF for the crew; a completely cut page keeps its number as omitted. | - |
| R_fdx_round_trip | s7 | Turn 7: fdx -> fountain -> fdx keeps every paragraph (Final Draft must not report big changes). | s7.round_trip_keeps_scenes |
| R_fdx_title_page | s7 | Turn 4: the title page is carried both ways between Fountain keys and the FDX TitlePage. | s7.title_page_both_ways |
| R_fdx_without_notes | s7 | Turn 6: leave her own notes out of the broadcaster's FDX. | s7.export_without_notes |
| R_cast_delta | s8 | Turn 3: which characters came in or dropped out between drafts, with the per-character scene-count change. | s8.cast_delta |
| R_compare_speed | s8 | Turn 8: comparing two full drafts must take seconds, not minutes. | s8.compare_fast |
| R_moved_from | s8 | Stretch: a moved_from column for moved scenes. | s8.moved_from |
| R_ep_report | s8 | Turn 4: the exec producer reads on paper: a PDF report from slugline's own PDF writer showing the changed words (deleted struck through, inserted underlined). | s8.report_pdf_escaping, s8.report_pdf_words |
| R_compare_summary | s8 | Turn 4: a summary block: page count change and how many scenes were new, cut, moved and changed. | s8.summary_counts |
| R_a4_pages_map | s9 | Stretch: pages --map a4 lists the Letter labels each A4 sheet carries. | - |
| R_remove_cross_scene | s9 | Turn 1 (remove): the automatic (CONT'D)-across-scenes option is dropped; asking for it gives a helpful message, and old settings files that set it still render. | s9.cross_scene_option_removed |
| R_actor_sides | s10 | Stretch: per-actor sides (--actor SAFIYA) keep only that actor's scenes. | s10.actor_sides |
| R_two_up | s10 | Turn 3 (outside, from Kasia): the 2nd AD wants sides half size, two pages to a landscape sheet, locked labels kept. | s10.two_up_landscape |
| R_week_run | s10 | Turn 5: sides for days 7-11 in one run, one PDF per day, and a 300-page script still renders quickly. | s10.week_in_one_run, s10.big_script_fast |

Specs per session: s1 16, s2 10, s3 11, s4 8, s5 7, s6 7, s7 8, s8 9, s9 6, s10 8
