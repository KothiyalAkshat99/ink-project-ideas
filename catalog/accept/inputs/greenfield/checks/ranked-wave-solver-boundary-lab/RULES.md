# wavelab rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_snapshots | s1 | Turn 4 (M): one CSV for each time listed under `snapshots` in the scenario file, not only the profile at t_end. | s1.snapshot_t02 |
| R_mixed_ends | s2 | Turn 4: fixed at one end and free at the other (period 4L/c). | s2.mixed_period |
| R_mur_left | s3 | Turn 4: the Mur boundary on the left end too (left-going pulse). | s3.mur_left |
| R_compare | s3 | Turn 5: a compare command that puts several scenarios side by side. | s3.compare_table |
| R_actual_time | s4 | Turn 3: say the exact time a snapshot was taken when the requested time is not on the grid. | s4.actual_time |
| R_config_errors | s5 | Turn 3: broken student files give a message naming the missing key, or the misspelt key and its line. | s5.missing_nx, s5.misspelt_key |
| R_energy_split | s6 | Turn 4: reflected and transmitted energy fractions (R^2 and 1 - R^2). | s6.energy_split |
| R_gnuplot_names | s7 | Turn 3: sensor files named so her trazas.gp works unchanged (sensor_x0.3000.csv). | s7.gnuplot_names |
| R_rerun_identical | s8 | Turn 5: rerunning the same file twice gives byte-identical outputs. | s8.rerun_identical |
| R_gauss2d | s9 | Turn 5: an off-centre Gaussian knock on the membrane with a sensor trace. | s9.membrane_pulse |
| R_tex_summary | s10 | Turn 3: a LaTeX tabular summary to paste in the handout. | s10.pack_tex |

Specs per session: s1 4, s2 4, s3 6, s4 5, s5 6, s6 5, s7 4, s8 6, s9 5, s10 5 (total 50)
