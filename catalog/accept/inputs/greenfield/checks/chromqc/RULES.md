# chromqc rule ids used by the check specs

Hand-written 2026-12-12 from the `rules:` maps of s<N>.yaml (same format as `gf.checks author` output). A spec
carrying a rule id is skipped until the planner releases that rule.

| rule_id | session | the detail it stands for | specs waiting on it |
|---|---|---|---|
| R_heldout_cdf2 | s1 | Turn 2-4: the HPLC-04's files (64-bit-offset netCDF header) read too. | s1.heldout_cdf2 |
| R_blank_subtract | s3 | Turn 3: the riboflavin area of the blank after the calibration is subtracted from every sample's riboflavin area before quantitation. | s3.blank_subtracted_014, s3.blank_subtracted_003 |
| R_not_reportable | s4 | Turn 3: a batch with any suitability FAIL is not reportable, and its status says so. | s4.hold_not_reportable |
| R_definition | s5 | Turn 3: every reported suitability value names its definition (USP 5% tailing, half-height plates and resolution). | s5.definitions |
| R_refusals | s6 | Turn 4: an approved batch is locked; the analyst cannot review or approve their own batch, the reviewer cannot approve; refused attempts are recorded. | s6.self_review, s6.locked |
| R_edits | s6 | Turn 3: manual integration changes are recorded in the audit trail with who, when, old and new limits and the reason. | s6.audit |
| R_blank_check | s10 | Turn 4: every blank's riboflavin area is checked against the reporting limit in a blanks file per batch; a batch with a blank above it is not reportable. | s10.blanks_003, s10.blanks_014, s10.status_003 |
