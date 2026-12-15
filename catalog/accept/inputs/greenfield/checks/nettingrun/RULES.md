# nettingrun rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_pages | s1 | Turn 3: a statement delivered in two pages (MsgPgntn) is one statement. | s1.de02_pages |
| R_control_totals | s2 | Turn 3: BAI2 control totals (49 record) checked. | s2.bad_control_total |
| R_sniffer | s2 | Turn 4: one call over the mixed folder detects each file's format. | — |
| R_ar_ap | s3 | Turn 3: invoices whose debtor's AP amount differs or is missing are listed. | s3.ar_ap |
| R_auto_settle_flag | s4 | Turn 3: disputed invoices auto-settled and flagged; a switch turns it off. | s4.disputed_flagged, s4.auto_settle_off, s4.auto_settle_off_gb03 |
| R_residual_line | s5 | Turn 4: the netting centre's rounding difference is its own report line. | s5.residual_line |
| R_lock | s6 | Turn 3: a locked cycle re-runs identically and refuses changed inputs. | s6.lock |
| R_confirm | s6 | Turn 4: settlements confirmed against the next month's statements. | s6.confirm |
| R_option_gone | s8 | Turn 1: the auto-settle switch is removed; asking for it says so. | s8.option_refused |
| R_carry | s8 | Turn 3: disputed invoices are listed as carried forward with their age until a release or a credit note resolves them. | s8.carried_forward |
| R_bai2_refused | s9 | Turn 3: a .bai file is refused with a pointer to the canonical archive. | s9.bai_refused |

Specs per session: s1 7, s2 7, s3 5, s4 7, s5 6, s6 5, s7 5, s8 4, s9 4, s10 5 (total 55).
