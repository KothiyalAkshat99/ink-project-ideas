# ranked-civic-works-project-evidence-register rule ids used by the check specs

Written from the `rules:` maps of s<N>.yaml (hand-written specs, 2026-12-11; same layout as `gf.checks author`).
A spec carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_sections | s1 | Turn 3: subtotals per section of the bid for her monthly summary. | s1.sections |
| R_json | s1 | Turn 5: the item list also as JSON for her scripts, agreeing with the table to the cent. | s1.all_items_json |
| R_no_work | s2 | Turn 4: rain days with no lines are listed as no-work days. | s2.no_work_days |
| R_bad_cell | s2 | Turn 6: a report with a bad quantity cell is refused alone with file and row; the rest imports. | s2.bad_cell |
| R_compare | s3 | Turn 2: compare the workbook's paid estimates with the ones built from the reports, naming item, difference and report. | s3.compare_estimate2 |
| R_due | s3 | Turn 4: Estimate 3 for May, with the amount due against what was actually paid on Estimates 1 and 2. | s3.estimate3, s3.paid_as_paid, s3.may_lines, s3.no_float_drift, s3.estimate3_deterministic |
| R_item_view | s4 | Turn 3: an item view listing the reports behind an item. | s4.item_view |
| R_screenshot | s4 | Turn 4: the headless mode renders the window to a PNG. | s4.screenshot |
| R_history | s5 | Turn 3: contract amount history by change order. | s5.history |
| R_database | s5 | Turn 4: one contract database for bid, reports, estimates and change orders; importing again doubles nothing. | s5.reimport_idempotent |
| R_estimate4 | s6 | Turn 2: Estimate 4 from the reports, with the retainage split at 50 %; the unknown item is not paid. | s6.estimate4, s6.retainage_not_whole_month, s6.unknown_not_paid |
| R_frozen | s6 | Turn 4: a paid estimate never changes; a late report counts in the next one. | s6.frozen_after_paid |
| R_approvals | s7 | Turn 3: work a subcontractor is not approved for is flagged with its report; wildcards and items added by change order count. | s7.unapproved, s7.wildcard_ok |
| R_statement | s7 | Turn 5: per-subcontractor statement for a month. | s7.statement |
| R_reason | s8 | Turn 3: she chooses which report counts; the decision records who, when and why, and the estimate uses it. | s8.resolved_quantity, s8.decision_record, s8.paid_estimate_kept |
| R_block | s8 | Turn 4: a final estimate is refused while a ticket dispute is open, naming it. | s8.blocked_while_open |
| R_speed | s9 | Turn 2: the whole export imports in seconds. | s9.import_speed |
| R_bg_import | s9 | Turn 4: the window imports in the background with progress. | s9.window_import |
| R_overrun | s10 | Turn 4: an over/underrun table per item for the close-out letter. | s10.overrun_table |
| R_old_import | s10 | Turn 3: the old per-file import command is removed and tells scripts to use the folder import. | s10.old_import_removed |
| R_packet | s10 | Turn 5: the audit packet folder, every paid quantity with its reports, the change orders, decisions and estimate history; written twice it is the same. | s10.audit_packet, s10.packet_twice |

Specs per session: s1 7, s2 7, s3 7, s4 5, s5 8, s6 6, s7 5, s8 6, s9 5, s10 5 (total 61).
