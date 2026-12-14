# yardplan rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_check_digit | s1 | Turn 5 (support): every container number is checked against its ISO 6346 check digit and a bad one is reported, also when the gate clerk never corrected it. | s1.uncorrected_number |
| R_odd_rows | s1 | Turn 3: a report on the export's odd rows: rows sent twice (skipped), corrected numbers, boxes booked out that are not in the yard. | s1.resent_rows, s1.double_exit, s1.corrections |
| R_manual_move | s3 | Turn 6 (add): the supervisor enters a manual move in the bay view; it is checked against the rules and saved back into the snapshot. | s3.manual_move_refused, s3.manual_move_saved |
| R_joblist | s3 | Turn 3: the shift's next moves for a job list, with the digs each pickup needs and dug boxes put where no later pickup is buried. | s3.shift_digs |
| R_wagon_check | s4 | Turn 4: wagon numbers in the wagon lists are checked (UIC check digit) and a bad one is named. | s4.bad_wagon_number |
| R_rebooking | s4 | Turn 3 (B?): when a haulier rebooks, the latest booking wins from the moment it was made. | s4.rebooked_slot |
| R_bad_scenario | s5 | Hunt: a what-if file naming a block the layout does not have is refused, naming it. | s5.unknown_block |
| R_policy_typo | s6 | Turn 5: a policy file with a key it does not know is refused, naming the key. | s6.policy_typo |
| R_static_check | s6 | Turn 6: a check of the yard as it stands against a policy (Lipník's rules on the January yard). | s6.lipnik_check |
| R_state_at | s7 | Turn 3: the yard as it stood at any moment of the year (time travel) without replaying from scratch each time. | s7.state_at |
| R_daily | s7 | Turn 4 (add): boxes on site at the end of every day of a period, for the operations manager. | s7.daily_boxes |

Specs per session: s1 8, s2 6, s3 6, s4 6, s5 4, s6 6, s7 6, s8 5, s9 4, s10 6 (total 57)
