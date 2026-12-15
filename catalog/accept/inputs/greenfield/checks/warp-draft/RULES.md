# warp-draft rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cell_size | s1 | Stretch: --cell N sets the pixel size of the PNG/SVG cells. | s1.cell_size |
| R_edit_undo | s1 | Turn 3: rethread one end (end 2 onto shaft 1) on a copy, see only that column change, and undo back to all sixteen cells. | s1.rethread_one_column, s1.undo_restores |
| R_why | s1 | Turn 3: why for one cell: which end, shaft, pick and treadle, what that treadle lifts, and which thread is on top. | s1.why_cell |
| R_colour_view | s1 | Turn 4: a colour view prints the code of the visible colour in each cell (the codes from her draft). | s1.colour_view |
| R_pictures | s1 | Turn 6: SVG and PNG pictures of the drawdown, 10 px per cell, no border, the PNG written by hand. | s1.png_valid_size, s1.svg_size |
| R_fix_recheck | s2 | Turn 5: fix the float in a copy of float-trap (treadle 1 also lifts shaft 3), re-check, undo to see it again. | s2.fix_clears_weft_floats |
| R_float_check | s2 | Turn 4: --check exits non-zero when any float is longer than her limit, for her pre-loom routine. | s2.check_fails_on_trap, s2.check_passes_practice |
| R_portable | s3 | Turn 5: the sheet and the next pick must be the same on another machine with no preferences (empty HOME). | s3.empty_home_same_sheet |
| R_stale_position | s3 | Turn 4: progress saved at pick 40, then the runner is shortened to 32 picks: the old place must be reported as stale, never silently mapped. | s3.stale_position_flagged |
| R_diff_cells_listing | s4 | Turn 6: diff-cells lists every changed cell by pick and end. | s4.diff_cells_lists_changes |
| R_editor_png | s4 | Turn 7: the editor exports its drawdown canvas as PNG, also without a window. | s4.editor_png |
| R_keep_unknown | s5 | Turn 4: sections it does not understand (PRIVATE ..., unknown ones) are kept when writing the WIF back. | s5.keep_unknown_sections |
| R_rounding | s7 | Turn 4: one decimal for lengths, two for widths. | - |
| R_top_n | s9 | Stretch: --top N lists the N longest floats, longest first. | - |

Specs per session: s1 12, s2 6, s3 4, s4 6, s5 9, s6 6, s7 4, s8 4, s9 3, s10 3
