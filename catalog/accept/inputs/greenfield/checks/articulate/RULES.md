# articulate rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_summary | s1 | Turn 2-4: a summary per student with total transfer credit. | s1.summary |
| R_unmatched | s1 | Turn 2-5: every transcript course that no awarded rule used is listed as unmatched. | s1.unmatched |
| R_counts | s2 | Turn 2-4: the import prints how many rows became rules and how many went to the report. | s2.counts |
| R_suggest | s4 | Turn 1-2: up to three suggestions per unmatched course with no rule, by the scoring in notes/suggestions-request.txt. | s4.suggestions |
