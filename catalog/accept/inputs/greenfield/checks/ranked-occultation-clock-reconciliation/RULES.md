# occtime rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_pc_csv | s1 | Turn 4: the capture-PC CSV (B_abashiri_pc.csv) gets the same summary, recognised from its header. | s1.B_fps, s1.B_first |
| R_subframe | s4 | README_kenji.txt + turn: use the LED brightness for sub-frame offsets. | s4.B_offset_subframe |
| R_generated_from | s10 | report_format.txt: generated_from with sha256. | s10.report_inputs_hashed |

Specs per session: s1 7, s2 2, s3 3, s4 3, s5 4, s6 6, s7 4, s8 2, s9 5, s10 4
