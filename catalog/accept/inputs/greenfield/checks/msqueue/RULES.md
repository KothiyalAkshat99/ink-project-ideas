# msqueue rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_refusals_named | s1 | Turn 3: refused form rows are listed with their file line number (header = line 1) and the reason: unknown method, empty sample id, sample id repeated within the submission. | s1.refusals_with_lines |
| R_bad_header | s1 | Turn 5: a form export missing an expected column (an old form version without Sample ID) is refused as a whole, naming the missing column, with a nonzero exit. | s1.broken_form_refused |
| R_too_many | s2 | Turn 3: a run list that needs more than two plates is refused with a message. | s2.too_many_samples_refused |
| R_masslynx | s2 | Turn 4: the Xevo run list is written as a MassLynx sample list like the February example. | s2.masslynx_row, s2.masslynx_full |
| R_masshunter | s2 | Turn 6: the triple-quad run list is written as a MassHunter worklist like the February example. | s2.masshunter_row |
| R_summary | s3 | Turn 2: the plan summary gives the number of changeovers and the minutes they take. | s3.changeover_minutes |
| R_cancelled_booking | s3 | Turn 4: PPMS bookings with STATUS:CANCELLED are ignored. | s3.cancelled_booking_ignored |
| R_after_booking | s3 | Turn 5: after a booked window the system comes back with the user's column: a 45-minute changeover, then Blank and QC before the next sample (the QC count restarts); a changeover that falls right after a booking also takes 45 minutes. | s3.qqq_with_bookings, s3.after_booking_setup, s3.overnight_booking_full_changeover |
| R_late_report | s4 | Turn 2-3: the plan summary reports late minutes: per submission, end of its last sample after its deadline day, summed. | s4.late_minutes |
| R_whatif_late | s4 | Turn 3: a what-if for an extra batch accepted as urgent: everyone's finish before and after, marking every submission that becomes late. | s4.whatif_table, s4.whatif_names_late |
| R_status | s5 | Turn 2: a status per submission: samples done, waiting and on hold. | s5.status_after_day1 |
| R_mail | s5 | Turn 4: one .eml into the relay's outbox when a submission completes, to the group's contact. | s5.complete_notification |
| R_hold_second_failure | s5 | Turn 5: the second failed or aborted injection of a sample puts it on hold (not back in the queue) and tells the group. | s5.hold_after_second_failure, s5.hold_notification |
| R_once | s5 | Turn 6: applying the same log again changes nothing and sends no second notification. | s5.update_twice_is_harmless, s5.no_second_mail |
| R_wait_for_instrument | s5 | Turn 7: a new plan never starts before the last injection in the applied logs finished. | s5.not_before_instrument_free |
| R_audit | s6 | Turn 3: an audit of any period from a log and its QC verdicts, as CSV: every sample injection ok, invalid or still open. | s6.week14_audit, s6.failed_qc_invalidates |
| R_aborted_qc | s6 | Turn 3: aborted or failed QC injections, and QCs with a FAIL verdict, are not passing QCs. | s6.aborted_qc_not_counted |
| R_method_break | s6 | Turn 4: a bracket never spans a method change; a tail whose history ends in the same method without a closing QC is open, not invalid. | s6.overnight_stop_method_change |
| R_migration | s7 | Turn 2: future PPMS bookings become queue submissions (BK-<uid>, <group>-BK<yymmdd>-nn, submitted at the booking's creation time); cancelled ones are skipped. | s7.migrated_plan, s7.migration_names_bookings |
| R_history | s7 | Turn 4: bookings that started before the migration date go into the history (listed by the history command), not into the queue. | s7.past_booking_in_history, s7.past_booking_not_queued |
| R_migrate_once | s7 | Turn 5: running the migration again with the same export adds nothing. | s7.migrate_twice |
| R_sciex | s8 | Turn 2: the ZenoTOF plan is exported as a SCIEX OS batch file like the example in instrument_examples/. | s8.zeno_export_rows, s8.zeno_export_full |
| R_strategy_names | s8 | Turn 3: strategies are chosen by name (fifo, batched, fair) on any instrument, including the ZenoTOF. | s8.zeno_fifo_strategy |
| R_unknown_strategy | s8 | Turn 5: an unknown strategy name is refused with the list of available strategies, no traceback. | s8.unknown_strategy |
| R_updated_time | s9 | Turn 2-4: the status file's updated column is the time of the submission's last change (from the log), YYYY-MM-DD HH:MM. | s9.updated_column |
| R_notify_ignored | s9 | Turn 3: a notify.toml still in the facility folder is reported as ignored (e-mail is gone), not silently used. | s9.notify_config_ignored |
| R_backlog | s10 | Turn 2: the 2,000-sample Xevo backlog is planned within seconds, also with --improve, the same on every run. | s10.backlog_greedy_objective, s10.backlog_samples, s10.backlog_fast, s10.backlog_deterministic |
