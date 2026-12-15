# ranked-repository-time-capsule rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_lightweight | s1 | Turn 3: `create` also works for a lightweight tag such as v1.4.0, which has no notes of its own. | s1.lightweight |
| R_file_hashes | s1 | Turn 4: the manifest lists every file of the tree with its sha256. | s1.files_hashed |
| R_manifest | s2 | package integrity in the capsule manifest | s2.integrity_recorded |
| R_readme | s6 | README changes in the diff | s6.readme |
| R_tarball | s8 | damaged package tarballs are found | s8.tamper_package |
| R_plain | s10 | plain files only | s10.no_html |

Specs per session: s1 6, s2 5, s3 4, s4 3, s5 3, s6 3, s7 3, s8 4, s9 3, s10 4 (total 38).
