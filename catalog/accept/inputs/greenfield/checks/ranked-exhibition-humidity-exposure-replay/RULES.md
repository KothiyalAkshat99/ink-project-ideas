# caseclimate (ranked-exhibition-humidity-exposure-replay) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_daily | s1 | Turn 4: a daily summary CSV per logger, min/max/mean RH and temperature per day, days as the logger clock shows them. | s1.daily_v12_mean, s1.daily_v12_min_rh |
| R_temperature | s3 | Turn 3: minutes outside the temperature band of the loan terms, per object. | s3.tapestry_temp |
| R_change24 | s3 | Turn 4: minutes over the 24 h RH change limit of the loan terms, in a window that slides along with the object. | s3.panel_change24 |
| R_charts | s9 | Turn 2: one PNG chart per object, RH and temperature over the loan period with the band, next to the Markdown report. | s9.four_charts |
| R_replay | s10 | Turn 4 (reliability): a run saved before the register correction replays its old figures. | s10.replay_saved, s10.now_corrected |

Specs per session: s1 7, s2 4, s3 5, s4 4, s5 5, s6 4, s7 4, s8 3, s9 4, s10 6
