# sunspec-commission rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_modpoll | s1 | Turn 4 (support): the simulator also serves modpoll captures ([40001] = protocol address 40000). | s1.sim_modpoll_capture |
| R_two_clients | s1 | Turn 5: the data logger and the tool at the same time: two connections, pipelined requests. | s1.sim_two_clients |
| R_meter_base0 | s2 | Turn 4 (add): the Wendmark WM3-CT meter, SunSpec block at register 0. | s2.meter_base_zero, s2.meter_energy |
| R_short_common | s2 | Turn 5 (M): the 2019 training-rig AX10 with a 65-register Common model. | s2.short_common_model |
| R_report_csv | s4 | Turn 4 (add): the result table also as CSV for the job file. | s4.report_csv |
| R_sheet_typo | s4 | Turn 5 (M): a misspelt key in a sheet is refused with the key and its line. | s4.sheet_typo_refused |
| R_signoff | s4 | Turn 6: reports are signed off with the engineer's name and a SHA-256 fingerprint of the result table; verify-report says whether a report was edited after sign-off. | s4.report_verifies, s4.edited_report_detected |
| R_apply | s5 | Turn 4 (add): apply a whole sheet after one confirmation (bulk write). | s5.apply_writes_differences |
| R_clamp | s5 | Turn 5 (reliability): a device that stores something else than was written; read-back mismatch fails. | s5.readback_mismatch |
| R_resolution | s5 | Turn 6 (M): a value the register can't hold at its resolution is refused, naming the nearest ones it can; nothing is written. | s5.resolution_refused |
| R_replay | s6 | Turn 6 (M): the simulator replays the Oakfield modpoll captures (raw registers, sentinels included). | s6.simulator_replays_capture |
| R_incomplete | s6 | Turn 2 (reliability): in a sheet check a required setting that isn't implemented makes the verdict INCOMPLETE, optional ones are only listed, real failures still FAIL; `set` refuses a point that isn't implemented. | s6.required_not_implemented_incomplete, s6.real_failure_still_fails, s6.set_not_implemented_refused |
| R_float_meter | s6 | Turn 5 (support): the WM3-F meter, model 213 with float32 points, NaN shown as not implemented. | s6.float_meter, s6.float_nan_not_implemented |
| R_site_csv | s7 | Turn 4 (add): the site summary also as CSV (tag, serial, verdict). | s7.site_csv |
| R_readonly_curve | s8 | Turn 6 (add): curve 1 on the HX10 is read-only (Crv[1].ReadOnly = R); writes to it are refused. | s8.read_only_curve_refused |
| R_curve_sheet | s8 | Turn 3 (add): sheets check curve points by their path (705.Crv[1].Pt[2].V) on both firmwares. | s8.sheet_on_curves, s8.sheet_old_firmware |
| R_trackers | s8 | Turn 5 (support): model 160 has one block per tracker, the count following from the model length; addressed as 160.module[3].DCV. | s8.tracker_blocks, s8.no_fourth_tracker |
| R_curve_set | s8 | Turn 6 (add): set on a curve point (705.Crv[2].Pt[3].Var) with scale factor, read-back and log. | s8.set_curve_point |
| R_log_engineer | s9 | Turn 5 (reliability): the write log names the engineer who confirmed, and logs only confirmed writes. | s9.log_names_engineer |
| R_plan | s9 | Turn 3 (add): plan lists, read-only, what differs from the sheet and the set commands that would fix it. | s9.plan_is_read_only |
| R_rtu_sim | s10 | Turn 5 (add): the simulator answers Modbus RTU on a serial path (tested with ptypair). | s10.simulator_on_rtu |
| R_pellam_check | s10 | Turn 2 (refactor): check and report work on a Pellam over RTU with its map file. | s10.check_pellam_unit2, s10.check_pellam_unit3, s10.check_pellam_unit1_passes |
| R_pellam_set | s10 | Turn 6 (support): set writes a map point over RTU after the usual typed confirmation. | s10.set_over_rtu |

Specs per session: s1 10, s2 9, s3 4, s4 8, s5 7, s6 13, s7 6, s8 11, s9 6, s10 8 (total 82)
