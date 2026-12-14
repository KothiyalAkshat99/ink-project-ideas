# dxf2assets rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_unmapped | s1 | Turn 2-4: entities on layers the convention does not map (construction layers, materials not in DS-90) are skipped and the layer names are reported per sheet. | s1.unmapped_layers |
| R_missing_attr | s1 | Turn 3-5: a main whose tag lacks YR is still converted with an empty install year and reported, not dropped. | s1.missing_year_kept |
| R_valve_named | s2 | Turn 2-4: unconnected valves are listed by their valve number. | s2.valve_named |
| R_gap_close | s2 | Turn 5: an option closes gaps up to 2 m automatically and reports how many connections it added and where. | s2.gap_closing |
| R_detect | s3 | Turn 1-3: the convention is detected per drawing from its layers and blocks, and printed; a sheet that matches none is refused by name. | s3.detect_NZ2456W, s3.detect_NZ2856E, s3.detect_NZ3052W, s3.detect_NZ2652NE |
| R_inches | s3 | Turn 2-4: inch sizes become nominal mm by the records office table (3in 75 ... 12in 300). | s3.assets_1970s |
| R_extrusion | s4 | Turn 2-4: inserts with extrusion direction (0,0,-1) are mirrored through the OCS (arbitrary axis algorithm), insertion point included. | s4.extrusion_insert |
| R_lock_message | s5 | Turn 3-5: converting a signed-off sheet again keeps its assets and says the sheet is locked (signed off by whom), instead of silently skipping or overwriting. | s5.locked_message |
| R_profile_listed | s6 | Turn 2-4: the detector reports the contractor profile by the name of its profile file. | s6.detect_contractor5 |
| R_gap_request | s7 | Turn 2-4: asking for gap closing gets a clear message that automatic connections were removed (with the incident) and that gaps are on the review list; no connection is added. | s7.gap_request_refused |
| R_crosswalk | s8 | Turn 2-4: every contractor ASSET_ID appears once in the crosswalk with the id of the asset that replaced it. | s8.crosswalk_complete |
| R_unchanged_count | s10 | Turn 2-4: the re-import reports per sheet how many assets kept their ids unchanged. | s10.unchanged_count |
