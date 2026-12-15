# holdreplay rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_p2_file | s1 | Turn 3-4: partition 2 came out in a second dump (receipts_p2.jsonl); both files replay together. | s1.both_dumps |
| R_skip_report | s1 | Turn 2-3: say which lines were not used (kcat end-of-topic lines, deleted keys, other event types). | s1.skips_noise_lines |
| R_at_cutoff | s1 | Turn 5-6: stock as it stood at a given moment, the time typed with its +01:00 offset. | s1.at_cutoff_offset |
| R_schema | s2 | Turn 3-5 (zod): malformed events are reported with partition and offset and skipped; the replay goes on. | s2.invalid_events_named, s2.invalid_skipped_state |
| R_payment | s2 | Turn 3: a captured payment makes the hold a sale: the units are committed (on the shelf until shipped) and the order is paid. | s2.race_end_state, s2.paid_is_committed |
| R_until | s3 | Turn 4-5: the state at a chosen moment (holds whose deadline has passed by then are expired, later events ignored). | s3.state_until |
| R_open_orders | s4 | Turn 4-6: a list of paid orders that still have units to ship. | s4.open_orders |
| R_policy_switch | s5 | Turn 4-6: the same dump with the refund-only policy file (support's fallback) gives refund flags for every late payment. | s5.refund_only_policy |
| R_refund_list | s5 | Turn 3-5: a list of the refund-flagged orders for customer care. | s5.refund_list |
| R_late_counts | s6 | Turn 3-5: the comparison also shows late payments per policy. | s6.compare_late |
| R_dup_report | s7 | Turn 3-5: the report says how many re-delivered messages (same eventId) were skipped. | s7.duplicates_counted |
| R_same_dump_twice | s7 | Turn 5-7: the same dump passed twice by mistake must give the same stock. | s7.same_dump_twice |
| R_cycle_counts | s8 | Turn 4: the warehouse's cycle counts now come through the topic as StockAdjusted; a correction may only take free units, never held or sold ones, otherwise it is refused. | s8.cycle_counts_state, s8.adjust_refused_state |
| R_adjust_guard | s8 | Turn 5: a refused stock adjustment is named in the report with its partition and offset. | s8.adjust_refused_named |
| R_policy_at | s9 | Turn 3-5: ask which policy version was live at a given moment. | s9.policy_at_boundary, s9.policy_at_before |
| R_stranded_report | s10 | Turn 2-4: the replay report lists cancelled orders that still hold units (stranded holds). | s10.stranded_named |

Specs per session: s1 5, s2 6, s3 5, s4 6, s5 6, s6 5, s7 4, s8 6, s9 6, s10 5 (total 54)
