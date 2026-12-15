# stationbox rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_export | s2 | Turn 3: the ledger exports as CSV with the columns of notes/ledger.txt. | s2.ledger, s2.archive_allowed |

Specs per session: s1 3, s2 4, s3 8, s4 4, s5 6, s6 6, s7 3, s8 4, s9 4, s10 2 (total 44).
