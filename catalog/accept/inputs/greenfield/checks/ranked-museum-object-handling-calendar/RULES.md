# objmove rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_dimensions | s1 | Turn 3-5: dimensions read in cm from every form in the export (mm, diam./h.), missing ones flagged. | s1.missing_dimensions_flagged, s1.millimetres_read_as_cm, s1.diameter_read |
| R_stable_ids | s1 | Turn 4-6: move ids stay the same when the export comes in another order. | s1.ids_stable_on_reorder |
| R_cycle | s2 | Turn 3-5: a prerequisite loop in the tasks file is an error naming the tasks in the loop. | s2.cycle_refused |
| R_friday | s3 | Turn 2-4: no moves on Friday afternoon (building closes to contractors at 12:00). | s3.plan, s3.no_friday_afternoon |
| R_excel | s4 | Turn 4-6: the registrar wants the plan for Excel: semicolons, a BOM, dates as DD.MM.YYYY. | s4.excel_export |
| R_no_dims_no_route | s5 | Turn 3-5: an object with no dimensions cannot be routed and is listed with the reason. | s5.no_dims_listed, s5.plan_with_routes |
| R_refuse_move | s6 | Turn 3-5: a move that breaks a prerequisite is refused with the reason and nothing is saved. | s6.refuse_before_conditioning |
| R_dwell | s7 | Turn 2-4: per textile, the hours between arriving in TS-1 and going into its case. | s7.longest_dwell |
| R_changed_list | s8 | Turn 2-4: list exactly which tasks changed against the plan before the email. | — |
| R_gaps | s9 | Turn 3-5: list the gaps between plan and scanner log for the whole install. | s9.gaps |
| R_excel_removed | s10 | Turn 4-6: the old Excel export is removed; asking for it says so. | s10.excel_removed |

Specs per session: s1 6, s2 4, s3 5, s4 4, s5 5, s6 4, s7 4, s8 3, s9 5, s10 3 (total 43)
