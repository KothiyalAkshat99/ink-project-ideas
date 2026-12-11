# qpcr rule ids used by the check specs

Made from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11). A spec carrying a
rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_spike | s1 | a single-cycle spike is not a threshold crossing | s1.bubble_well_cq |
| R_baseline | s1 | the baseline fit handles a sloping baseline | s1.drift_well_cq |
| R_no_amp | s1 | wells without amplification get a blank Cq and a flag | s1.no_amp_blank |
| R_curve_qc | s1 | low plateau and hook wells are flagged | s1.low_plateau_flag, s1.hook_flag |
| R_outlier | s2 | one replicate far from two agreeing ones is dropped; spread without a clear outlier is flagged | s2.drop_outlier_p1, s2.drop_outlier_p3, s2.limit_03 |
| R_exclusions | s2 | manual exclusions are applied and unknown ids reported | s2.exclusion_file |
| R_design_check | s3 | samples in the design that are not on any plate are reported | s3.missing_sample |
| R_irc | s5 | inter-run calibration per plate and assay; missing or off calibrators are reported | s5.missing_irc, s5.irc_offset_flag |
| R_coverage | s5 | the study coverage report lists unmeasured and multi-plate combinations | s5.coverage_missing, s5.rerun_plate |
| R_melt_flags | s6 | Tm shifts and shoulders/second peaks are flagged per well | s6.tm_shift_flag, s6.shoulder_flag |
| R_genorm | s7 | geNorm M values and stepwise exclusion of the least stable reference | s7.genorm_ubi_first, s7.genorm_m_ubi |
| R_formats | s8 | every instrument export gives the same Cq as the reference | s8.decimal_comma, s8.core_text, s8.plate384 |
| R_duplex | s8 | duplex wells have one result per dye | s8.duplex_hex |
| R_stats | s9 | Welch t on the log scale per bio replicate with optional BH adjustment | s9.welch_p, s9.bh_p |
| R_design_errors | s9 | design file problems are reported with line numbers | s9.design_errors |
| R_deposit | s10 | the deposit has an RDML file, a Markdown MIQE report and a stable checksum manifest | s10.rdml_wellformed, s10.report_markdown_table, s10.manifest_stable |
| R_escaping | s10 | names with < > & | stay readable in Markdown tables and XML | s10.report_escaping |
