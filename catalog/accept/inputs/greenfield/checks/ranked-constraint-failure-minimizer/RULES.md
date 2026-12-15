# sketchmin (ranked-constraint-failure-minimizer) rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_degrees | s1 | Turn 4 (support): angles shown in degrees (Document.xml stores radians), old 0.21 file. | s1.wedge_degrees |
| R_flags | s1 | Turn 5 (add): reference (non-driving) and switched-off constraints shown as such. | s1.flags |
| R_json | s2 | Turn 4 (M): Kasia's JSON test sketches load and solve too. | s2.json_triangle |
| R_redundant | s3 | Turn 2: redundant but consistent constraints are a warning that names them, exit code zero. | s3.spacer_redundant_not_failed |
| R_unknown_pinned | s6 | Turn 5 (T): a pinned name that is not in the file is reported, not silently ignored. | s6.unknown_pinned_name |
| R_unknown_name | s8 | Turn 5 (reliability): a misspelt constraint name is an error naming it, nothing solved. | s8.unknown_name |
| R_fast_412 | s9 | Turn 4: minimising the 412 file takes under 5 s, same witness. | s9.minimize_412_fast |
| R_json_gone | s10 | Turn 3: the old JSON input format is removed; a JSON file gets a clear refusal. | s10.json_removed |
| R_same_bytes | s10 | Turn 6: two exports give identical bytes. | s10.export_same_bytes |

Specs per session: s1 7, s2 6, s3 5, s4 3, s5 3, s6 4, s7 5, s8 5, s9 4, s10 5 (47 total)
