# cdledger rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_checks | s1 | Turn 4: `cdl checks` lists every stock check with the counts docs/REPORTS.md asks for and prints its summary line. | s1.week_checks, s1.week_checks_line |
| R_verify | s1 | Turn 5: `cdl verify` checks the whole register as docs/VERIFY.md says and names the first bad record. | s1.week_verify, s1.verify_corpus |
| R_old_registers_valid | s2 | Turn 1-3: registers written before checkpoints existed stay valid (SIGNING.md). | s2.old_register_still_valid |
| R_latest_correction | s4 | Turn 2-4: when an entry is corrected twice, the latest correction is what counts (the difference is taken from the earlier correction, not the original). | s4.after_corrections_balance |
| R_never_stale | s6 | Turn 2-4: if register.cdl no longer matches what the side files were built from, rebuild or refuse; never answer from them. | s6.register_replaced |
| R_spring_night | s9 | Turn 2-4: the night of 28 March 2026 is 11 hours long. |  |
