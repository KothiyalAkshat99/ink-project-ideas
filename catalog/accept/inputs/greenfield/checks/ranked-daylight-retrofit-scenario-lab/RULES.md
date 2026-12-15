# ranked-daylight-retrofit-scenario-lab rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_no_windows | s1 | a room without windows | s1.no_windows |
| R_grid | s1 | Turn 3: the sky component over the 0.5 m workplane grid, with the number of points each way, the average and the minimum. | s1.grid |
| R_direct | s2 | Turn 3: the direct sun through the windows at the control points and on the grid, separate from the sky component. | s2.direct_P1, s2.lit_points_10, s2.morning_P6 |
| R_png | s4 | Turn 4: false-colour PNG of a grid | s4.png |
| R_tilt | s4 | Turn 5: TILT=NONE only | s4.tilt_include |
| R_layout_b | s4 | Turn 2: layout B and the relative difference between the layouts at the control points | s4.layout_b_P2, s4.rel_diff |
| R_sparse | s5 | Turn 4: a logger with fewer than 30 readings is listed as not to be trusted and left out of the fit | s5.untrusted |
| R_compare | s6 | Turn 3: before and after the move side by side, with the counts | s6.compare |
| R_lights_off | s8 | Turn 3: the same coverage from daylight alone | s8.lights_off |
| R_per_desk | s8 | Turn 4: coverage per workstation, hours met out of hours occupied | s8.per_desk |
| R_pinned | s9 | Turn 4: saved scenarios pin their inputs; a changed input is reported | s9.input_changed |
| R_plain | s10 | Turn 6: plain files only, CSV and a short Markdown note | s10.no_html |

Specs per session: s1 6, s2 4, s3 3, s4 6, s5 3, s6 3, s7 3, s8 4, s9 4, s10 4 (total 40).
