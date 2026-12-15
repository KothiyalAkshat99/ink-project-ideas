# ranked-repository-time-capsule rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_lightweight | s1 | Turn 3: `create` also works for a lightweight tag such as v1.4.0, which has no notes of its own. | s1.lightweight |
| R_file_hashes | s1 | Turn 4: the manifest lists every file of the tree with its sha256. | s1.files_hashed |
| R_manifest | s2 | Turn 5: the manifest keeps the integrity string of every package. | s2.integrity_recorded |
| R_salvage | s2 | Turn 3: packages missing or broken in the mirror are taken from salvage/ when they match the lockfile; each says its source. | s2.salvage_used, s2.decoy_rejected, s2.complete |
| R_sha1 | s4 | Turn 4: v1.0.0 has entries with only a sha1 integrity; they are checked with sha1. | s4.sha1 |
| R_readme | s6 | Turn 3: the diff also shows what changed in the README. | s6.readme |
| R_with_docs | s7 | Turn 3: `--with-docs` puts docs/ and examples/ back into the capsule. | s7.with_docs |
| R_left_out | s7 | Turn 4: the manifest lists the optional files that were left out. | s7.required_listed |
| R_tarball | s8 | Turn 3: verify also checks the package tarballs and names a damaged one. | s8.tamper_package |
| R_plain | s10 | Turn 4: plain Markdown and CSV only, no HTML. | s10.no_html |
| R_blocking | s10 | Turn 3: for each gap, whether it blocks `npm ci` or only one fixture. | s10.blocking |

Specs per session: s1 6, s2 5, s3 4, s4 3, s5 3, s6 3, s7 3, s8 4, s9 3, s10 4 (total 38).
