# cfrwatch rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_asof | s1 | Turn 2-4: 'as of D' is the latest stored version dated on or before D. | s1.asof |
| R_bad_citation | s2 | Turn 2-4: a register line whose citation is not in the stored text, or whose procedure is unknown, is reported by line and not imported. | s2.bad_lines |
| R_untagged | s3 | Turn 1-3: changes to paragraphs nobody tagged create no item. | s3.untagged |
| R_editorial | s3 | Turn 3-5 (until s7): editorial-only changes (whitespace, punctuation, case, renumbered cross-references, one misspelt word) close themselves. | s3.editorial |
| R_unchanged | s4 | Turn 2-4: paragraphs whose text did not change are not reported as rewritten. | s4.unchanged |
| R_low_conf | s5 | Turn 2-4: a tag whose best match is weak (below 0.85 word similarity) is not moved silently; it goes to the review list. | s5.review_list |
| R_no_autoclose | s7 | Turn 1-3: no item closes without a named reviewer's sign-off, editorial or not. | s7.no_autoclose |
