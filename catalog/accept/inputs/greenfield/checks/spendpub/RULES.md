# spendpub rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_summary | s1 | Turn 2-4: after publishing, print the month's row count and net total so Rhodri can tie it to the ledger report. | s1.summary |
| R_same_bytes | s1 | Turn 3-5: publishing the same month from the same extract twice gives a byte-identical file. | s1.same_bytes |
| R_redaction_log | s2 | Turn 2-4: a redaction log per month: each redacted transaction with the supplier number, the register type and the register entry that caused it. | s2.redaction_log |
| R_queue | s3 | Turn 2: the review queue as a CSV (council,supplier_no,supplier_name,reason) for the information governance officer. | s3.queue |
| R_reuse | s3 | Turn 4: a decision is stored and reused: a supplier decided in December is never queued again in January. | s3.decisions_reused |
| R_decide | s3 | Turn 4: a decide command records the supplier's type, who decided and a note, and releases the month. | s3.december_after_review, s3.personal_names_never_out |
| R_changes | s5 | Turn 2: a what-changed-since-first-publication report of added, removed and changed transactions, as a CSV. | s5.what_changed |
| R_no_empty_version | s5 | Turn 4: republishing a month whose content did not change makes no new version. | s5.no_change_no_version |
| R_cards | s5 | Turn 3: card spend goes in the monthly file too: purchase-card lines over £500 as Purchase card, code 5901, merchant as supplier, blank ID, a Merchant Category column at the end, never the cardholder. | s5.card_lines_in_january |
| R_reconciliation | s6 | Turn 2-4: a reconciliation per month: ledger net total = published total + total below the threshold, and the netted pairs listed. | s6.reconciliation |
| R_split | s9 | Turn 2: the second check, invoices split under the threshold. | s9.split_invoices |
| R_inactive_all | s9 | Turn 4: every payment to a supplier marked INACTIVE on the payment date, not only those over the threshold. | s9.inactive_supplier |
| R_stages | s10 | Turn 2: a stages listing shows where a month is and what it waits for. | s10.stage_listing |
