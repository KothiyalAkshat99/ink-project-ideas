# adjusterdesk rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_bad_record | s1 | Turn 4: a Northgate record that cannot be read (bad date) is reported with its line number and the rest of the file is imported. | s1.bad_record |
| R_states | s1 | Turn 5: a case steps new → contacted → visited → reported → closed, one step at a time with its time; it cannot be marked visited before it was contacted. | s1.state_order |
| R_leave | s1 | Turn 6: districts of an adjuster on leave go to that adjuster's backup from firm/adjusters.csv. | s1.leave_backup |
| R_scotland | s2 | Turn 2: each contract names its bank-holiday calendar; Northgate counts business days on Scottish holidays (Easter Monday is a working day). | s2.scottish_calendar |
| R_pause | s2 | Turn 3: the report clock stops while the adjuster is awaiting documents from the policyholder. | s2.pause_honoured |
| R_diary_script | s2 | Turn 4: the diary screen can run from a key script and dump its screen, for his regression tests. | s2.diary_dump |
| R_signoff | s3 | Turn 3: recommendations above an adjuster's authority wait in a list until a partner signs them off; only then the reserve changes. | s3.pending |
| R_history | s3 | Turn 4: the reserve history of a case: initial, each revision with who, when and why, and the sign-off. | s3.history |
| R_costs | s3 | Turn 5: time and expenses per case from the timesheet export. | s3.costs |
| R_held | s4 | Turn 2: an instruction whose peril code has no mapping is held (not a case) and named with its code until the mapping is added. | s4.held_unmapped |
| R_flags | s4 | Turn 4: instruction flags such as a vulnerable-customer marker show on the case. | s4.vulnerable |
| R_interim | s5 | Turn 3: every 30 days the fee run raises an interim fee note on each open case with time on it (his note notes/interim_fees.txt). | s5.interim |
| R_vat | s5 | Turn 4: VAT at the scale's rate on fee plus disbursements, shown per note. | s5.vat |
| R_pause_settings | s6 | Turn 3: pause start, end and minimum are settings in each contract file, not code; Harbourline keeps its own rule. | — |
| R_ngm_fixed | s7 | Turn 2: Northgate's return is fixed-width with amounts in pence, per its layout file. | s7.ngm_fixed |
| R_cwu_layout | s7 | Turn 3: Calder & Wye's return uses semicolons, UK dates and a decimal comma. | s7.cwu_layout |
| R_manual_interim | s8 | Turn 3: a manual interim request on one case, with a reason, only where the client's terms allow it (Northgate). | s8.manual_ngm, s8.manual_hbl_refused |
| R_diff | s9 | Turn 3: a diff of a client's terms between two dates. | s9.diff |
| R_timing | s10 | Turn 2: the diary can print how long it took to open (a --timing line in milliseconds); with the whole history loaded it stays under 300 ms. | s10.diary_fast |
| R_archive | s10 | Turn 4: closed instruction years are archived to one file per year and stay searchable. | s10.import_time, s10.search |

Specs per session: s1 10, s2 7, s3 6, s4 7, s5 7, s6 5, s7 5, s8 5, s9 4, s10 6 (total 62).
