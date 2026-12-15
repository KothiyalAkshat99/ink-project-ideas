# ranked-generated-file-forensic-diff rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_artifact | s1 | Turn 2: one generated file can be shown with its generator, version and input hashes. | s1.input_hash |
| R_inputs | s1 | Turn 3: the distinct source inputs of a build are listed, each once; generated outputs used as inputs are not sources. | s1.inputs |
| R_bad_manifest | s2 | broken manifest input | s2.bad_manifest |
| R_no_protoc | s5 | generator not available | s5.protoc |
| R_no_mutation | s5 | replay leaves the checkout alone | s5.src_untouched |
| R_incremental | s9 | Turn 2: after an edit, an incremental rescan gives exactly the same result as a full scan. | s9.incremental |
| R_plain | s10 | plain report formats | s10.no_html |
| R_json | s10 | Turn 4: the report folder has a report.json with the causes (generator and version, or input and commit) and their files with class. | s10.json |

Specs per session: s1 6, s2 4, s3 4, s4 4, s5 4, s6 3, s7 3, s8 4, s9 4, s10 4 (total 40).
