# ranked-heat-recovery-design-comparer rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_hold | s1 | Turn 2 (B?): a slot takes the latest reading at or before it, no older than 60 minutes (ESTATES_METHOD.md); humidity logs on change. | s1.humidity_hold |
| R_ls | s1 | Turn 3 (B?): the extract volume is logged in l/s; everything in m3/h on the grid. | s1.extract_volume_units |
| R_fan_gain | s2 | Turn 3 (M): off-coil temperature is SAT minus 1.0 K (fan after the coil), per the method notes. | s2.coil_daily |
| R_gas_cv | s2 | Turn 2 (B?): AMR m3 are uncorrected; kWh = m3 x 1.02264 x CV / 3.6 with each day's CV. | s2.gas_daily |
| R_min_flow | s3 | Turn 2 (B?): effectiveness applies to the smaller of supply and extract volume (EN 308), as the method notes say. | s3.plate_jan |
| R_latent_cap | s4 | Turn 3 (M): latent recovery counts only up to the humidifier load (40 %RH at 19 C), never more. | s4.latent |
| R_range | s5 | Turn 1: for the dead extract RH, low/high from the lowest and highest daily mean of the 7 complete days before and after the gap. | s5.wheel_feb |
| R_slots | s5 | Turn 3 (B?): the 24 Feb outside-air dropout leaves slots empty; the day is reported with its slot count, not filled or dropped. | s5.dropout_day |
| R_min_dt | s6 | Turn 3 (M): fit only on slots where EAT - OAT is at least 5 K. | s6.test_week |
| R_pump_off | s6 | Turn 2 (B?): slots with the pump off are not part of the fit or of measured heat (the weekend trip in the trial note). | s6.effectiveness |
| R_dst | s7 | Turn 3 (B?): the exports are local time; 30 March has 92 slots and 26 October 100, nothing doubled or lost. | s7.dst_days |
| R_seasons | s7 | Turn 1: heating season 1 Oct-30 Apr, shoulder May and September, summer June-August (method notes). | s7.periods |
| R_status | s8 | Turn 2 (B?): Niagara rows not {ok} (the {down} rows around the swap) are not readings. | s8.t5_daily |
| R_unit_header | s8 | Turn 4: a Trend export whose header says degF is converted, wherever it comes from. | s8.degf_trend_export |
| R_chart | s9 | Turn 4 (add): a chart per option with the uncertainty band (matplotlib, PNG). | (none) |
| R_correlated | s9 | Turn 1: SAT and EAT share calibration CAL-B and the two flow grids CAL-F; a shared bias moves together. | s9.fraction_sigma |
| R_one_command | s10 | Turn 1: one command rebuilds the study folder (assumptions, inputs with checksums, tables, charts). | s10.study_summary |
| R_charts | s10 | Turn 2: the study folder holds PNG charts for the panel (plate against wheel per season, the saving over the year). | s10.study_contents |

Specs per session: s1 4, s2 4, s3 3, s4 3, s5 4, s6 3, s7 4, s8 4, s9 4, s10 4
