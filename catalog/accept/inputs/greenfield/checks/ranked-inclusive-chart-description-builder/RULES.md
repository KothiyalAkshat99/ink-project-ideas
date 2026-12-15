# chartsay rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_filter_count | s1 | Turn 5: counts are taken after the spec's own filter (the 2025 bar chart has five bars, not 35 rows). | s1.filter_count |
| R_bad_field | s1 | Turn 6: a spec field that is not in the CSV is an error naming the field. | s1.bad_field |
| R_ons | s1 | Turn 2: read the raw ONS download as it comes (metadata lines, mixed annual/quarterly/monthly rows): title, series id, release date and rows of each kind. | s1.ons_download |
| R_series | s1 | Turn 4: for coloured charts, list the series (the quarterly chart has five). | s1.quarterly_series |
| R_row_order | s2 | Turn 3 (B?): the CSV rows come in any order; latest and year-earlier follow the dates, not the row order. | s2.row_order |
| R_nations_question | s2 | Turn 5: drafts for the 2025 bar chart answer Ffion's nations question. | s2.nations_question |
| R_inspect_gaps | s3 | Turn 4 (M): inspect counts gaps and zeros separately. | s3.inspect_gaps |
| R_published_total | s3 | Turn 5: totals say how many months they cover when months are missing. | s3.published_total |
| R_units | s4 | Turn 3 (B?): a change in a rate given in % instead of percentage points is flagged. | s4.alt_05_units |
| R_vague | s4 | Turn 5 (M): vague claims ("around 6%") are listed as not checked and do not fail the file. | s4.alt_08_vague |
| R_bare_month | s4 | Turn 6: a single month named for a three-month LFS period is flagged with the full period. | s4.alt_09_bare_month |
| R_recheck_revised | s5 | Turn 4: a single published text can be re-checked against the revised file. | s5.recheck_fresh_text, s5.recheck_stale_text |
| R_cy_data | s6 | Turn 4: a Welsh text on its own is checked against the data like an English one. | s6.cy_alone_ok, s6.cy_alone_wrong_lowest |
| R_aria | s7 | Turn 3 (B?): the SVG says it is an image and points at its title and desc (role, aria-labelledby). | s7.aria |
| R_escape | s7 | Turn 5 (B?): & < and quotes in a description are escaped; the SVG stays valid. | s7.escape |
| R_welsh_svg | s7 | Turn 4 (support): a Welsh SVG with the Welsh title and lang cy. | s7.welsh |
| R_held_reasons | s8 | Turn 3: the package run says which charts were held back and why. | s8.held_reasons |
| R_approved_must_pass | s8 | Turn 5 (B?): an approved text that fails the data check is held back too. | s8.approved_must_pass, s8.approved_must_pass_reason |
| R_ties | s9 | Turn 3 (B?): an extreme reached in more than one quarter names every quarter. | s9.ties |
| R_long_check | s9 | Turn 5: the long description passes the s4 check against the data. | s9.long_passes_check |
| R_sidecar_removed | s10 | Turn 6 (remove): the old JSON-only facts sidecar is dropped with a clear message. | s10.sidecar_removed |
| R_clean_rows | s10 | Turn 4: every chart gets a row in the summary, clean ones marked ok. | s10.clean_rows |
| R_ci_time | s10 | Turn 2: the archive run is for every CI build: the 600 charts in under half a minute. | s10.archive_speed |

Specs per session: s1 7, s2 6, s3 6, s4 12, s5 6, s6 8, s7 6, s8 6, s9 6, s10 6 (total 69)
