# assetbook rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_catchup | s2 | Turn 3: closing a month after a skipped one posts the missing months together in that journal. | s2.catchup |
| R_resolutions | s8 | Turn 3: resolutions (relocate, write-off, register) are applied with an audit trail. | s8.resolved |

Specs per session: s1 5, s2 5, s3 6, s4 6, s5 5, s6 6, s7 4, s8 5, s9 5, s10 4 (total 51).
