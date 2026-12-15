# retainrule rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_all_problems | s1 | Turn 2: check reports every problem in a file with its line number, not just the first one, and exits non-zero. | s1.draft_every_problem |
| R_diff | s1 | Turn 3: `schedule diff` two revisions lists classes added, removed, and changed in period, trigger or action. | s1.diff_rev2_rev3, s1.diff_rev1_rev2 |
| R_schedule_at | s1 | Turn 4: "which revision was in force on a date" with that revision's classes. | s1.in_force_2019, s1.in_force_new_year |
| R_unclassified_report | s2 | Turn 2-4: an unclassified report: every record no rule matched, per system, with a count. | s2.unclassified_report |
| R_open_batch_once | s3 | Turn 5: a record already in an earlier batch that is not yet disposed of is not proposed again next month. | s3.second_month_only_new |
| R_signed_entries | s3 | Turn 3: each approval entry records who, which role, when, and a SHA-256 digest of the batch contents it approved. | s3.approval_entries_signed |
| R_order_enforced | s3 | Turn 4: approvals only in the order business owner, records lead, legal; nothing is disposed of before all three. | s3.no_disposal_out_of_order |
| R_dispose | s3 | Turn 3: `retainrule dispose` deletes the approved destroy folders of a fully approved batch on the share, tried on the Finance test copy. | s3.testcopy_proposal, s3.direct_delete_after_full_chain |
| R_trigger_set | s4 | Turn 2-4: record a missing trigger date for one record (who, when, a note); the record leaves the queue and is judged on that date. | s4.trigger_set_due, s4.trigger_set_leaves_queue |
| R_active_not_queued | s4 | Turn 3-5: a record with no trigger date that was active within its retention period is simply open: not queued. | s4.recently_active_not_queued |
| R_hold_report | s5 | Turn 3: a hold report: each hold with its selector, reason, who/when, status (active or released with the release reason) and how many records it covers. | s5.hold_report |
| R_hold_after_approval | s5 | Turn 4: a hold placed after a batch was approved still stops those records being disposed of; the batch records the withdrawal. | s5.hold_after_approval |
| R_release | s5 | Turn 2: a hold is released with a reason; after that its records come back in the next proposal if they are due. | s5.holds_then_release, s5.case_hold_covers_case_and_folder, s5.custodian_hold, s5.path_hold |
| R_diff_transition | s6 | Turn 2: schedule diff shows the transitional rules of a revision as well as the period changes. | s6.diff_shows_transition |
| R_revision_column | s6 | Turn 4: every proposal row names the revision whose period was applied (3 for records kept on the old period by a transition). | s6.april_proposal, s6.revision_column |
| R_manifest_fields | s7 | Turn 2: the manifest carries, per item, path, size, class, schedule revision, batch and the batch's approval digest. | s7.manifest_fields |
| R_unexpected_confirmation | s8 | Turn 2-4: a confirmation for a path that is not in the batch's manifest is reported as an exception, never silently accepted. | s8.unexpected_confirmation |
| R_age_days | s8 | Turn 3: `retainrule age` writes reports/ageing.txt with every manifest item still unconfirmed and its age in days since the manifest, flagging anything over 30 days. | s8.ageing_lists_unconfirmed, s8.ageing_days, s8.ageing_clear_when_complete |
| R_explain_sample | s9 | Turn 2-4: explain every record in an auditor sample CSV at once, as JSON lines with the same field names. | s9.explain_sample |
| R_archive_hold | s10 | Turn 2: the archive's litigation_hold flag counts as a hold in retainrule (shown in the hold report as coming from the archive). | s10.june_proposal, s10.archive_hold |
| R_mail_queue | s10 | Turn 4: archive folders whose class needs a trigger the archive cannot supply (grant-closed) go to the trigger-needed queue, judged on newest_item. | s10.mail_queue |
