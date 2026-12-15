# fieldmask (ranked-visual-field-occlusion-experiment) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_pixel_removed | s10 | Turn 3: the old pixel-only mask mode is removed; calling it fails. | s10.pixel_gone |

Specs per session: s1 4, s2 1, s3 1, s4 3, s5 2, s6 1, s7 3, s8 2, s9 4, s10 2
