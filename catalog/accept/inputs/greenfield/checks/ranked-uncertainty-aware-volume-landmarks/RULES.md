# ranked-uncertainty-aware-volume-landmarks rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_ijk | s1 | Turn 3: with the volume's NRRD header given, the voxel index of each point too. | s1.ijk |
| R_refuse_unknown_frame | s7 | unknown frame refused | s7.refuse |
| R_png | s9 | PNG preview | s9.preview |

Specs per session: s1 5, s2 4, s3 3, s4 3, s5 4, s6 4, s7 4, s8 3, s9 4, s10 4 (total 38).
