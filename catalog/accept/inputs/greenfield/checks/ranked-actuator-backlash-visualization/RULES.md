# lashmeter rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_decimal_comma | s1 | Turn 3-5: a laser log re-saved from LibreOffice with ; and decimal commas reads the same. | s1.libreoffice_resave |
| R_feed_hold | s2 | Turn 2-4: a feed hold (the axis stops and carries on the same way) is not a reversal. | s2.feed_hold_ignored |
| R_tolerance | s3 | Turn 2-4: the estimate carries a tolerance (2 standard deviations over root n). | s3.tolerance_given |
| R_reason | s4 | Turn 2-4: say which reversal and by how much, not just the sweep. | s4.reason_names_reversal |
| R_overrange | s6 | Turn 2-4: +FFFFFFF rows from the laser (target lost) are missing samples, not numbers. | s6.overrange_rows |
| R_param_units | s7 | Turn 2-4: BACKLASH_X is entered in 0.1 um units (cell_params_x.ini says so). | s7.parameter_units |
| R_overcomp | s7 | Turn 3-5: a value bigger than the backlash is called overcompensation, with the sign. | s7.overcompensation |
| R_verdict_tol | s8 | Turn 2-4: PASS when measured and predicted residual agree within 0.003 mm. | s8.verdict |
| R_list | s9 | Turn 2-4: list stored calibrations with feed, load and estimate. | s9.list_with_settings |
| R_report | s10 | Turn 2-4: a short report for the customer file with the value to enter and the validation verdict. | s10.report_content |

Specs per session: s1 5, s2 3, s3 4, s4 3, s5 3, s6 3, s7 4, s8 3, s9 3, s10 4 (total 35)
