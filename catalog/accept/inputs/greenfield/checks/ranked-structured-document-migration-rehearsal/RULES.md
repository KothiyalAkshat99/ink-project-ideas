# migdry rule ids used by the check specs

Hand-written 2026-12-11 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_missing | s1 | Turn 2: the profile also says how often each field is missing. | s1.agent_code_missing |
| R_epoch_london | s2 | Turn 2-4: epoch dates are local midnight in London (the mobile app), so take the London date. | s2.epoch_london_midnight |
| R_custref | s2 | Turn 3-5: 2013-2015 docs carry custRef instead of customer_id; same thing, C + the five digits. | s2.custref_mapped |
| R_polno_tidy | s2 | Turn 3-5: polNo sometimes has spaces or lower case; the policy number is trimmed and upper case. | s2.policy_number_tidy |
| R_line1_60 | s3 | Turn 3-5: address line1 is at most 60 characters in the new schema; truncation is a loss too. | s3.line1_truncation_listed |
| R_rider_parent | s4 | Turn 3: each rider carries its position (seq) and the parent policy number. | s4.keyed_riders_numeric_order, s4.array_riders |
| R_optin | s5 | Turn 3-5: marketing_optin (Y/N/yes/true...) maps to marketing_opt_in true/false, null when absent. | s5.optin_boolean |
| R_loss_needs_approval | s5 | Turn 2-4: every lossy rule (rounding, truncation) needs its approval id too, not only drops. | s5.unapproved_rounding_stops_run |
| R_customers | s6 | Turn 3: customers are migrated with their own mapping and schema, and rebuild the same way as policies. | s6.rebuild_customer, s6.customer_migrated |
| R_bad_date_quarantine | s7 | Turn 3-5: an impossible date (31/02) quarantines the record with reason bad date. | s7.counts, s7.bad_date_quarantined, s7.all_quarantined_ids |
| R_status_default | s8 | Turn 2-4: v4 also changes the default for a missing status from live to unknown. | s8.status_default_changed, s8.total_changed |
| R_resume_summary | s9 | Turn 3-5: after a resume the summary counts the whole run, not only the part after the restart. | s9.resume_summary_whole_run |
| R_lineage | s10 | Turn 2-4: field lineage per target column (which legacy field or fields feed it). | s10.lineage_premium |
| R_force_gone | s10 | Turn 3: the --force flag is removed; using it is refused with a clear message. | s10.force_removed |

Specs per session: s1 5, s2 8, s3 5, s4 4, s5 4, s6 6, s7 6, s8 5, s9 4, s10 4 (total 51)
