# legible rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_reshoot | s1 | Turn 2 (B?): a re-shot mark (P08 hit the case glass first) - the later shot wins. | s1.reshot_row_wins |
| R_row_report | s1 | Turn 4: rows the tool cannot use (plain distance mode, no tilt) are skipped and named. | s1.plain_distance_row_reported |
| R_install_list | s1 | Turn 5 (add): cross-check the measured centre heights against the installation list (> 2 cm). | s1.install_list_mismatch |
| R_repeatable | s2 | Turn 5: the same photo always gives the same scale (no random sampling, stated). | s2.same_twice |
| R_title_x | s3 | Turn 4 (M): x-height of the title too, not only its capitals. | s3.title_x_lectern |
| R_tolerance | s4 | Turn 6 (T): a stated tolerance; labels printed as designed are not flagged. | s4.no_false_mismatch |
| R_print_check | s4 | Turn 3: a print check compares the design with the photo measurements per label and names the labels printed at the wrong size. | s4.print_scale_found |
| R_source_named | s5 | Turn 4 (add): every verdict says whether the letter height came from a photo or from the design file. | s5.design_fallback_named |
| R_unknown_mark | s6 | Turn 3 (B?): an obstruction for a mark that does not exist (P21) is warned about, not ignored. | s6.unknown_mark_warned |
| R_tilted | s7 | Turn 4 (M): a photo taken at an angle is corrected with the card's perspective, precision widened. | s7.tilted_rectified |
| R_unchanged | s8 | Turn 3 (Q/M): changes under a stated noise threshold (a few mm) count as unchanged. | s8.unchanged_same |
| R_print_100 | s9 | Turn 4 (M): the reprinted mirror label is evaluated at 100 % (the revised artwork is not printed yet: design sizes). | s9.print_corrected |
| R_attribution | s9 | Turn 5: for every viewpoint whose verdict changes, which change did it: the artwork or the position. | s9.fixed_by_artwork, s9.fixed_by_position |
| R_all_metadata | s10 | Turn 4 (add+Q): strip all camera metadata from the crops (make, model, serial, owner), not only GPS. | s10.serial_stripped |

Specs per session: s1 10, s2 6, s3 7, s4 6, s5 6, s6 5, s7 6, s8 5, s9 5, s10 5
