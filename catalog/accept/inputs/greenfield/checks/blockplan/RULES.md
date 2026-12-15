# blockplan rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_alternate_weeks | s1 | Turn 2-4: weeks odd/even follow the ISO week number; an alternating slot is two blocks, one per service. | s1.block_table, s1.alternating_slot_split |
| R_surgeon_cover | s1 | Turn 3-5: per surgeon block, minutes operated by the named surgeon vs cover by colleagues of the same service. | s1.surgeon_own_cover |
| R_bad_rows | s1 | Turn 4-6: case rows that cannot be used (unknown theatre, time out before time in) are listed with CaseRef and reason, the rest imported. | s1.bad_rows_named |
| R_72h_boundary | s2 | Turn 3: a release report per service: early- and late-released and picked-up minutes; released exactly 72:00 before the session start is early (out of the denominator); 71:59 is late. | s2.release_columns, s2.breast_72h_edge |
| R_dsu_bad_row | s3 | Turn 3: a DSU row whose time out is before its time in is reported by its Ref like the theatre-system rows. | s3.dsu_bad_row_reported |
| R_feature_check | s4 | Turn 4: a service that needs a theatre feature (VASC hybrid imaging, ORTH laminar flow, OPH microscope) is refused or warned in a theatre without it. | s4.feature_check |
| R_alternate_edit | s4 | Turn 3: editing one week-parity of an alternating slot keeps the other parity's owner. | s4.alternate_week_edit |
| R_grid_edit | s4 | Turn 3: blocks can be given to another service in the grid and the change is saved back to the template. | s4.edit_saved |
| R_compare_saved | s5 | Turn 3: scenarios are saved by name and two can be compared side by side per service. | s5.compare_saved |
| R_missing_out | s6 | Turn 5: a case with no out-of-theatre time is left out of the minutes and listed for data quality with its CaseRef. | s6.missing_out_listed |
| R_overrun | s6 | Turn 3: minutes a morning case takes from the afternoon list come off the afternoon owner's allocated time and are shown as lost to overrun (memo point 2). | s6.w15_table, s6.lost_to_overrun_breast |
| R_definitions_text | s7 | Turn 5: the product prints its metric definitions (raw and adjusted, turnover allowance, per-list cap). | s7.definitions_printed |
| R_adjusted | s7 | Turn 3: adjusted utilisation per service: raw plus a turnover allowance per changeover, capped per list, as the draft definitions say. | s7.adjusted_q1, s7.adjusted_capped_per_list |
| R_approved_immutable | s8 | Turn 5: an approved plan version cannot be edited; changes go into a new draft. | s8.approved_locked |
| R_plan_diff | s8 | Turn 3: the difference between two plan versions: sessions and hours per week gained or lost per service. | s8.diff_q1_q2 |
| R_old_template_note | s9 | Turn 5: an old template file with a surgeon column still loads; the column is ignored with a note saying so. | s9.old_template_loads_with_note |
| R_migrate_versions | s9 | Turn 3: the stored plan versions are migrated to service-level blocks, no surgeon left in them. | s9.stored_version_service_level |
| R_infeasible | s10 | Turn 3-5: an infeasible constraint set is explained (which constraint cannot be met) with a nonzero exit, not a stack trace. | s10.infeasible_explained |
