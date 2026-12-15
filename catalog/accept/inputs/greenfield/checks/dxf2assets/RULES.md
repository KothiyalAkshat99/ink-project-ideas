# dxf2assets rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unmapped | s1 | Turn 2-4: entities on layers the convention does not map (construction layers, materials not in DS-90) are skipped and the layer names are reported per sheet. | s1.unmapped_layers |
| R_missing_attr | s1 | Turn 3-5: a main whose tag lacks YR is still converted with an empty install year and reported, not dropped. | s1.missing_year_kept |
| R_valve_named | s2 | Turn 3: unconnected valves are counted and listed by their valve number. | s2.unconnected_valves, s2.valve_named |
| R_gap_close | s2 | Turn 6: an option closes gaps up to 2 m automatically and reports how many connections it added and where. | s2.gap_closing |
| R_dangle_list | s2 | Turn 2: the loose main ends are listed one by one with their sheet and position. | s2.dangle_list |
| R_detect | s3 | Turn 6: the convention is detected per drawing from its layers and blocks, and printed; a sheet that matches none is refused by name. | s3.detect_NZ2456W, s3.detect_NZ2856E, s3.detect_NZ3052W, s3.detect_NZ2652NE |
| R_inches | s3 | Turn 2: inch sizes become nominal mm by the records office table (3in 75 ... 12in 300). | s3.assets_1970s |
| R_1980s | s3 | Turn 4: the 1980s CAD sheets are read by their own layers, POLYLINE mains and TAG80 blocks. | s3.summary_1980s |
| R_contractor | s3 | Turn 5: the 2000s contractor set is read too; PE100 and PE80 count as PE and the contractor's ASSET_ID is kept. | s3.summary_2000s |
| R_extrusion | s4 | Turn 2: inserts with extrusion direction (0,0,-1) are mirrored through the OCS (arbitrary axis algorithm), insertion point included. | s4.extrusion_insert |
| R_governors | s4 | Turn 3: every governor is listed with the pressure tier at its inlet and at its outlet. | s4.governor_sides |
| R_lock_message | s5 | Turn 3: converting a signed-off sheet again keeps its assets and says the sheet is locked (signed off by whom), instead of silently skipping or overwriting. | s5.locked_message |
| R_review_lists | s5 | Turn 2: every sheet has a review list (unmapped layers, missing attributes, dangles, unconnected valves), with the totals in one CSV. | s5.review_lists |
| R_profile_listed | s6 | Turn 3: the detector reports the contractor profile by the name of its profile file. | s6.detect_contractor5 |
| R_contractor5 | s6 | Turn 3: a profile for survey contract SC-2026-09 converts its sheets (mbar pressures, material codes). | s6.contractor5 |
| R_gap_request | s7 | Turn 3: asking for gap closing gets a clear message that automatic connections were removed (with the incident) and that gaps are on the review list; no connection is added. | s7.gap_request_refused |
| R_gap_list | s7 | Turn 2: every gap is listed with its length and the candidate main's pressure tier, for a person to decide. | s7.gap_list |
| R_crosswalk | s8 | Turn 2: every contractor ASSET_ID appears once in the crosswalk with the id of the asset that replaced it. | s8.crosswalk_complete |
| R_totals | s9 | Turn 4: the run gives the number of mains and the metres per material for the regulator's return. | s9.lengths |
| R_unchanged_count | s10 | Turn 2-4: the re-import reports per sheet how many assets kept their ids unchanged. | s10.unchanged_count |
