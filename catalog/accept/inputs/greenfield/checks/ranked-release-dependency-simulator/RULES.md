# ranked-release-dependency-simulator rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_bad_changeset | s2 | bad changeset files | s2.bad_changesets |

Specs per session: s1 5, s2 6, s3 4, s4 3, s5 4, s6 4, s7 3, s8 3, s9 4, s10 4 (total 40).
