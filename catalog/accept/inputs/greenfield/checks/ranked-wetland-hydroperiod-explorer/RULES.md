# hydroperiod (ranked-wetland-hydroperiod-explorer) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_baro_interp | s1 | Turn 2/4: barologger gaps of up to 6 hours are bridged linearly (method.md). | s1.baro_interp |

| R_check | s1 | Turn 5: a check of the export folder names every export whose well is not in survey.csv. | s1.unknown_well |
| R_fast | s9 | Turn 4: the whole archive runs in under two minutes with the same totals. | s9.speed |
| R_plots | s10 | Turn 3: plots in the snapshot folder as PNG. | s10.png |
Specs per session: s1 4, s2 3, s3 2, s4 1, s5 2, s6 3, s7 2, s8 2, s9 2, s10 2
