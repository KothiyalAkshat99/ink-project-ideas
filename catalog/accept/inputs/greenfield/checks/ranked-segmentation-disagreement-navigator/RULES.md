# labelrecon (ranked-segmentation-disagreement-navigator) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_rss | s9 | Turn 2/4: the whole-slide diff must not load the slide into memory (it is 4.8 GB as uint32). | s9.memory |
| R_import_removed | s10 | Turn 3: the old CSV import path is removed; calling it fails. | s10.import_gone |

Specs per session: s1 3, s2 3, s3 2, s4 2, s5 3, s6 2, s7 2, s8 2, s9 3, s10 3
