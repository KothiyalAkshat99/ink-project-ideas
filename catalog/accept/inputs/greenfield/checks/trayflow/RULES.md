# trayflow rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_cancelled | s1 | Turn 2-3: rows with Status CANCELLED in Colne's export are not cases and are not counted. | s1.cancelled_not_counted |
| R_van_rule | s1 | Turn 3-4: each use must catch the latest van whose arrival (departure + travel) is no later than planned start - set-up minutes; trays per site per van. | s1.van_loads |
| R_unknown_proc | s1 | Turn 4-5: a list row whose procedure code the mapping does not know is reported with its file and line, not silently dropped. | s1.unknown_procedure_line |
| R_bad_rows | s1 | Turn 4-6 (hunt): rows with an impossible start time or a date other than the planning day are reported, not planned. | s1.bad_rows_reported |
| R_pack_split | s2 | Turn 2-3: pack minutes in the workload are split by competency (general, orthopaedic, ophthalmic). | s2.pack_minutes_by_competency |
| R_min_loads | s2 | Turn 4: the workload gives the minimum number of washer loads and steriliser loads (total units / capacity, rounded up). | s2.minimum_loads |
| R_ties | s3 | Turn 2-3: queue ties go to the set waiting longest, then barcode order; among free packers the lowest staff code. | s3.coverage, s3.plan_ready_times |
| R_worklists | s3 | Turn 4: a work list per packer per shift (sets in start order) for the shift leads. | s3.packer_worklists, s3.hips_packed_at_night |
| R_report_cases | s3 | Turn 6: the plan report names every missed, late and short case with its tray. | s3.report_names_cases |
| R_p7_only | s4 | Turn 2: the steriliser loads are listed with their sets and program; trays of 10 kg and over only on ST3, and such a load runs the extended cycle. | s4.heavy_loads_on_st3, s4.hip_p7_and_cooling |
| R_show | s5 | Turn 2: `show SET` answers from the saved plan (ready time of the set). | s5.show_late_return |
| R_unknown_barcode | s5 | Turn 4 (hunt): a status row with a barcode the unit does not own is reported with that barcode. | s5.unknown_barcode |
| R_readonly | s6 | Turn 2: what-ifs never change the saved plan. | s6.saved_plan_untouched |
| R_compare | s6 | Turn 4: one comparison table, each scenario (machine down, late van, extra list) next to the saved plan: ok, late, missed, shortfall. | s6.compare, s6.van_delay_lates |
| R_bad_scenario | s6 | Turn 5 (hunt): a scenario naming a machine the unit does not have stops with that machine's name. | s6.unknown_machine |
| R_kelsall_short | s7 | Turn 3: Kelsall uses that no set can reach in time are shortfall (a returning set never claims a use whose van has gone). | s7.hand_shortfall |
| R_at_risk | s8 | Turn 3: flag ok / at risk / missed per loan tray from the latest and earliest arrival. | s8.loan_status, s8.acet_at_risk |
| R_no_window | s8 | Turn 4: a manifest line without a delivery window is refused, naming the tray. | s8.no_window_refused |
| R_totals | s9 | Turn 3: the report ends with totals per status and per site. | s9.tender_totals |
| R_same_bytes | s9 | Turn 4: two runs on the same inputs give byte-identical output. | s9.repeatable |
| R_no_names | s10 | Turn 2: no staff names anywhere in plans, reports or exports. | s10.no_names |
| R_roster_notice | s10 | Turn 3: an old roster file still plans (benches in staff-code order) with a notice that names are dropped. | s10.old_roster_notice |
