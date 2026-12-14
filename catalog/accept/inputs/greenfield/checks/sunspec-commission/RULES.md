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
| R_replay | s6 | Turn 6 (M): the simulator replays the Oakfield modpoll captures (raw registers, sentinels included). | s6.simulator_replays_capture |
| R_site_csv | s7 | Turn 6 (M): the site summary also as CSV (tag, serial, verdict). | s7.site_csv |
| R_readonly_curve | s8 | Turn 6 (T): curve 1 on the HX10 is read-only (Crv[1].ReadOnly = R); writes to it are refused. | s8.read_only_curve_refused |
| R_log_engineer | s9 | Turn 6 (reliability): the write log names the engineer who confirmed, and logs only confirmed writes. | s9.log_names_engineer |
| R_rtu_sim | s10 | Turn 5 (add): the simulator answers Modbus RTU on a serial path (tested with ptypair). | s10.simulator_on_rtu |

Specs per session: s1 10, s2 9, s3 4, s4 8, s5 7, s6 13, s7 6, s8 11, s9 6, s10 8 (total 82)
