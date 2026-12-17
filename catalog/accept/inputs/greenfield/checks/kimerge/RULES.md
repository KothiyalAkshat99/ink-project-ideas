# kimerge rule ids used by the check specs

From the `rules:` maps of s<N>.yaml. A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_nets | s1 | Turn 3: `--nets` (docs/SHOW.md, Nets). | s1.nets, s1.nets_blink |
| R_sch | s1 | Turn 4: schematics (docs/SHOW.md, Schematic). | s1.sheet, s1.sheet_blink |
| R_map | s1 | Turn 5: `--map` (docs/SHOW.md, Map). | s1.map, s1.map_blink |
| R_tracks | s2 | Turn 3: `--tracks` (docs/TAKE.md, With tracks). | s2.tracks, s2.stage |
| R_again | s2 | Turn 4: `--at` and `--as` (docs/TAKE.md, Again, somewhere else). | s2.put_down, s2.somewhere |
| R_settle | s3 | Turn 3: `kimerge settle` (docs/MERGE.md, Settle). | s3.answers, s3.theirs, s3.base, s3.open |
| R_two | s4 | Turn 3: two R9, on both files the same (docs/SCHEMATIC.md, Two R9). | s4.two, s4.two_board, s4.two_ways |
| R_rules | s4 | Turn 4: kimerge.rules (docs/SCHEMATIC.md, Rules). | s4.rules, s4.rules_clean |
| R_tracks | s5 | Turn 3: the lines about tracks and zones (docs/WORDS.md, Tracks). | s5.all_power, s5.all_wild1, s5.all_whole, s5.all_wild3 |
| R_rest | s5 | Turn 4: drawing, title and settings (docs/WORDS.md, The rest). | s5.all_rev4, s5.all_week |
| R_recheck | s6 | Turn 3: `kimerge recheck` (docs/RECHECK.md, Recheck). | s6.january, s6.other, s6.back, s6.clean |
| R_pending | s6 | Turn 4: `kimerge pending` (docs/RECHECK.md, What is still open). | s6.pending, s6.pending_none |
| R_sheets | s7 | Turn 3: schematics (docs/KICAD8.md, Schematics). | s7.sheet, s7.sheet_two, s7.sheet_show |
| R_back | s7 | Turn 4: `kimerge back` (docs/KICAD8.md, Back to 7). | s7.back, s7.back_sheet, s7.back_datasheet, s7.back_seven, s7.back_no |
| R_again | s8 | Turn 3: what is settled stays settled, aloud (docs/REBASE.md, Settled already). | s8.again, s8.again_wild, s8.again_8, s8.cat |
| R_forget | s8 | Turn 4: `kimerge forget`. | s8.forget, s8.forget_all |
| R_light | s9 | Turn 3: `KIMERGE_LIGHT` and what is on the disk then (docs/BROKEN.md, Light goes). | s9.light_merge, s9.light_clean, s9.light_settle |
| R_check | s9 | Turn 4: `kimerge check` (docs/BROKEN.md, Again, for the hook). | s9.check, s9.check_broken |
| R_small | s10 | Turn 3: the small map (docs/SCREEN.md). | s10.map |
| R_write | s10 | Turn 4: `w`, with open ones and at the end. | s10.saved, s10.saved_file, s10.done, s10.wild |
