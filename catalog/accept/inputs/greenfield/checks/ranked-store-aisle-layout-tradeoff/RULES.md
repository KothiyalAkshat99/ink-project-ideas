# aislesim rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_demo_layer | s1 | Turn 2 (B?): the old fixtures on the switched-off layer A-FIXT-DEMO are counted as obstacles. | s1.demo_layer_ignored |
| R_layout_b | s1 | Turn 6 (support): the same summary for the layout B proposal drawing. | s1.layout_b |
| R_narrowest | s1 | Turn 4: the narrowest point of each aisle (columns and promo units), not just the width at the label. | s1.narrowest_points |
| R_goods_in | s2 | Turn 5: a walk that starts at the goods-in door at the back. | s2.goods_in_till6 |
| R_more_routes | s2 | Turn 4: any list of points from waypoints.toml, e.g. door -> dairy -> checkout, legs printed. | s2.door_dairy_checkout |
| R_cage_mover | s3 | Turn 5: routes for a roll cage being pushed (500 mm off fixtures), with and without the parked kit. | s3.cage_route_with_kit, s3.cage_route_open |
| R_unreachable | s3 | Turn 3 (B?): a point inside a blocked section is reported as unreachable, not routed through the cage. | s3.unreachable_point |
| R_bad_row | s4 | Turn 5 (reliability): a mistyped time in an arrivals file is refused with its line number. | s4.bad_time_line |
| R_compare | s5 | Turn 3: the basket sample walked through both layouts, and mean walk and waits for A and B side by side. | s5.walk_means, s5.queue_b |
| R_walk_p90 | s5 | Turn 5: the bad end of the walks too (90th percentile, nearest rank), not only the average. | s5.walk_p90 |
| R_layout_b6 | s6 | Turn 5: the same audit on the layout B proposal. | s6.layout_b_r1 |
| R_pinch_report | s6 | Turn 3: pinch points are listed even when the route passes. | s6.r2_pinch_listed, s6.r4_back_aisle |
| R_spill_time | s7 | Turn 3: how long each till's queue stood out in the front aisle (time with at least one spilled customer). | s7.till1_spill_time, s7.till1_max_spill |
| R_plan_changed | s8 | Turn 4 (B?): the drawing behind a saved scenario was revised (rev D); reopening must say so, not quietly use the new one. | s8.plan_changed_flagged |
| R_defaults_vs_fit | s9 | Turn 6: residuals of the old default rates next to the fitted ones. | s9.defaults_residual |
| R_resim | s9 | Turn 4: re-run the Saturday with the fitted rates and the till events, and per till the residual against the staff's 15-minute counts. | s9.resim_fitted, s9.residual_till4 |
| R_pictures | s10 | Turn 3: before/after plan PNGs in the pack. | s10.pack_pictures |
| R_routes_in_pack | s10 | Turn 4: the accessible-route result (routes failing per layout) goes into the metrics CSV. | s10.pack_routes |

Specs per session: s1 6, s2 5, s3 6, s4 6, s5 4, s6 6, s7 5, s8 4, s9 6, s10 6 (total 54)
