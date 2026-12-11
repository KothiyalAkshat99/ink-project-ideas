# recipediff (ranked-statistical-recipe-diff) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_by_district | s4 | Turn 1/4: how many of the changed episodes are Blackmere residents. | s4.blackmere_share |
| R_where_left | s6 | Turn 2: the rates did not change, so where did the new rows go. | s6.left_at_standardise |

Specs per session: s1 5, s2 2, s3 3, s4 3, s5 2, s6 3, s7 4, s8 4, s9 2, s10 4
