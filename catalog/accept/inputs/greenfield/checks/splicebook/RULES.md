# splicebook rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_colour_aliases | s1 | Turn 3: crews write PK for rose and GY for slate (README); those rows are good rows. | s1.pink_is_rose, s1.grey_is_slate |
| R_lookup | s1 | Turn 2: look up where a fibre of a cable is spliced inside a closure (tray, slot, the other end); a dark fibre is answered as not spliced there. | s1.locate_fibre |
| R_check | s1 | Turn 4: a check over the records names fibre counts that do not match the tubes, a fibre end used twice, a tray over capacity and a cable that is not at that closure. | s1.count_mismatch, s1.fibre_end_twice, s1.tray_over_capacity, s1.cable_not_at_closure |
| R_refuse_used_end | s3 | Turn 2: the editor refuses a fibre end that is already in another splice, and says where. | s3.editor_refuses_used_end |
| R_checkout | s3 | Turn 5: a closure checked out to a crew laptop cannot be changed by the office until the crew checks it back in. | s3.checkout_blocks_office |
| R_checkin | s3 | Turn 6: the crew copy comes back with check-in and its edits land in the office records. | s3.checkin_fills_gap |
| R_budget | s4 | Turn 2: a paper loss budget for a customer at 1310 and 1490 nm by osp/loss_assumptions.txt, with a warning under the wanted margin. | s4.loss_1310_rules, s4.loss_1490, s4.low_margin_flagged |
| R_down_trace | s4 | Turn 5: from an OLT port down to every customer it feeds (for an outage call). | s4.down_from_port |
| R_route02 | s4 | Turn 6: the west road (route02 + the contractor sheets) traces too. | s4.route02_traces |
| R_merge_twice | s5 | Turn 2: the same USB stick was merged twice; the second merge changes nothing. | s5.merge_twice_noop |
| R_conflict | s5 | Turn 3: the merge is three-way against the copy; where office and crew changed the same tray position it lists a conflict and brings in the rest. | s5.office_conflict_listed |
| R_same_change | s5 | Turn 4: the office typed the same splice as the crew from a photo; that is not a conflict. | s5.same_change_not_conflict |
| R_live | s6 | Turn 2: a splitter leg feeds one drop, and a change that leaves a connected customer without a path is held with the reason. | s6.splitter_leg_held, s6.dead_circuit_held, s6.held_not_connected |
| R_tray_move | s6 | Turn 3: crew A moved CL-0307 tray 3 to tray 4 while crew B added a drop in tray 3. | s6.tray_move_followed |
| R_copies | s7 | Turn 3: a report of which crew copies are out, since when, and which came back. | s7.copies_outstanding, s7.copies_returned |
| R_migrate_copies | s8 | Turn 4: crew copies made before the change (one file on the stick) still come in. | s8.copy_migrates |
| R_ribbon_trace | s9 | Turn 3: the fibre lookup and the trace go through mass splices and breakouts, fibre by fibre. | s9.rolled_ribbon_trace, s9.locate_in_mass |
| R_ribbon_editor | s9 | Turn 6: the editor shows a mass splice as one position holding a whole ribbon. | s9.editor_mass |
| R_ribbon_budget | s9 | Turn 7: the loss budget of a ribbon circuit, with the loss file's figure for an unrecorded mass splice. | s9.mass_loss |
| R_not_reached | s10 | Turn 4: a report of every customer the records cannot reach, grouped by the closure where the trace stops. | s10.trace_all_report |
| R_geojson | s10 | Turn 5: the GIS technician wants closure locations and cable routes as GeoJSON (drops left out). | s10.geojson |
| R_kml | s10 | Turn 6: the GIS team also wants KML for the field tablets. | s10.kml |

Specs per session: s1 8, s2 5, s3 6, s4 7, s5 4, s6 7, s7 4, s8 5, s9 6, s10 6 (58 in all; s1.locate_fibre is hunt-only)
