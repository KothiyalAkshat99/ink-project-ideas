# ranked-release-dependency-simulator rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_bad_changeset | s2 | bad changeset files | s2.bad_changesets |
| R_cause | s4 | Turn 4: each broken range names the root changeset that causes it. | s4.cause |
| R_why | s6 | Turn 4: each delayed package is explained by its chain of prerequisites back to the package that slipped. | s6.why |
| R_flag_gone | s10 | Turn 3: the old `--ignore-peers` flag is removed and answered with a message. | s10.flag_removed |
| R_saved_plan | s10 | Turn 4: last train's saved plan (trains/2026-02-17.plan.json) can be exported again unchanged. | s10.last_train |

Specs per session: s1 5, s2 6, s3 4, s4 3, s5 4, s6 4, s7 3, s8 3, s9 4, s10 4 (total 40).
