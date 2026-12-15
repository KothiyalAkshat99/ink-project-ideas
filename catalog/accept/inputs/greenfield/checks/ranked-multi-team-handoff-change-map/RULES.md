# handoffdiff rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_list_rev | s1 | Turn 4: list the handoffs as they were at an older revision (the lab still reads an old copy). | s1.list_at_lab_rev |
| R_block_errors | s1 | Turn 6 (hunt): a handoff with a repeated id and a broken YAML block is reported with file:line, not half-read. | s1.block_errors |
| R_ack_refs | s2 | Turn 3: an ack may name a tag or a branch; it is stored as the full commit id it meant at that moment. | s2.ack_branch_resolved |
| R_ack_unknown | s2 | Turn 5: a typo in a commit id must be refused, not stored. | s2.ack_unknown_refused |
| R_lab_baseline | s3 | Turn 4: the lab view against its own (older) ack, including a whole handoff created since. | s3.lab_since_old_ack |
| R_due_slip | s4 | Turn 4 (add+M): a commitment whose prerequisite due date moved is impacted too, with that reason. | s4.due_slip |
| R_cycles | s4 | Turn 6 (hunt): depends_on cycles and unknown ids are reported, never loop. | s4.cycle_terminates |
| R_jira_labels | s5 | Turn 4: Jira repeats the Labels column; every handoff:<id> label in either column counts. | s5.second_label_column |
| R_orphans | s5 | Turn 5: a question on a commitment that no longer exists is kept and marked, never dropped. | s5.orphan_kept |
| R_unlabelled | s5 | Turn 6: a Jira row without a handoff label is reported, not attached anywhere. | s5.unlabelled_reported |
| R_question_add | s5 | Turn 2: questions can be added to a commitment by hand and resolved; they stay with the commitment id when its text changes. | s5.survives_doc_edits, s5.resolve_closes |
| R_impact_no_leak | s6 | Turn 4: impact reasons never name or quote hidden items. | s6.impact_no_leak |
| R_merge_reformat | s7 | Turn 3 (B?): reformatting (YAML block lists, rewrapped prose) is not an edit. | s7.reformat_only |
| R_resolve | s8 | Turn 3: resolve a conflict by naming the value; the rest stay listed. | s8.resolve_one, s8.resolved_value |
| R_rename | s9 | Turn 4: a renamed evidence file with identical content is reported as renamed, not changed. | s9.renamed_not_changed |
| R_who_when | s10 | Turn 3: each change in the report says who changed it and on which date. | s10.who_and_when |
| R_archive | s10 | Turn 5 (L): the 2023-2026 archive (1,900 commits, 24 handoffs) reports in seconds. | s10.archive_speed |
| R_report_json | s10 | Turn 2: the same report comes as JSON for the release script. | s10.report_json |

Specs per session: s1 8, s2 5, s3 6, s4 5, s5 6, s6 6, s7 5, s8 5, s9 5, s10 7
