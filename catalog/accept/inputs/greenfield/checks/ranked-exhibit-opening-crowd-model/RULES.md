# doorflow (ranked-exhibit-opening-crowd-model) rule ids used by the check specs

Hand-written 2026-12-11 (phase 2) from the `rules:` maps of s<N>.yaml (same format as `gf.checks author`
output). A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_spill_opening | s8 | Turn 2/4: the spill time for the November opening itself. | s8.opening_spill |
| R_compare | s8 | Turn 3: the two ticket schemes are compared side by side on the same layout and rules. | s8.staggered_none |
| R_plans | s10 | Turn 4: the brief has SVG floor plans of the scenarios. | s10.svg |

Specs per session: s1 3, s2 3, s3 3, s4 3, s5 2, s6 3, s7 2, s8 4, s9 3, s10 3
