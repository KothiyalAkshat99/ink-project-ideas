# yardplan rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_check_digit | s1 | Turn 8 (support): every container number is checked against its ISO 6346 check digit and a bad one is reported, also when the gate clerk never corrected it. | s1.uncorrected_number |
| R_odd_rows | s1 | Turn 4: a report on the export's odd rows: rows sent twice (skipped), corrected numbers, boxes booked out that are not in the yard. | s1.resent_rows, s1.double_exit, s1.corrections |
| R_rule_breaks | s1 | Turn 3: every break of yard/STACKING_RULES.md is listed with box, slot and R-number. | s1.rule_breaks |
| R_snapshot | s1 | Turn 7: the yard is saved as a snapshot (stock-take columns, time in the file name) that the next run starts from, and a box can be looked up in it. | s1.snapshot_roundtrip |
| R_first_free | s2 | Turn 3: first-free is a planner option exactly as yard/first_free.md describes it, set beside the planner's week. | s2.first_free_week, s2.test_yard_first_free |
| R_manual_move | s3 | Turn 6 (add): the supervisor enters a manual move in the bay view; it is checked against the rules and saved back into the snapshot. | s3.manual_move_refused, s3.manual_move_saved |
| R_joblist | s3 | Turn 3: the shift's next moves for a job list, with the digs each pickup needs and dug boxes put where no later pickup is buried. | s3.shift_digs |
| R_search | s3 | Turn 5: a box is looked up by its number at a given moment: its slot and how many boxes stand on it. | s3.find_buried |
| R_wagon_check | s4 | Turn 4: wagon numbers in the wagon lists are checked (UIC check digit) and a bad one is named. | s4.bad_wagon_number |
| R_rebooking | s4 | Turn 3 (B?): when a haulier rebooks, the latest booking wins from the moment it was made. | s4.rebooked_slot |
| R_wagonlists | s4 | Turn 4: the rail operator's wagon lists set the pickups of the train boxes, together with the truck bookings. | s4.fewer_digs_with_bookings |
| R_bad_scenario | s5 | Turn 4 (hunt): a what-if file naming a block the layout does not have is refused, naming it. | s5.unknown_block |
| R_late_train | s5 | Turn 3: a scenario can delay a train; the comparison shows the peak on site with its hour. | s5.late_train_peak |
| R_siding | s5 | Turn 4: a scenario can add a block; the comparison shows the ground positions. | s5.siding_positions |
| R_policy_typo | s6 | Turn 5: a policy file with a key it does not know is refused, naming the key. | s6.policy_typo |
| R_static_check | s6 | Turn 6: a check of the yard as it stands against a policy (Lipník's rules on the January yard). | s6.lipnik_check |
| R_first_free_policy | s6 | Turn 3: first-free is a policy file too; the file names the planner. | s6.first_free_as_policy |
| R_state_at | s7 | Turn 4: the yard as it stood at any moment of the year (time travel) without replaying from scratch each time. | s7.state_at |
| R_daily | s7 | Turn 5 (add): boxes on site at the end of every day of a period, for the operations manager. | s7.daily_boxes |
| R_year_plan | s7 | Turn 2: one planner run over 2026 takes under 30 seconds and plans no worse. | s7.year_replay_fast, s7.year_fewer_digs |
| R_reefer_plan | s9 | Turn 3: the planner keeps running reefers on powered positions, also after a dig; a reefer without a free socket waits at the genset and is listed. | s9.july_plan_powered, s9.july_fewer_digs, s9.test_rack_waits |
| R_history | s10 | Turn 3: the history of a box names every slot, the user and the time. | s10.who_moved |
| R_undo | s10 | Turn 4: a manual move can be undone; the undo is its own record. | s10.undo |
| R_old_saves | s10 | Turn 5: the old saves in state/ are converted, and the yard of each save can be looked at again. | s10.old_saves_latest, s10.old_saves_earlier |

Specs per session: s1 8, s2 6, s3 6, s4 6, s5 4, s6 6, s7 6, s8 5, s9 4, s10 6 (total 57)
