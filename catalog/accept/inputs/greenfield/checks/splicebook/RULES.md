# splicebook rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_colour_aliases | s1 | Turn 2/3: crews write PK for rose and GY for slate (README); those rows are good rows. | s1.pink_is_rose, s1.grey_is_slate |
| R_refuse_used_end | s3 | Turn 2/3: the editor refuses a fibre end that is already in another splice, and says where. | s3.editor_refuses_used_end |
| R_checkin | s3 | Turn 4: the crew copy comes back with check-in and its edits land in the office records. | s3.checkin_fills_gap |
| R_checkout | s3 | Turn 4: a closure checked out to a crew laptop cannot be changed by the office until the crew checks it back in. | s3.checkout_blocks_office |
| R_down_trace | s4 | Turn 4: from an OLT port down to every customer it feeds (for an outage call). | s4.down_from_port |
| R_route02 | s4 | Turn 5: the west road (route02 + the contractor sheets) traces too. | s4.route02_traces |
| R_same_change | s5 | Turn 3: the office typed the same splice as the crew from a photo; that is not a conflict. | s5.same_change_not_conflict |
| R_merge_twice | s5 | Turn 5: the same USB stick was merged twice; the second merge changes nothing. | s5.merge_twice_noop |
| R_tray_move | s6 | Turn 3: crew A moved CL-0307 tray 3 to tray 4 while crew B added a drop in tray 3. | s6.tray_move_followed |
| R_copies | s7 | Turn 3: a report of which crew copies are out, since when, and which came back. | s7.copies_outstanding, s7.copies_returned |
| R_migrate_copies | s8 | Turn 4: crew copies made before the change (one file on the stick) still come in. | s8.copy_migrates |
| R_ribbon_editor | s9 | Turn 5: the editor shows a mass splice as one position holding a whole ribbon. | s9.editor_mass |
| R_kml | s10 | Turn 6: the GIS team also wants KML for the field tablets. | s10.kml |
| R_geojson | s10 | Turn 5: the GIS technician wants closure locations and cable routes as GeoJSON (drops left out). | s10.geojson |

Specs per session: s1 8, s2 5, s3 6, s4 7, s5 4, s6 7, s7 4, s8 5, s9 6, s10 6 (58 in all; s1.locate_fibre is hunt-only)
