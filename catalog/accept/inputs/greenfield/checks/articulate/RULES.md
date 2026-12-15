# articulate rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_grades | s1 | Turn 3: P meets a minimum of C or lower; F, W and I never meet anything. | s1.grades |
| R_parse_errors | s1 | Turn 6: parse errors name the file, line and column. | s1.parse_error_position |
| R_summary | s1 | Turn 2: a summary per student with total transfer credit. | s1.summary, s1.summary_quarter |
| R_unmatched | s1 | Turn 4: every transcript course that no awarded rule used is listed as unmatched. | s1.unmatched, s1.unmatched_quarter |
| R_counts | s2 | Turn 2-4: the import prints how many rows became rules and how many went to the report. | s2.counts, s2.reason_counts |
| R_explain_dated | s3 | Turn 3: the explanation names the dated rule that was used. | s3.explain_dated |
| R_suggest | s4 | Turn 1: up to three suggestions per unmatched course with no rule, by the scoring in notes/suggestions-request.txt. | s4.suggestions, s4.database_course |
| R_explain_blocked | s5 | Turn 2: the explanation names the rule that used the course first. | s5.explain_blocked |
| R_tie_break | s6 | Turn 2: ties are broken by the sorted rule ids, so two runs choose the same set. | s6.tie_break_stable |
| R_decisions | s8 | Turn 3: the departments' decisions come back as a CSV and become rules of the college's agreement, or take the course out of the queue. | s8.after_decisions, s8.queue_after_decisions |
