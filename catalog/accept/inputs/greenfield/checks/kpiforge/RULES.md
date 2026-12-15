# kpiforge rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_lookup | s1 | Turn 3: look up one counter for one cell in one quarter, the quarter named by its begin time with offset. | s1.dst_second_0230, s1.dst_first_0230, s1.gauge_decimal |
| R_dst_hour | s2 | Turn 5: the hour that happens twice on 25 Oct is two separate hours. | s2.dst_repeated_hour |
| R_reatt | s2 | Turn 2 follow-up: the vendor-specific re-attempt counter in a KPI. | s2.reatt_share |
| R_check | s2 | Turn 4: a check command reads formula files and reports every mistake with file, line and what is wrong, with a non-zero exit, before anything is computed. | s2.syntax_errors |
| R_legacy_mode | s3 | Turn 4: PMX legacy aggregation mode for throughput (mean of quarter DRB.UEThpDl, empty quarters skipped). | s3.legacy_mode_thp |
| R_pmx_columns | s3 | Turn 6: the daily export carries PMX's column names for the regional templates. | s3.export_pmx_columns |
| R_week_speed | s3 | Turn 5: the week for 90 cells in seconds. | s3.week_speed |
| R_compare | s3 | Turn 4: compare against the PMX daily export: per KPI the cell-days that agree (within 0.01 after PMX's rounding), disagree, and cells only one side has. | s3.compare_drop_disagrees, s3.compare_drop_agree_count, s3.compare_rrc_agrees, s3.compare_new_cells |
| R_na_vendor | s4 | Turn 4: where a vendor has no counter for a KPI, n/a for those cells instead of a number. | s4.reatt_na |
| R_nr | s4 | Turn 6: NR KPIs from nr.kf on the NR cells. | s4.nr_sgnb, s4.nr_thp |
| R_both_vendors | s4 | Turn 4: one network report covers both vendors, from the summed counters of both. | s4.network_both_vendors |
| R_suspect | s5 | Turn 5: suspect quarters after the power came back are left out unless asked. | s5.suspect_excluded |
| R_broken_file | s5 | Turn 5: a broken upload is named and skipped; the rest is processed. | s5.broken_file_named |
| R_coverage | s5 | Turn 3: a coverage report per cell and day against topology/cells.csv (received, NIL, missing), also only the incomplete cells. | s5.coverage_redelivered, s5.silent_site_listed, s5.nil_quarters |
| R_busy_hour | s6 | Turn 4: the busy hour per listed cell. | s6.busy_hour |
| R_markdown | s6 | Turn 5: the Markdown summary with the per-cluster table. | s6.markdown_summary |
| R_availability | s7 | Turn 5: per-vendor availability in the check output (warning, not error). | s7.valtek_only_warning |
| R_units | s7 | Turn 4: units are carried through the arithmetic and checked against the declared unit; cycles and unknown KPIs are refused. | s7.draft_errors, s7.units_named, s7.typed_broken_all |
| R_incremental | s8 | Turn 4: a new day reads only that day; ingesting a day again replaces it. | s8.incremental_day, s8.reingest_day |
| R_as_published | s9 | Turn 4: reproduce a pack as published on a date (definitions decided by then). | s9.thp_as_published |
| R_explain | s9 | Turn 5: explain which definition applies to a day. | s9.explain_current, s9.explain_as_published |
| R_remove | s10 | Turn 3: compare, the PMX legacy aggregation mode and the PMX column names are removed; asking for them gives a clear message. | s10.legacy_mode_removed, s10.export_catalogue_names |

Specs per session: s1 5, s2 11, s3 13, s4 8, s5 8, s6 7, s7 8, s8 9, s9 7, s10 4 (total 80)
