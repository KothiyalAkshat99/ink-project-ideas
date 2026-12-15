# readorder rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_interruptions | s2 | Turn 3: paragraphs interrupted mid-sentence are flagged, with what interrupts them and where they continue. | s2.interruptions |
| R_nav_hidden | s5 | Turn 5: the nav is checked and entries whose target is hidden are reported with their label. | s5.nav_hidden |
| R_zip_out | s9 | Turn 2: the result is written as a zipped EPUB laid out like the vendor's. | s9.cleanup_order, s9.epub_container |
| R_changes | s10 | Turn 3: the list of changes is in the audit, refused requests with their reason, and who asked where the list says. | s10.audit |

Specs per session: s1 3, s2 2, s3 3, s4 1, s5 3, s6 1, s7 1, s8 2, s9 3, s10 3
