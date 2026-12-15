# ranked-shoreline-position-register rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_by_date | s1 | Turn 3: list the shorelines oldest first, by survey date rather than file name. | s1.order |
| R_vertices | s1 | Turn 4: vertex count and length (m) of each shoreline. | s1.vertices |
| R_t001 | s2 | Turn 3: print the start and end coordinates of each transect. | s2.ends |
| R_gap | s2 | Turn 4: say which shorelines miss which transects (no crossing). | s2.gap_listed |
| R_json | s3 | Turn 3: the same rates as JSON (--json). | s3.json |
| R_r2 | s3 | Turn 4: LR2 (r squared of the regression) per transect. | s3.r2 |
| R_wlr | s4 | Turn 3: weighted regression (WLR, WCI95) with weights 1/U squared. | s4.wlr_t050 |
| R_total_u | s4 | Turn 4: print each survey's total uncertainty. | s4.total_u |
| R_pairs | s5 | Turn 3: list neighbouring transects that cross each other within their length. | s5.pairs, s5.no_pairs |
| R_n_crossings | s5 | Turn 4: a column with the number of crossings found per transect and shoreline. | s5.n_col |
| R_reasons | s6 | Turn 3: each excluded file with the reason (horizontal or vertical). | s6.reasons |
| R_only_sig_export | s7 | Turn 3: a CSV with only the significant transects. | s7.only |
| R_coverage | s8 | Turn 3: per transect which surveys were used, and flag transects where a survey is missing. | s8.coverage |
| R_rerun | s9 | Turn 3: `rerun RECORD` repeats a run from its record and says whether the result is the same. | s9.rerun_same |
| R_rerun_detect | s9 | Turn 4: re-running an old record after an input changed names the changed file instead of quietly giving new numbers. | s9.detect |
| R_profile | s10 | Turn 3: the export has an SVG profile per area, the rate along the coast with its band. | s10.files, s10.svg |
| R_method_note | s10 | Turn 6: the method note they will cite (README or METHOD). | s10.note |

Specs per session: s1 8, s2 9, s3 8, s4 8, s5 10, s6 7, s7 7, s8 7, s9 5, s10 7 (total 76).
