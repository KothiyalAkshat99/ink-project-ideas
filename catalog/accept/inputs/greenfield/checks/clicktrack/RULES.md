# clicktrack rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_window | s1 | Turn 2: detections between two times in a file can be listed on their own (to compare with the viewer). | s1.window_click |
| R_energy | s1 | Turn 4: the old energy detector from the spec can be chosen instead of the click detector, to compare with the thesis. | s1.energy_file3 |
| R_summary | s2 | Turn 2: a deployment summary: effort as recorded time, clicks, clicks per recorded minute, RL range. | s2.deployment |
| R_dpm | s5 | Turn 4: detection-positive minutes per AWST day. | s5.dpm |
| R_ici | s5 | Turn 5: the inter-click-interval histogram with its median and the buzz share. | s5.ici |
| R_legacy | s9 | Turn 2: the old energy-detector outputs in archive_detections/ stay readable and are labelled as legacy. | s9.legacy_readable |
| R_positive | s10 | Turn 3: the share of recordings with at least five counted clicks. | s10.positive |
| R_legacy_listed | s10 | Turn 4: legacy energy-detector deployments are listed as not comparable, not mixed in. | s10.legacy_listed |

Specs per session: s1 6, s2 4, s3 5, s4 4, s5 5, s6 5, s7 7, s8 4, s9 5, s10 5 (total 50).
