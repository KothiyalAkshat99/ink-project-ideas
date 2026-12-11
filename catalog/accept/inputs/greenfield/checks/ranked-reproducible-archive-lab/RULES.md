# archdiff rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_swu_first | s7 | Turn 1 / Kasia's README: sw-description must be the first member of a .swu. | s7.swu_pack_order |
| R_recipe | s9 | Turn 1: archdiff writes a recipe with each pack and can rebuild from it. | s9.recipe_rebuild |
| R_evidence | s10 | Turn 1: evidence folder (recipe, SHA256SUMS, diff report). | s10.evidence_verifies |
| R_no_sort | s10 | Turn 1: remove --no-sort (added in s2 turn 4). | s10.no_sort_removed |

Specs per session: s1 3, s2 5, s3 5, s4 5, s5 3, s6 6, s7 5, s8 4, s9 5, s10 4
