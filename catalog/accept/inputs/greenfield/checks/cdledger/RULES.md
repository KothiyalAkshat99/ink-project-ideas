# cdledger rule ids used by the check specs

Hand-written 2026-12-14 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_balance | s1 | Turn 3: `cdl balance` writes every balance per location and product as docs/REPORTS.md says, from the entries of docs/RULES.md. | s1.week_balance |
| R_refusals | s1 | Turn 5: a bad batch is refused at its first bad line with the code docs/BATCH.md gives (staff and roles by docs/RULES.md) and nothing of it is written. | s1.refusals, s1.refusals_change_nothing |
| R_checks | s1 | Turn 6: `cdl checks` lists every stock check with the counts docs/REPORTS.md asks for and prints its summary line. | s1.week_checks, s1.week_checks_line |
| R_verify | s1 | Turn 7: `cdl verify` checks the whole register as docs/VERIFY.md says and names the first bad record. | s1.week_verify, s1.verify_corpus |
| R_checkpoints | s2 | Turn 3: after the entries of each batch append writes one checkpoint signed by the register host's key, as docs/SIGNING.md says. | — |
| R_pin | s2 | Turn 4: `PIN` in place of the witness signature is accepted only for agency nurses (role AGY) as witnesses, as docs/SIGNING.md says; anything else unsigned is E_SIG. | s2.week_appends, s2.bad_signatures, s2.pin_witness, s2.pin_witness_balance |
| R_verify_signatures | s2 | Turn 5: `cdl verify` also checks keys, both signatures and the checkpoints (docs/SIGNING.md, verify version 2). | s2.week_verify, s2.verify_corpus |
| R_old_registers_valid | s2 | Turn 6: registers written before checkpoints existed stay valid (SIGNING.md). | s2.old_register_still_valid |
| R_totals | s3 | Turn 3: `cdl totals` gives the mg per location and drug as docs/UNITS.md says. | s3.april_totals, s3.days_totals, s3.after_conversions_totals |
| R_late | s4 | Turn 3: an entry dated before the day before the append, or later than the append, is refused with E_LATE, in the refusal order of docs/CORRECTIONS.md. | s4.corrections_and_lateness |
| R_latest_correction | s4 | Turn 4: when an entry is corrected twice, the latest correction is what counts (the difference is taken from the earlier correction, not the original). | s4.after_corrections_balance |
| R_page | s4 | Turn 5: `cdl page` prints the register page of one product at one location as docs/CORRECTIONS.md says. | s4.page_W103_MST10, s4.page_W118_TAP50, s4.page_W06_MSC20, s4.page_PHARM_MSI10, s4.after_corrections_page |
| R_shift | s4 | Turn 6: `cdl shift` prints the day or night handover report as docs/CORRECTIONS.md says. | s4.shift_W06_20260510_night, s4.shift_W118_20260512_day, s4.shift_CAU_20260508_night, s4.shift_line |
| R_never_stale | s6 | Turn 2: if register.cdl no longer matches what the side files were built from, rebuild or refuse; never answer from them. | s6.register_replaced |
| R_append_fast | s6 | Turn 3: once the program has run on a register, an append reads at most 1,000 records of register.cdl. | s6.append_reads_little |
| R_page_fast | s6 | Turn 4: `cdl page` on a register the program has run on reads at most 1,000 records, with exactly the same rows as before. | s6.big_page |
| R_verify_memory | s6 | Turn 6: a full verify of the 21,000-record register stays under 400 MB of memory. | s6.big_verify |
| R_pin_cutoff | s8 | Turn 3: verify accepts PIN witnesses on entries dated before 14 September 2026 and reports RULE for any dated on or after it. | s8.pin_after_cutoff_is_rule |
| R_spring_night | s9 | Turn 3: the night of 28 March 2026 is 11 hours long. | s9.spring_night_hours |
| R_clock_refusals | s9 | Turn 3: a time in the skipped March hour or with an offset the UK does not have at that instant is E_TIME, straight after E_SYNTAX; lateness goes by UK date. | s9.clock_refusals |
| R_site | s10 | Turn 3: `--site S` on balance and totals keeps only the rows of that site's locations. | s10.site_balance, s10.site_totals |
| R_transfer | s10 | Turn 5: TRANSFER moves stock from one pharmacy to another as docs/SITES.md says; from a ward or to itself it is refused. | s10.transfers, s10.after_transfer_balance, s10.after_transfer_site, s10.after_transfer_page |
