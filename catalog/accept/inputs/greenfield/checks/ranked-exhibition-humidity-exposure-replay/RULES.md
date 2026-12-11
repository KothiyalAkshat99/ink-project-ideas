# caseclimate (ranked-exhibition-humidity-exposure-replay) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_replay | s10 | Turn 4 (reliability): a run saved before the register correction replays its old figures. | s10.replay_saved, s10.now_corrected |

Specs per session: s1 7, s2 4, s3 5, s4 4, s5 5, s6 4, s7 4, s8 3, s9 4, s10 6
